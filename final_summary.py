"""Headline-results table for the paper, from the final v3 runs.

Rows: RQ1 (spread_v3, all canonical): near_spread and exact_spread x Model A / Model B x body / description
cross-entropy (ratio per 1 SD, Wald 95% CI, Holm p); RQ2 (temporal_v3): lexical_gap, cloning, semantic
slopes per month (95% CI, Holm p).
Robustness columns ("yes" = same direction and same significance at 0.05 as the main result):
  batch < 10          spread_v3, canonical batch_size < 10 sample (Holm p)                  [RQ1]
  population-average  glm.nb with repo-clustered SEs, unadjusted p (Model B rows only)       [RQ1]
  without July        temporal_v3 refit without 2026-07 (Holm p over its 3 slopes)          [RQ2]
  leave-one-month-out rq2_lomo_final.py: all 7 refits keep the sign and p < 0.05 status      [RQ2]
"n/a" = check does not apply to that row.

Usage (WSL env): python final_summary.py
Outputs (out/): summary_final.csv, summary_final.md; adds/replaces the section "## Final summary table"
in results.md.
"""
import numpy as np
import pandas as pd

from spread import OUT, write_results_section

SECTION = "## Final summary table"
TERM_LABEL = {"z_body_ce": "body CE", "z_desc_ce": "description CE"}
MODEL_LABEL = {"A_any_spread": "A (any spread, OR)", "B_spread_count": "B (count | spread > 0, RR)"}


def same(est_main, sig_main, est_other, sig_other, log=True):
    s1 = np.sign(np.log(est_main)) if log else np.sign(est_main)
    s2 = np.sign(np.log(est_other)) if log else np.sign(est_other)
    return "yes" if (s1 == s2 and sig_main == sig_other) else "no"


def fmt_p(p):
    return f"{p:.2g}"


def main():
    c = pd.read_csv(OUT / "spread_v3_coefs.csv")
    tr = pd.read_csv(OUT / "temporal_v3_trends.csv").set_index("series")
    rob = pd.read_csv(OUT / "temporal_v3_robustness.csv").set_index("series")
    lomo = pd.read_csv(OUT / "rq2_lomo_final.csv")
    rows = []
    for measure in ["near_spread", "exact_spread"]:
        for model in ["A_any_spread", "B_spread_count"]:
            for term in ["z_body_ce", "z_desc_ce"]:
                pick = lambda s, mdl: c[(c["sample"] == s) & (c["measure"] == measure) & (c["model"] == mdl)
                                        & (c["term"] == term)].iloc[0]
                m, b = pick("all_canonical", model), pick("canonical_batch_lt10", model)
                sig = m["p_holm"] < 0.05
                row = {"RQ": "RQ1", "test": f"{measure} {MODEL_LABEL[model]} {TERM_LABEL[term]}",
                       "estimate": m["ratio"], "ci_low": m["ratio_ci_low"], "ci_high": m["ratio_ci_high"],
                       "p_holm": m["p_holm"],
                       "batch_lt10": f"{same(m['ratio'], sig, b['ratio'], b['p_holm'] < 0.05)} "
                                     f"({b['ratio']:.3g}, p_holm {fmt_p(b['p_holm'])})"}
                if model == "B_spread_count":
                    k = pick("all_canonical", "B_check_glmnb")
                    row["population_average"] = (f"{same(m['ratio'], sig, k['ratio'], k['p'] < 0.05)} "
                                                 f"({k['ratio']:.3g}, p {fmt_p(k['p'])})")
                else:
                    row["population_average"] = "n/a"
                row["without_july"] = row["leave_one_month_out"] = "n/a"
                rows.append(row)
    for series, label in [("lexical_gap", "lexical novelty gap (bits/token per month)"),
                          ("cloning", "cloning (log-odds per month)"),
                          ("semantic", "semantic mean cosine (per month)")]:
        m, r = tr.loc[series], rob.loc[series]
        sig = m["p_holm"] < 0.05
        lo = lomo[lomo["series"] == series]
        n_flag = int(lo["flag"].fillna("").ne("").sum())
        rows.append({"RQ": "RQ2", "test": label, "estimate": m["estimate"], "ci_low": m["ci_low"],
                     "ci_high": m["ci_high"], "p_holm": m["p_holm"], "batch_lt10": "n/a", "population_average": "n/a",
                     "without_july": f"{same(m['estimate'], sig, r['estimate_robust'], r['p_holm_robust'] < 0.05, log=False)} "
                                     f"({r['estimate_robust']:.3g}, p_holm {fmt_p(r['p_holm_robust'])})",
                     "leave_one_month_out": f"{'yes' if n_flag == 0 else 'no'} ({len(lo) - n_flag}/{len(lo)} refits unflagged; "
                                            f"slopes {lo['estimate'].min():.3g} to {lo['estimate'].max():.3g})"})
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "summary_final.csv", index=False)
    lines = [SECTION, "",
             "Headline tests from the final runs (v3 sample: out/sample_canonical_v3.parquet; RQ1 = \"RQ1 v3\", all "
             "canonical; RQ2 = \"RQ2 v3\"). RQ1 estimates are odds ratios (Model A) or rate ratios (Model B, zero-"
             "truncated NB) per 1 SD of cross-entropy; RQ2 estimates are slopes per month. 95% Wald CIs; Holm p from "
             "the families defined in those sections. Robustness: \"yes\" = same direction and same significance at "
             "0.05 as the main result (value and p in brackets). batch_lt10 = canonical batch_size < 10 (Holm p); "
             "population_average = glm.nb with repo-clustered SEs (unadjusted p, Model B rows only); without_july = "
             "refit without 2026-07 (Holm p over 3 slopes); leave_one_month_out = all 7 single-month-dropped refits "
             "keep the sign and the p < 0.05 status (unadjusted). n/a = check not applicable.", "",
             t.to_markdown(index=False, floatfmt=".4g"), ""]
    (OUT / "summary_final.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_results_section(SECTION, lines)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
