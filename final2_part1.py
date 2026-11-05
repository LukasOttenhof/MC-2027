"""final2 Part 1 (scoring): first versions of edited skills, cleaned/filtered/tokenized as v3 and scored with
the fold model that held out their skill (no leakage). Needs out/first_versions_final2.parquet
(mine_first_versions.py) and the fold models from final2_prep.py.

Scored with: j08 (v3 folds) orders 3 (main), 4, 5 (Part 5e); the family-leakage fold variant (Part 5c).
Usage (WSL env): python final2_part1.py
Outputs (out/): final2_ce_first.parquet, final2_part1_summary.md; section "## Final2 Part 1: first versions".
"""
import numpy as np
import pandas as pd

import final2_lib as L
import naturalness as N

OUT = L.OUT
SECTION = "## Final2 Part 1: first versions"


def main():
    base = L.load_base()
    folds = pd.read_parquet(OUT / "final2_folds.parquet")
    info = pd.read_csv(OUT / "final2_fold_info.csv")
    fam = info.loc[info["family_variant_used"], "threshold"].iloc[0]
    fv = L.prepare_first_versions(base, N.english_mask)
    ok = fv["fv_status"] == "ok"
    n = len(base)
    docs = {f: [[] for _ in range(n)] for f in ["prose", "desc"]}
    for r in fv[ok].itertuples(index=False):
        docs["prose"][r.idx], docs["desc"][r.idx] = r.prose_lines, r.desc_lines
    mask = np.zeros(n, dtype=bool)
    mask[fv.loc[ok, "idx"].to_numpy()] = True
    out = fv[["idx", "repo_full_name", "path", "status", "reason", "fv_status", "rename_mismatch", "oldest_sha",
              "oldest_date", "api_commits", "fv_nonlatin_share", "prose_tokens", "desc_tokens"]].rename(
        columns={"prose_tokens": "fv_prose_tokens", "desc_tokens": "fv_desc_tokens"})
    for variant, order in [("j08", 3), ("j08", 4), ("j08", 5), (f"t{fam:.1f}", 3)]:
        fcol = folds["fold_j08" if variant == "j08" else f"fold_{variant}"].to_numpy()
        for field in ["prose", "desc"]:
            res = L.score_with_folds(f"{variant}_{field}", fcol, order, {"fv": (docs[field], mask)})
            out[f"fv_ce_{variant}_{field}_o{order}"] = res["fv"][out["idx"].to_numpy()]
            print(f"scored first versions with {variant}_{field} o{order}", flush=True)
    out.to_parquet(OUT / "final2_ce_first.parquet", index=False)

    mining = (OUT / "first_versions_final2_mining.md").read_text(encoding="utf-8").strip()
    status = out["fv_status"].value_counts().rename_axis("first-version status").reset_index(name="skills")
    e = out[out["fv_status"] == "ok"].merge(base[["repo_full_name", "path", "ce_prose_n3", "ce_desc_n3", "prose_tokens"]],
                                            on=["repo_full_name", "path"])
    desc = pd.DataFrame([
        {"text": "first version", "n": len(e), "median_body_ce": e["fv_ce_j08_prose_o3"].median(),
         "median_desc_ce": e["fv_ce_j08_desc_o3"].median(), "median_prose_tokens": e["fv_prose_tokens"].median()},
        {"text": "current (v3)", "n": len(e), "median_body_ce": e["ce_prose_n3"].median(),
         "median_desc_ce": e["ce_desc_n3"].median(), "median_prose_tokens": e["prose_tokens"].median()}])
    rho_b = e["fv_ce_j08_prose_o3"].corr(e["ce_prose_n3"], method="spearman")
    rho_d = e["fv_ce_j08_desc_o3"].corr(e["ce_desc_n3"], method="spearman")
    lines = [SECTION, "",
             "Edited skills = v3 sample, age_days >= 60, commit_count > 1. First version = file content at the oldest "
             "commit the GitHub API lists for the skill's current path (mine_first_versions.py; responses cached in "
             "out/first_version_cache/). Cleaned, filtered (English via lingua as build_sample.py; non-Latin share "
             "< 0.05; >= 50 prose tokens) and tokenized as v3; description from the first version's front matter. "
             "Each first version is scored with the v3 fold model (order 3, modified KN) that held out its skill.", "",
             mining.replace("### First-version mining", "### Mining").strip(), "",
             "### Usable first versions", "", status.to_markdown(index=False), "",
             f"Usable first versions with rename_mismatch: {int(out.loc[out['fv_status'] == 'ok', 'rename_mismatch'].sum()):,}.", "",
             "### First version vs current text (usable first versions)", "", L.md(desc, ".3f"), "",
             f"Spearman, first-version vs current CE: body prose {rho_b:.3f}, description {rho_d:.3f}.", ""]
    (OUT / "final2_part1_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    L.write_section(SECTION, lines)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
