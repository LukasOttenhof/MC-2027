"""RQ2 (new direction): are skills converging or diversifying over time?

Canonical sample. Cohorts by first_commit_at month (UTC); 2025-10..2025-12 merged into the seed
cohort "2025Q4"; evaluation months 2026-01..2026-07. For each evaluation month t the reference pool
is every sample skill first committed before t. For each of 5 seeds (2027..2031) the pool is
subsampled
  - to a fixed prose-token budget (= the seed cohort's prose tokens) for (a)
  - to a fixed document count (= the seed cohort's size) for (b) and (c)
and each month-t skill gets
  (a) lexical: bits/token of its body prose under KenLM order 3 (modified Kneser-Ney, naturalness.py
      tokenizer and prose split) trained on the pool's body prose
  (b) cloning: near_copy = 1 if any pool skill has MinHash Jaccard >= 0.8 with it (5-token
      shingles, 128 permutations, seed 2027; LSH candidates verified by the Jaccard estimate)
  (c) semantic: max cosine similarity of its description to the pool's descriptions
      (sentence-transformers all-MiniLM-L6-v2, normalised)
Variants for (a) and (c): "all", and "unique" with near-duplicates of the scored skill removed from
the pool. (c) unique is exact per skill. (a) unique cannot retrain one model per skill, so it removes
from the pool every skill that is a near-duplicate of ANY month-t skill, then draws the same
token budget from what is left.
Values are averaged across seeds per skill; per-seed monthly medians/shares give the figure's ranges.
Trend tests (R, out/temporal_trends.R): lmer(value ~ month_index + log_tokens + agent + (1 | repo)) for
lexical and semantic (each variant), glmer binomial for cloning (seed-averaged near_copy as the
response; non-integer values when seeds disagree). month_index and log_tokens are centred;
log_tokens = log(prose tokens + 1). Holm over the 5 trend tests.

Usage:
  python temporal.py --embed   (Windows Python with sentence-transformers; writes the embeddings)
  python temporal.py           (WSL env; everything else)
Outputs (out/): temporal_desc_emb.npy + temporal_desc_emb_keys.parquet, temporal_cohorts.csv,
temporal_seed_values.parquet, temporal_skill_values.parquet, temporal_monthly.csv,
temporal_trends.csv, fig_temporal.png, temporal_summary.md; adds/replaces the section
"## RQ2: convergence over time" in results.md.
"""
import argparse
import subprocess
import tempfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
SEED = 2027
SEEDS = [SEED + k for k in range(5)]
SEED_MONTHS = ["2025-10", "2025-11", "2025-12"]
EVAL_MONTHS = [f"2026-{m:02d}" for m in range(1, 8)]
SECTION = "## RQ2: convergence over time"
EMB_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
JACCARD = 0.8
ORDER = 3
TRENDS = [("lexical", "all"), ("lexical", "unique"), ("cloning", "all"), ("semantic", "all"), ("semantic", "unique")]

summary = []
DOCS = None  # prose lines per skill, shared with forked workers


def emit(text=""):
    print(text, flush=True)
    summary.append(text)


def md(df, floatfmt=".3f"):
    return df.to_markdown(index=False, floatfmt=floatfmt)


def load_sample():
    s = pd.read_parquet(OUT / "sample_canonical.parquet")
    s["month"] = pd.to_datetime(s["first_commit_at"], utc=True).dt.strftime("%Y-%m")
    s["cohort"] = np.where(s["month"].isin(SEED_MONTHS), "2025Q4", s["month"])
    return s


# ------------------------------------------------------------------ embeddings (Windows) ----
def embed():
    from sentence_transformers import SentenceTransformer
    import torch
    torch.manual_seed(SEED)
    s = load_sample()
    model = SentenceTransformer(EMB_MODEL, device="cuda" if torch.cuda.is_available() else "cpu")
    emb = model.encode(s["description"].fillna("").tolist(), batch_size=256, normalize_embeddings=True,
                       show_progress_bar=True, convert_to_numpy=True).astype(np.float32)
    np.save(OUT / "temporal_desc_emb.npy", emb)
    s[["repo_full_name", "path"]].to_parquet(OUT / "temporal_desc_emb_keys.parquet", index=False)
    print(f"embedded {len(emb):,} descriptions with {EMB_MODEL} on {model.device}; dim {emb.shape[1]}")


# ------------------------------------------------------------------ lexical ----
def train_lm(train_path, workdir):
    """naturalness.train_lm settings (order 3, modified KN, --discount_fallback) with a fixed 1G sort
    buffer so several fits can run in parallel."""
    import kenlm
    import naturalness as N
    arpa, binary = workdir / "o3.arpa", workdir / "o3.bin"
    res = subprocess.run([N.tool("lmplz"), "-o", str(ORDER), "--discount_fallback", "-S", "1G", "-T", str(workdir),
                          "--text", str(train_path), "--arpa", str(arpa)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(res.stderr[-2000:])
    subprocess.run([N.tool("build_binary"), str(arpa), str(binary)], check=True, capture_output=True)
    return kenlm.Model(str(binary))


def lexical_task(task):
    import naturalness as N
    month, seed, variant, train_idx, test_idx = task
    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        train_path = workdir / "train.txt"
        with open(train_path, "w", encoding="utf-8") as fh:
            for i in train_idx:
                fh.write("\n".join(DOCS[i]) + "\n")
        model = train_lm(train_path, workdir)
        ce = [N.doc_ce(model, DOCS[i]) for i in test_idx]
    print(f"  lexical {month} seed {seed} {variant}: trained on {len(train_idx):,} docs", flush=True)
    return month, seed, variant, test_idx, ce


def take_tokens(order, tokens, budget):
    cum = tokens[order].cumsum()
    return order[: int(np.searchsorted(cum, budget)) + 1]


# ------------------------------------------------------------------ near duplicates ----
def near_dup_neighbours(bodies):
    """For each skill, indices of other sample skills with MinHash Jaccard >= 0.8."""
    from spread import BandIndex, body_tokens, minhash_tokens, near_duplicates
    with Pool(14) as pool:
        hv = np.vstack(pool.map(minhash_tokens, [body_tokens(b) for b in bodies], chunksize=200))
    index = BandIndex(hv)
    nb = []
    for k in range(0, len(hv), 2000):
        for j, (hits, _) in enumerate(near_duplicates(hv[k:k + 2000], hv, index)):
            nb.append(hits[hits != k + j])
    return nb


# ------------------------------------------------------------------ trends ----
R_SCRIPT = r"""
suppressPackageStartupMessages(library(lme4))
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1]); d$repo <- factor(d$repo)
out <- NULL
for (key in unique(d$series)) {
  x <- d[d$series == key, ]
  x$c_month <- x$month_index - mean(x$month_index); x$c_log_tokens <- x$log_tokens - mean(x$log_tokens)
  w <- character(0)
  h <- function(e) { w <<- c(w, conditionMessage(e)); invokeRestart("muffleWarning") }
  if (grepl("^cloning", key)) {
    m <- withCallingHandlers(glmer(value ~ c_month + c_log_tokens + agent + (1 | repo), data = x, family = binomial,
                                   control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))),
                             warning = h)
    method <- "lme4::glmer binomial (1|repo); slope on log-odds scale"
  } else {
    m <- withCallingHandlers(lmer(value ~ c_month + c_log_tokens + agent + (1 | repo), data = x, REML = TRUE),
                             warning = h)
    method <- "lme4::lmer (1|repo), REML"
  }
  msgs <- unique(c(w, m@optinfo$conv$lme4$messages))
  b <- fixef(m); se <- sqrt(diag(as.matrix(vcov(m))))
  out <- rbind(out, data.frame(series = key, term = names(b), estimate = b, se = se, z = b / se,
                               p = 2 * pnorm(-abs(b / se)), method = method, n = nrow(x),
                               n_repos = nlevels(droplevels(x$repo)), converged = length(msgs) == 0,
                               singular = isSingular(m), note = paste(msgs, collapse = " | "), row.names = NULL))
}
write.csv(out, args[2], row.names = FALSE)
"""


def figure(per_seed, per_skill, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    colors = {"all": "#2a78d6", "unique": "#eb6834"}
    styles = {"all": "-", "unique": "--"}
    panels = [("lexical", "Lexical: median bits/token\n(lower = more predictable from the pool)"),
              ("cloning", "Cloning: share with a near-copy\nin the pool"),
              ("semantic", "Semantic: median max cosine\nsimilarity to the pool")]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), constrained_layout=True)
    x = np.arange(len(EVAL_MONTHS))
    for ax, (measure, title) in zip(axes, panels):
        for variant in ["all", "unique"]:
            col = f"{measure}_{variant}"
            if col not in per_skill:
                continue
            ps = per_seed[per_seed["series"] == col].pivot(index="month", columns="seed", values="stat")
            ps = ps.reindex(EVAL_MONTHS)
            central = (per_skill.groupby("month")[col].mean() if measure == "cloning"
                       else per_skill.groupby("month")[col].median()).reindex(EVAL_MONTHS)
            ax.fill_between(x, ps.min(axis=1), ps.max(axis=1), color=colors[variant], alpha=0.18, linewidth=0)
            ax.plot(x, central, styles[variant], color=colors[variant], linewidth=2, marker="o", markersize=5,
                    label=variant if measure != "cloning" else "all")
        ax.set_title(title, fontsize=10, loc="left", color="#0b0b0b")
        ax.set_xticks(x, [m[2:] for m in EVAL_MONTHS], fontsize=8)
        ax.set_xlim(-0.3, len(x) - 0.4)
        ax.grid(axis="y", color="#e6e5e0", linewidth=0.8)
        for side in ["top", "right"]:
            ax.spines[side].set_visible(False)
        for side in ["left", "bottom"]:
            ax.spines[side].set_color("#b8b7b0")
        ax.tick_params(colors="#52514e", labelsize=8)
        if measure != "cloning":
            ax.legend(frameon=False, fontsize=8, loc="best")
    fig.supxlabel("First-commit month (evaluation cohort); bands = min-max across 5 pool subsamples",
                  fontsize=9, color="#52514e")
    fig.savefig(path, dpi=200, facecolor="#fcfcfb")
    plt.close(fig)


# ------------------------------------------------------------------ main ----
def main():
    global DOCS
    import naturalness as N
    from spread import write_results_section
    from statsmodels.stats.multitest import multipletests

    s = load_sample()
    assert s["month"].min() >= SEED_MONTHS[0] and s["month"].max() <= EVAL_MONTHS[-1]
    keys = pd.read_parquet(OUT / "temporal_desc_emb_keys.parquet")
    assert (keys["repo_full_name"].to_numpy() == s["repo_full_name"].to_numpy()).all()
    assert (keys["path"].to_numpy() == s["path"].to_numpy()).all()
    emb = np.load(OUT / "temporal_desc_emb.npy")
    s = N.prepare(s)
    DOCS = s["prose_lines"].tolist()
    prose_tokens = s["prose_tokens"].to_numpy()
    month = s["month"].to_numpy()
    cohort = s["cohort"].to_numpy()

    emit(SECTION + "\n")
    emit(f"Canonical sample ({len(s):,} skills). Produced by temporal.py; pool subsample seeds {SEEDS[0]}-{SEEDS[-1]}, "
         f"MinHash seed {SEED}. Seed cohort 2025Q4 = first commits {SEED_MONTHS[0]} to {SEED_MONTHS[-1]}; evaluation "
         f"months {EVAL_MONTHS[0]} to {EVAL_MONTHS[-1]} (collection ended 2026-07-23, so 2026-07 is a partial month).\n")

    # Cohort table
    rows = []
    for c in ["2025Q4"] + EVAL_MONTHS:
        x = s[cohort == c]
        rows.append({"cohort": c, "n": len(x), "agent_share": x["first_agent"].mean(),
                     "median_body_tokens": x["body_tokens"].median(), "median_prose_tokens": x["prose_tokens"].median(),
                     "median_desc_tokens": x["desc_tokens"].median(), "prose_tokens_total": int(x["prose_tokens"].sum()),
                     "empty_description": int((x["description"].fillna("").str.strip() == "").sum())})
    coh = pd.DataFrame(rows)
    coh.to_csv(OUT / "temporal_cohorts.csv", index=False)
    emit("### Cohorts\n")
    emit(md(coh, ".3f") + "\n")
    seed_mask = cohort == "2025Q4"
    budget_tokens, budget_docs = int(prose_tokens[seed_mask].sum()), int(seed_mask.sum())
    emit(f"Pool budgets: (a) {budget_tokens:,} prose tokens; (b), (c) {budget_docs:,} skills.\n")

    print("near-duplicate neighbours ...", flush=True)
    nb = near_dup_neighbours(s["body"].tolist())
    n_pairs = sum(len(v) for v in nb) // 2
    emit(f"Near-duplicate pairs within the sample (MinHash Jaccard >= {JACCARD}): {n_pairs:,}; skills with at least one: "
         f"{sum(len(v) > 0 for v in nb):,}.\n")

    # Pools and non-lexical measures
    tasks, rec, pool_info = [], [], []
    for ti, t in enumerate(EVAL_MONTHS):
        pool = np.where(month < t)[0]
        test = np.where(month == t)[0]
        test_lex = test[prose_tokens[test] > 0]
        excl = np.zeros(len(s), bool)
        for i in test:
            excl[nb[i]] = True
        pool_u = pool[~excl[pool]]
        for seed in SEEDS:
            rng = np.random.default_rng([seed, ti])
            lex_pool = pool[prose_tokens[pool] > 0]
            lex_pool_u = pool_u[prose_tokens[pool_u] > 0]
            tr_all = np.sort(take_tokens(rng.permutation(lex_pool), prose_tokens, budget_tokens))
            tr_uni = np.sort(take_tokens(rng.permutation(lex_pool_u), prose_tokens, budget_tokens))
            docs = np.sort(rng.choice(pool, min(budget_docs, len(pool)), replace=False))
            tasks += [(t, seed, "all", tr_all, test_lex), (t, seed, "unique", tr_uni, test_lex)]
            in_pool = np.zeros(len(s), bool)
            in_pool[docs] = True
            sims = emb[test] @ emb[docs].T
            sem_all = sims.max(axis=1)
            col = {d: k for k, d in enumerate(docs)}
            near_copy = np.empty(len(test))
            for r, i in enumerate(test):
                hit = [col[j] for j in nb[i] if in_pool[j]]
                near_copy[r] = 1.0 if hit else 0.0
                sims[r, hit] = -np.inf
            sem_uni = sims.max(axis=1)
            for name, vals in [("cloning_all", near_copy), ("semantic_all", sem_all), ("semantic_unique", sem_uni)]:
                rec.append(pd.DataFrame({"idx": test, "month": t, "seed": seed, "series": name, "value": vals}))
            pool_info.append({"month": t, "seed": seed, "pool_skills": len(pool), "pool_skills_unique": len(pool_u),
                              "lex_train_docs_all": len(tr_all), "lex_train_tokens_all": int(prose_tokens[tr_all].sum()),
                              "lex_train_docs_unique": len(tr_uni),
                              "lex_train_tokens_unique": int(prose_tokens[tr_uni].sum()),
                              "doc_pool_size": len(docs), "skills_scored": len(test), "skills_scored_lexical": len(test_lex)})
        print(f"  pools {t}: {len(pool):,} earlier skills, {len(pool) - len(pool_u):,} removed for 'unique'", flush=True)

    print(f"lexical: {len(tasks)} KenLM fits", flush=True)
    with Pool(6) as pool:
        for t, seed, variant, test_idx, ce in pool.imap_unordered(lexical_task, tasks):
            rec.append(pd.DataFrame({"idx": test_idx, "month": t, "seed": seed, "series": f"lexical_{variant}",
                                     "value": ce}))
    seed_vals = pd.concat(rec, ignore_index=True)
    seed_vals["repo_full_name"] = s["repo_full_name"].to_numpy()[seed_vals["idx"]]
    seed_vals["path"] = s["path"].to_numpy()[seed_vals["idx"]]
    seed_vals.to_parquet(OUT / "temporal_seed_values.parquet", index=False)
    pinfo = pd.DataFrame(pool_info)

    per_skill = seed_vals.pivot_table(index="idx", columns="series", values="value", aggfunc="mean").reset_index()
    seed_spread = seed_vals.groupby(["idx", "series"])["value"].agg(lambda v: v.max() - v.min()).unstack()
    per_skill = per_skill.merge(seed_spread.add_suffix("_seed_range").reset_index(), on="idx")
    per_skill["month"] = month[per_skill["idx"]]
    per_skill["repo_full_name"] = s["repo_full_name"].to_numpy()[per_skill["idx"]]
    per_skill["path"] = s["path"].to_numpy()[per_skill["idx"]]
    per_skill["agent"] = s["first_agent"].astype(int).to_numpy()[per_skill["idx"]]
    per_skill["prose_tokens"] = prose_tokens[per_skill["idx"]]
    per_skill.to_parquet(OUT / "temporal_skill_values.parquet", index=False)

    # Per-seed monthly statistic (median; share for cloning) -> ranges
    per_seed = (seed_vals.dropna(subset=["value"]).groupby(["series", "month", "seed"])["value"]
                .median().rename("stat").reset_index())
    clone = seed_vals[seed_vals["series"] == "cloning_all"].groupby(["series", "month", "seed"])["value"].mean()
    per_seed = pd.concat([per_seed[per_seed["series"] != "cloning_all"], clone.rename("stat").reset_index()])

    emit("### Pools\n")
    pi = pinfo.groupby("month").agg(pool_skills=("pool_skills", "first"), pool_skills_unique=("pool_skills_unique", "first"),
                                    skills_scored=("skills_scored", "first"), skills_scored_lexical=("skills_scored_lexical", "first"),
                                    lex_train_docs_all=("lex_train_docs_all", "mean"),
                                    lex_train_docs_unique=("lex_train_docs_unique", "mean"),
                                    lex_train_tokens_all=("lex_train_tokens_all", "mean"),
                                    lex_train_tokens_unique=("lex_train_tokens_unique", "mean"),
                                    doc_pool_size=("doc_pool_size", "first")).reset_index()
    emit("pool_skills_unique = pool after removing near-duplicates of any month-t skill (lexical 'unique'). "
         "Training docs/tokens are means over the 5 seeds.\n")
    emit(md(pi, ".0f") + "\n")

    emit("### Monthly values\n")
    emit("Central value = median over skills of the seed-averaged value (share for cloning); [min, max] = range of "
         "the per-seed monthly medians (shares) across the 5 seeds.\n")
    mrows = []
    for t in EVAL_MONTHS:
        row = {"month": t}
        for key, var in TRENDS:
            col = f"{key}_{var}"
            v = per_skill.loc[per_skill["month"] == t, col].dropna()
            ps = per_seed[(per_seed["series"] == col) & (per_seed["month"] == t)]["stat"]
            row[col] = v.mean() if key == "cloning" else v.median()
            row[f"{col}_seed_min"], row[f"{col}_seed_max"] = ps.min(), ps.max()
        mrows.append(row)
    monthly = pd.DataFrame(mrows)
    monthly.to_csv(OUT / "temporal_monthly.csv", index=False)
    show = pd.DataFrame({"month": monthly["month"]})
    for key, var in TRENDS:
        col = f"{key}_{var}"
        show[col] = [f"{a:.3f} [{b:.3f}, {c:.3f}]" for a, b, c in
                     zip(monthly[col], monthly[f"{col}_seed_min"], monthly[f"{col}_seed_max"])]
    emit(show.to_markdown(index=False) + "\n")
    cl = seed_vals[seed_vals["series"] == "cloning_all"].groupby("idx")["value"].nunique()
    emit(f"Cloning: skills whose near_copy differs across seeds: {int((cl > 1).sum()):,} of {len(cl):,}.\n")

    # Trend models
    long = []
    for key, var in TRENDS:
        col = f"{key}_{var}"
        x = per_skill.dropna(subset=[col])
        long.append(pd.DataFrame({"series": col, "value": x[col], "month_index": x["month"].map(EVAL_MONTHS.index) + 1,
                                  "log_tokens": np.log(x["prose_tokens"] + 1), "agent": x["agent"],
                                  "repo": x["repo_full_name"]}))
    pd.concat(long).to_csv(OUT / "temporal_trend_data.csv", index=False)
    script = OUT / "temporal_trends.R"
    script.write_text(R_SCRIPT, encoding="utf-8")
    subprocess.run(["Rscript", str(script), str(OUT / "temporal_trend_data.csv"), str(OUT / "temporal_trend_coefs.csv")],
                   check=True)
    coefs = pd.read_csv(OUT / "temporal_trend_coefs.csv")
    tr = coefs[coefs["term"] == "c_month"].copy()
    tr["ci_low"], tr["ci_high"] = tr["estimate"] - 1.96 * tr["se"], tr["estimate"] + 1.96 * tr["se"]
    tr["p_holm"] = multipletests(tr["p"], method="holm")[1]
    tr.to_csv(OUT / "temporal_trends.csv", index=False)
    emit("### Trend tests\n")
    emit("Slope per month (month_index centred) from value ~ month_index + log_tokens + agent + (1 | repo); "
         "lmer for lexical (bits/token) and semantic (cosine), glmer binomial for cloning (log-odds; seed-averaged "
         "near_copy as response). Wald 95% CI. Holm over the 5 slopes.\n")
    emit(md(tr[["series", "estimate", "ci_low", "ci_high", "p", "p_holm", "n", "n_repos", "converged", "singular"]],
            ".4g") + "\n")
    notes = tr[tr["note"].fillna("") != ""]
    for r in notes.itertuples():
        emit(f"Note ({r.series}): {r.note}\n")
    c = tr[tr["series"] == "cloning_all"]
    if len(c):
        emit(f"Cloning slope as odds ratio per month: {np.exp(c['estimate'].iloc[0]):.3f} "
             f"[{np.exp(c['ci_low'].iloc[0]):.3f}, {np.exp(c['ci_high'].iloc[0]):.3f}].\n")

    figure(per_seed, per_skill, OUT / "fig_temporal.png")
    emit("Figure: out/fig_temporal.png.\n")
    (OUT / "temporal_summary.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    write_results_section(SECTION, summary)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--embed", action="store_true")
    if ap.parse_args().embed:
        embed()
    else:
        main()
