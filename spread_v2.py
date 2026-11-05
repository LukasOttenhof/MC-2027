"""RQ1 v2: naturalness and spread, with naturalness_v2 cross-entropy (cleaned skill bodies) and a
zero-truncated negative binomial for Model B.

As spread.py except:
  - z_body_ce / z_desc_ce and log_tokens (prose tokens) come from out/naturalness_v2.parquet
  - Model B: glmmTMB family = truncated_nbinom2 on the spread > 0 rows (the LRT uses the same family)
  - near_spread is reported first (primary measure), exact_spread second
The spread measures themselves are reused from out/spread.parquet (unchanged). The population-
average check (MASS::glm.nb, cluster-robust SEs by repo, not truncated) and the LRTs are kept.
Holm within each sample over the 8 cross-entropy Wald tests and 4 LRTs.

Usage (WSL env):
  python spread_v2.py      (v2: canonical sample, naturalness_v2, compared with spread.py)
  python spread_v2.py --sample sample_canonical_v3.parquet --nat naturalness_v3.parquet --tag v3 \
      --compare-prefix spread_v2 --compare-label v2
Outputs (out/): spread_<tag>_*.csv, spread_models_<tag>.R, spread_<tag>_summary.md; adds/replaces the
section "## RQ1 <tag>: naturalness and spread" in results.md.
"""
import argparse
import subprocess

import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests

import spread as S

OUT = S.OUT
MEASURES = ["near_spread", "exact_spread"]
SAMPLES = S.SAMPLES
CE_TERMS = S.CE_TERMS
R_SCRIPT = S.R_SCRIPT.replace("family = nbinom2", "family = truncated_nbinom2").replace(
    '"glmmTMB nbinom2 (1|repo), ML"', '"glmmTMB truncated_nbinom2 (1|repo), ML"')
assert R_SCRIPT.count("truncated_nbinom2") == 3

summary = []


def emit(text=""):
    print(text, flush=True)
    summary.append(text)


def fit_models(v, measure, sample, tag):
    a, b = S.model_frames(v, measure)
    stem = OUT / f"spread_{tag}_{measure}_{sample}"
    a.to_csv(f"{stem}_dataA.csv", index=False)
    b.to_csv(f"{stem}_dataB.csv", index=False)
    script = OUT / f"spread_models_{tag}.R"
    script.write_text(R_SCRIPT, encoding="utf-8")
    subprocess.run(["Rscript", str(script), f"{stem}_dataA.csv", str(stem), f"{stem}_dataB.csv"], check=True)
    coefs = pd.read_csv(f"{stem}_coefs.csv")
    coefs["ratio"] = np.exp(coefs["estimate"])
    coefs["ratio_ci_low"] = np.exp(coefs["estimate"] - 1.96 * coefs["se"])
    coefs["ratio_ci_high"] = np.exp(coefs["estimate"] + 1.96 * coefs["se"])
    lrt = pd.read_csv(f"{stem}_lrt.csv")
    return coefs.assign(measure=measure, sample=sample), lrt.assign(measure=measure, sample=sample)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", default="sample_canonical.parquet")
    ap.add_argument("--nat", default="naturalness_v2.parquet")
    ap.add_argument("--tag", default="v2")
    ap.add_argument("--compare-prefix", default="spread")
    ap.add_argument("--compare-label", default="v1")
    args = ap.parse_args()
    tag, old = args.tag, args.compare_label
    section = f"## RQ1 {tag}: naturalness and spread"
    np.random.seed(S.SEED)
    s = pd.read_parquet(OUT / args.sample)
    nat = pd.read_parquet(OUT / args.nat).drop(columns=["sample"])
    d = s.merge(nat, on=["repo_full_name", "path"], how="inner", validate="one_to_one")
    assert len(d) == len(s)
    d["agent"] = d["first_agent"].astype(int)
    d["body_ce"], d["desc_ce"] = d["ce_prose_n3"], d["ce_desc_n3"]
    sp = pd.read_parquet(OUT / "spread.parquet")
    d = d.merge(sp[["repo_full_name", "path"] + MEASURES], on=["repo_full_name", "path"], validate="one_to_one")

    emit(section + "\n")
    emit(f"Sample out/{args.sample} ({len(d):,} skills). Produced by spread_v2.py --tag {tag}; seed {S.SEED}. Spread "
         "measures as in \"RQ1: naturalness and spread\" (out/spread.parquet). Changes from v1: cross-entropy and prose "
         f"tokens from out/{args.nat} (cleaned skill bodies); Model B is a zero-truncated negative binomial "
         "(glmmTMB truncated_nbinom2) on spread > 0, and its LRT uses the same family. Model A, the population-average "
         "check (glm.nb, not truncated, cluster-robust SEs by repo), centring, z-scaling and the Holm family "
         "(8 cross-entropy Wald tests + 4 LRTs per sample) are as in v1. near_spread is the primary measure.\n")

    samples = {"all_canonical": d, "canonical_batch_lt10": d[d["batch_size"] < 10]}
    all_coefs, all_lrt = [], []
    for name, v in samples.items():
        v = v.dropna(subset=["body_ce", "desc_ce"])
        v = v[(v["prose_tokens"] > 0) & (v["age_days"] >= 0)]
        for m in MEASURES:
            print(f"fitting {m} / {name} ({len(v):,} rows)", flush=True)
            c, l = fit_models(v, m, name, tag)
            all_coefs.append(c)
            all_lrt.append(l)
    emit(f"Rows per model: skills with both cross-entropies and age_days >= 0 (1 skill has a first commit after the "
         "collection end).\n")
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
    tests["measure"] = pd.Categorical(tests["measure"], MEASURES)
    tests = tests.sort_values(["sample", "measure"], kind="stable").reset_index(drop=True)
    tests["measure"] = tests["measure"].astype(str)
    tests.to_csv(OUT / f"spread_{tag}_tests.csv", index=False)
    coefs = coefs.merge(tests[["sample", "measure", "test", "p_holm"]].assign(
        model=lambda x: x["test"].str.split(" ").str[0], term=lambda x: x["test"].str.split(" ").str[1])
        .drop(columns="test"), on=["sample", "measure", "model", "term"], how="left")
    coefs.to_csv(OUT / f"spread_{tag}_coefs.csv", index=False)
    lrt = lrt.merge(tests[tests["test"].str.contains("LRT")].assign(model=lambda x: x["test"].str.split(" ").str[0])
                    [["sample", "measure", "model", "p_holm"]], on=["sample", "measure", "model"], how="left")
    lrt.to_csv(OUT / f"spread_{tag}_lrt.csv", index=False)

    for name in SAMPLES:
        for m in MEASURES:
            emit(f"#### {m}, {SAMPLES[name]}\n")
            c = coefs[(coefs["sample"] == name) & (coefs["measure"] == m)]
            for model, label in [("A_any_spread", "Model A, odds ratios"),
                                 ("B_spread_count", "Model B (zero-truncated NB), rate ratios"),
                                 ("B_check_glmnb", "Check (glm.nb, clustered SE), rate ratios")]:
                x = c[c["model"] == model]
                if x.empty or x["term"].isna().all():
                    emit(f"{label}: not fitted ({x['note'].iloc[0] if len(x) else 'no output'}).\n")
                    continue
                note = x["note"].iloc[0]
                emit(f"{label}; n = {int(x['n'].iloc[0]):,} skills, {int(x['n_repos'].iloc[0]):,} repos; "
                     f"converged = {bool(x['converged'].iloc[0])}"
                     + (f"; notes: {note}" if isinstance(note, str) and note else "") + "\n")
                emit(S.md(x[["term", "ratio", "ratio_ci_low", "ratio_ci_high", "p", "p_holm"]], ".4g") + "\n")
            l = lrt[(lrt["sample"] == name) & (lrt["measure"] == m)]
            emit("LRT, with vs without z_body_ce + z_desc_ce:\n")
            emit(S.md(l[["model", "n", "chisq", "df", "p", "p_holm", "converged_both"]], ".4g") + "\n")

    emit("### Holm-adjusted tests\n")
    emit(S.md(tests, ".4g") + "\n")

    # previous version vs this one for the Holm-family tests
    v1c = pd.read_csv(OUT / f"{args.compare_prefix}_coefs.csv")
    v1l = pd.read_csv(OUT / f"{args.compare_prefix}_lrt.csv")
    rows = []
    for name in SAMPLES:
        for m in MEASURES:
            for model in ["A_any_spread", "B_spread_count"]:
                for term in CE_TERMS + ["LRT"]:
                    if term == "LRT":
                        a = v1l[(v1l["sample"] == name) & (v1l["measure"] == m) & (v1l["model"] == model)]
                        b = lrt[(lrt["sample"] == name) & (lrt["measure"] == m) & (lrt["model"] == model)]
                        r1 = r2 = np.nan
                    else:
                        a = v1c[(v1c["sample"] == name) & (v1c["measure"] == m) & (v1c["model"] == model) & (v1c["term"] == term)]
                        b = coefs[(coefs["sample"] == name) & (coefs["measure"] == m) & (coefs["model"] == model) & (coefs["term"] == term)]
                        r1, r2 = a["ratio"].iloc[0], b["ratio"].iloc[0]
                    p1, p2 = a["p_holm"].iloc[0], b["p_holm"].iloc[0]
                    s1, s2 = p1 < 0.05, p2 < 0.05
                    change = []
                    if term != "LRT" and np.sign(np.log(r1)) != np.sign(np.log(r2)):
                        change.append("direction reversed")
                    if s1 != s2:
                        change.append("sig -> ns" if s1 else "ns -> sig")
                    rows.append({"sample": name, "measure": m, "model": model, "term": term, f"ratio_{old}": r1,
                                 f"p_holm_{old}": p1, f"ratio_{tag}": r2, f"p_holm_{tag}": p2,
                                 "change": "; ".join(change) or "same direction and significance"})
    cmp = pd.DataFrame(rows)
    cmp.to_csv(OUT / f"spread_{tag}_vs_{old}.csv", index=False)
    prev_desc = ("spread.py (uncleaned cross-entropy, non-truncated nbinom2 for Model B)" if args.compare_prefix == "spread"
                 else f"out/{args.compare_prefix}_*.csv (same models, previous sample/cross-entropy)")
    emit(f"### {old} vs {tag} (Holm-family tests)\n")
    emit(f"{old} = {prev_desc}; {tag} = this section. Ratios are per 1 SD of cross-entropy; significance at Holm "
         "p < 0.05.\n")
    emit(S.md(cmp, ".4g") + "\n")
    (OUT / f"spread_{tag}_summary.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    S.write_results_section(section, summary)


if __name__ == "__main__":
    main()
