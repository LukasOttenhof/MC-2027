"""Feasibility check for an MSR 2027 Mining Challenge paper on the naturalness of
agent skills (SKILL.md), using the GitSkills dataset.

Feasibility only: schema, filter funnel, commit-message checks, agent-authorship
labels, edit-frequency distribution, language check, go/no-go.

Usage:  python feasibility.py [path/to/agent_skills_release.db]
Outputs (next to this script): feasibility_report.md, out/*.csv
The database is opened read-only (sqlite URI mode=ro) and is never written.
"""
import random
import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd

DB_PATH = sys.argv[1] if len(sys.argv) > 1 else r"E:\Downloads2\agent_skills_release.db"
HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
REPORT = HERE / "feasibility_report.md"
SEED = 2027

STANDARD_LOCATIONS = ("canonical", "skills-dir")
MIN_STARS = 10

# (a) AI assistants matched (case-insensitive, word boundary) in the name part of
# a Co-authored-by trailer.
AGENT_PATTERNS = ["Claude", "Anthropic", "Copilot", "Cursor", "Codex", "OpenAI", "Devin",
                  "Gemini", "Jules", "Aider", "Windsurf", "Cline", "Amp"]
# (b) Known agent bot accounts (first/last commit author login, case-insensitive).
# Bot logins are not pseudonymized in this dataset; human logins are hashed.
AGENT_BOT_LOGINS = {
    "copilot", "copilot-swe-agent[bot]", "claude", "claude[bot]", "devin-ai-integration[bot]",
    "google-labs-jules[bot]", "cursor[bot]", "cursoragent", "chatgpt-codex-connector[bot]",
    "openai-codex[bot]", "codex[bot]", "gemini-code-assist[bot]", "opencode-agent[bot]",
    "lovable-dev[bot]", "kilo-code-bot[bot]", "amazon-q-developer[bot]", "factory-droid[bot]",
    "sweep-ai[bot]", "codegen-sh[bot]", "windsurf[bot]", "cline[bot]", "aider[bot]",
    "amp[bot]", "jules[bot]",
}

TRAILER_RE = re.compile(r"^[ \t]*co-authored-by:[ \t]*(.*?)[ \t]*$", re.IGNORECASE | re.MULTILINE)
PATTERN_RES = {p: re.compile(rf"\b{re.escape(p)}\b", re.IGNORECASE) for p in AGENT_PATTERNS}
FRONT_MATTER_RE = re.compile(r"\A\ufeff?---[ \t]*\r?\n.*?\r?\n---[ \t]*(\r?\n|\Z)", re.DOTALL)
FENCED_CODE_RE = re.compile(r"^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$", re.DOTALL | re.MULTILINE)

report_lines = []


def emit(text=""):
    """Print to stdout and append to the markdown report."""
    print(text)
    report_lines.append(text)


def md_table(df, floatfmt=".1f"):
    return df.to_markdown(index=False, floatfmt=floatfmt)


def save_csv(df, name):
    df.to_csv(OUT / name, index=False)


def connect():
    uri = "file:" + Path(DB_PATH).as_posix() + "?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    con.execute("PRAGMA query_only = ON")
    return con


def truncate(v, n=120):
    s = repr(v)
    return s if len(s) <= n else s[:n] + f"...[{len(s)} chars]"


# ---------------------------------------------------------------- STEP 1 ----
def step1_schema(con):
    emit("## Step 1: Schema\n")
    tables = [r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    rows = []
    for t in tables:
        n = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        emit(f"### `{t}` ({n:,} rows)\n")
        cols = con.execute(f"PRAGMA table_info({t})").fetchall()
        df = pd.DataFrame([(c[1], c[2], "PK" if c[5] else "") for c in cols],
                          columns=["column", "type", "key"])
        emit(md_table(df) + "\n")
        rows += [(t, n, c[1], c[2]) for c in cols]
    save_csv(pd.DataFrame(rows, columns=["table", "row_count", "column", "type"]), "schema.csv")

    emit("### Sample rows (3 per main table, long values truncated)\n")
    samples = {
        "artifacts": "WHERE history_fetched = 1 AND dedup_primary = 1 AND rowid % 1000 = 7",
        "repos": "WHERE rowid % 5000 = 3",
        "artifact_siblings": "WHERE rowid % 100000 = 5",
    }
    for t, where in samples.items():
        cur = con.execute(f"SELECT * FROM {t} {where} LIMIT 3")
        cols = [d[0] for d in cur.description]
        for i, row in enumerate(cur.fetchall(), 1):
            emit(f"**{t} sample {i}**\n\n```")
            for k, v in zip(cols, row):
                emit(f"{k}: {truncate(v)}")
            emit("```\n")

    emit("### Value distributions of key columns (artifacts)\n")
    for col in ["dedup_primary", "location_class", "frontmatter_valid", "history_fetched",
                "first_commit_author_type"]:
        df = pd.read_sql(f"SELECT {col} AS value, COUNT(*) AS n FROM artifacts GROUP BY 1 ORDER BY 2 DESC", con)
        emit(f"`{col}`: " + ", ".join(f"{v!r}={n:,}" for v, n in df.itertuples(index=False)) + "\n")

    emit("### Concept → column mapping\n")
    mapping = [
        ("representative flag", "artifacts.dedup_primary (1 = representative copy of a duplicate group)"),
        ("exact basename", "artifacts.filename (equals basename of artifacts.path)"),
        ("location class", "artifacts.location_class: canonical (.claude/skills/<n>/SKILL.md), "
                           "skills-dir (<x>/skills/<n>/SKILL.md, e.g. .gemini, .qwen, skills/), other"),
        ("front-matter validity", "artifacts.frontmatter_valid (1/0; NULL = content not fetched)"),
        ("skill body text", "artifacts.content (full file; body = content minus YAML front matter); "
                            "artifacts.body_chars = body length"),
        ("parsed front matter / description", "artifacts.name, artifacts.description"),
        ("repo stars", "repos.stars (JOIN repos.full_name = artifacts.repo_full_name)"),
        ("fork status", "repos.is_fork"),
        ("primary language", "repos.language"),
        ("first/last commit date", "artifacts.first_commit_at / last_commit_at"),
        ("first/last commit author", "artifacts.first_commit_author / last_commit_author (+ *_author_type). "
                                     "Human logins are 16-hex pseudonyms; Bot logins are in clear"),
        ("commit count", "artifacts.commit_count (non-NULL iff history_fetched = 1)"),
        ("first/last commit message", "artifacts.first_commit_message / last_commit_message"),
    ]
    emit(md_table(pd.DataFrame(mapping, columns=["concept", "column(s)"])) + "\n")
    emit("All concepts are covered. \"Standard location class\" is taken as "
         f"{' + '.join(STANDARD_LOCATIONS)} (i.e. not `other`).\n")


# ---------------------------------------------------------------- STEP 2 ----
FILTERS = [
    ("1. representative rows only", "a.dedup_primary = 1"),
    ("2. basename exactly 'SKILL.md'", "a.filename = 'SKILL.md'"),  # '=' is case-sensitive in SQLite
    ("3. valid front matter", "a.frontmatter_valid = 1"),
    ("4. standard location class",
     "a.location_class IN (" + ", ".join(f"'{x}'" for x in STANDARD_LOCATIONS) + ")"),
    (f"5. repo stars >= {MIN_STARS}", f"r.stars >= {MIN_STARS}"),
    ("6. repo is not a fork", "r.is_fork = 0"),
    ("7. has commit history", "a.history_fetched = 1 AND a.commit_count >= 1"),
]
FROM_JOIN = "FROM artifacts a LEFT JOIN repos r ON r.full_name = a.repo_full_name"


def step2_funnel(con):
    emit("## Step 2: Filter funnel\n")
    sums, cond = [], []
    for _, c in FILTERS:
        cond.append(f"({c})")
        sums.append(f"SUM(CASE WHEN {' AND '.join(cond)} THEN 1 ELSE 0 END)")
    canonical_only = f"SUM(CASE WHEN {' AND '.join(cond)} AND a.location_class = 'canonical' THEN 1 ELSE 0 END)"
    res = con.execute(f"SELECT COUNT(*), {', '.join(sums)}, {canonical_only} {FROM_JOIN}").fetchone()
    total, counts, canon = res[0], res[1:-1], res[-1]
    rows = [("0. all artifacts", total, 0, 100.0)]
    prev = total
    for (label, _), n in zip(FILTERS, counts):
        rows.append((label, n, prev - n, 100 * n / total))
        prev = n
    df = pd.DataFrame(rows, columns=["step", "remaining", "dropped_by_step", "pct_of_all"])
    save_csv(df, "funnel.csv")
    emit(md_table(df) + "\n")
    emit(f"Sensitivity: restricting step 4 to `canonical` only would leave **{canon:,}** skills.\n")

    # Step 7 is the big drop: commit history was not fetched uniformly across location classes.
    pre7 = " AND ".join(f"({c})" for _, c in FILTERS[:-1])
    cov = pd.read_sql(f"""SELECT a.location_class, COUNT(*) AS after_step6,
                                 SUM(a.history_fetched) AS with_history,
                                 100.0 * AVG(a.history_fetched) AS pct_with_history
                          {FROM_JOIN} WHERE {pre7} GROUP BY 1""", con)
    save_csv(cov, "history_coverage.csv")
    emit("History coverage after step 6, by location class:\n")
    emit(md_table(cov) + "\n")
    return counts[-1]


def load_filtered(con):
    where = " AND ".join(f"({c})" for _, c in FILTERS)
    sql = f"""SELECT a.repo_full_name, a.path, a.commit_count, a.first_commit_at, a.last_commit_at,
                     a.first_commit_author, a.first_commit_author_type, a.first_commit_message,
                     a.last_commit_author, a.last_commit_author_type, a.last_commit_message,
                     r.stars, r.language
              {FROM_JOIN} WHERE {where}"""
    df = pd.read_sql(sql, con)
    for c in ["first_commit_message", "last_commit_message", "first_commit_author", "last_commit_author"]:
        df[c] = df[c].fillna("")
    return df


# ---------------------------------------------------------------- STEP 3 ----
def step3_messages(df):
    emit("## Step 3: Verify commit messages\n")
    sample = df.sample(10, random_state=SEED)
    for i, (repo, path, msg) in enumerate(sample[["repo_full_name", "path", "first_commit_message"]]
                                          .itertuples(index=False), 1):
        emit(f"**Message {i}** ({repo} / {path})\n\n```text\n{msg}\n```\n")
    multiline = df["first_commit_message"].str.contains("\n", regex=False)
    trailer = df["first_commit_message"].map(lambda m: bool(TRAILER_RE.search(m)))
    emit(f"Across the whole filtered set (n={len(df):,}): {multiline.mean():.1%} of first-commit messages "
         f"are multi-line (have a body), and {trailer.mean():.1%} ({trailer.sum():,}) contain a "
         f"`Co-authored-by:` trailer. Trailer emails are redacted (`<redacted>`), names are kept for agents.\n")
    emit(f"Verdict: commit messages are stored in full (subject + body). Co-authored-by trailers "
         f"**{'DO' if trailer.sum() > 0 else 'DO NOT'} appear** in the data.\n")


# ---------------------------------------------------------------- STEP 4 ----
def trailer_names(msg):
    return [re.sub(r"\s*<[^>]*>+\s*$", "", m).strip() for m in TRAILER_RE.findall(msg)]


def agent_match(msg, login):
    """Return (set of matched trailer patterns, bot-login matched?)."""
    hits = {p for name in trailer_names(msg) for p, rx in PATTERN_RES.items() if rx.search(name)}
    return hits, login.lower() in AGENT_BOT_LOGINS


def label(df, which):
    matches = [agent_match(m, a) for m, a in zip(df[f"{which}_commit_message"], df[f"{which}_commit_author"])]
    df[f"{which}_trailer_hits"] = [h for h, _ in matches]
    df[f"{which}_bot_hit"] = [b for _, b in matches]
    df[f"{which}_agent"] = [bool(h) or b for h, b in matches]


def step4_agents(df):
    emit("## Step 4: Agent authorship\n")
    emit("Rule: agent-authored if (a) a `Co-authored-by` trailer name matches one of "
         f"{', '.join(AGENT_PATTERNS)} (case-insensitive, whole word), or (b) the commit author login "
         "is in the known agent-bot list (see `AGENT_BOT_LOGINS` in feasibility.py).\n")
    label(df, "first")
    label(df, "last")

    rows = [(f"trailer: {p}", int(df["first_trailer_hits"].map(lambda s: p in s).sum())) for p in AGENT_PATTERNS]
    rows.append(("(a) any trailer pattern", int(df["first_trailer_hits"].map(bool).sum())))
    for login, n in df.loc[df["first_bot_hit"], "first_commit_author"].value_counts().items():
        rows.append((f"bot login: {login}", int(n)))
    rows.append(("(b) any agent bot login", int(df["first_bot_hit"].sum())))
    rows.append(("(a) AND (b)", int((df["first_trailer_hits"].map(bool) & df["first_bot_hit"]).sum())))
    rows.append(("TOTAL agent-authored (first commit)", int(df["first_agent"].sum())))
    rows.append(("TOTAL agent-authored (last commit)", int(df["last_agent"].sum())))
    rows.append(("agent on first OR last commit", int((df["first_agent"] | df["last_agent"]).sum())))
    pat = pd.DataFrame(rows, columns=["pattern", "n_skills"])
    pat["pct_of_filtered"] = 100 * pat["n_skills"] / len(df)
    save_csv(pat, "agent_patterns.csv")
    emit("Counts are per skill (a skill can match several patterns), on the first commit unless noted.\n")
    emit(md_table(pat, floatfmt=".2f") + "\n")

    agent = df[df["first_agent"]]
    emit(f"Agent-authored skills come from **{agent['repo_full_name'].nunique():,} repos** and "
         f"**{agent.groupby(['repo_full_name', 'first_commit_at']).ngroups:,} distinct first commits** "
         f"(filtered set: {df['repo_full_name'].nunique():,} repos, "
         f"{df.groupby(['repo_full_name', 'first_commit_at']).ngroups:,} first commits).\n")

    # Other agent markers in first-commit messages that the rule above does not use.
    markers = {
        "claude.ai/code/session URL": r"claude\.ai/code/session",
        "Generated with [Claude Code]": r"generated with \[?claude code",
        "Made-with: Cursor": r"^made-with:\s*cursor",
    }
    has = {k: df["first_commit_message"].str.contains(rx, case=False, regex=True, flags=re.M)
           for k, rx in markers.items()}
    miss = pd.DataFrame([(k, int(h.sum()), int((h & ~df["first_agent"]).sum())) for k, h in has.items()],
                        columns=["marker (not part of the label)", "n_skills", "n_not_labelled_agent"])
    extra = int((pd.concat(has, axis=1).any(axis=1) & ~df["first_agent"]).sum())
    save_csv(miss, "missed_agent_markers.csv")
    emit("### Agent markers the rule misses (reported only)\n")
    emit(md_table(miss) + "\n")
    emit(f"Any of these, not already labelled: {extra:,} skills (+{100 * extra / len(df):.1f} pp).\n")

    names = pd.Series([n for m in df["first_commit_message"] for n in trailer_names(m)], dtype=object)
    top = names.value_counts().head(30).rename_axis("co_authored_by_name").reset_index(name="n_trailers")
    top["matches_agent_pattern"] = top["co_authored_by_name"].map(
        lambda s: ", ".join(p for p, rx in PATTERN_RES.items() if rx.search(s)))
    save_csv(names.value_counts().rename_axis("co_authored_by_name").reset_index(name="n_trailers"),
             "coauthors_all_first_commit.csv")
    emit("### Top 30 Co-authored-by names (first commits, filtered set)\n")
    emit(md_table(top) + "\n")

    logins = pd.concat([df["first_commit_author"], df["last_commit_author"]], keys=["first", "last"])
    botlike = logins[logins.str.contains("bot", case=False)]
    bots = (pd.DataFrame({"login": botlike.values, "commit": botlike.index.get_level_values(0)})
            .groupby("login")["commit"].value_counts().unstack(fill_value=0)
            .reindex(columns=["first", "last"], fill_value=0))
    bots["total"] = bots.sum(axis=1)
    bots = bots.sort_values("total", ascending=False).head(30).reset_index()
    bots["in_agent_list"] = bots["login"].str.lower().isin(AGENT_BOT_LOGINS)
    save_csv(bots, "top_bot_logins.csv")
    emit("### Top 30 bot-looking author logins (containing 'bot')\n")
    emit(md_table(bots) + "\n")
    types = df["first_commit_author_type"].value_counts(dropna=False).rename_axis("type").reset_index(name="n")
    emit("First-commit author_type in the filtered set: "
         + ", ".join(f"{t!r}={n:,}" for t, n in types.itertuples(index=False)) + "\n")
    return int(df["first_agent"].sum())


# ---------------------------------------------------------------- STEP 5 ----
BUCKETS = [(1, 1, "1"), (2, 2, "2"), (3, 5, "3-5"), (6, 10, "6-10"), (11, float("inf"), ">10")]


def commit_dist(s):
    row = {lab: 100 * ((s >= lo) & (s <= hi)).mean() for lo, hi, lab in BUCKETS}
    row.update(n=len(s), median=s.median(), mean=s.mean())
    return row


def step5_edits(df, con):
    emit("## Step 5: Edit-frequency distribution\n")
    groups = {"all": df, "agent first author": df[df["first_agent"]], "human first author": df[~df["first_agent"]]}
    dist = pd.DataFrame([{"group": g, **commit_dist(d["commit_count"])} for g, d in groups.items()])
    dist = dist[["group", "n"] + [b[2] for b in BUCKETS] + ["median", "mean"]]
    save_csv(dist, "commit_count_distribution.csv")
    emit("Percent of skills by commit count:\n")
    emit(md_table(dist, floatfmt=".2f") + "\n")

    first = pd.to_datetime(df["first_commit_at"], utc=True)
    end = pd.to_datetime(con.execute("SELECT MAX(last_commit_at) FROM artifacts").fetchone()[0], utc=True)
    mining_end = con.execute("SELECT MAX(finished_at) FROM mining_runs").fetchone()[0]
    month = (pd.DataFrame({"month": first.dt.strftime("%Y-%m"), "agent": df["first_agent"]})
             .groupby("month")["agent"].agg(n="size", n_agent="sum").reset_index())
    month["pct_of_all"] = 100 * month["n"] / len(df)
    save_csv(month, "first_commit_by_month.csv")
    emit("### First-commit date by month\n")
    emit(md_table(month, floatfmt=".2f") + "\n")
    old = first <= end - pd.Timedelta(days=60)
    emit(f"End of collection window = latest commit timestamp in the dataset: **{end:%Y-%m-%d %H:%M} UTC** "
         f"(discovery runs finished {mining_end[:10]}).\n")
    emit(f"Skills whose first commit is older than 60 days at that point (first commit <= "
         f"{end - pd.Timedelta(days=60):%Y-%m-%d}): **{old.sum():,} / {len(df):,} ({old.mean():.1%})**; "
         f"agent-authored among them: {int((old & df['first_agent']).sum()):,}.\n")
    return float((df["commit_count"] == 1).mean())


# ---------------------------------------------------------------- STEP 6 ----
def body_of(content):
    return FRONT_MATTER_RE.sub("", content or "", count=1)


def step6_language(df, con):
    from lingua import LanguageDetectorBuilder
    emit("## Step 6: Language check\n")
    detector = LanguageDetectorBuilder.from_all_languages().with_preloaded_language_models().build()
    keys = df[["repo_full_name", "path"]].sample(1000, random_state=SEED).itertuples(index=False)
    langs = []
    for repo, path in keys:
        content = con.execute("SELECT content FROM artifacts WHERE repo_full_name = ? AND path = ?",
                              (repo, path)).fetchone()[0]
        # Fenced code blocks are removed so code does not count as English prose.
        prose = FENCED_CODE_RE.sub(" ", body_of(content)).strip()
        if len(re.findall(r"[^\W\d_]", prose)) < 20:
            langs.append("(too little prose)")
            continue
        lang = detector.detect_language_of(prose[:5000])
        langs.append(lang.name.title() if lang else "(undetermined)")
    counts = pd.Series(langs).value_counts().rename_axis("language").reset_index(name="n")
    counts["pct"] = 100 * counts["n"] / len(langs)
    save_csv(counts, "language_sample.csv")
    emit(f"Random sample of {len(langs):,} filtered skill bodies (seed {SEED}), front matter and fenced "
         "code removed, detected with lingua (all languages, first 5,000 chars).\n")
    emit(md_table(counts) + "\n")
    eng = float((pd.Series(langs) == "English").mean())
    emit(f"Estimated English share: **{eng:.1%}**.\n")


# ---------------------------------------------------------------- STEP 7 ----
def step7_go(n_agent, share_one):
    emit("## Step 7: Go / no-go\n")
    checks = pd.DataFrame([
        ("agent-authored n >= 1,000", f"{n_agent:,}", "PASS" if n_agent >= 1000 else "FAIL"),
        ("<= 80% of skills have only 1 commit", f"{share_one:.1%}", "PASS" if share_one <= 0.80 else "FAIL"),
    ], columns=["check", "actual", "result"])
    save_csv(checks, "go_no_go.csv")
    emit(md_table(checks) + "\n")


def main():
    OUT.mkdir(exist_ok=True)
    random.seed(SEED)
    con = connect()
    emit("# Feasibility report: naturalness of agent skills (GitSkills)\n")
    emit(f"Database: `{DB_PATH}` (opened read-only). Generated by `feasibility.py`, seed {SEED}.\n")
    step1_schema(con)
    step2_funnel(con)
    df = load_filtered(con)
    step3_messages(df)
    n_agent = step4_agents(df)
    share_one = step5_edits(df, con)
    step6_language(df, con)
    step7_go(n_agent, share_one)
    # Hand-written interpretation of this run lives in notes.md so re-runs keep it.
    notes = HERE / "notes.md"
    emit(notes.read_text(encoding="utf-8") if notes.exists() else "## Notes on surprises\n\n_(notes.md not found)_\n")
    REPORT.write_text("\n".join(report_lines), encoding="utf-8")
    con.close()


if __name__ == "__main__":
    main()
