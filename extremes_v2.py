"""The 20 highest prose cross-entropy skills under naturalness_v2 (cleaned bodies), with a heuristic
cause label, plus how many canonical skills each heuristic would flag. No filter is applied.

Heuristics (on the cleaned body prose, i.e. outside closed code fences), first match wins:
  base64      a run of >= 80 base64 characters ([A-Za-z0-9+/], optional = padding)
  minified    a prose line >= 1,000 characters
  table       >= 30% of non-empty prose lines start with "|"
  non-English lingua (same detector as build_sample.py) does not return English for the prose
  other       none of the above

Usage: python extremes_v2.py
Outputs (out/): ce_extremes_v2.md, ce_extremes_v2_flags.csv
"""
import re

import numpy as np
import pandas as pd

import naturalness as N
from baseline_readmes import clean_readme

N_TOP = 20
BASE64_RE = re.compile(r"[A-Za-z0-9+/]{80,}={0,2}")


def prose_of(body):
    return N.split_body(body)[0]


def cause(f):
    for k in ["base64", "minified", "table", "non_english"]:
        if f[k]:
            return k.replace("_", "-")
    return "other"


def main():
    from lingua import LanguageDetectorBuilder
    detector = LanguageDetectorBuilder.from_all_languages().with_preloaded_language_models().build()
    s = pd.read_parquet(N.OUT / "sample_canonical.parquet")
    s["body"] = s["body"].map(lambda b: clean_readme(b)[0])
    v2 = pd.read_parquet(N.OUT / "naturalness_v2.parquet")
    d = s.merge(v2, on=["repo_full_name", "path"], validate="one_to_one")
    d["prose"] = d["body"].map(prose_of)

    d["base64"] = d["prose"].map(lambda p: bool(BASE64_RE.search(p)))
    d["minified"] = d["prose"].map(lambda p: any(len(l) >= 1000 for l in p.splitlines()))
    d["table"] = d["prose"].map(lambda p: (lambda ls: bool(ls) and np.mean([l.lstrip().startswith("|") for l in ls]) >= 0.3)
                                ([l for l in p.splitlines() if l.strip()]))
    langs = detector.detect_languages_in_parallel_of([p[:5000] for p in d["prose"]])
    d["detected_language"] = [l.name if l is not None else "" for l in langs]
    d["non_english"] = (d["detected_language"] != "ENGLISH") & (d["detected_language"] != "")
    d["cause"] = d.apply(lambda r: cause(r), axis=1)

    v = d.dropna(subset=["ce_prose_n3"]).sort_values("ce_prose_n3", ascending=False, kind="stable")
    top = v.head(N_TOP)
    out = ["# Highest prose cross-entropy skills, v2 (cleaned bodies)\n",
           f"KenLM order 3 (out/naturalness_v2.parquet), bits/token; {len(v):,} skills scored. Excerpt = first 300 "
           "characters of the cleaned SKILL.md body. Cause = first matching heuristic (base64, minified, table, "
           "non-English, other); see extremes_v2.py.\n"]
    for rank, r in enumerate(top.itertuples(index=False), 1):
        out.append(f"## {rank}. {r.ce_prose_n3:.3f} bits/token, {r.prose_tokens:,} prose tokens, cause: {r.cause}"
                   + (f" ({r.detected_language})" if r.non_english else "") + "\n")
        out.append(f"`{r.repo_full_name}` / `{r.path}`\n")
        out.append("~~~text\n" + r.body[:300].replace("~~~", "~ ~ ~") + "\n~~~\n")
    (N.OUT / "ce_extremes_v2.md").write_text("\n".join(out), encoding="utf-8")

    cols = ["repo_full_name", "path", "ce_prose_n3", "prose_tokens", "base64", "minified", "table", "non_english",
            "detected_language", "cause"]
    d[cols].to_csv(N.OUT / "ce_extremes_v2_flags.csv", index=False)
    print("top-20 causes:", top["cause"].value_counts().to_dict())
    print("flags over all canonical skills:", {k: int(d[k].sum()) for k in ["base64", "minified", "table", "non_english"]})
    print("cause over all:", d["cause"].value_counts().to_dict())
    print(top[["ce_prose_n3", "prose_tokens", "cause", "detected_language"]].to_string())


if __name__ == "__main__":
    main()
