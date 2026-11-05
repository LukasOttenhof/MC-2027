"""final2 Parts 3 and 4 (main models with repo controls: c_log_repo_age_days, c_log_days_since_push).

Part 3, RQ2 edits (v3 sample, age_days >= 60): Model A glmer binomial edited ~ z_body_ce + z_desc_ce + agent +
c_log_tokens + c_log_stars + has_scripts + c_log_age + controls + (1 | repo); Model B among edited, glmmTMB
truncated_nbinom2 on commit_count - 1 with offset(log_age); glm.nb check (repo-clustered SEs); LRTs for the
two CE terms. CE and tokens = first version (final2_part1.py) for edited skills, current v3 text for unedited
skills; edited skills without a usable first version are excluded. Holm over the 4 CE Wald tests + 2 LRTs.
Also reported, each with its own Holm family: current-text CE on the same rows; first-version CE excluding
rename_mismatch skills.
Part 4, RQ1 spread: the v3 near_spread (primary) and exact_spread hurdle models with the repo controls added;
samples all canonical and batch_size < 10; Holm within each sample over 8 CE Wald tests + 4 LRTs.

Usage (WSL env): python final2_models.py --part 3|4
Outputs (out/): final2_rq2_*.csv, final2_rq1_*.csv, summaries; sections "## Final2 Part 3: RQ2 edits" and
"## Final2 Part 4: RQ1 spread with repo controls" in results.md.
"""
import argparse

import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests

import final2_lib as L

OUT = L.OUT
MAIN = {"body_cur": "ce_prose_n3", "desc_cur": "ce_desc_n3",
        "body_fv": "fv_ce_j08_prose_o3", "desc_fv": "fv_ce_j08_desc_o3"}


def load():
    base = pd.read_parquet(OUT / "final2_base.parquet")
    cur = pd.read_parquet(OUT / "final2_ce_current.parquet")
    base = base.merge(cur, on=["repo_full_name", "path"], validate="one_to_one")
    if not (OUT / "final2_ce_first.parquet").exists():  # Part 4 does not need first versions
        return base
    cef = pd.read_parquet(OUT / "final2_ce_first.parquet").drop(columns=["idx"])
    return base.merge(cef, on=["repo_full_name", "path"], how="left", validate="one_to_one")


def rq2_frame(d, cols=MAIN, first=True, drop_mismatch=False):
    v = d[d["age_days"] >= 60].copy()
    ed = v["edited"] == 1
    v = v[~ed | (v["fv_status"] == "ok")].copy()
    ed = v["edited"] == 1
    if drop_mismatch:
        v = v[~(ed & v["rename_mismatch"].fillna(False).astype(bool))].copy()
        ed = v["edited"] == 1
    if first:
        v["body_ce"] = np.where(ed, v[cols["body_fv"]], v[cols["body_cur"]])
        v["desc_ce"] = np.where(ed, v[cols["desc_fv"]], v[cols["desc_cur"]])
        v["tok"] = np.where(ed, v["fv_prose_tokens"], v["prose_tokens"])
    else:
        v["body_ce"], v["desc_ce"], v["tok"] = v[cols["body_cur"]], v[cols["desc_cur"]], v["prose_tokens"]
    v["log_age"] = np.log(v["age_days"])
    v["count"] = v["commit_count"] - 1
    return v.dropna(subset=["body_ce", "desc_ce"])


def rq1_frame(d, measure="near_spread", body="ce_prose_n3", desc="ce_desc_n3"):
    v = d[(d["age_days"] >= 0) & (d["prose_tokens"] > 0)].copy()
    v["body_ce"], v["desc_ce"], v["tok"] = v[body], v[desc], v["prose_tokens"]
    v["log_age"] = np.log(v["age_days"] + 1)
    v["any_spread"] = (v[measure] > 0).astype(int)
    v["count"] = v[measure]
    return v.dropna(subset=["body_ce", "desc_ce"])


def fit_rq2(v, stem, extra=(), lrt=True):
    return L.hurdle(v, OUT / stem, "edited", "count", "log_age", tok_col="tok", extra=extra, lrt=lrt)


def fit_rq1(v, stem, extra=(), lrt=True):
    return L.hurdle(v, OUT / stem, "any_spread", "count", "log_age", tok_col="tok", extra=extra, lrt=lrt)


def holm_table(coefs, lrt, label):
    t = pd.concat([
        coefs[coefs["term"].isin(L.CE_TERMS) & coefs["model"].isin(["A", "B"])]
        .assign(test=lambda x: x["model"] + " " + x["term"])[["test", "ratio", "ci_low", "ci_high", "p"]],
        lrt.assign(test=lambda x: x["model"] + " LRT (both CE terms)", ratio=np.nan, ci_low=np.nan,
                   ci_high=np.nan)[["test", "ratio", "ci_low", "ci_high", "p"]]], ignore_index=True)
    t["p_holm"] = multipletests(t["p"], method="holm")[1]
    return t.assign(run=label)


def coef_block(coefs, lrt, title):
    out = [f"#### {title}", ""]
    for model, label in [("A", "Model A, odds ratios"), ("B", "Model B (zero-truncated NB), rate ratios"),
                         ("B_check", "Population-average check (glm.nb, clustered SE), rate ratios")]:
        x = coefs[coefs["model"] == model]
        note = x["note"].iloc[0] if len(x) else ""
        out += [f"{label}; n = {int(x['n'].iloc[0]):,} skills, {int(x['n_repos'].iloc[0]):,} repos; converged = "
                f"{bool(x['converged'].iloc[0])}" + (f"; singular = {bool(x['singular'].iloc[0])}" if model == "A" else "")
                + (f"; notes: {note}" if isinstance(note, str) and note else ""), "",
                L.md(x[["term", "ratio", "ci_low", "ci_high", "p"]]), ""]
    out += ["LRT, with vs without z_body_ce + z_desc_ce:", "", L.md(lrt), ""]
    return out


def part3():
    section = "## Final2 Part 3: RQ2 edits"
    d = load()
    runs = [("main", "first-version CE (main)", dict(first=True)),
            ("current", "current-text CE, same rows", dict(first=False)),
            ("no_mismatch", "first-version CE, excluding rename_mismatch", dict(first=True, drop_mismatch=True))]
    lines = [section, "",
             "v3 sample, age_days >= 60. Edited = commit_count > 1. CE (body prose, description) and log_tokens use the "
             "first version for edited skills (final2_part1.py) and the current v3 text for unedited skills; edited "
             "skills without a usable first version are excluded. Model A: glmer binomial edited ~ z_body_ce + "
             "z_desc_ce + agent + c_log_tokens + c_log_stars + has_scripts + c_log_age + c_log_repo_age_days + "
             "c_log_days_since_push + (1 | repo). Model B: edited only, glmmTMB truncated_nbinom2 on commit_count - 1, "
             "same predictors with offset(log_age) instead of c_log_age. Check: glm.nb of Model B without the random "
             "intercept, repo-clustered SEs. LRT: A and B with vs without both CE terms (ML). Continuous predictors "
             "centred per model; z = CE / SD on the Model A rows; log_age = log(age_days). Holm within each run over "
             "the 4 CE Wald tests + 2 LRTs.", ""]
    tables = []
    for key, label, kw in runs:
        v = rq2_frame(d, **kw)
        n_ed = int(v["edited"].sum())
        print(f"RQ2 {key}: {len(v):,} rows, {n_ed:,} edited", flush=True)
        coefs, lrt = fit_rq2(v, f"final2_rq2_{key}")
        coefs.to_csv(OUT / f"final2_rq2_{key}_coefs_all.csv", index=False)
        t = holm_table(coefs, lrt, key)
        tables.append(t)
        lines += coef_block(coefs, lrt, f"{label} (n = {len(v):,}; edited {n_ed:,})")
    t = pd.concat(tables, ignore_index=True)
    t.to_csv(OUT / "final2_rq2_tests.csv", index=False)
    wide = t.pivot(index="test", columns="run", values=["ratio", "p_holm"])
    wide.columns = [f"{a}_{b}" for a, b in wide.columns]
    wide = wide.reset_index()[["test"] + [f"{a}_{r}" for r in ["main", "current", "no_mismatch"] for a in ["ratio", "p_holm"]]]
    lines += ["### Holm-adjusted tests, side by side", "",
              "ratio = OR (A) or RR (B) per 1 SD of CE; LRT rows have no ratio.", "", L.md(wide), ""]
    d0 = d[d["age_days"] >= 60]
    excl = int(((d0["edited"] == 1) & (d0["fv_status"] != "ok")).sum())
    lines += [f"Edited skills excluded for lack of a usable first version: {excl:,} of {int(d0['edited'].sum()):,}.", ""]
    (OUT / "final2_part3_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    L.write_section(section, lines)
    print("\n".join(lines))


def part4():
    section = "## Final2 Part 4: RQ1 spread with repo controls"
    d = load()
    lines = [section, "",
             "As \"RQ1 v3\" (v3 sample, v3 CE, zero-truncated NB for Model B, glm.nb check, LRTs) with "
             "c_log_repo_age_days and c_log_days_since_push added to every model. log_age = log(age_days + 1); 1 skill "
             "with negative age excluded. Holm within each sample over the 8 CE Wald tests + 4 LRTs. near_spread primary.", ""]
    tests, allc = [], []
    for sample, sub in [("all_canonical", d), ("canonical_batch_lt10", d[d["batch_size"] < 10])]:
        st = []
        for measure in ["near_spread", "exact_spread"]:
            v = rq1_frame(sub, measure)
            coefs, lrt = fit_rq1(v, f"final2_rq1_{measure}_{sample}")
            allc.append(coefs.assign(sample=sample, measure=measure))
            st.append(holm_table(coefs, lrt, f"{sample}|{measure}").assign(sample=sample, measure=measure))
            lines += coef_block(coefs, lrt, f"{measure}, {sample}")
        st = pd.concat(st, ignore_index=True)
        st["p_holm"] = multipletests(st["p"], method="holm")[1]  # family = both measures in this sample
        tests.append(st)
    t = pd.concat(tests, ignore_index=True)
    t.to_csv(OUT / "final2_rq1_tests.csv", index=False)
    pd.concat(allc).to_csv(OUT / "final2_rq1_coefs_all.csv", index=False)
    v3 = pd.read_csv(OUT / "spread_v3_coefs.csv")
    v3l = pd.read_csv(OUT / "spread_v3_lrt.csv")
    rows = []
    for r in t.itertuples(index=False):
        model, term = r.test.split(" ")[0], r.test.split(" ")[1]
        m3 = {"A": "A_any_spread", "B": "B_spread_count"}[model]
        if term == "LRT":
            o = v3l[(v3l["sample"] == r.sample) & (v3l["measure"] == r.measure) & (v3l["model"] == m3)].iloc[0]
            ratio_v3 = np.nan
        else:
            o = v3[(v3["sample"] == r.sample) & (v3["measure"] == r.measure) & (v3["model"] == m3) & (v3["term"] == term)].iloc[0]
            ratio_v3 = o["ratio"]
        change = []
        if term != "LRT" and np.sign(np.log(ratio_v3)) != np.sign(np.log(r.ratio)):
            change.append("direction reversed")
        if (o["p_holm"] < 0.05) != (r.p_holm < 0.05):
            change.append("sig -> ns" if o["p_holm"] < 0.05 else "ns -> sig")
        rows.append({"sample": r.sample, "measure": r.measure, "test": r.test, "ratio_v3": ratio_v3,
                     "p_holm_v3": o["p_holm"], "ratio_final2": r.ratio, "ci_low": r.ci_low, "ci_high": r.ci_high,
                     "p_holm_final2": r.p_holm, "change": "; ".join(change) or "same"})
    cmp = pd.DataFrame(rows)
    cmp.to_csv(OUT / "final2_rq1_vs_v3.csv", index=False)
    lines += ["### Holm-adjusted tests: v3 (no repo controls) vs final2 (with repo controls)", "", L.md(cmp), ""]
    (OUT / "final2_part4_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    L.write_section(section, lines)
    print("\n".join(lines))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", type=int, choices=[3, 4], required=True)
    {3: part3, 4: part4}[ap.parse_args().part]()
