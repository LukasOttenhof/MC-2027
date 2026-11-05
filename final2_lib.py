"""Shared code for the final2 run (v3 sample, v3 cleaning and filters, seed 2027).

- load_base(): v3 sample + naturalness_v3 CE + spread measures + repo controls
- first-version preparation (front matter, cleaning, v3 filters) and scoring with saved fold models
- fold variants (repo OR verified MinHash near-duplicate at threshold t) and KenLM fold models kept on disk
  (out/final2_models on E:) so held-out first versions can be scored with the model that held out their skill
- hurdle(): generic R hurdle fit (A: glmer binomial; B: glmmTMB truncated_nbinom2 + offset; glm.nb check with
  repo-clustered SEs; LRTs for the two CE terms)
"""
import re
import subprocess
import tempfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from datasketch import MinHashLSH

import naturalness as N
import spread as S
from baseline_readmes import clean_readme
from build_sample_v3 import MAX_NONLATIN, MIN_PROSE_TOKENS, nonlatin_share

OUT = N.OUT
SEED = 2027
COLLECTION_END = pd.Timestamp("2026-07-23", tz="UTC")
MODEL_DIR = OUT / "final2_models"
CE_TERMS = ["z_body_ce", "z_desc_ce"]
BASE_FX = ["agent", "c_log_tokens", "c_log_stars", "has_scripts"]
CONTROLS = ["c_log_repo_age_days", "c_log_days_since_push"]
write_section = S.write_results_section


# ------------------------------------------------------------------ data ----
def repo_controls(db, repos):
    con = S.connect(db)
    r = pd.read_sql("SELECT full_name AS repo_full_name, created_at, pushed_at FROM repos", con)
    con.close()
    r = r[r["repo_full_name"].isin(set(repos))].copy()
    created = pd.to_datetime(r["created_at"], utc=True)
    pushed = pd.to_datetime(r["pushed_at"], utc=True)
    r["repo_age_days"] = (COLLECTION_END - created).dt.total_seconds() / 86400
    r["days_since_push"] = ((COLLECTION_END - pushed).dt.total_seconds() / 86400).clip(lower=0)
    r["log_repo_age_days"] = np.log(r["repo_age_days"])
    r["log_days_since_push"] = np.log(r["days_since_push"] + 1)
    return r[["repo_full_name", "repo_age_days", "days_since_push", "log_repo_age_days", "log_days_since_push"]]


def load_base(db="/mnt/e/Downloads2/agent_skills_release.db"):
    """v3 sample (cleaned bodies prepared) + v3 CE + spread measures + repo controls, in sample order."""
    s = pd.read_parquet(OUT / "sample_canonical_v3.parquet")
    s["raw_body"] = s["body"]
    s["body"] = s["body"].map(lambda b: clean_readme(b)[0])
    s = N.prepare(s)
    nat = pd.read_parquet(OUT / "naturalness_v3.parquet")[
        ["repo_full_name", "path", "fold", "group", "ce_prose_n3", "ce_desc_n3"]]
    s = s.merge(nat, on=["repo_full_name", "path"], how="left", validate="one_to_one")
    sp = pd.read_parquet(OUT / "spread.parquet")[["repo_full_name", "path", "near_spread", "exact_spread"]]
    s = s.merge(sp, on=["repo_full_name", "path"], how="left", validate="one_to_one")
    s = s.merge(repo_controls(db, s["repo_full_name"]), on="repo_full_name", how="left", validate="many_to_one")
    s["agent"] = s["first_agent"].astype(int)
    s["edited"] = (s["commit_count"] > 1).astype(int)
    return s.reset_index(drop=True)


FM_RE = re.compile(r"\A﻿?---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(\r?\n|\Z)", re.DOTALL)


def front_matter_description(text):
    m = FM_RE.match(text or "")
    if not m:
        return None
    try:
        fm = yaml.safe_load(m.group(1))
    except yaml.YAMLError:
        return None
    if not isinstance(fm, dict) or fm.get("description") is None:
        return None
    return str(fm["description"])


def prepare_first_versions(base, english_mask):
    """Merge mined first versions onto base rows; clean, filter (v3 rules) and tokenize. Returns a frame
    indexed like base rows (column idx) with fv_status and first-version lines/tokens."""
    fv = pd.read_parquet(OUT / "first_versions_final2.parquet")
    key = base[["repo_full_name", "path"]].reset_index().rename(columns={"index": "idx"})
    fv = fv.merge(key, on=["repo_full_name", "path"], how="inner", validate="one_to_one")
    ok = fv["status"] == "ok"
    fv["fv_status"] = np.where(ok, "ok", "not retrieved: " + fv["reason"].astype(str))
    text = fv["first_version"].fillna("")
    fv["description"] = text.map(front_matter_description)
    fv["body"] = text.map(lambda t: clean_readme(N.FRONT_MATTER_RE.sub("", t, count=1))[0])
    fv.loc[ok & fv["description"].isna(), "fv_status"] = "no front-matter description"
    fv["description"] = fv["description"].fillna("")
    fv = N.prepare(fv)
    prose = fv["body"].map(lambda b: N.split_body(b)[0])
    fv["fv_nonlatin_share"] = prose.map(nonlatin_share)
    eng = np.zeros(len(fv), dtype=bool)
    cand = (fv["fv_status"] == "ok").to_numpy()
    eng[cand] = english_mask(fv.loc[cand, "body"].tolist())
    rules = [(fv["fv_status"] == "ok") & ~eng, (fv["fv_status"] == "ok") & (fv["fv_nonlatin_share"] >= MAX_NONLATIN),
             (fv["fv_status"] == "ok") & (fv["prose_tokens"] < MIN_PROSE_TOKENS)]
    labels = ["fails v3 filter: not English", f"fails v3 filter: non-Latin share >= {MAX_NONLATIN}",
              f"fails v3 filter: < {MIN_PROSE_TOKENS} prose tokens"]
    for m, lab in zip(rules, labels):
        fv.loc[m & (fv["fv_status"] == "ok"), "fv_status"] = lab
    return fv


# ------------------------------------------------------------------ folds ----
class BandIndexT(S.BandIndex):
    """spread.BandIndex at an arbitrary Jaccard threshold."""

    def __init__(self, hv, threshold):
        lsh = MinHashLSH(threshold=threshold, num_perm=N.NUM_PERM)
        self.b, self.r = lsh.b, lsh.r
        self.mult = np.random.default_rng(SEED).integers(1, 2**63, size=self.r, dtype=np.uint64) | np.uint64(1)
        keys = self.band_keys(hv)
        self.order = np.argsort(keys, axis=0, kind="stable")
        self.sorted = np.take_along_axis(keys, self.order, axis=0)


def neighbours(hv_q, hv_db, index, threshold, chunk=2000):
    """Per query row: indexed rows with MinHash Jaccard >= threshold."""
    out = []
    for k in range(0, len(hv_q), chunk):
        for i, cand in enumerate(index.candidates(hv_q[k:k + chunk])):
            if len(cand) == 0:
                out.append(cand)
                continue
            jac = (hv_db[cand] == hv_q[k + i]).mean(axis=1)
            out.append(cand[jac >= threshold])
    return out


def sample_minhash(bodies):
    with Pool(14) as pool:
        return np.vstack(pool.map(S.minhash_tokens, [S.body_tokens(b) for b in bodies], chunksize=200))


def fold_variant(hv, repos, threshold):
    """Groups = repo OR verified near-duplicate (Jaccard >= threshold); GroupKFold(10). Returns folds, info."""
    nb = neighbours(hv, hv, BandIndexT(hv, threshold), threshold)
    uf = N.UnionFind(len(hv))
    first = {}
    for i, r in enumerate(repos):
        uf.union(i, first.setdefault(r, i))
    pairs = 0
    for i, js in enumerate(nb):
        for j in js:
            if j > i:
                pairs += 1
                uf.union(i, int(j))
    groups = np.array([uf.find(i) for i in range(len(hv))])
    sizes = pd.Series(groups).value_counts()
    return N.fold_ids(groups), {"threshold": threshold, "near_duplicate_pairs": pairs, "n_groups": len(sizes),
                                "largest_group": int(sizes.max()), "largest_group_pct": 100 * sizes.max() / len(hv)}


# ------------------------------------------------------------------ language models ----
DOCS = None  # list of line lists for training, shared with forked workers


def _train(task):
    import kenlm
    path, train_idx, order = task
    if path.exists():
        return str(path)
    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        train_path, arpa = workdir / "train.txt", workdir / "m.arpa"
        with open(train_path, "w", encoding="utf-8") as fh:
            for i in train_idx:
                fh.write("\n".join(DOCS[i]) + "\n")
        res = subprocess.run([N.tool("lmplz"), "-o", str(order), "--discount_fallback", "-S", "2G", "-T", str(workdir),
                              "--text", str(train_path), "--arpa", str(arpa)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(res.stderr[-2000:])
        tmp_bin = path.with_suffix(".tmp")
        subprocess.run([N.tool("build_binary"), str(arpa), str(tmp_bin)], check=True, capture_output=True)
        tmp_bin.rename(path)
    print(f"  trained {path.name}", flush=True)
    return str(path)


def train_fold_models(name, folds, docs, order, workers=4):
    """Train (or reuse) one KenLM model per fold on all other folds' docs. Returns model paths by fold."""
    global DOCS
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    DOCS = docs
    has = np.array([N.n_tokens(d) > 0 for d in docs])
    tasks = [(MODEL_DIR / f"{name}_o{order}_k{k}.bin", np.where((folds != k) & has)[0], order)
             for k in range(N.N_FOLDS)]
    with Pool(workers) as pool:
        paths = pool.map(_train, tasks)
    return paths


def score_with_folds(name, folds, order, docs_by_set):
    """docs_by_set: {set_name: (doc lists aligned to sample rows, mask of rows to score)}. Each row is scored by
    the model of its own fold. Returns {set_name: array of CE}."""
    import kenlm
    out = {k: np.full(len(folds), np.nan) for k in docs_by_set}
    for k in range(N.N_FOLDS):
        model = kenlm.Model(str(MODEL_DIR / f"{name}_o{order}_k{k}.bin"))
        for set_name, (docs, mask) in docs_by_set.items():
            for i in np.where((folds == k) & mask)[0]:
                out[set_name][i] = N.doc_ce(model, docs[i])
        del model
    return out


# ------------------------------------------------------------------ hurdle models ----
R_HURDLE = r"""
suppressPackageStartupMessages({library(lme4); library(glmmTMB); library(MASS); library(sandwich)})
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1]); e <- read.csv(args[2]); stem <- args[3]
fx1 <- args[4]; fx0 <- args[5]; do_lrt <- args[6] == "1"
d$repo <- factor(d$repo); e$repo <- factor(e$repo)
catch <- function(expr, env) withCallingHandlers(expr,
  warning = function(w) { env$w <- c(env$w, conditionMessage(w)); invokeRestart("muffleWarning") })
wald <- function(est, se, model, method, converged, note, n, n_repos, singular = NA) {
  z <- est / se
  data.frame(model = model, term = names(est), estimate = est, se = se, z = z, p = 2 * pnorm(-abs(z)),
             method = method, converged = converged, singular = singular, note = note, n = n, n_repos = n_repos,
             row.names = NULL)
}
fitA <- function(fx) {
  env <- new.env(); env$w <- character(0)
  m <- catch(glmer(as.formula(paste("any ~", fx, "+ c_log_age + (1 | repo)")), data = d, family = binomial,
                   control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))), env)
  msgs <- unique(c(env$w, m@optinfo$conv$lme4$messages))
  list(m = m, ok = length(msgs) == 0, note = paste(msgs, collapse = " | "))
}
fitB <- function(fx) {
  env <- new.env(); env$w <- character(0)
  m <- tryCatch(catch(glmmTMB(as.formula(paste("count ~", fx, "+ offset(log_age) + (1 | repo)")), data = e,
                              family = truncated_nbinom2, REML = FALSE), env),
                error = function(err) { env$w <- c(env$w, conditionMessage(err)); NULL })
  ok <- !is.null(m) && m$fit$convergence == 0 && isTRUE(m$sdr$pdHess)
  list(m = m, ok = ok, note = paste(unique(env$w), collapse = " | "))
}
a1 <- fitA(fx1)
rA <- wald(fixef(a1$m), sqrt(diag(as.matrix(vcov(a1$m)))), "A", "lme4::glmer binomial (1|repo), ML Laplace",
           a1$ok, a1$note, nrow(d), nlevels(droplevels(d$repo)), isSingular(a1$m))
b1 <- fitB(fx1)
if (!is.null(b1$m)) {
  rB <- wald(fixef(b1$m)$cond, sqrt(diag(vcov(b1$m)$cond)), "B", "glmmTMB truncated_nbinom2 (1|repo), ML",
             b1$ok, b1$note, nrow(e), nlevels(droplevels(e$repo)))
} else {
  rB <- data.frame(model = "B", term = NA, estimate = NA, se = NA, z = NA, p = NA, method = "glmmTMB truncated_nbinom2",
                   converged = FALSE, singular = NA, note = b1$note, n = nrow(e), n_repos = nlevels(droplevels(e$repo)))
}
env <- new.env(); env$w <- character(0)
g <- catch(glm.nb(as.formula(paste("count ~", fx1, "+ offset(log_age)")), data = e), env)
rC <- wald(coef(g), sqrt(diag(vcovCL(g, cluster = ~repo))), "B_check", "MASS::glm.nb, cluster-robust SE by repo",
           g$converged && length(env$w) == 0, paste(unique(env$w), collapse = " | "), nrow(e), nlevels(droplevels(e$repo)))
write.csv(rbind(rA, rB, rC), paste0(stem, "_coefs.csv"), row.names = FALSE)
if (do_lrt) {
  a0 <- fitA(fx0); lA <- anova(a0$m, a1$m)
  lrt <- data.frame(model = "A", chisq = lA$Chisq[2], df = lA$Df[2], p = lA[["Pr(>Chisq)"]][2],
                    converged_both = a0$ok && a1$ok, n = nrow(d))
  b0 <- fitB(fx0)
  if (!is.null(b0$m) && !is.null(b1$m)) {
    lB <- anova(b0$m, b1$m)
    lrt <- rbind(lrt, data.frame(model = "B", chisq = lB$Chisq[2], df = lB[["Chi Df"]][2], p = lB[["Pr(>Chisq)"]][2],
                                 converged_both = b0$ok && b1$ok, n = nrow(e)))
  }
  write.csv(lrt, paste0(stem, "_lrt.csv"), row.names = FALSE)
}
"""


def hurdle_frames(v, any_col, count_col, age_col, ce_cols, tok_col, extra=()):
    """A rows: all of v; B rows: count > 0. Continuous predictors centred per frame; z = CE / SD on A rows.
    age_col is the log-age column (used centred in A and as the offset in B)."""
    sd = {c: v[c].std() for c in ce_cols}
    raw = pd.DataFrame({
        "repo": v["repo_full_name"].to_numpy(), "any": v[any_col].astype(int).to_numpy(),
        "count": v[count_col].to_numpy(), "body_ce": v[ce_cols[0]].to_numpy(), "desc_ce": v[ce_cols[1]].to_numpy(),
        "agent": v["agent"].to_numpy(), "log_tokens": np.log(v[tok_col]).to_numpy(),
        "log_stars": np.log(v["stars"]).to_numpy(), "has_scripts": v["has_scripts"].fillna(0).astype(int).to_numpy(),
        "log_age": v[age_col].to_numpy(), "log_repo_age_days": v["log_repo_age_days"].to_numpy(),
        "log_days_since_push": v["log_days_since_push"].to_numpy(),
    })
    for c in extra:
        raw[c] = v[c].to_numpy()

    def centre(f):
        f = f.copy()
        for c, src in [("z_body_ce", "body_ce"), ("z_desc_ce", "desc_ce")]:
            f[c] = (f[src] - f[src].mean()) / sd[ce_cols[0] if src == "body_ce" else ce_cols[1]]
        for c in ["log_tokens", "log_stars", "log_age", "log_repo_age_days", "log_days_since_push"]:
            f[f"c_{c}"] = f[c] - f[c].mean()
        for c in extra:
            if not set(np.unique(f[c])) <= {0, 1}:
                f[f"c_{c}"] = f[c] - f[c].mean()
        return f

    return centre(raw), centre(raw[raw["count"] > 0])


def hurdle(v, stem, any_col, count_col, age_col, ce_cols=("body_ce", "desc_ce"), tok_col="prose_tokens",
           extra=(), lrt=True):
    """Fit the hurdle models; returns (coefs, lrt or None). extra = additional predictors (binary used as-is,
    continuous centred as c_<name>)."""
    a, b = hurdle_frames(v, any_col, count_col, age_col, list(ce_cols), tok_col, extra)
    extra_terms = [c if set(np.unique(a[c])) <= {0, 1} else f"c_{c}" for c in extra]
    fx0 = " + ".join(BASE_FX + CONTROLS + extra_terms)
    fx1 = " + ".join(CE_TERMS) + " + " + fx0
    a.to_csv(f"{stem}_dataA.csv", index=False)
    b.to_csv(f"{stem}_dataB.csv", index=False)
    script = OUT / "final2_hurdle.R"
    script.write_text(R_HURDLE, encoding="utf-8")
    subprocess.run(["Rscript", str(script), f"{stem}_dataA.csv", f"{stem}_dataB.csv", str(stem), fx1, fx0,
                    "1" if lrt else "0"], check=True)
    coefs = pd.read_csv(f"{stem}_coefs.csv")
    coefs["ratio"] = np.exp(coefs["estimate"])
    coefs["ci_low"] = np.exp(coefs["estimate"] - 1.96 * coefs["se"])
    coefs["ci_high"] = np.exp(coefs["estimate"] + 1.96 * coefs["se"])
    l = pd.read_csv(f"{stem}_lrt.csv") if lrt else None
    return coefs, l


def md(df, floatfmt=".4g"):
    return df.to_markdown(index=False, floatfmt=floatfmt)
