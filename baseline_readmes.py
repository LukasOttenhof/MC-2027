"""README and reference-doc baselines for skill naturalness (steps 2-5 of the README baseline).

Corpora (canonical sample):
  skills      - SKILL.md body prose (as in naturalness.py)
  readmes     - repo README as of 2026-07-23 (mine_readmes.py), HTML tags, badge/image lines and
                link-only lines removed outside fenced code
  references  - bundled .md files next to the skills (artifact_siblings), LICENSE files excluded
Each corpus: same prose/code split, lingua English filter and tokenizer as the skills; MinHash LSH
near-duplicate + repo groups; 10-fold GroupKFold; KenLM order 3 modified Kneser-Ney. Training
tokens are equalized by subsampling every corpus to the smallest corpus' prose token total.

Tests: Mann-Whitney U + rank-biserial r (skills vs READMEs, skills vs references); paired
Wilcoxon signed-rank on per-repo median skill cross-entropy vs README cross-entropy.

Also TOST equivalence (|r| < 0.1, DeLong SE) for both unpaired comparisons.

--clean-all applies the README cleaning to all three corpora (skills and references too) and writes
separate outputs (out/baseline_cleanall_*) and its own results.md section, leaving the original
"## Baseline" outputs untouched.

Usage (WSL env): python baseline_readmes.py [--db /mnt/e/Downloads2/agent_skills_release.db] [--clean-all]
Outputs (out/): baseline_docs.parquet, baseline_*.csv, baseline_readme_summary.md; replaces the
"## Baseline" section of results.md. Existing outputs are not modified.
"""
import argparse
import re

import numpy as np
import pandas as pd
from scipy.stats import norm, rankdata, wilcoxon

import naturalness as N
from stats import TOST_BOUND, delong_r

ORDER = N.PRIMARY_ORDER
SECTION = "## Baseline"
CLEAN_ALL_SECTION = "## Baseline (cleaning applied to all corpora)"

HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
HTML_TAG_RE = re.compile(r"</?[A-Za-z][^<>\n]*>")
FENCE_LINE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})")
MD_IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)|!\[[^\]]*\]\[[^\]]*\]")
MD_LINK_RE = re.compile(r"\[[^\]]*\]\([^)]*\)|\[[^\]]*\]\[[^\]]*\]")
LINK_DEF_RE = re.compile(r"^[ \t]*\[[^\]]+\]:[ \t]*\S+.*$")
URL_RE = re.compile(r"https?://\S+|www\.\S+")
LETTER_RE = re.compile(r"[^\W\d_]")
LATIN_RE = re.compile(r"[A-Za-zÀ-ɏ]")
MAX_NONLATIN = 0.05  # same filter as build_sample_v3.py
MIN_PROSE_TOKENS = 50

summary = []


def emit(text=""):
    print(text, flush=True)
    summary.append(text)


def clean_readme(text):
    """Outside fenced code: strip HTML comments/tags and inline images; drop lines with no
    letters left once images, links, link definitions and bare URLs are removed
    (badge, image and link-only lines). Returns (cleaned text, dropped line count)."""
    text = HTML_COMMENT_RE.sub("", text)
    out, dropped, fence = [], 0, None
    for line in text.splitlines():
        m = FENCE_LINE_RE.match(line)
        if fence is None and m:
            fence = m.group(1)[0]
            out.append(line)
            continue
        if fence is not None:
            if m and m.group(1)[0] == fence:
                fence = None
            out.append(line)
            continue
        kept = MD_IMAGE_RE.sub("", HTML_TAG_RE.sub("", line))
        residue = URL_RE.sub("", MD_LINK_RE.sub("", LINK_DEF_RE.sub("", kept)))
        if line.strip() and not LETTER_RE.search(residue):
            dropped += 1
            continue
        out.append(kept)
    return "\n".join(out), dropped


def nonlatin_share(prose):
    """1 - Latin-script letters / all letters (as build_sample_v3.py)."""
    letters = LETTER_RE.findall(prose)
    if not letters:
        return 0.0
    return 1 - sum(bool(LATIN_RE.match(c)) for c in letters) / len(letters)


def ref_category(entry_name):
    base = entry_name.rsplit("/", 1)[-1].lower()
    if base.startswith("license") or base.startswith("licence"):
        return "LICENSE"
    if base.startswith("changelog"):
        return "CHANGELOG"
    if base == "readme.md":
        return "README.md in skill folder"
    if entry_name.lower().startswith("references/"):
        return "references/*"
    return "other"


def matched_pairs_r(diff):
    """Matched-pairs rank-biserial r = (R+ - R-) / (R+ + R-), zero differences dropped."""
    d = diff[diff != 0]
    ranks = rankdata(np.abs(d))
    return (ranks[d > 0].sum() - ranks[d < 0].sum()) / ranks.sum()


def score_corpus(name, d):
    groups, n_pairs = N.fold_groups(d["body"].tolist(), d["repo_full_name"].tolist())
    folds = N.fold_ids(groups)
    ce, _ = N.cv_cross_entropy(d["prose_lines"].tolist(), folds, [ORDER], f"{name}")
    sizes = pd.Series(groups).value_counts()
    info = {"corpus": name, "n_docs": len(d), "n_repos": d["repo_full_name"].nunique(),
            "near_duplicate_pairs": n_pairs, "n_groups": len(sizes), "largest_group": int(sizes.max())}
    return d.assign(group=groups, fold=folds, ce=ce[ORDER]), info


def write_results_section(section):
    """Replace this section (up to the next level-2 heading) in results.md, or append it."""
    path = N.HERE / "results.md"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    body = "\n".join(summary).strip() + "\n"
    m = re.search(rf"^{re.escape(section)}$", text, flags=re.MULTILINE)
    if m:
        nxt = re.search(r"^## ", text[m.end():], flags=re.MULTILINE)
        rest = text[m.end() + nxt.start():] if nxt else ""
        text = text[:m.start()] + body + ("\n" + rest if rest else "")
    else:
        text = text.rstrip() + "\n\n" + body
    path.write_text(text, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="/mnt/e/Downloads2/agent_skills_release.db")
    ap.add_argument("--clean-all", action="store_true")
    ap.add_argument("--sample", default="sample_canonical.parquet")
    ap.add_argument("--filter", action="store_true",
                    help="drop documents with non-Latin letter share >= 0.05 or < 50 prose tokens (all corpora)")
    ap.add_argument("--tag", default=None, help="output prefix baseline_<tag>_ and section '## Baseline <tag>'")
    args = ap.parse_args()
    np.random.seed(N.SEED)
    rng = np.random.default_rng(N.SEED)
    section = CLEAN_ALL_SECTION if args.clean_all else SECTION
    pre = "baseline_cleanall_" if args.clean_all else "baseline_"
    if args.tag:
        section = f"## Baseline {args.tag} (v3 sample, cleaned and filtered corpora)"
        pre = f"baseline_{args.tag}_"

    emit(section + "\n")
    emit(f"Skill bodies vs repo READMEs vs bundled reference Markdown (canonical sample). KenLM order {ORDER}, "
         f"modified Kneser-Ney, {N.N_FOLDS}-fold GroupKFold within each corpus (groups = repo OR MinHash LSH "
         f"near-duplicate, threshold {N.LSH_THRESHOLD}), prose only, bits/token. Seed {N.SEED}. Produced by "
         "baseline_readmes.py; the earlier skills-vs-references comparison above (from naturalness.py, LICENSE "
         "included) is left unchanged.\n")
    if args.clean_all:
        emit("This rerun applies the README cleaning (HTML comments/tags and inline images stripped; badge, image "
             "and link-only lines dropped; fenced code untouched) to all three corpora before the prose/code "
             f"split. Everything else is as in the section \"Baseline\". Outputs: out/{pre}*.\n")
    if args.filter or args.sample != "sample_canonical.parquet":
        emit(f"Skills: out/{args.sample}; READMEs restricted to that sample's repos; reference files are those next to "
             "its skills." + (f" Filter applied to every corpus after cleaning: non-Latin letter share of the prose "
                              f">= {MAX_NONLATIN} or fewer than {MIN_PROSE_TOKENS} prose tokens -> excluded."
                              if args.filter else "") + "\n")
    mining = N.OUT / "readme_mining.md"
    if mining.exists() and not args.clean_all:
        emit(mining.read_text(encoding="utf-8").replace("## README mining", "### README mining").strip() + "\n")
    filter_rows = []

    def apply_filter(name, d):
        if not args.filter:
            return d
        share = d["body"].map(lambda b: nonlatin_share(N.split_body(b)[0]))
        r1, r2 = share >= MAX_NONLATIN, d["prose_tokens"] < MIN_PROSE_TOKENS
        filter_rows.append({"corpus": name, "before": len(d), f"nonlatin>={MAX_NONLATIN}": int(r1.sum()),
                            f"prose_tokens<{MIN_PROSE_TOKENS}": int(r2.sum()), "both": int((r1 & r2).sum()),
                            "after": int((~(r1 | r2)).sum())})
        return d[~(r1 | r2)]

    # Skills
    skills = pd.read_parquet(N.OUT / args.sample)
    lines_dropped_skills = 0
    if args.clean_all:
        cl = skills["body"].map(clean_readme)
        skills["body"] = cl.map(lambda c: c[0])
        lines_dropped_skills = int(cl.map(lambda c: c[1]).sum())
    skills = apply_filter("skills", N.prepare(skills))
    skills = skills[skills["prose_tokens"] > 0][["repo_full_name", "path", "body", "prose_lines", "prose_tokens"]]
    skills = skills.rename(columns={"path": "doc"}).assign(category="SKILL.md").reset_index(drop=True)

    # READMEs
    rd = pd.read_parquet(N.OUT / "readmes.parquet")
    rd = rd[rd["status"] == "ok"]
    rd = rd[rd["repo_full_name"].isin(skills["repo_full_name"])].reset_index(drop=True)
    n_fetched = len(rd)
    cleaned = rd["readme_text"].map(clean_readme)
    rd["body"] = cleaned.map(lambda c: c[0])
    lines_dropped = int(cleaned.map(lambda c: c[1]).sum())
    rd = rd[N.english_mask(rd["body"].tolist())].reset_index(drop=True)
    n_english = len(rd)
    rd = apply_filter("readmes", N.prepare(rd.assign(description="")))
    rd = rd[rd["prose_tokens"] > 0]
    readmes = (rd[["repo_full_name", "readme_path", "body", "prose_lines", "prose_tokens"]]
               .rename(columns={"readme_path": "doc"}).assign(category="repo README").reset_index(drop=True))

    # Reference .md files (LICENSE excluded)
    refs = N.load_reference_docs(args.db, skills.rename(columns={"doc": "path"}))
    refs["category"] = refs["entry_name"].map(ref_category)
    n_raw = refs["category"].value_counts()
    n_license = int(n_raw.get("LICENSE", 0))
    refs = refs[refs["category"] != "LICENSE"].reset_index(drop=True)
    refs["body"] = refs["content"].map(lambda c: N.FRONT_MATTER_RE.sub("", c or "", count=1))
    lines_dropped_refs = 0
    if args.clean_all:
        cl = refs["body"].map(clean_readme)
        refs["body"] = cl.map(lambda c: c[0])
        lines_dropped_refs = int(cl.map(lambda c: c[1]).sum())
    refs = refs[N.english_mask(refs["body"].tolist())].reset_index(drop=True)
    n_eng_cat = refs["category"].value_counts()
    refs = apply_filter("references", N.prepare(refs.assign(description="")))
    refs = refs[refs["prose_tokens"] > 0]
    refs = (refs[["repo_full_name", "entry_name", "body", "prose_lines", "prose_tokens", "category"]]
            .rename(columns={"entry_name": "doc"}).reset_index(drop=True))

    emit("### Corpus preparation\n")
    emit(f"READMEs: {n_fetched:,} fetched; cleaning dropped {lines_dropped:,} badge/image/link-only lines; "
         f"{n_english:,} detected as English; {len(readmes):,} with prose tokens.\n")
    emit(f"Reference .md files: {int(n_raw.sum()):,} found, {n_license:,} LICENSE files excluded; "
         f"{int(n_eng_cat.sum()):,} English; {len(refs):,} with prose tokens.\n")
    if args.clean_all:
        emit(f"Cleaning dropped {lines_dropped_skills:,} lines from skill bodies and {lines_dropped_refs:,} lines "
             f"from reference files; {len(skills):,} skills with prose tokens after cleaning.\n")
    if filter_rows:
        emit("Filter (after cleaning and the English check):\n")
        emit(pd.DataFrame(filter_rows).to_markdown(index=False) + "\n")

    totals = {"skills": int(skills["prose_tokens"].sum()), "readmes": int(readmes["prose_tokens"].sum()),
              "references": int(refs["prose_tokens"].sum())}
    target = min(totals.values())
    corpora = {"skills": skills, "readmes": readmes, "references": refs}
    for name in corpora:  # fixed order keeps the rng sequence reproducible
        if totals[name] > target:
            corpora[name] = N.subsample_to_tokens(corpora[name], target, rng)
    emit("Prose tokens before equalizing: " + ", ".join(f"{k} {v:,}" for k, v in totals.items())
         + f". Each corpus subsampled (seed {N.SEED}) to ~{target:,} tokens.\n")

    scored, infos = [], []
    for name, d in corpora.items():
        s, info = score_corpus(name, d)
        scored.append(s.assign(corpus=name))
        infos.append(info)
    docs = pd.concat(scored, ignore_index=True).drop(columns=["body", "prose_lines"])
    docs.to_parquet(N.OUT / (pre + "docs.parquet"), index=False)

    emit("### Fold groups\n")
    g = pd.DataFrame(infos)
    g.to_csv(N.OUT / (pre + "groups.csv"), index=False)
    emit(g.to_markdown(index=False) + "\n")

    emit("### Median prose cross-entropy\n")
    med = (docs.groupby("corpus", sort=False)
           .agg(n_docs=("ce", "count"), train_tokens_total=("prose_tokens", "sum"), median_ce=("ce", "median"))
           .reset_index())
    med.to_csv(N.OUT / (pre + "medians.csv"), index=False)
    emit(med.to_markdown(index=False, floatfmt=".3f") + "\n")

    emit("### Tests (unpaired)\n")
    sk = docs.loc[docs["corpus"] == "skills", "ce"].dropna()
    rows = []
    for other in ["readmes", "references"]:
        o = docs.loc[docs["corpus"] == other, "ce"].dropna()
        u, p, r = N.rank_biserial(sk, o)
        r_dl, se = delong_r(sk.to_numpy(), o.to_numpy())
        p_tost = max(1 - norm.cdf((r_dl + TOST_BOUND) / se), norm.cdf((r_dl - TOST_BOUND) / se))
        rows.append({"comparison": f"skills vs {other}", "n_skills": len(sk), "n_other": len(o),
                     "median_skills": sk.median(), "median_other": o.median(), "U": u, "p": p,
                     "rank_biserial_r": r, "r_se_delong": se, "r_ci90_low": r_dl - 1.645 * se,
                     "r_ci90_high": r_dl + 1.645 * se, "p_tost": p_tost})
    tests = pd.DataFrame(rows)
    tests.to_csv(N.OUT / (pre + "tests.csv"), index=False)
    emit(f"Mann-Whitney U, two-sided; r > 0 means skills have higher cross-entropy. TOST: equivalence bound "
         f"|r| < {TOST_BOUND}, DeLong SE, p_tost = max of the two one-sided p (90% CI shown); p_tost < 0.05 = "
         "equivalent.\n")
    emit(tests.to_markdown(index=False, floatfmt=".4g") + "\n")

    emit("### Paired: per-repo median skill cross-entropy vs README cross-entropy\n")
    rep_sk = docs[docs["corpus"] == "skills"].groupby("repo_full_name")["ce"].median()
    rep_rd = docs[docs["corpus"] == "readmes"].groupby("repo_full_name")["ce"].median()
    pair = pd.concat([rep_sk.rename("skill_ce"), rep_rd.rename("readme_ce")], axis=1, join="inner").dropna()
    pair["diff"] = pair["skill_ce"] - pair["readme_ce"]
    pair.reset_index().to_csv(N.OUT / (pre + "paired.csv"), index=False)
    w = wilcoxon(pair["skill_ce"], pair["readme_ce"], alternative="two-sided")
    paired = pd.DataFrame([{"n_repos": len(pair), "median_skill_ce": pair["skill_ce"].median(),
                            "median_readme_ce": pair["readme_ce"].median(), "median_diff": pair["diff"].median(),
                            "W": w.statistic, "p": w.pvalue, "matched_pairs_r": matched_pairs_r(pair["diff"].to_numpy())}])
    emit("Repos with both a scored skill and a scored README after subsampling. Wilcoxon signed-rank, "
         "two-sided; r > 0 means skills have higher cross-entropy than the repo README.\n")
    emit(paired.to_markdown(index=False, floatfmt=".4g") + "\n")

    emit("### Reference files by filename\n")
    cats = ["README.md in skill folder", "CHANGELOG", "references/*", "other"]
    ref_docs = docs[docs["corpus"] == "references"]
    by = []
    for c in cats + ["LICENSE"]:
        v = ref_docs.loc[ref_docs["category"] == c, "ce"].dropna()
        by.append({"category": c, "found": int(n_raw.get(c, 0)), "english": int(n_eng_cat.get(c, 0)),
                   "scored_after_subsampling": len(v), "median_ce": v.median() if len(v) else np.nan,
                   "note": "excluded from baseline" if c == "LICENSE" else ""})
    by = pd.DataFrame(by)
    by.to_csv(N.OUT / (pre + "reference_categories.csv"), index=False)
    emit(by.to_markdown(index=False, floatfmt=".3f") + "\n")

    summary_name = "baseline_cleanall_summary.md" if args.clean_all else "baseline_readme_summary.md"
    if args.tag:
        summary_name = f"{pre}summary.md"
    (N.OUT / summary_name).write_text("\n".join(summary) + "\n", encoding="utf-8")
    write_results_section(section)


if __name__ == "__main__":
    main()
