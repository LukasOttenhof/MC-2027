"""RQ2 v2/v3: convergence over time, with naturalness_v2 cleaning (baseline README cleaning applied to skill
bodies before the prose/code split; MinHash on the cleaned bodies).

Seed cohort 2025Q4 (2025-10..12); evaluation months 2026-01..2026-07; pool for month t = all sample skills
first committed before t.
  a. Cloning: near_copy = 1 if ANY skill in the full pool (no subsampling) has MinHash Jaccard >= 0.8 with
     the month-t skill (5-token shingles, 128 permutations, seed 2027; LSH candidates verified). One 0/1
     value per skill.
  b. Semantic: cosine similarity of the month-t description to all pool descriptions (all-MiniLM-L6-v2,
     normalised; out/temporal_desc_emb.npy from temporal.py --embed). --semantic max (v2) uses the maximum,
     --semantic mean (v3) the mean; the other statistic is kept as a descriptive column.
  c. Lexical: per month and seed (2027..2031) the pool's skills with prose are subsampled to the fixed
     prose-token budget (= the seed cohort's cleaned prose tokens); a random 10% of the subsample is held
     out of training. KenLM order 3 (modified Kneser-Ney) is trained on the other 90% and scores both the
     month-t skills and the held-out pool skills. novelty_gap = CE(month-t skill) - median CE(held-out pool
     skills), per seed; then averaged over seeds per skill.
Trend models (R): lmer(gap ~ month_index + log_tokens + agent + (1 | repo));
lmer(semantic ~ month_index + log_tokens + log_desc_tokens + agent + (1 | repo)); glmer binomial
(near_copy ~ month_index + log_tokens + agent + (1 | repo)) with lme4's default optimizer, refitted with
bobyqa if it does not converge. Continuous predictors centred; log_tokens = log(prose tokens + 1),
log_desc_tokens = log(description tokens). Holm over the 3 trend tests. --robust-drop-month refits the
three models without that month (its own Holm family) and reports both side by side.

Usage (WSL env):
  python temporal_v2.py                                     (v2, compared with temporal.py)
  python temporal_v2.py --sample sample_canonical_v3.parquet --tag v3 --semantic mean \
      --compare-prefix temporal_v2 --compare-label v2 --robust-drop-month 2026-07
Outputs (out/): temporal_<tag>_*.csv/.parquet, temporal_trends_<tag>.R, fig_temporal_<tag>.png,
temporal_<tag>_summary.md; adds/replaces the section "## RQ2 <tag>: convergence over time" in results.md.
"""
import argparse
import subprocess
import tempfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests

import naturalness as N
import temporal as T
from baseline_readmes import clean_readme
from spread import write_results_section

OUT = T.OUT
SEED = T.SEED
SEEDS = T.SEEDS
EVAL_MONTHS = T.EVAL_MONTHS
HOLDOUT = 0.10
SERIES = ["lexical_gap", "cloning", "semantic"]

summary = []
DOCS = None


def emit(text=""):
    print(text, flush=True)
    summary.append(text)


def md(df, floatfmt=".3f"):
    return df.to_markdown(index=False, floatfmt=floatfmt)


def load_sample(fname):
    s = pd.read_parquet(OUT / fname)
    s["month"] = pd.to_datetime(s["first_commit_at"], utc=True).dt.strftime("%Y-%m")
    s["cohort"] = np.where(s["month"].isin(T.SEED_MONTHS), "2025Q4", s["month"])
    return s


def lexical_task(task):
    month, seed, train_idx, test_idx, held_idx = task
    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        train_path = workdir / "train.txt"
        with open(train_path, "w", encoding="utf-8") as fh:
            for i in train_idx:
                fh.write("\n".join(DOCS[i]) + "\n")
        model = T.train_lm(train_path, workdir)
        ce_test = [N.doc_ce(model, DOCS[i]) for i in test_idx]
        ce_held = [N.doc_ce(model, DOCS[i]) for i in held_idx]
    print(f"  lexical {month} seed {seed}: trained on {len(train_idx):,} docs, {len(held_idx):,} held out", flush=True)
    return month, seed, test_idx, ce_test, held_idx, ce_held


R_SCRIPT = r"""
suppressPackageStartupMessages(library(lme4))
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1]); d$repo <- factor(d$repo)
row <- function(m, key, method, attempt, msgs, x) {
  b <- fixef(m); se <- sqrt(diag(as.matrix(vcov(m))))
  data.frame(series = key, attempt = attempt, term = names(b), estimate = b, se = se, z = b / se,
             p = 2 * pnorm(-abs(b / se)), method = method, n = nrow(x), n_repos = nlevels(droplevels(x$repo)),
             converged = length(msgs) == 0, singular = isSingular(m), note = paste(msgs, collapse = " | "),
             row.names = NULL)
}
fit <- function(expr) {
  w <- character(0)
  m <- withCallingHandlers(expr, warning = function(e) { w <<- c(w, conditionMessage(e)); invokeRestart("muffleWarning") })
  list(m = m, msgs = unique(c(w, m@optinfo$conv$lme4$messages)))
}
out <- NULL
for (key in unique(d$series)) {
  x <- d[d$series == key, ]
  x$c_month <- x$month_index - mean(x$month_index)
  x$c_log_tokens <- x$log_tokens - mean(x$log_tokens)
  x$c_log_desc_tokens <- x$log_desc_tokens - mean(x$log_desc_tokens)
  if (key == "cloning") {
    f <- value ~ c_month + c_log_tokens + agent + (1 | repo)
    r <- fit(glmer(f, data = x, family = binomial))
    out <- rbind(out, row(r$m, key, "lme4::glmer binomial (1|repo), default optimizer; slope on log-odds scale",
                          "default", r$msgs, x))
    if (length(r$msgs) > 0) {
      r2 <- fit(glmer(f, data = x, family = binomial,
                      control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))))
      out <- rbind(out, row(r2$m, key, "lme4::glmer binomial (1|repo), bobyqa refit; slope on log-odds scale",
                            "bobyqa", r2$msgs, x))
    }
  } else {
    f <- if (key == "semantic") value ~ c_month + c_log_tokens + c_log_desc_tokens + agent + (1 | repo)
         else value ~ c_month + c_log_tokens + agent + (1 | repo)
    r <- fit(lmer(f, data = x, REML = TRUE))
    out <- rbind(out, row(r$m, key, "lme4::lmer (1|repo), REML", "default", r$msgs, x))
  }
}
write.csv(out, args[2], row.names = FALSE)
"""


def fit_trends(ps, months, tag, label):
    """Fit the three trend models on skills from `months`; returns (all fits, reported slope per series)."""
    long = []
    for key in SERIES:
        x = ps[ps["month"].isin(months)].dropna(subset=[key])
        long.append(pd.DataFrame({"series": key, "value": x[key], "month_index": x["month"].map(EVAL_MONTHS.index) + 1,
                                  "log_tokens": np.log(x["prose_tokens"] + 1), "log_desc_tokens": np.log(x["desc_tokens"]),
                                  "agent": x["agent"], "repo": x["repo_full_name"]}))
    data, coefs_path = OUT / f"temporal_{tag}_trend_data{label}.csv", OUT / f"temporal_{tag}_trend_coefs{label}.csv"
    pd.concat(long).to_csv(data, index=False)
    script = OUT / f"temporal_trends_{tag}.R"
    script.write_text(R_SCRIPT, encoding="utf-8")
    subprocess.run(["Rscript", str(script), str(data), str(coefs_path)], check=True)
    fits = pd.read_csv(coefs_path)
    fits = fits[fits["term"] == "c_month"].copy()
    # The reported fit per series: the bobyqa refit if one was needed, else the default fit.
    tr = fits.sort_values("attempt", key=lambda a: a.map({"default": 0, "bobyqa": 1})).groupby("series").tail(1).copy()
    tr["series"] = pd.Categorical(tr["series"], SERIES)
    tr = tr.sort_values("series")
    tr["series"] = tr["series"].astype(str)
    tr["ci_low"], tr["ci_high"] = tr["estimate"] - 1.96 * tr["se"], tr["estimate"] + 1.96 * tr["se"]
    tr["p_holm"] = multipletests(tr["p"], method="holm")[1]
    return fits, tr


def figure(lex_monthly, monthly, path, semantic):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    blue, orange, ink2 = "#2a78d6", "#eb6834", "#52514e"
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), constrained_layout=True)
    x = np.arange(len(EVAL_MONTHS))
    ax = axes[0]
    for col, label, color, style in [("new", "new skills (month t)", blue, "-"),
                                     ("held", "held-out pool skills", orange, "--")]:
        ax.fill_between(x, lex_monthly[f"{col}_seed_min"], lex_monthly[f"{col}_seed_max"], color=color, alpha=0.18,
                        linewidth=0)
        ax.plot(x, lex_monthly[f"{col}_median"], style, color=color, linewidth=2, marker="o", markersize=5, label=label)
    ax.legend(frameon=False, fontsize=8, loc="best")
    ax.set_title("Lexical: median bits/token under the pool model\n(gap = new - held-out)", fontsize=10, loc="left")
    axes[1].plot(x, monthly["cloning_share"], "-", color=blue, linewidth=2, marker="o", markersize=5)
    axes[1].set_title("Cloning: share with a near-copy\nanywhere in the earlier pool", fontsize=10, loc="left")
    axes[2].plot(x, monthly["semantic_median"], "-", color=blue, linewidth=2, marker="o", markersize=5)
    axes[2].set_title(f"Semantic: median {semantic} cosine similarity\nto all earlier descriptions", fontsize=10,
                      loc="left")
    for ax in axes:
        ax.set_xticks(x, [m[2:] for m in EVAL_MONTHS], fontsize=8)
        ax.grid(axis="y", color="#e6e5e0", linewidth=0.8)
        for side in ["top", "right"]:
            ax.spines[side].set_visible(False)
        for side in ["left", "bottom"]:
            ax.spines[side].set_color("#b8b7b0")
        ax.tick_params(colors=ink2, labelsize=8)
        ax.title.set_color("#0b0b0b")
    fig.supxlabel("First-commit month (evaluation cohort); lexical bands = min-max across 5 seeds",
                  fontsize=9, color=ink2)
    fig.savefig(path, dpi=200, facecolor="#fcfcfb")
    plt.close(fig)


def main():
    global DOCS
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", default="sample_canonical.parquet")
    ap.add_argument("--tag", default="v2")
    ap.add_argument("--semantic", choices=["max", "mean"], default="max")
    ap.add_argument("--compare-prefix", default="temporal")
    ap.add_argument("--compare-label", default="v1")
    ap.add_argument("--robust-drop-month", default=None)
    args = ap.parse_args()
    tag, old = args.tag, args.compare_label
    other = "mean" if args.semantic == "max" else "max"
    section = f"## RQ2 {tag}: convergence over time"

    s = load_sample(args.sample)
    keys = pd.read_parquet(OUT / "temporal_desc_emb_keys.parquet")
    emb_all = np.load(OUT / "temporal_desc_emb.npy")
    pos = pd.Series(np.arange(len(keys)), index=pd.MultiIndex.from_frame(keys[["repo_full_name", "path"]]))
    emb = emb_all[pos.loc[list(zip(s["repo_full_name"], s["path"]))].to_numpy()]
    s["body"] = s["body"].map(lambda b: clean_readme(b)[0])
    s = N.prepare(s)
    assert (s["desc_tokens"] > 0).all()
    DOCS = s["prose_lines"].tolist()
    prose_tokens = s["prose_tokens"].to_numpy()
    month = s["month"].to_numpy()
    cohort = s["cohort"].to_numpy()

    emit(section + "\n")
    emit(f"Sample out/{args.sample} ({len(s):,} skills). Produced by temporal_v2.py --tag {tag}; lexical seeds "
         f"{SEEDS[0]}-{SEEDS[-1]}, MinHash seed {SEED}. Skill bodies cleaned as in naturalness_v2 before the prose/code "
         "split and before MinHash. Pool for month t = all sample skills first committed before t. Cloning and "
         "semantic use the full pool (one value per skill); lexical uses a held-out novelty gap; the semantic model "
         f"includes log(description tokens). Semantic response = {args.semantic} cosine similarity to all earlier "
         f"descriptions ({other} kept as a descriptive column, no trend test).\n")

    rows = []
    for c in ["2025Q4"] + EVAL_MONTHS:
        x = s[cohort == c]
        rows.append({"cohort": c, "n": len(x), "agent_share": x["first_agent"].mean(),
                     "median_prose_tokens": x["prose_tokens"].median(), "median_desc_tokens": x["desc_tokens"].median(),
                     "prose_tokens_total": int(x["prose_tokens"].sum()),
                     "pool_skills": int((month < c).sum()) if c != "2025Q4" else 0})
    coh = pd.DataFrame(rows)
    coh.to_csv(OUT / f"temporal_{tag}_cohorts.csv", index=False)
    emit("### Cohorts\n")
    emit("Prose tokens after cleaning; pool_skills = full pool size for that evaluation month.\n")
    emit(md(coh, ".3f") + "\n")
    budget = int(prose_tokens[cohort == "2025Q4"].sum())
    emit(f"Lexical token budget (seed cohort cleaned prose tokens): {budget:,}; {int(HOLDOUT * 100)}% of each subsample "
         "held out of training.\n")

    print("near-duplicate neighbours ...", flush=True)
    nb = T.near_dup_neighbours(s["body"].tolist())
    emit(f"Near-duplicate pairs within the sample (cleaned bodies, MinHash Jaccard >= 0.8): "
         f"{sum(len(v) for v in nb) // 2:,}; skills with at least one: {sum(len(v) > 0 for v in nb):,}.\n")

    per_skill, tasks, lex_info = [], [], []
    for ti, t in enumerate(EVAL_MONTHS):
        pool = np.where(month < t)[0]
        test = np.where(month == t)[0]
        near_copy = np.array([int((month[nb[i]] < t).any()) if len(nb[i]) else 0 for i in test])
        sem_max = np.concatenate([(emb[test[k:k + 1000]] @ emb[pool].T).max(axis=1) for k in range(0, len(test), 1000)])
        sem_mean = emb[test] @ emb[pool].mean(axis=0)  # mean of dot products = dot with the mean vector
        sem = {"max": sem_max, "mean": sem_mean}
        per_skill.append(pd.DataFrame({"idx": test, "month": t, "cloning": near_copy, "semantic": sem[args.semantic],
                                       f"semantic_{other}": sem[other]}))
        lex_pool = pool[prose_tokens[pool] > 0]
        test_lex = test[prose_tokens[test] > 0]
        for seed in SEEDS:
            rng = np.random.default_rng([seed, ti])
            sub = T.take_tokens(rng.permutation(lex_pool), prose_tokens, budget)
            held = np.sort(rng.choice(sub, int(round(HOLDOUT * len(sub))), replace=False))
            train = np.sort(np.setdiff1d(sub, held))
            tasks.append((t, seed, train, test_lex, held))
            lex_info.append({"month": t, "seed": seed, "subsample_docs": len(sub), "train_docs": len(train),
                             "train_tokens": int(prose_tokens[train].sum()), "held_docs": len(held)})

    print(f"lexical: {len(tasks)} KenLM fits", flush=True)
    lex_test, lex_held = [], []
    with Pool(6) as pool:
        for t, seed, test_idx, ce_test, held_idx, ce_held in pool.imap_unordered(lexical_task, tasks):
            held_med = float(np.nanmedian(ce_held))
            lex_test.append(pd.DataFrame({"idx": test_idx, "month": t, "seed": seed, "ce": ce_test,
                                          "held_median": held_med}))
            lex_held.append(pd.DataFrame({"idx": held_idx, "month": t, "seed": seed, "ce": ce_held}))
    lt = pd.concat(lex_test, ignore_index=True)
    lt["gap"] = lt["ce"] - lt["held_median"]
    lh = pd.concat(lex_held, ignore_index=True)
    lt.to_parquet(OUT / f"temporal_{tag}_lexical_seed_values.parquet", index=False)
    lh.to_parquet(OUT / f"temporal_{tag}_lexical_heldout.parquet", index=False)

    ps = pd.concat(per_skill, ignore_index=True)
    lex = lt.groupby("idx").agg(lexical_ce=("ce", "mean"), lexical_gap=("gap", "mean"),
                                lexical_gap_seed_range=("gap", lambda v: v.max() - v.min())).reset_index()
    ps = ps.merge(lex, on="idx", how="left")
    ps["repo_full_name"] = s["repo_full_name"].to_numpy()[ps["idx"]]
    ps["path"] = s["path"].to_numpy()[ps["idx"]]
    ps["agent"] = s["first_agent"].astype(int).to_numpy()[ps["idx"]]
    ps["prose_tokens"] = prose_tokens[ps["idx"]]
    ps["desc_tokens"] = s["desc_tokens"].to_numpy()[ps["idx"]]
    ps.to_parquet(OUT / f"temporal_{tag}_skill_values.parquet", index=False)

    li = pd.DataFrame(lex_info).groupby("month").mean(numeric_only=True).drop(columns="seed").reset_index()
    emit("### Lexical pools\n")
    emit("Means over the 5 seeds.\n")
    emit(md(li, ".0f") + "\n")

    # Monthly lexical: per-seed medians -> mean and range across seeds; gap from seed-averaged per-skill values.
    seed_new = lt.groupby(["month", "seed"])["ce"].median()
    seed_held = lh.groupby(["month", "seed"])["ce"].median()
    seed_gap = lt.groupby(["month", "seed"])["gap"].median()
    lex_monthly = pd.DataFrame({"month": EVAL_MONTHS})
    for col, ser in [("new", seed_new), ("held", seed_held), ("gap", seed_gap)]:
        g = ser.groupby("month")
        lex_monthly[f"{col}_median"] = g.mean().reindex(EVAL_MONTHS).to_numpy()
        lex_monthly[f"{col}_seed_min"] = g.min().reindex(EVAL_MONTHS).to_numpy()
        lex_monthly[f"{col}_seed_max"] = g.max().reindex(EVAL_MONTHS).to_numpy()
    lex_monthly["gap_median_seed_averaged"] = ps.groupby("month")["lexical_gap"].median().reindex(EVAL_MONTHS).to_numpy()
    lex_monthly.to_csv(OUT / f"temporal_{tag}_lexical_monthly.csv", index=False)
    emit("### Lexical: new vs held-out pool skills\n")
    emit("Per seed: median CE of month-t skills (new), median CE of held-out pool skills (held), median of per-skill "
         "gaps (gap). Shown: mean over the 5 seeds [min, max]. gap_median_seed_averaged = median over skills of the "
         "seed-averaged gap (the trend-model response).\n")
    show = pd.DataFrame({"month": EVAL_MONTHS})
    for col in ["new", "held", "gap"]:
        show[f"{col}_median"] = [f"{a:.3f} [{b:.3f}, {c:.3f}]" for a, b, c in
                                 zip(lex_monthly[f"{col}_median"], lex_monthly[f"{col}_seed_min"], lex_monthly[f"{col}_seed_max"])]
    show["gap_median_seed_averaged"] = lex_monthly["gap_median_seed_averaged"].map(lambda v: f"{v:.3f}")
    emit(show.to_markdown(index=False) + "\n")

    monthly = ps.groupby("month").agg(n=("idx", "size"), cloning_n=("cloning", "sum"), cloning_share=("cloning", "mean"),
                                      semantic_median=("semantic", "median"),
                                      **{f"semantic_{other}_median": (f"semantic_{other}", "median")},
                                      median_prose_tokens=("prose_tokens", "median"),
                                      median_desc_tokens=("desc_tokens", "median")).reindex(EVAL_MONTHS).reset_index()
    monthly["pool_skills"] = [int((month < t).sum()) for t in EVAL_MONTHS]
    monthly.to_csv(OUT / f"temporal_{tag}_monthly.csv", index=False)
    emit("### Cloning and semantic (full pool), with token medians\n")
    emit(f"semantic_median = median {args.semantic} cosine (trend-model response); semantic_{other}_median is "
         "descriptive only.\n")
    emit(md(monthly, ".4g") + "\n")

    # Trend models
    fits, tr = fit_trends(ps, EVAL_MONTHS, tag, "")
    fits.to_csv(OUT / f"temporal_{tag}_trend_fits.csv", index=False)
    tr.to_csv(OUT / f"temporal_{tag}_trends.csv", index=False)
    emit("### Trend tests\n")
    emit(f"Slope per month (month_index centred). lexical_gap and semantic ({args.semantic} cosine): lmer, REML "
         "(semantic adds log description tokens); cloning: glmer binomial on the 0/1 near_copy (log-odds), default "
         "optimizer, refitted with bobyqa if not converged. Wald 95% CI. Holm over the 3 slopes.\n")
    emit("All fits (convergence and singularity for every model):\n")
    emit(md(fits[["series", "attempt", "method", "estimate", "se", "p", "n", "n_repos", "converged", "singular", "note"]],
            ".4g") + "\n")
    emit("Reported slopes:\n")
    emit(md(tr[["series", "attempt", "estimate", "ci_low", "ci_high", "p", "p_holm", "converged", "singular"]], ".4g") + "\n")
    c = tr[tr["series"] == "cloning"]
    emit(f"Cloning slope as odds ratio per month: {np.exp(c['estimate'].iloc[0]):.3f} "
         f"[{np.exp(c['ci_low'].iloc[0]):.3f}, {np.exp(c['ci_high'].iloc[0]):.3f}].\n")

    if args.robust_drop_month:
        months = [m for m in EVAL_MONTHS if m != args.robust_drop_month]
        rfits, rtr = fit_trends(ps, months, tag, "_robust")
        rfits.to_csv(OUT / f"temporal_{tag}_trend_fits_robust.csv", index=False)
        rtr.to_csv(OUT / f"temporal_{tag}_trends_robust.csv", index=False)
        side = tr[["series", "estimate", "ci_low", "ci_high", "p_holm", "n", "converged", "singular"]].merge(
            rtr[["series", "estimate", "ci_low", "ci_high", "p_holm", "n", "converged", "singular", "attempt"]],
            on="series", suffixes=("_main", "_robust"))
        side.to_csv(OUT / f"temporal_{tag}_robustness.csv", index=False)
        emit(f"### Robustness: without {args.robust_drop_month}\n")
        emit(f"Same three models fitted without the {args.robust_drop_month} cohort (partial month); Holm over these 3 "
             "slopes separately. Pools and per-skill values are unchanged (later months never enter earlier pools).\n")
        emit(md(side, ".4g") + "\n")
        notes = rfits[rfits["note"].fillna("") != ""]
        for r in notes.itertuples():
            emit(f"Note ({r.series}, {r.attempt}): {r.note}\n")

    prev = pd.read_csv(OUT / f"{args.compare_prefix}_trends.csv").set_index("series")
    if args.compare_prefix == "temporal":
        pairs = [("lexical_gap", "lexical_all", "v1 response = raw CE vs a subsampled pool; v2 = held-out gap"),
                 ("cloning", "cloning_all", "v1 = subsampled pool (1,337 skills), seed-averaged; v2 = full pool, 0/1"),
                 ("semantic", "semantic_all", "v1 = subsampled pool; v2 = full pool + log(desc tokens)")]
    else:
        pairs = [("lexical_gap", "lexical_gap", "same definition; filtered sample"),
                 ("cloning", "cloning", "same definition; filtered sample"),
                 ("semantic", "semantic", f"{old} = max cosine; {tag} = {args.semantic} cosine; filtered sample"
                  if args.semantic != "max" else "same definition; filtered sample")]
    cmp = []
    for key, prev_key, note in pairs:
        a, b = prev.loc[prev_key], tr.set_index("series").loc[key]
        change = []
        if np.sign(a["estimate"]) != np.sign(b["estimate"]):
            change.append("direction reversed")
        if (a["p_holm"] < 0.05) != (b["p_holm"] < 0.05):
            change.append("sig -> ns" if a["p_holm"] < 0.05 else "ns -> sig")
        cmp.append({"series": key, f"series_{old}": prev_key, f"slope_{old}": a["estimate"], f"p_holm_{old}": a["p_holm"],
                    f"slope_{tag}": b["estimate"], f"p_holm_{tag}": b["p_holm"],
                    "change": "; ".join(change) or "same direction and significance", "definition_change": note})
    cmp = pd.DataFrame(cmp)
    cmp.to_csv(OUT / f"temporal_{tag}_vs_{old}.csv", index=False)
    emit(f"### {old} vs {tag}\n")
    emit(md(cmp, ".4g") + "\n")

    figure(lex_monthly, monthly, OUT / f"fig_temporal_{tag}.png", args.semantic)
    emit(f"Figure: out/fig_temporal_{tag}.png.\n")
    (OUT / f"temporal_{tag}_summary.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    write_results_section(section, summary)


if __name__ == "__main__":
    main()
