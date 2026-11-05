"""Naturalness v2: naturalness.py's canonical cross-validation with the baseline README cleaning
(baseline_readmes.clean_readme: HTML comments/tags and inline images stripped; badge, image and
link-only lines dropped; fenced code untouched) applied to skill bodies before the prose/code split.

Everything else as naturalness.py (seed 2027, MinHash LSH 0.8 / 5-token shingles / 128 perms on the
cleaned body + repo groups, 10-fold GroupKFold, KenLM modified Kneser-Ney), order 3 only (the order
used by every downstream analysis); prose, description and code scored separately.

Usage (WSL env):
  python naturalness_v2.py                      (v2: canonical sample, compared with naturalness.py)
  python naturalness_v2.py --sample sample_canonical_v3.parquet --tag v3 \
      --compare naturalness_v2.parquet --compare-label v2
Outputs (out/): naturalness_<tag>.parquet, naturalness_<tag>_compare.csv, naturalness_<tag>_summary.md;
adds/replaces the section "## Naturalness <tag> (cleaned skill bodies)" in results.md.
"""
import argparse

import numpy as np
import pandas as pd

import naturalness as N
from baseline_readmes import clean_readme
from spread import write_results_section

ORDER = N.PRIMARY_ORDER

summary = []


def emit(text=""):
    print(text, flush=True)
    summary.append(text)


def clean_bodies(df):
    cl = df["body"].map(clean_readme)
    df["body"] = cl.map(lambda c: c[0])
    df["clean_lines_dropped"] = cl.map(lambda c: c[1])
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", default="sample_canonical.parquet")
    ap.add_argument("--tag", default="v2")
    ap.add_argument("--compare", default="naturalness.parquet")
    ap.add_argument("--compare-label", default="v1")
    args = ap.parse_args()
    tag, old = args.tag, args.compare_label
    section = f"## Naturalness {tag} (cleaned skill bodies)"

    np.random.seed(N.SEED)
    df = clean_bodies(pd.read_parquet(N.OUT / args.sample))
    df = N.prepare(df)
    groups, n_pairs = N.fold_groups(df["body"].tolist(), df["repo_full_name"].tolist())
    df["group"] = groups
    df["fold"] = N.fold_ids(groups)
    for field in N.FIELDS:
        ce, _ = N.cv_cross_entropy(df[f"{field}_lines"].tolist(), df["fold"].to_numpy(), [ORDER], f"{tag} {field}")
        df[f"ce_{field}_n{ORDER}"] = ce[ORDER]
    keep = ["repo_full_name", "path", "group", "fold", "prose_tokens", "desc_tokens", "code_tokens",
            "clean_lines_dropped"] + [f"ce_{f}_n{ORDER}" for f in N.FIELDS]
    new = df[keep].assign(sample="canonical")
    new.to_parquet(N.OUT / f"naturalness_{tag}.parquet", index=False)

    prev = pd.read_parquet(N.OUT / args.compare)
    prev = prev[prev["sample"] == "canonical"]
    prev_sizes = prev["group"].value_counts()
    m = prev.merge(new, on=["repo_full_name", "path"], suffixes=(f"_{old}", f"_{tag}"), validate="one_to_one")
    m = m.merge(df[["repo_full_name", "path", "first_agent"]], on=["repo_full_name", "path"])

    emit(section + "\n")
    emit(f"Sample out/{args.sample} ({len(df):,} skills). Produced by naturalness_v2.py --tag {tag}; seed {N.SEED}. As "
         "naturalness.py, but skill bodies get the baseline cleaning (HTML comments/tags and inline images stripped; "
         "badge, image and link-only lines dropped; fenced code untouched) before the prose/code split. KenLM order "
         f"{ORDER} only. Fold groups recomputed on the cleaned bodies. Output: out/naturalness_{tag}.parquet. "
         f"Compared with out/{args.compare} ({old}) on the {len(m):,} skills in both.\n")
    sizes = pd.Series(groups).value_counts()
    emit(f"Cleaning dropped {int(df['clean_lines_dropped'].sum()):,} lines in {int((df['clean_lines_dropped'] > 0).sum()):,} "
         f"skills. Fold groups: {n_pairs:,} near-duplicate pairs, {len(sizes):,} groups, largest {int(sizes.max()):,} "
         f"skills ({100 * sizes.max() / len(df):.1f}%); {old}: {len(prev_sizes):,} groups, largest "
         f"{int(prev_sizes.max()):,} ({100 * prev_sizes.max() / len(prev):.1f}%). Skills with prose tokens: "
         f"{tag} {int((new['prose_tokens'] > 0).sum()):,} of {len(new):,}.\n")

    rows = []
    for field in N.FIELDS:
        a, b = f"ce_{field}_n{ORDER}_{old}", f"ce_{field}_n{ORDER}_{tag}"
        for g, d in [("all", m), ("agent", m[m["first_agent"]]), ("human", m[~m["first_agent"]])]:
            both = d.dropna(subset=[a, b])
            rows.append({"field": field, "group": g, f"n_{old}": int(d[a].notna().sum()), f"n_{tag}": int(d[b].notna().sum()),
                         f"median_{old}": d[a].median(), f"median_{tag}": d[b].median(),
                         "median_change": d[b].median() - d[a].median(),
                         "median_per_skill_diff": (both[b] - both[a]).median(),
                         f"spearman_{old}_{tag}": both[a].corr(both[b], method="spearman") if g == "all" else np.nan,
                         f"tokens_median_{old}": d[f"{field}_tokens_{old}"].median(),
                         f"tokens_median_{tag}": d[f"{field}_tokens_{tag}"].median()})
    comp = pd.DataFrame(rows)
    comp.to_csv(N.OUT / f"naturalness_{tag}_compare.csv", index=False)
    emit(f"Median cross-entropy (bits/token), {old} vs {tag}, on skills present in both samples; Spearman over skills "
         "scored in both.\n")
    emit(comp.to_markdown(index=False, floatfmt=".4g") + "\n")
    emit(f"Full {tag} sample medians (bits/token): " + ", ".join(
        f"{f} {new[f'ce_{f}_n{ORDER}'].median():.3f} (n = {int(new[f'ce_{f}_n{ORDER}'].notna().sum()):,})"
        for f in N.FIELDS) + ".\n")
    (N.OUT / f"naturalness_{tag}_summary.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    write_results_section(section, summary)


if __name__ == "__main__":
    main()
