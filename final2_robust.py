"""final2 Part 5: robustness refits (no Holm) for the headline CE terms of RQ1 near_spread A/B and RQ2 edits A/B,
side by side with the final2 main models (Parts 3 and 4).

  a. template exclusion (out/final2_templates.parquet; rules in final2_prep.py)
  b. trim the predictable tail: drop the bottom 5% of the body prose CE used in each model
  c. family-level leakage: CE from fold groups at Jaccard >= 0.5 (or 0.6 if a group exceeds 25% of skills)
  d. threshold sensitivity (RQ1 only): fold groups AND near_spread at Jaccard 0.6, 0.7, 0.9
  e. n-gram order 4 and 5 (v3 folds)
  f. overlap: Spearman(near_spread, commit_count) at age >= 60; RQ2 + c_log1p_near_spread; RQ1 + edited (0/1)
  g. edit type (descriptive): last_commit_message fix|bug|typo|correct|patch vs other, by quartile of
     first-version body CE (edited skills with a usable first version)
"holds" = same sign and same p < 0.05 status as the main result (main: Holm p; refit: unadjusted p).

Usage (WSL env): python final2_robust.py
Outputs (out/): final2_robust.csv, final2_edit_type.csv, final2_part5_summary.md; section
"## Final2 Part 5: robustness" in results.md.
"""
import re

import numpy as np
import pandas as pd

import final2_lib as L
import final2_models as M

OUT = L.OUT
SECTION = "## Final2 Part 5: robustness"
FIX_RE = re.compile(r"fix|bug|typo|correct|patch", re.IGNORECASE)
HEAD = [(m, t) for m in ["A", "B"] for t in L.CE_TERMS]


def main_results():
    t1 = pd.read_csv(OUT / "final2_rq1_tests.csv")
    t1 = t1[(t1["sample"] == "all_canonical") & (t1["measure"] == "near_spread")]
    t2 = pd.read_csv(OUT / "final2_rq2_tests.csv")
    t2 = t2[t2["run"] == "main"]
    rows = []
    for rq, t in [("RQ1 near_spread", t1), ("RQ2 edits", t2)]:
        for m, term in HEAD:
            r = t[t["test"] == f"{m} {term}"].iloc[0]
            rows.append({"rq": rq, "model": m, "term": term, "ratio": r["ratio"], "ci_low": r["ci_low"],
                         "ci_high": r["ci_high"], "p": r["p_holm"]})
    return pd.DataFrame(rows)


def extract(coefs, rq, check):
    rows = []
    for m, term in HEAD:
        r = coefs[(coefs["model"] == m) & (coefs["term"] == term)].iloc[0]
        rows.append({"rq": rq, "check": check, "model": m, "term": term, "ratio": r["ratio"], "ci_low": r["ci_low"],
                     "ci_high": r["ci_high"], "p": r["p"], "n": r["n"], "converged": r["converged"]})
    return rows


def main():
    d = M.load()
    d = d.merge(pd.read_parquet(OUT / "final2_templates.parquet"), on=["repo_full_name", "path"], validate="one_to_one")
    d = d.merge(pd.read_parquet(OUT / "final2_near_spread_t.parquet"), on=["repo_full_name", "path"], validate="one_to_one")
    info = pd.read_csv(OUT / "final2_fold_info.csv")
    fam = info.loc[info["family_variant_used"], "threshold"].iloc[0]
    rows, notes = [], []

    def run(rq, check, v, extra=()):
        print(f"{rq} / {check}: {len(v):,} rows", flush=True)
        stem = f"final2_rob_{rq.split()[0]}_{re.sub(r'[^A-Za-z0-9]+', '_', check)}"
        fit = M.fit_rq1 if rq.startswith("RQ1") else M.fit_rq2
        coefs, _ = fit(v, stem, extra=extra, lrt=False)
        rows.extend(extract(coefs, rq, check))

    rq1 = lambda **kw: M.rq1_frame(d, **kw)
    rq2 = lambda cols=M.MAIN: M.rq2_frame(d, cols=cols)

    # a. templates
    run("RQ1 near_spread", "a. template exclusion", rq1()[lambda x: x["template"] == 0])
    run("RQ2 edits", "a. template exclusion", rq2()[lambda x: x["template"] == 0])
    # b. trim bottom 5% of the body CE used in each model
    for rq, v in [("RQ1 near_spread", rq1()), ("RQ2 edits", rq2())]:
        run(rq, "b. trim bottom 5% body CE", v[v["body_ce"] > v["body_ce"].quantile(0.05)])
    # c. family-level leakage
    fv = f"t{fam:.1f}"
    run("RQ1 near_spread", f"c. family folds (Jaccard {fam})", rq1(body=f"ce_{fv}_prose_o3", desc=f"ce_{fv}_desc_o3"))
    run("RQ2 edits", f"c. family folds (Jaccard {fam})", rq2({"body_cur": f"ce_{fv}_prose_o3", "desc_cur": f"ce_{fv}_desc_o3",
                                                              "body_fv": f"fv_ce_{fv}_prose_o3", "desc_fv": f"fv_ce_{fv}_desc_o3"}))
    sp = {f: d[f"ce_{fv}_{f}_o3"].corr(d[f"ce_{f}_n3"], method="spearman") for f in ["prose", "desc"]}
    okfv = d["fv_status"] == "ok"
    sp_fv = {f: d.loc[okfv, f"fv_ce_{fv}_{f}_o3"].corr(d.loc[okfv, f"fv_ce_j08_{f}_o3"], method="spearman")
             for f in ["prose", "desc"]}
    notes.append(f"c. Fold groups at Jaccard {fam}: largest group {info.loc[info['threshold'] == fam, 'largest_group_pct'].iloc[0]:.1f}% "
                 f"of skills (cap 25%). Spearman with the 0.8-fold CE: current body {sp['prose']:.4f}, description "
                 f"{sp['desc']:.4f}; first versions body {sp_fv['prose']:.4f}, description {sp_fv['desc']:.4f}.")
    # d. thresholds (RQ1)
    for t in [0.6, 0.7, 0.9]:
        v = M.rq1_frame(d, measure=f"near_spread_t{t:.1f}", body=f"ce_t{t:.1f}_prose_o3", desc=f"ce_t{t:.1f}_desc_o3")
        run("RQ1 near_spread", f"d. threshold {t}", v)
    zero = {t: 100 * (d[f"near_spread_t{t:.1f}"] == 0).mean() for t in [0.6, 0.7, 0.8, 0.9]}
    notes.append("d. near_spread % zero by threshold: " + ", ".join(f"{t}: {z:.1f}%" for t, z in zero.items()) +
                 f"; t0.8 equals the stored near_spread for {int((d['near_spread_t0.8'] == d['near_spread']).sum()):,} "
                 f"of {len(d):,} skills.")
    # e. n-gram orders
    for o in [4, 5]:
        run("RQ1 near_spread", f"e. order {o}", rq1(body=f"ce_j08_prose_o{o}", desc=f"ce_j08_desc_o{o}"))
        run("RQ2 edits", f"e. order {o}", rq2({"body_cur": f"ce_j08_prose_o{o}", "desc_cur": f"ce_j08_desc_o{o}",
                                                "body_fv": f"fv_ce_j08_prose_o{o}", "desc_fv": f"fv_ce_j08_desc_o{o}"}))
    # f. overlap
    a60 = d[d["age_days"] >= 60]
    rho = a60["near_spread"].corr(a60["commit_count"], method="spearman")
    notes.append(f"f. Spearman(near_spread, commit_count), age_days >= 60: {rho:.3f} (n = {len(a60):,}).")
    v = rq2()
    v["log1p_near_spread"] = np.log1p(v["near_spread"])
    run("RQ2 edits", "f. + c_log1p_near_spread", v, extra=("log1p_near_spread",))
    run("RQ1 near_spread", "f. + edited", rq1(), extra=("edited",))

    rob = pd.DataFrame(rows)
    main = main_results()
    rob = rob.merge(main.rename(columns={"ratio": "main_ratio", "ci_low": "main_ci_low", "ci_high": "main_ci_high",
                                         "p": "main_p_holm"}), on=["rq", "model", "term"])
    rob["holds"] = np.where((np.sign(np.log(rob["ratio"])) == np.sign(np.log(rob["main_ratio"])))
                            & ((rob["p"] < 0.05) == (rob["main_p_holm"] < 0.05)), "yes", "no")
    rob.to_csv(OUT / "final2_robust.csv", index=False)

    # g. edit type
    e = d[(d["age_days"] >= 60) & (d["edited"] == 1) & okfv].copy()
    e["fix"] = e["last_commit_message"].fillna("").map(lambda m: bool(FIX_RE.search(m)))
    e["quartile"] = pd.qcut(e["fv_ce_j08_prose_o3"], 4, labels=["Q1 (lowest CE)", "Q2", "Q3", "Q4 (highest CE)"])
    g = e.groupby("quartile", observed=True).agg(n=("fix", "size"), fix_share=("fix", "mean"),
                                                 ce_min=("fv_ce_j08_prose_o3", "min"),
                                                 ce_max=("fv_ce_j08_prose_o3", "max")).reset_index()
    g.to_csv(OUT / "final2_edit_type.csv", index=False)

    lines = [SECTION, "",
             "Refits of the final2 main models (repo controls included) for the headline CE terms; no Holm correction. "
             "main = Part 4 (RQ1 near_spread, all canonical) or Part 3 (RQ2 edits, first-version CE), Holm p. Refit p is "
             "unadjusted. holds = same sign and same p < 0.05 status. Ratios are OR (A) or RR (B) per 1 SD of CE.", ""]
    show = rob[["rq", "check", "model", "term", "ratio", "ci_low", "ci_high", "p", "n", "converged", "main_ratio",
                "main_p_holm", "holds"]]
    lines += [L.md(show), ""]
    tmpl = d["template"] == 1
    lines += [f"a. Template rules (v3 sample, {len(d):,} skills): (i) near-duplicate (Jaccard >= 0.8) of a SKILL.md in an "
              f"anthropics/* repo or one of the 10 repos with the most SKILL.md rows in the DB (out/final2_template_ref_repos.csv): "
              f"{int(d['t_ref_neardup'].sum()):,}; (ii) first commit adds >= 50 skills (batch_size >= 50): "
              f"{int(d['t_batch50'].sum()):,}; (iii) skill-creator scaffold placeholder \"[TODO\" in the body: "
              f"{int(d['t_scaffold'].sum()):,}; any rule: {int(tmpl.sum()):,}.", ""]
    lines += [n + "\n" for n in notes]
    lines += ["g. Edit type (descriptive). Edited skills (age_days >= 60) with a usable first version; fix = last commit "
              "message matches fix|bug|typo|correct|patch (case-insensitive). Quartiles of first-version body prose CE.", "",
              L.md(g, ".3f"), "",
              f"Overall fix share: {e['fix'].mean():.3f} (n = {len(e):,}).", ""]
    (OUT / "final2_part5_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    L.write_section(SECTION, lines)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
