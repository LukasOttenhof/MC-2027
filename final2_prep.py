"""final2 preparation (independent of the first-version mining):
  1. base table (v3 sample, v3 CE, spread, repo controls)       -> out/final2_base.parquet
  2. fold variants: repo OR verified near-duplicate at 0.5/0.6/0.7/0.9 (0.8 = naturalness_v3 folds)
                                                                  -> out/final2_folds.parquet, final2_fold_info.csv
  3. KenLM fold models (kept in out/final2_models on E:) and held-out CE of the current texts:
       j08 (v3 folds) orders 3, 4, 5; t0.5 or t0.6 (family leakage); t0.6, t0.7, t0.9 (threshold) order 3;
       body prose and description                                -> out/final2_ce_current.parquet
  4. near_spread at Jaccard 0.6/0.7/0.9 (0.8 re-derived as a check), as spread.py otherwise
                                                                  -> out/final2_near_spread_t.parquet
  5. template flags: (i) near-duplicate (>= 0.8) of a SKILL.md in an anthropics/* repo or in the 10 repos
     with the most SKILL.md rows in the DB (own row excluded); (ii) batch_size >= 50; (iii) body contains the
     skill-creator scaffold placeholder "[TODO"                  -> out/final2_templates.parquet
Usage (WSL env): python final2_prep.py [--db ...]
"""
import argparse

import numpy as np
import pandas as pd

import final2_lib as L
import naturalness as N
import spread as S

OUT = L.OUT
FAMILY_CAP = 25.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="/mnt/e/Downloads2/agent_skills_release.db")
    args = ap.parse_args()
    np.random.seed(L.SEED)

    base = L.load_base(args.db)
    keep = ["repo_full_name", "path", "file_sha", "first_commit_at", "age_days", "commit_count", "stars",
            "has_scripts", "batch_size", "agent", "edited", "prose_tokens", "desc_tokens", "fold", "ce_prose_n3",
            "ce_desc_n3", "near_spread", "exact_spread", "repo_age_days", "days_since_push", "log_repo_age_days",
            "log_days_since_push", "last_commit_message"]
    base[keep].to_parquet(OUT / "final2_base.parquet", index=False)
    print(f"base: {len(base):,} skills; repo controls missing for {int(base['log_repo_age_days'].isna().sum())}",
          flush=True)

    # 2. fold variants on the cleaned bodies (as naturalness_v3's fold groups)
    hv = L.sample_minhash(base["body"].tolist())
    folds = pd.DataFrame({"repo_full_name": base["repo_full_name"], "path": base["path"], "fold_j08": base["fold"]})
    info = []
    for t in [0.5, 0.6, 0.7, 0.9]:
        f, i = L.fold_variant(hv, base["repo_full_name"].tolist(), t)
        folds[f"fold_t{t:.1f}"] = f
        info.append(i)
        print(f"folds t={t}: {i}", flush=True)
    v3_sizes = base["group"].value_counts()
    info.append({"threshold": 0.8, "near_duplicate_pairs": np.nan, "n_groups": len(v3_sizes),
                 "largest_group": int(v3_sizes.max()), "largest_group_pct": 100 * v3_sizes.max() / len(base)})
    info = pd.DataFrame(info)
    fam = 0.5 if info.loc[info["threshold"] == 0.5, "largest_group_pct"].iloc[0] <= FAMILY_CAP else 0.6
    info["family_variant_used"] = info["threshold"] == fam
    info.to_csv(OUT / "final2_fold_info.csv", index=False)
    folds.to_parquet(OUT / "final2_folds.parquet", index=False)

    # 3. fold models and current-text CE
    docs = {"prose": base["prose_lines"].tolist(), "desc": base["desc_lines"].tolist()}
    has = {f: np.array([N.n_tokens(d) > 0 for d in docs[f]]) for f in docs}
    jobs = [("j08", 3), ("j08", 4), ("j08", 5)] + [(f"t{t:.1f}", 3) for t in sorted({fam, 0.6, 0.7, 0.9})]
    ce = folds[["repo_full_name", "path"]].copy()
    for variant, order in jobs:
        fcol = folds["fold_j08" if variant == "j08" else f"fold_{variant}"].to_numpy()
        for field in ["prose", "desc"]:
            name = f"{variant}_{field}"
            L.train_fold_models(name, fcol, docs[field], order, workers=3 if order >= 4 else 4)
            res = L.score_with_folds(name, fcol, order, {"cur": (docs[field], has[field])})
            ce[f"ce_{variant}_{field}_o{order}"] = res["cur"]
            print(f"scored {name} o{order}", flush=True)
            ce.to_parquet(OUT / "final2_ce_current.parquet", index=False)
    for field in ["prose", "desc"]:
        d = (ce[f"ce_j08_{field}_o3"] - base[f"ce_{field}_n3"]).abs().max()
        print(f"check: max |j08 o3 rescored - naturalness_v3| {field} = {d:.2e}", flush=True)

    # 4. near_spread at other thresholds (raw bodies, DB index of representative SKILL.md >= 50 tokens)
    idx, hv_db = S.db_minhashes(args.db)
    db_repo = pd.Categorical(idx["repo_full_name"])
    hv_q = np.vstack([S.minhash_tokens(S.body_tokens(b)) for b in base["raw_body"]])
    ns = folds[["repo_full_name", "path"]].copy()
    for t in [0.6, 0.7, 0.8, 0.9]:
        nb = L.neighbours(hv_q, hv_db, L.BandIndexT(hv_db, t), t)
        ns[f"near_spread_t{t:.1f}"] = [len(set(db_repo.categories[np.unique(db_repo.codes[h])]) - {own})
                                       for h, own in zip(nb, base["repo_full_name"])]
        print(f"near_spread t={t} done; % zero {100 * (ns[f'near_spread_t{t:.1f}'] == 0).mean():.2f}", flush=True)
    ns.to_parquet(OUT / "final2_near_spread_t.parquet", index=False)
    print("check: near_spread_t0.8 == spread.parquet near_spread for "
          f"{int((ns['near_spread_t0.8'] == base['near_spread']).sum()):,} of {len(ns):,}", flush=True)

    # 5. templates
    con = S.connect(args.db)
    top = pd.read_sql("""SELECT repo_full_name, COUNT(*) AS n FROM artifacts WHERE filename = 'SKILL.md'
                         GROUP BY repo_full_name ORDER BY n DESC LIMIT 10""", con)
    con.close()
    ref_repos = set(top["repo_full_name"]) | {r for r in idx["repo_full_name"].unique() if r.lower().startswith("anthropics/")}
    sel = np.where(idx["repo_full_name"].isin(ref_repos).to_numpy())[0]
    ref_hv = hv_db[sel]
    ref_keys = list(zip(idx["repo_full_name"].to_numpy()[sel], idx["path"].to_numpy()[sel]))
    nb = L.neighbours(hv_q, ref_hv, L.BandIndexT(ref_hv, 0.8), 0.8)
    own = list(zip(base["repo_full_name"], base["path"]))
    t1 = np.array([any(ref_keys[j] != own[i] for j in h) for i, h in enumerate(nb)])
    t2 = (base["batch_size"] >= 50).to_numpy()
    t3 = base["raw_body"].str.contains(r"\[TODO", regex=True).to_numpy()
    tmpl = folds[["repo_full_name", "path"]].copy()
    tmpl["t_ref_neardup"], tmpl["t_batch50"], tmpl["t_scaffold"] = t1, t2, t3
    tmpl["template"] = (t1 | t2 | t3).astype(int)
    tmpl.to_parquet(OUT / "final2_templates.parquet", index=False)
    top.assign(anthropics_repos_in_index=len(ref_repos) - len(top)).to_csv(OUT / "final2_template_ref_repos.csv",
                                                                            index=False)
    print(f"templates: ref repos {len(ref_repos)} ({len(sel):,} indexed SKILL.md rows); (i) {int(t1.sum())}, "
          f"(ii) {int(t2.sum())}, (iii) {int(t3.sum())}, any {int(tmpl['template'].sum())}", flush=True)


if __name__ == "__main__":
    main()
