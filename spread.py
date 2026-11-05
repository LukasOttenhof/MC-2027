"""RQ1 (new direction): is skill naturalness associated with how widely a skill spreads?

Inputs (out/): sample_canonical.parquet (build_sample.py), naturalness.parquet (naturalness.py);
the GitSkills DB, opened read-only.

Spread measures, per canonical sample skill:
  exact_spread - distinct repos in the whole DB (any row, location or stars) holding an artifact with
                 the same file_sha, minus the skill's own repo
  near_spread  - distinct other repos holding a representative SKILL.md (dedup_primary = 1) with
                 >= 50 tokens whose body is a MinHash near-duplicate of the skill body (5-token
                 shingles, 128 permutations, seed 2027; LSH banding at threshold 0.8, candidates
                 kept when the MinHash Jaccard estimate is >= 0.8)

Hurdle models per measure (R, out/spread_models.R); primary = all canonical, sensitivity =
batch_size < 10:
  Model A: glmer binomial (spread > 0) ~ z_body_ce + z_desc_ce + agent + log_tokens + log_stars
           + has_scripts + log_age + (1 | repo)
  Model B: spread > 0 only, glmmTMB nbinom2 spread ~ same + offset(log_age) + (1 | repo)
  Check:   MASS::glm.nb of Model B without the random intercept, cluster-robust SEs by repo
  LRT:     A and B with vs without the two cross-entropy terms (same rows, ML)
Continuous predictors are centred on each model's own rows; z_* are divided by the SD on the
Model A rows. log_tokens = log(prose tokens); age = days to 2026-07-23 + 1 (some skills are 0 days old).
Holm correction within each sample over the cross-entropy Wald tests and LRTs (not the check).

Usage (WSL env): python spread.py [--db /mnt/e/Downloads2/agent_skills_release.db]
Outputs (out/): spread.parquet, spread_db_minhash.npy + spread_db_index.parquet (cache),
spread_distribution.csv, spread_coefs_*.csv, spread_lrt_*.csv, spread_tests.csv,
spread_summary.md; adds/replaces the section "## RQ1: naturalness and spread" in results.md.
"""
import argparse
import re
import sqlite3
import subprocess
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from datasketch import MinHash, MinHashLSH
from statsmodels.stats.multitest import multipletests

import naturalness as N

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
SEED = 2027
SECTION = "## RQ1: naturalness and spread"
MIN_TOKENS = 50
JACCARD = 0.8
MEASURES = ["exact_spread", "near_spread"]
SAMPLES = {"all_canonical": "canonical, all (primary)", "canonical_batch_lt10": "canonical, batch_size < 10"}
CE_TERMS = ["z_body_ce", "z_desc_ce"]
CHUNK = 2000

summary = []


def emit(text=""):
    print(text, flush=True)
    summary.append(text)


def md(df, floatfmt=".3f"):
    return df.to_markdown(index=False, floatfmt=floatfmt)


def connect(db):
    # check_same_thread=False: Pool.imap pulls row batches from its task-feeder thread
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True, check_same_thread=False)
    con.execute("PRAGMA query_only = ON")
    return con


def write_results_section(section, lines):
    """Replace this section (up to the next level-2 heading) in results.md, or append it."""
    path = HERE / "results.md"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    body = "\n".join(lines).strip() + "\n"
    m = re.search(rf"^{re.escape(section)}$", text, flags=re.MULTILINE)
    if m:
        nxt = re.search(r"^## ", text[m.end():], flags=re.MULTILINE)
        rest = text[m.end() + nxt.start():] if nxt else ""
        text = text[:m.start()] + body + ("\n" + rest if rest else "")
    else:
        text = text.rstrip() + "\n\n" + body
    path.write_text(text, encoding="utf-8")


# ------------------------------------------------------------------ MinHash ----
def body_tokens(body):
    return N.TOKEN_RE.findall(body.lower())


def minhash_tokens(toks):
    """Same shingling and permutations as naturalness.fold_groups; returns uint32[128]."""
    shingles = {" ".join(toks[k:k + N.SHINGLE]) for k in range(max(1, len(toks) - N.SHINGLE + 1))}
    m = MinHash(num_perm=N.NUM_PERM, seed=SEED)
    m.update_batch([s.encode("utf-8") for s in shingles])
    return m.hashvalues.astype(np.uint32)


def _minhash_rows(rows):
    keep, hv = [], []
    for repo, path, content in rows:
        toks = body_tokens(N.FRONT_MATTER_RE.sub("", content or "", count=1))
        if len(toks) >= MIN_TOKENS:
            keep.append((repo, path, len(toks)))
            hv.append(minhash_tokens(toks))
    return keep, (np.vstack(hv) if hv else np.empty((0, N.NUM_PERM), np.uint32))


def _row_batches(con, size=5000):
    cur = con.execute("""SELECT repo_full_name, path, content FROM artifacts
                         WHERE dedup_primary = 1 AND filename = 'SKILL.md' AND content IS NOT NULL""")
    while True:
        rows = cur.fetchmany(size)
        if not rows:
            return
        yield rows


def db_minhashes(db):
    """MinHash of every representative SKILL.md body with >= 50 tokens (cached in out/)."""
    hv_path, idx_path = OUT / "spread_db_minhash.npy", OUT / "spread_db_index.parquet"
    if hv_path.exists() and idx_path.exists():
        print("using cached DB MinHashes", flush=True)
        return pd.read_parquet(idx_path), np.load(hv_path)
    con = connect(db)
    n_rep = con.execute("""SELECT COUNT(*) FROM artifacts
                           WHERE dedup_primary = 1 AND filename = 'SKILL.md' AND content IS NOT NULL""").fetchone()[0]
    keep, hvs, seen = [], [], 0
    with Pool(14) as pool:
        for k, (rows, hv) in enumerate(pool.imap(_minhash_rows, _row_batches(con))):
            keep.extend(rows)
            hvs.append(hv)
            seen += 5000
            if k % 40 == 0:
                print(f"  minhash: ~{min(seen, n_rep):,}/{n_rep:,} bodies read, {len(keep):,} kept", flush=True)
    con.close()
    idx = pd.DataFrame(keep, columns=["repo_full_name", "path", "tokens"])
    idx.attrs["n_representative"] = n_rep
    hv = np.vstack(hvs)
    np.save(hv_path, hv)
    idx.assign(n_representative=n_rep).to_parquet(idx_path, index=False)
    return pd.read_parquet(idx_path), hv


class BandIndex:
    """LSH banding (datasketch's optimal b x r for threshold 0.8, 128 perms) over a MinHash matrix;
    each band is hashed to 64 bits and kept sorted for range lookups."""

    def __init__(self, hv):
        lsh = MinHashLSH(threshold=JACCARD, num_perm=N.NUM_PERM)
        self.b, self.r = lsh.b, lsh.r
        self.mult = np.random.default_rng(SEED).integers(1, 2**63, size=self.r, dtype=np.uint64) | np.uint64(1)
        keys = self.band_keys(hv)
        self.order = np.argsort(keys, axis=0, kind="stable")
        self.sorted = np.take_along_axis(keys, self.order, axis=0)

    def band_keys(self, hv):
        out = np.empty((len(hv), self.b), dtype=np.uint64)
        with np.errstate(over="ignore"):
            for j in range(self.b):
                part = hv[:, j * self.r:(j + 1) * self.r].astype(np.uint64)
                k = (part * self.mult).sum(axis=1, dtype=np.uint64)
                out[:, j] = k ^ (k >> np.uint64(31))
        return out

    def candidates(self, hv_q):
        """List (per query row) of indexed rows sharing at least one band."""
        keys = self.band_keys(hv_q)
        lo = np.stack([np.searchsorted(self.sorted[:, j], keys[:, j], "left") for j in range(self.b)], 1)
        hi = np.stack([np.searchsorted(self.sorted[:, j], keys[:, j], "right") for j in range(self.b)], 1)
        return [np.unique(np.concatenate([self.order[lo[i, j]:hi[i, j], j] for j in range(self.b)]))
                for i in range(len(hv_q))]


def near_duplicates(hv_q, hv_db, index):
    """Per query row: (indexed rows with MinHash Jaccard >= 0.8, number of LSH candidates)."""
    out = []
    for i, cand in enumerate(index.candidates(hv_q)):
        if len(cand) == 0:
            out.append((cand, 0))
            continue
        jac = (hv_db[cand] == hv_q[i]).mean(axis=1)
        out.append((cand[jac >= JACCARD], len(cand)))
    return out


# ------------------------------------------------------------------ spread ----
def exact_spread(db, skills):
    con = connect(db)
    shas = skills["file_sha"].unique().tolist()
    rows = []
    for k in range(0, len(shas), 900):
        part = shas[k:k + 900]
        q = f"SELECT DISTINCT file_sha, repo_full_name FROM artifacts WHERE file_sha IN ({','.join('?' * len(part))})"
        rows.extend(con.execute(q, part).fetchall())
    con.close()
    repos = pd.DataFrame(rows, columns=["file_sha", "other_repo"]).groupby("file_sha")["other_repo"].apply(set)
    return [len(repos.get(sha, set()) - {own}) for sha, own in zip(skills["file_sha"], skills["repo_full_name"])]


def near_spread(skills, idx, hv_db):
    index = BandIndex(hv_db)
    emit(f"LSH banding: b = {index.b} bands x r = {index.r} rows (datasketch optimum for threshold {JACCARD}, "
         f"{N.NUM_PERM} permutations).\n")
    db_repo = pd.Categorical(idx["repo_full_name"])
    db_codes, cats = db_repo.codes, db_repo.categories
    toks = skills["body"].map(body_tokens)
    hv_q = np.vstack([minhash_tokens(t) for t in toks])
    spread, n_cand, n_near = [], [], []
    for k in range(0, len(skills), CHUNK):
        res = near_duplicates(hv_q[k:k + CHUNK], hv_db, index)
        for (hits, nc), own in zip(res, skills["repo_full_name"].iloc[k:k + CHUNK]):
            repos = set(cats[np.unique(db_codes[hits])]) - {own}
            spread.append(len(repos))
            n_cand.append(nc)
            n_near.append(len(hits))
        print(f"  near_spread: {min(k + CHUNK, len(skills)):,}/{len(skills):,}", flush=True)
    return spread, n_cand, n_near, toks.map(len)


def distribution(d, col):
    v = d[col]
    return {"measure": col, "n": len(v), "pct_zero": 100 * (v == 0).mean(), "median": v.median(),
            "p90": v.quantile(0.9), "max": v.max(), "mean": v.mean()}


# ------------------------------------------------------------------ models ----
R_SCRIPT = r"""
suppressPackageStartupMessages({library(lme4); library(glmmTMB); library(MASS); library(sandwich)})
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1]); stem <- args[2]
d$repo <- factor(d$repo)
fx1 <- "z_body_ce + z_desc_ce + agent + c_log_tokens + c_log_stars + has_scripts"
fx0 <- "agent + c_log_tokens + c_log_stars + has_scripts"
catch <- function(expr, env) withCallingHandlers(expr,
  warning = function(w) { env$w <- c(env$w, conditionMessage(w)); invokeRestart("muffleWarning") })
wald <- function(est, se, model, method, converged, note, n, n_repos) {
  z <- est / se
  data.frame(model = model, term = names(est), estimate = est, se = se, z = z, p = 2 * pnorm(-abs(z)),
             method = method, converged = converged, note = note, n = n, n_repos = n_repos, row.names = NULL)
}

# Model A: any spread (all rows). Continuous predictors centred on these rows (done in Python).
fitA <- function(fx) {
  env <- new.env(); env$w <- character(0)
  m <- catch(glmer(as.formula(paste("any ~", fx, "+ c_log_age + (1 | repo)")), data = d, family = binomial,
                   control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))), env)
  msgs <- c(env$w, m@optinfo$conv$lme4$messages)
  list(m = m, ok = length(msgs) == 0, note = paste(unique(msgs), collapse = " | "))
}
a1 <- fitA(fx1); a0 <- fitA(fx0)
rA <- wald(fixef(a1$m), sqrt(diag(as.matrix(vcov(a1$m)))), "A_any_spread", "lme4::glmer binomial (1|repo), ML Laplace",
           a1$ok, a1$note, nrow(d), nlevels(droplevels(d$repo)))
lA <- anova(a0$m, a1$m)
lrt <- data.frame(model = "A_any_spread", chisq = lA$Chisq[2], df = lA$Df[2], p = lA[["Pr(>Chisq)"]][2],
                  loglik_without = as.numeric(logLik(a0$m)), loglik_with = as.numeric(logLik(a1$m)),
                  converged_both = a0$ok && a1$ok, note = paste(c(a0$note, a1$note)[nzchar(c(a0$note, a1$note))], collapse = " | "),
                  n = nrow(d))

# Model B: spread > 0 rows, nbinom2 with offset(log_age). Predictors re-centred on these rows (Python).
e <- read.csv(args[3]); e$repo <- factor(e$repo)
fitB <- function(fx) {
  env <- new.env(); env$w <- character(0)
  m <- tryCatch(catch(glmmTMB(as.formula(paste("spread ~", fx, "+ offset(log_age) + (1 | repo)")), data = e,
                              family = nbinom2, REML = FALSE), env),
                error = function(err) { env$w <- c(env$w, conditionMessage(err)); NULL })
  ok <- !is.null(m) && m$fit$convergence == 0 && isTRUE(m$sdr$pdHess)
  list(m = m, ok = ok, note = paste(unique(env$w), collapse = " | "))
}
b1 <- fitB(fx1); b0 <- fitB(fx0)
if (!is.null(b1$m)) {
  rB <- wald(fixef(b1$m)$cond, sqrt(diag(vcov(b1$m)$cond)), "B_spread_count", "glmmTMB nbinom2 (1|repo), ML",
             b1$ok, b1$note, nrow(e), nlevels(droplevels(e$repo)))
} else {
  rB <- data.frame(model = "B_spread_count", term = NA, estimate = NA, se = NA, z = NA, p = NA,
                   method = "glmmTMB nbinom2 (1|repo), ML", converged = FALSE, note = b1$note, n = nrow(e),
                   n_repos = nlevels(droplevels(e$repo)))
}
if (!is.null(b1$m) && !is.null(b0$m)) {
  lB <- anova(b0$m, b1$m)
  lrt <- rbind(lrt, data.frame(model = "B_spread_count", chisq = lB$Chisq[2], df = lB[["Chi Df"]][2],
                               p = lB[["Pr(>Chisq)"]][2], loglik_without = as.numeric(logLik(b0$m)),
                               loglik_with = as.numeric(logLik(b1$m)), converged_both = b0$ok && b1$ok,
                               note = paste(c(b0$note, b1$note)[nzchar(c(b0$note, b1$note))], collapse = " | "),
                               n = nrow(e)))
}

# Check: glm.nb without random intercept, cluster-robust SEs by repo.
env <- new.env(); env$w <- character(0)
g <- catch(glm.nb(as.formula(paste("spread ~", fx1, "+ offset(log_age)")), data = e), env)
rC <- wald(coef(g), sqrt(diag(vcovCL(g, cluster = ~repo))), "B_check_glmnb", "MASS::glm.nb, cluster-robust SE by repo",
           g$converged && length(env$w) == 0, paste(unique(env$w), collapse = " | "), nrow(e), nlevels(droplevels(e$repo)))
write.csv(rbind(rA, rB, rC), paste0(stem, "_coefs.csv"), row.names = FALSE)
write.csv(lrt, paste0(stem, "_lrt.csv"), row.names = FALSE)
"""


def model_frames(v, measure):
    """Model A rows (all) and Model B rows (spread > 0), continuous predictors centred per frame."""
    sd = {c: v[c].std() for c in ["body_ce", "desc_ce"]}
    raw = pd.DataFrame({
        "repo": v["repo_full_name"].to_numpy(),
        "spread": v[measure].to_numpy(),
        "any": (v[measure] > 0).astype(int).to_numpy(),
        "body_ce": v["body_ce"].to_numpy(), "desc_ce": v["desc_ce"].to_numpy(),
        "agent": v["agent"].to_numpy(),
        "log_tokens": np.log(v["prose_tokens"]).to_numpy(),
        "log_stars": np.log(v["stars"]).to_numpy(),
        "has_scripts": v["has_scripts"].fillna(0).astype(int).to_numpy(),
        "log_age": np.log(v["age_days"] + 1).to_numpy(),
    })

    def centre(f):
        f = f.copy()
        for c in ["body_ce", "desc_ce"]:
            f[f"z_{c}"] = (f[c] - f[c].mean()) / sd[c]
        for c in ["log_tokens", "log_stars", "log_age"]:
            f[f"c_{c}"] = f[c] - f[c].mean()
        return f

    return centre(raw), centre(raw[raw["spread"] > 0])


def fit_models(v, measure, sample):
    a, b = model_frames(v, measure)
    stem = OUT / f"spread_{measure}_{sample}"
    a.to_csv(f"{stem}_dataA.csv", index=False)
    b.to_csv(f"{stem}_dataB.csv", index=False)
    script = OUT / "spread_models.R"
    script.write_text(R_SCRIPT, encoding="utf-8")
    subprocess.run(["Rscript", str(script), f"{stem}_dataA.csv", str(stem), f"{stem}_dataB.csv"], check=True)
    coefs = pd.read_csv(f"{stem}_coefs.csv")
    coefs["ratio"] = np.exp(coefs["estimate"])
    coefs["ratio_ci_low"] = np.exp(coefs["estimate"] - 1.96 * coefs["se"])
    coefs["ratio_ci_high"] = np.exp(coefs["estimate"] + 1.96 * coefs["se"])
    lrt = pd.read_csv(f"{stem}_lrt.csv")
    return coefs.assign(measure=measure, sample=sample), lrt.assign(measure=measure, sample=sample)


# ------------------------------------------------------------------ main ----
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="/mnt/e/Downloads2/agent_skills_release.db")
    args = ap.parse_args()
    np.random.seed(SEED)

    s = pd.read_parquet(OUT / "sample_canonical.parquet")
    nat = pd.read_parquet(OUT / "naturalness.parquet")
    nat = nat[nat["sample"] == "canonical"].drop(columns=["sample"])
    d = s.merge(nat, on=["repo_full_name", "path"], how="inner", validate="one_to_one")
    assert len(d) == len(s)
    d["agent"] = d["first_agent"].astype(int)
    d["body_ce"], d["desc_ce"] = d["ce_prose_n3"], d["ce_desc_n3"]

    emit(SECTION + "\n")
    emit(f"Canonical sample ({len(d):,} skills). Produced by spread.py; seed {SEED}. Cross-entropy (bits/token, "
         "KenLM order 3, 10-fold GroupKFold) reused from out/naturalness.parquet.\n")

    sp_path = OUT / "spread.parquet"
    if sp_path.exists():
        sp = pd.read_parquet(sp_path)
        print("using cached out/spread.parquet", flush=True)
    else:
        sp = d[["repo_full_name", "path", "file_sha"]].copy()
        sp["exact_spread"] = exact_spread(args.db, d)
        print("exact_spread done", flush=True)
        idx, hv_db = db_minhashes(args.db)
        n_rep = int(idx["n_representative"].iloc[0])
        sp["near_spread"], sp["near_lsh_candidates"], sp["near_dup_rows"], sp["body_tokens_lc"] = \
            near_spread(d, idx, hv_db)
        sp.attrs = {}
        sp = sp.assign(db_representative=n_rep, db_indexed=len(idx))
        sp.to_parquet(sp_path, index=False)
    emit(f"### Spread measures\n")
    emit(f"exact_spread: distinct repos anywhere in the DB (all artifact rows, any location/stars) with the same "
         f"file_sha, minus the skill's own repo. near_spread: distinct other repos with a representative "
         f"SKILL.md (dedup_primary = 1, >= {MIN_TOKENS} tokens) whose body has MinHash Jaccard >= {JACCARD} with "
         f"the skill body ({N.SHINGLE}-token shingles, {N.NUM_PERM} permutations, LSH candidates verified by the "
         f"MinHash Jaccard estimate). Representative SKILL.md rows with content: "
         f"{int(sp['db_representative'].iloc[0]):,}; with >= {MIN_TOKENS} tokens (indexed): "
         f"{int(sp['db_indexed'].iloc[0]):,}. Because only one row per file_sha is representative, near_spread "
         f"does not count other repos holding a byte-identical copy (those are counted by exact_spread).\n")
    n_short = int((sp["body_tokens_lc"] < MIN_TOKENS).sum())
    n_cand = int(sp["near_lsh_candidates"].sum())
    emit(f"Sample skills with < {MIN_TOKENS} body tokens (queried, but not themselves in the index): {n_short:,}. "
         f"LSH candidate rows over all sample skills: {n_cand:,}; kept after the Jaccard check: "
         f"{int(sp['near_dup_rows'].sum()):,}.\n")
    d = d.merge(sp[["repo_full_name", "path"] + MEASURES], on=["repo_full_name", "path"], validate="one_to_one")
    samples = {"all_canonical": d, "canonical_batch_lt10": d[d["batch_size"] < 10]}
    dist = pd.DataFrame([{**distribution(v, m), "sample": SAMPLES[name]}
                         for name, v in samples.items() for m in MEASURES])
    dist.to_csv(OUT / "spread_distribution.csv", index=False)
    emit(md(dist[["sample", "measure", "n", "pct_zero", "median", "p90", "max", "mean"]], ".2f") + "\n")
    emit("Spearman correlation between the two measures (all canonical): "
         f"{d['exact_spread'].corr(d['near_spread'], method='spearman'):.3f}.\n")

    emit("### Hurdle models\n")
    emit("Model A: glmer binomial, (spread > 0) ~ z_body_ce + z_desc_ce + agent + log_tokens + log_stars + "
         "has_scripts + log_age + (1 | repo). Model B (spread > 0 only): glmmTMB nbinom2, spread ~ same "
         "predictors + offset(log_age) instead of log_age + (1 | repo); not zero-truncated. Check: glm.nb of "
         "Model B without the random intercept, cluster-robust SEs by repo. LRT: each of A and B with vs without "
         "z_body_ce and z_desc_ce (same rows, ML). All continuous predictors centred on each model's rows; z_* = "
         "cross-entropy / SD (SD on the Model A rows). log_tokens = log(prose tokens); log_age = log(age_days + 1). "
         "Rows with both cross-entropies only. Holm within each sample over the 8 cross-entropy Wald tests and 4 LRTs "
         "(check excluded).\n")
    emit(f"Excluded from the models: {int((d['age_days'] < 0).sum())} skill(s) with first_commit_at after the "
         "2026-07-23 collection end (negative age).\n")
    all_coefs, all_lrt = [], []
    for name, v in samples.items():
        v = v.dropna(subset=["body_ce", "desc_ce"])
        v = v[(v["prose_tokens"] > 0) & (v["age_days"] >= 0)]
        for m in MEASURES:
            print(f"fitting {m} / {name} ({len(v):,} rows)", flush=True)
            c, l = fit_models(v, m, name)
            all_coefs.append(c)
            all_lrt.append(l)
    coefs, lrt = pd.concat(all_coefs, ignore_index=True), pd.concat(all_lrt, ignore_index=True)

    tests = pd.concat([
        coefs[coefs["term"].isin(CE_TERMS) & coefs["model"].isin(["A_any_spread", "B_spread_count"])]
        .assign(test=lambda x: x["model"] + " " + x["term"])[["sample", "measure", "test", "p"]],
        lrt.assign(test=lambda x: x["model"] + " LRT (both CE terms)")[["sample", "measure", "test", "p"]],
    ], ignore_index=True)
    tests["p_holm"] = np.nan
    for name in SAMPLES:
        mask = (tests["sample"] == name) & tests["p"].notna()
        tests.loc[mask, "p_holm"] = multipletests(tests.loc[mask, "p"], method="holm")[1]
    tests["sig_holm_0.05"] = tests["p_holm"] < 0.05
    tests.to_csv(OUT / "spread_tests.csv", index=False)
    coefs = coefs.merge(tests[["sample", "measure", "test", "p_holm"]].assign(
        model=lambda x: x["test"].str.split(" ").str[0], term=lambda x: x["test"].str.split(" ").str[1])
        .drop(columns="test"), on=["sample", "measure", "model", "term"], how="left")
    coefs.to_csv(OUT / "spread_coefs.csv", index=False)
    lrt = lrt.merge(tests[tests["test"].str.contains("LRT")].assign(model=lambda x: x["test"].str.split(" ").str[0])
                    [["sample", "measure", "model", "p_holm"]], on=["sample", "measure", "model"], how="left")
    lrt.to_csv(OUT / "spread_lrt.csv", index=False)

    for name in SAMPLES:
        for m in MEASURES:
            emit(f"#### {m}, {SAMPLES[name]}\n")
            c = coefs[(coefs["sample"] == name) & (coefs["measure"] == m)]
            for model, label in [("A_any_spread", "Model A, odds ratios"), ("B_spread_count", "Model B, rate ratios"),
                                 ("B_check_glmnb", "Check (glm.nb, clustered SE), rate ratios")]:
                x = c[c["model"] == model]
                if x.empty or x["term"].isna().all():
                    emit(f"{label}: not fitted ({x['note'].iloc[0] if len(x) else 'no output'}).\n")
                    continue
                emit(f"{label}; n = {int(x['n'].iloc[0]):,} skills, {int(x['n_repos'].iloc[0]):,} repos; "
                     f"converged = {bool(x['converged'].iloc[0])}" +
                     (f"; notes: {x['note'].iloc[0]}" if isinstance(x['note'].iloc[0], str) and x['note'].iloc[0] else "")
                     + "\n")
                emit(md(x[["term", "ratio", "ratio_ci_low", "ratio_ci_high", "p", "p_holm"]], ".4g") + "\n")
            l = lrt[(lrt["sample"] == name) & (lrt["measure"] == m)]
            emit("LRT, with vs without z_body_ce + z_desc_ce:\n")
            emit(md(l[["model", "n", "chisq", "df", "p", "p_holm", "converged_both"]], ".4g") + "\n")

    emit("### Holm-adjusted tests\n")
    emit(md(tests, ".4g") + "\n")
    (OUT / "spread_summary.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    write_results_section(SECTION, summary)


if __name__ == "__main__":
    main()
