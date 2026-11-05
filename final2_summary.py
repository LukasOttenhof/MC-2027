"""final2 Part 6: headline summary table. One row per headline test (RQ1 near_spread and exact_spread, Models A/B,
body and description CE, all canonical, Part 4; RQ2 edits Models A/B, body and description CE, Part 3 main) with
estimate, 95% CI and Holm p, plus one column per Part 5 robustness check: "yes"/"no" = same sign and same
p < 0.05 status (refit value and unadjusted p in brackets); n/a where the check was not run for that row.

Usage (WSL env): python final2_summary.py
Outputs (out/): summary_final2.csv, summary_final2.md; section "## Final2 Part 6: summary table" in results.md.
"""
import pandas as pd

import final2_lib as L

OUT = L.OUT
SECTION = "## Final2 Part 6: summary table"
TERM = {"z_body_ce": "body CE", "z_desc_ce": "desc CE"}


def main():
    t1 = pd.read_csv(OUT / "final2_rq1_tests.csv")
    t1 = t1[t1["sample"] == "all_canonical"]
    t2 = pd.read_csv(OUT / "final2_rq2_tests.csv")
    t2 = t2[t2["run"] == "main"]
    rob = pd.read_csv(OUT / "final2_robust.csv")
    checks = list(dict.fromkeys(rob["check"]))
    rows = []
    heads = [("RQ1 near_spread", t1[t1["measure"] == "near_spread"]), ("RQ1 exact_spread", t1[t1["measure"] == "exact_spread"]),
             ("RQ2 edits", t2)]
    for rq, t in heads:
        for m in ["A", "B"]:
            for term in L.CE_TERMS:
                r = t[t["test"] == f"{m} {term}"].iloc[0]
                row = {"test": f"{rq} {m} {TERM[term]}", "estimate": r["ratio"], "ci_low": r["ci_low"],
                       "ci_high": r["ci_high"], "p_holm": r["p_holm"]}
                for c in checks:
                    x = rob[(rob["rq"] == rq) & (rob["check"] == c) & (rob["model"] == m) & (rob["term"] == term)]
                    row[c] = f"{x['holds'].iloc[0]} ({x['ratio'].iloc[0]:.3g}, p {x['p'].iloc[0]:.2g})" if len(x) else "n/a"
                rows.append(row)
    s = pd.DataFrame(rows)
    s.to_csv(OUT / "summary_final2.csv", index=False)
    lines = [SECTION, "",
             "Main estimates: RQ1 = Part 4 (v3 sample, all canonical, repo controls; OR for A, RR for zero-truncated NB "
             "B, per 1 SD of CE); RQ2 = Part 3 main (first-version CE, repo controls). Holm p from those families. "
             "Robustness columns from Part 5 (no Holm): yes/no = same sign and same p < 0.05 status (refit ratio and "
             "unadjusted p in brackets); n/a = check not run for that row (exact_spread rows; threshold check is RQ1 only).",
             "", L.md(s), ""]
    (OUT / "summary_final2.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    L.write_section(SECTION, lines)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
