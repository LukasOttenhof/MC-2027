"""v3 analysis sample: the canonical sample minus skills whose cleaned body prose (baseline README
cleaning, as naturalness_v2) has a non-Latin letter share >= 0.05 or fewer than 50 prose tokens.

nonlatin_share = 1 - (Latin-script letters / all letters) in the cleaned body prose; Latin script =
A-Z, a-z and U+00C0-U+024F. Prose tokens = naturalness.py tokenizer on the cleaned prose.

Usage (WSL env): python build_sample_v3.py
Outputs (out/): sample_canonical_v3.parquet (same columns as sample_canonical.parquet plus
nonlatin_share and prose_tokens_clean), sample_v3_filter.csv, sample_v3_summary.md; adds/replaces
the section "## Sample v3 (filters)" in results.md.
"""
import re

import numpy as np
import pandas as pd

import naturalness as N
from baseline_readmes import clean_readme
from spread import write_results_section

SECTION = "## Sample v3 (filters)"
MAX_NONLATIN = 0.05
MIN_PROSE_TOKENS = 50
LETTER_RE = re.compile(r"[^\W\d_]")
LATIN_RE = re.compile(r"[A-Za-zÀ-ɏ]")


def nonlatin_share(prose):
    letters = LETTER_RE.findall(prose)
    if not letters:
        return 0.0
    return 1 - sum(bool(LATIN_RE.match(c)) for c in letters) / len(letters)


def main():
    s = pd.read_parquet(N.OUT / "sample_canonical.parquet")
    prose = s["body"].map(lambda b: N.split_body(clean_readme(b)[0])[0])
    s["nonlatin_share"] = prose.map(nonlatin_share)
    s["prose_tokens_clean"] = prose.map(lambda p: N.n_tokens(N.tokenize_lines(p)))
    r1 = s["nonlatin_share"] >= MAX_NONLATIN
    r2 = s["prose_tokens_clean"] < MIN_PROSE_TOKENS
    keep = ~(r1 | r2)
    v3 = s[keep].reset_index(drop=True)
    v3.to_parquet(N.OUT / "sample_canonical_v3.parquet", index=False)

    lines = [SECTION, "",
             f"Produced by build_sample_v3.py from out/sample_canonical.parquet. Cleaned body prose = baseline README "
             f"cleaning, then the prose/code split (as naturalness_v2). Exclusion rules: non-Latin letter share >= "
             f"{MAX_NONLATIN} OR fewer than {MIN_PROSE_TOKENS} prose tokens. Output: out/sample_canonical_v3.parquet.", ""]
    filt = pd.DataFrame([
        {"rule": f"nonlatin_share >= {MAX_NONLATIN}", "removed": int(r1.sum())},
        {"rule": f"prose tokens < {MIN_PROSE_TOKENS}", "removed": int(r2.sum())},
        {"rule": "both rules", "removed": int((r1 & r2).sum())},
        {"rule": "either rule (total removed)", "removed": int((r1 | r2).sum())},
    ])
    filt.to_csv(N.OUT / "sample_v3_filter.csv", index=False)
    lines += [filt.to_markdown(index=False), ""]
    rows = []
    for name, d in [("canonical (v1/v2)", s), ("canonical v3", v3)]:
        rows.append({"sample": name, "skills": len(d), "agent": int(d["first_agent"].sum()),
                     "human": int((~d["first_agent"]).sum()), "agent_share": d["first_agent"].mean(),
                     "repos": d["repo_full_name"].nunique()})
    lines += [pd.DataFrame(rows).to_markdown(index=False, floatfmt=".3f"), ""]
    removed = s[~keep]
    lines += [f"Removed skills: {int(removed['first_agent'].sum()):,} agent, {int((~removed['first_agent']).sum()):,} "
              f"human; repos losing all their skills: "
              f"{s['repo_full_name'].nunique() - v3['repo_full_name'].nunique():,}.", ""]
    (N.OUT / "sample_v3_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_results_section(SECTION, lines)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
