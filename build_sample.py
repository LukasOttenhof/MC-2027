"""Build the analysis sample for the agent-skills naturalness study (GitSkills).

Starts from the feasibility funnel in feasibility.py (steps 1-7), then:
  1. splits by location class: canonical = main sample, skills-dir = robustness sample
  2. keeps first commit date >= 2025-10-01
  3. keeps bodies detected as English (lingua, every row)
  4. labels agent authorship with the feasibility rule plus extra message markers
and adds copy_count, batch_size, age_days, description/body text and token counts.
No modelling.

Usage:  python build_sample.py [path/to/agent_skills_release.db]
        (run feasibility.py first; this appends a section to feasibility_report.md)
Outputs: out/sample_canonical.parquet, out/sample_skillsdir.parquet, out/sample_*.csv
The database is opened read-only (sqlite URI mode=ro) and is never written.
"""
import re

import pandas as pd

import feasibility as F  # shares DB_PATH (argv[1]), filters, agent rule, seed

MIN_FIRST_COMMIT = "2025-10-01"
COLLECTION_END = pd.Timestamp("2026-07-23", tz="UTC")
SAMPLES = {"canonical": "sample_canonical", "skills-dir": "sample_skillsdir"}
SECTION = "## Analysis sample (build_sample.py)"

# Extra first-commit message markers added to the feasibility agent rule.
EXTRA_MARKERS = {
    "Made-with: Cursor": re.compile(r"^[ \t]*made-with:[ \t]*cursor", re.IGNORECASE | re.MULTILINE),
    "claude.ai/code/session link": re.compile(r"claude\.ai/code/session", re.IGNORECASE),
    "Generated with Claude Code": re.compile(r"generated with \[?claude code", re.IGNORECASE),
}
# Simple, reproducible word/punctuation tokenizer; model tokenizers come later.
TOKEN_RE = re.compile(r"\w+|[^\w\s]")
COMMIT_KEY = ["repo_full_name", "first_commit_at", "first_commit_author", "first_commit_message"]

report_lines = []


def emit(text=""):
    print(text)
    report_lines.append(text)


def load_base(con):
    """Feasibility funnel steps 1-7, with the extra columns needed for the sample."""
    where = " AND ".join(f"({c})" for _, c in F.FILTERS)
    sql = f"""SELECT a.repo_full_name, a.path, a.location_class, a.file_sha,
                     a.name, a.description, a.content, a.body_chars, a.has_scripts, a.has_references,
                     a.commit_count, a.first_commit_at, a.last_commit_at,
                     a.first_commit_author, a.first_commit_author_type, a.first_commit_message,
                     a.last_commit_author, a.last_commit_author_type, a.last_commit_message,
                     r.stars, r.language AS repo_language,
                     (SELECT COUNT(*) FROM artifacts x WHERE x.file_sha = a.file_sha) AS copy_count
              {F.FROM_JOIN} WHERE {where}"""
    df = pd.read_sql(sql, con)
    for c in ["first_commit_message", "last_commit_message", "first_commit_author", "last_commit_author",
              "description", "content"]:
        df[c] = df[c].fillna("")
    return df


def add_batch_size(df, con):
    """Skills (artifact rows with history, any location/filter) sharing the same first commit."""
    groups = pd.read_sql("""SELECT repo_full_name, first_commit_at,
                                   COALESCE(first_commit_author, '') AS first_commit_author,
                                   COALESCE(first_commit_message, '') AS first_commit_message,
                                   COUNT(*) AS batch_size
                            FROM artifacts WHERE history_fetched = 1 GROUP BY 1, 2, 3, 4""", con)
    out = df.merge(groups, on=COMMIT_KEY, how="left", validate="many_to_one")
    assert out["batch_size"].notna().all()
    return out


def detect_english(df):
    """lingua on every body (front matter and fenced code removed, first 5,000 chars), as in feasibility.py."""
    from lingua import LanguageDetectorBuilder
    detector = LanguageDetectorBuilder.from_all_languages().with_preloaded_language_models().build()
    prose = [F.FENCED_CODE_RE.sub(" ", b).strip() for b in df["body"]]
    enough = [len(re.findall(r"[^\W\d_]", p)) >= 20 for p in prose]
    texts = [p[:5000] for p, ok in zip(prose, enough) if ok]
    detected = iter(detector.detect_languages_in_parallel_of(texts))
    langs = []
    for ok in enough:
        if not ok:
            langs.append("(too little prose)")
        else:
            lang = next(detected)
            langs.append(lang.name.title() if lang else "(undetermined)")
    return langs


def label_agents(df):
    """Feasibility rule (trailer patterns + bot logins) plus EXTRA_MARKERS, for first and last commit."""
    contributions = {}
    for which in ["first", "last"]:
        F.label(df, which)  # adds {which}_trailer_hits, {which}_bot_hit, {which}_agent
        base = df[f"{which}_agent"].copy()
        df[f"{which}_agent_base"] = base
        marker_hits = pd.DataFrame({k: df[f"{which}_commit_message"].map(lambda m, rx=rx: bool(rx.search(m)))
                                    for k, rx in EXTRA_MARKERS.items()})
        df[f"{which}_agent"] = base | marker_hits.any(axis=1)
        if which == "first":
            df["first_agent_markers"] = marker_hits.apply(lambda r: ";".join(k for k, v in r.items() if v), axis=1)
            contributions = {k: (int(h.sum()), int((h & ~base).sum()),
                                 int((h & ~base & (marker_hits.drop(columns=k).sum(axis=1) == 0)).sum()))
                             for k, h in marker_hits.items()}
    df["first_trailer_hits"] = df["first_trailer_hits"].map(lambda s: ";".join(sorted(s)))
    df["last_trailer_hits"] = df["last_trailer_hits"].map(lambda s: ";".join(sorted(s)))
    df["author_group"] = df["first_agent"].map({True: "agent", False: "human"})
    return contributions


def count_tokens(text):
    return len(TOKEN_RE.findall(text))


def group_summary(d):
    rows = []
    for g in ["agent", "human", "all"]:
        x = d if g == "all" else d[d["author_group"] == g]
        rows.append({
            "group": g,
            "n": len(x),
            "copy_count==1": int((x["copy_count"] == 1).sum()),
            "batch_size<10": int((x["batch_size"] < 10).sum()),
            "copy==1 & batch<10": int(((x["copy_count"] == 1) & (x["batch_size"] < 10)).sum()),
            "age_days>=60": int((x["age_days"] >= 60).sum()),
            "distinct_repos": x["repo_full_name"].nunique(),
            "distinct_first_commits": x.groupby(COMMIT_KEY).ngroups if len(x) else 0,
        })
    return pd.DataFrame(rows)


def append_to_report():
    """Replace any previous build_sample section of the report with this run's output."""
    text = F.REPORT.read_text(encoding="utf-8") if F.REPORT.exists() else ""
    if SECTION in text:
        text = text[:text.index(SECTION)]
    F.REPORT.write_text(text.rstrip() + "\n\n" + "\n".join(report_lines) + "\n", encoding="utf-8")


def main():
    F.OUT.mkdir(exist_ok=True)
    con = F.connect()
    emit(SECTION + "\n")
    emit(f"Starts from the feasibility funnel (step 7, n shown below). Seed {F.SEED}. "
         f"Collection end for age_days: {COLLECTION_END:%Y-%m-%d}.\n")

    df = load_base(con)
    df = add_batch_size(df, con)
    df["body"] = df["content"].map(F.body_of)

    funnel = {k: [("feasibility funnel step 7 (standard location, with history)", len(df))] for k in SAMPLES}
    for loc in SAMPLES:
        funnel[loc].append((f"1. location class = {loc}", int((df["location_class"] == loc).sum())))
    df = df[df["location_class"].isin(SAMPLES)]
    df = df[df["first_commit_at"] >= MIN_FIRST_COMMIT].copy()
    for loc in SAMPLES:
        funnel[loc].append((f"2. first commit >= {MIN_FIRST_COMMIT}", int((df["location_class"] == loc).sum())))

    df["body_language"] = detect_english(df)
    lang_tab = (df.groupby("location_class")["body_language"].value_counts()
                .rename("n").reset_index().sort_values(["location_class", "n"], ascending=[True, False]))
    F.save_csv(lang_tab, "sample_language_full.csv")
    df = df[df["body_language"] == "English"].copy()
    for loc in SAMPLES:
        funnel[loc].append(("3. body detected as English", int((df["location_class"] == loc).sum())))

    contributions, parts = {}, []
    for loc in SAMPLES:
        part = df[df["location_class"] == loc].copy()
        contributions[loc] = label_agents(part)
        parts.append(part)
    df = pd.concat(parts)
    for loc in SAMPLES:
        part = df[df["location_class"] == loc]
        funnel[loc].append(("4. agent label (rule + markers): n agent / n human",
                            f"{int(part['first_agent'].sum()):,} / {int((~part['first_agent'].astype(bool)).sum()):,}"))

    df["age_days"] = (COLLECTION_END - pd.to_datetime(df["first_commit_at"], utc=True)).dt.days
    df["description_tokens"] = df["description"].map(count_tokens)
    df["body_tokens"] = df["body"].map(count_tokens)
    df = df.drop(columns=["content", "first_bot_hit", "last_bot_hit"])
    for c in ["first_agent", "last_agent", "first_agent_base", "last_agent_base"]:
        df[c] = df[c].astype(bool)

    emit("### Funnel (on top of the feasibility funnel)\n")
    fun = pd.concat([pd.DataFrame(v, columns=["step", "remaining"]).assign(sample=k) for k, v in funnel.items()])
    F.save_csv(fun, "sample_funnel.csv")
    for loc in SAMPLES:
        emit(f"**{loc}**\n")
        emit(F.md_table(fun[fun["sample"] == loc][["step", "remaining"]]) + "\n")
    emit("Non-English bodies removed in step 3 (top 5 per sample): " + "; ".join(
        f"{loc}: " + ", ".join(f"{r.body_language} {r.n:,}" for r in
                               lang_tab[(lang_tab["location_class"] == loc) & (lang_tab["body_language"] != "English")]
                               .head(5).itertuples())
        for loc in SAMPLES) + " (full table in out/sample_language_full.csv).\n")

    emit("### Agent label: what the extra markers add (first commit)\n")
    rows = [(loc, k, *v) for loc, c in contributions.items() for k, v in c.items()]
    for loc in SAMPLES:
        part = df[df["location_class"] == loc]
        rows.append((loc, "TOTAL: base rule -> extended rule", int(part["first_agent_base"].sum()),
                     int(part["first_agent"].sum() - part["first_agent_base"].sum()), pd.NA))
    add = pd.DataFrame(rows, columns=["sample", "marker", "n_with_marker", "added_over_base_rule",
                                      "added_by_this_marker_only"])
    F.save_csv(add, "sample_agent_marker_adds.csv")
    emit("`n_with_marker` = skills whose first-commit message has the marker. `added_over_base_rule` = those "
         "not already agent under the feasibility rule. `added_by_this_marker_only` = of those, how many no other "
         "extra marker would add. In the TOTAL rows the columns are base-rule n and the net increase.\n")
    emit(F.md_table(add) + "\n")

    emit("### Sample summary by first author\n")
    emit("copy_count = artifacts rows (whole DB) with the same file_sha. batch_size = artifact rows with history "
         "(whole DB) sharing repo + first-commit date/author/message. A distinct first commit is the same 4-tuple. "
         "For skills-dir, history was fetched for only ~11% of artifacts, so batch_size is a lower bound there.\n")
    for loc, stem in SAMPLES.items():
        part = df[df["location_class"] == loc].reset_index(drop=True)
        summ = group_summary(part)
        F.save_csv(summ.assign(sample=loc), f"{stem}_summary.csv")
        emit(f"**{loc}** (saved to out/{stem}.parquet, {len(part):,} rows)\n")
        emit(F.md_table(summ) + "\n")
        tok = part.groupby("author_group")[["description_tokens", "body_tokens"]].median()
        emit("Median tokens (description / body): " + ", ".join(
            f"{g} {int(r.description_tokens)} / {int(r.body_tokens)}" for g, r in tok.iterrows()) + "\n")
        part.to_parquet(F.OUT / f"{stem}.parquet", index=False)

    emit("Sample columns: " + ", ".join(f"`{c}`" for c in df.columns) + "\n")
    append_to_report()
    con.close()


if __name__ == "__main__":
    main()
