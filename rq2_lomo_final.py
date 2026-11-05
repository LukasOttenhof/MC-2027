"""RQ2 leave-one-month-out (robustness): refit the three temporal v3 trend models (lexical_gap, cloning,
semantic = mean cosine) dropping each evaluation month in turn, from out/temporal_v3_skill_values.parquet.
Same models as temporal_v2.py (lmer / glmer with bobyqa refit if needed). No Holm correction.
A refit is flagged when its slope has the opposite sign to the full v3 slope, or when p < 0.05 differs
from the full v3 fit (unadjusted p in both).

Usage (WSL env): python rq2_lomo_final.py
Outputs (out/): rq2_lomo_final.csv, temporal_final_trend_*_lomo_*.csv; adds/replaces the section
"## RQ2 final: leave-one-month-out" in results.md.
"""
import pandas as pd

import temporal_v2 as TV
from spread import write_results_section

OUT = TV.OUT
SECTION = "## RQ2 final: leave-one-month-out"


def main():
    ps = pd.read_parquet(OUT / "temporal_v3_skill_values.parquet")
    full = pd.read_csv(OUT / "temporal_v3_trends.csv").set_index("series")
    rows = []
    for m in TV.EVAL_MONTHS:
        months = [x for x in TV.EVAL_MONTHS if x != m]
        print(f"dropping {m}", flush=True)
        _, tr = TV.fit_trends(ps, months, "final", f"_lomo_{m}")
        for r in tr.itertuples(index=False):
            f = full.loc[r.series]
            flags = []
            if (r.estimate > 0) != (f["estimate"] > 0):
                flags.append("sign flip")
            if (r.p < 0.05) != (f["p"] < 0.05):
                flags.append("significance change")
            rows.append({"series": r.series, "dropped_month": m, "estimate": r.estimate, "ci_low": r.ci_low,
                         "ci_high": r.ci_high, "p": r.p, "n": r.n, "attempt": r.attempt, "converged": r.converged,
                         "singular": r.singular, "full_estimate": f["estimate"], "full_p": f["p"],
                         "flag": "; ".join(flags)})
    out = pd.DataFrame(rows)
    out = out.assign(order=out["series"].map(TV.SERIES.index)).sort_values(["order", "dropped_month"]).drop(columns="order")
    out.to_csv(OUT / "rq2_lomo_final.csv", index=False)
    full_p = ", ".join(f"{s} {full.loc[s, 'p']:.2g}" for s in TV.SERIES)
    lines = [SECTION, "",
             "Robustness only (no Holm correction). Each temporal v3 trend model refitted with one evaluation month "
             "dropped; per-skill values from out/temporal_v3_skill_values.parquet (pools unchanged). Slope per month, "
             "Wald 95% CI, unadjusted p. Flag = sign differs from the full v3 slope, or p < 0.05 differs from the "
             f"full v3 fit (unadjusted p: {full_p}).", "",
             out.drop(columns=["full_estimate", "full_p"]).to_markdown(index=False, floatfmt=".4g"), ""]
    n_flag = int((out["flag"] != "").sum())
    lines += [f"Flagged refits: {n_flag} of {len(out)}." + (
        " " + "; ".join(f"{r.series} without {r.dropped_month}: {r.flag}" for r in out[out["flag"] != ""].itertuples())
        if n_flag else ""), ""]
    write_results_section(SECTION, lines)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
