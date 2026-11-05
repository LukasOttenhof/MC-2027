"""Skill-type labelling (v3 sample) with the Ling et al. (arXiv 2602.08004) taxonomy: 6 major categories,
20 sub-categories.

Prompt = their Figure 14 classification prompt, verbatim from the paper's LaTeX source (acl_latex.tex, Appendix D);
only the \\textbf{} markup is dropped. The typeset figure loses the JSON braces and the {{...}} placeholder
braces (fancyvrb commandchars); the source keeps them, so the source text is used. {{SKILL_NAME}} and
{{SKILL_DESCRIPTION}} are replaced by the skill's front-matter name and description.
Model: claude-haiku-4-5, temperature 0, one user message, structured output (JSON schema with the five fields of
the prompt's Output Format, all strings), max_tokens 1024. Every completed response is cached in
out/skilltype_cache/ (keyed by a hash of repo + path), so re-running resumes and costs nothing.
Validation: the response must parse as JSON; sub_category_id must be one of the 20 ids; major_category_id must be
the major of that sub-category; names must match the taxonomy (case and whitespace ignored). Anything else is
recorded as invalid with the reason; refusals and API errors that persist after retries as failed.

Usage (WSL env): python skilltype_label.py [--workers 8] [--limit N]   (key from ANTHROPIC_API_KEY or .env)
Outputs (out/): skilltype_labels.parquet (one row per skill), skilltype_label_failures.csv
"""
import argparse
import hashlib
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import anthropic
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
CACHE = OUT / "skilltype_cache"
MODEL = "claude-haiku-4-5"

PROMPT = """Role
You are an expert AI Agent Skill Classifier. Your task is to categorize a given agent skill into a specific taxonomy based on its name and description.

Taxonomy
You must classify the skill into one of the following 6 Major Categories and their corresponding Sub Categories. Read the definitions carefully.

1. Software Engineering
1.1 Code Generation: Skills related to writing source code, generating unit tests, code translation, refactoring, or code completion.
1.2 Debug & Analysis: Skills for finding bugs, static analysis, code explanation, security auditing, or linting.
1.3 Version Control: Skills involving Git, GitHub, GitLab, managing pull requests, commits, or branching.
1.4 Infrastructure: Skills related to DevOps, Python environment, cloud services (AWS/Azure), Docker, Kubernetes, CI/CD pipelines, or server deployment.
2. Information Retrieval
2.1 Web Search: General purpose internet search engines (Google/Bing) for current events, general knowledge, or news.
2.2 Academic Search: Searching specific knowledge bases, encyclopedias (Wikipedia), academic papers (ArXiv), or legal databases.
2.3 Live Data Streams: Fetching real time dynamic data such as stock prices, weather forecasts, traffic status, or sports scores.
3. Productivity Tools
3.1 Team Communication: Tools for messaging (Slack/Discord), emails, calendar scheduling, or meeting management.
3.2 Document Systems: Interactions with documentation tools (Notion/Google Docs), wiki systems, or reading/parsing PDF documents.
3.3 Task Management: Skills for project planning tools (Jira/Trello), to do lists, or issue tracking.
4. Data & Analytics
4.1 Data Processing: ETL tasks, data cleaning, format conversion (JSON to CSV), sorting, filtering, or database querying (SQL).
4.2 Math & Calculation: Performing mathematical operations, using calculators, symbolic math, or complex physics/logic formulas.
4.3 Data Visualization: Generating charts, graphs, plots, or visual reports from data sets.
5. Content Creation
5.1 Image Generation: Creating images from text, editing photos, style transfer, or object removal.
5.2 Text Generation: Creative writing, storytelling, translation between languages, poetry, or marketing copy.
5.3 Audio & Video: Text to Speech, Speech to Text, video editing, music generation, or video analysis.
6. Utilities & Other
6.1 Local File Control: Operations on the local file system such as reading, writing, moving, or deleting files and folders.
6.2 Command Execution: Running shell commands, terminal operations, or monitoring system resources (CPU/RAM).
6.3 Memory & Cognition: Managing conversation history, summarizing long contexts for memory, or storing user preferences.
6.4 Other Utilities: Miscellaneous tools that do not fit elsewhere, such as random number generation, UUID creation, or specific API wrappers.

Constraints
Analyze the Skill Name and Skill Description deeply.
Select exactly ONE Sub Category that best fits the skill.
Output the result in strict JSON format.
Do not output any conversational text.

Input Format
Skill Name: [Name] Skill Description: [Description]

Output Format
{
  "major_category_id": "Number",
  "major_category_name": "String",
  "sub_category_id": "Number.Number",
  "sub_category_name": "String",
  "reasoning": "Brief explanation in English"
}

Task
Input: Skill Name: {{SKILL_NAME}} Skill Description: {{SKILL_DESCRIPTION}}

Output:"""

MAJORS = {"1": "Software Engineering", "2": "Information Retrieval", "3": "Productivity Tools",
          "4": "Data & Analytics", "5": "Content Creation", "6": "Utilities & Other"}
SUBS = {"1.1": "Code Generation", "1.2": "Debug & Analysis", "1.3": "Version Control", "1.4": "Infrastructure",
        "2.1": "Web Search", "2.2": "Academic Search", "2.3": "Live Data Streams",
        "3.1": "Team Communication", "3.2": "Document Systems", "3.3": "Task Management",
        "4.1": "Data Processing", "4.2": "Math & Calculation", "4.3": "Data Visualization",
        "5.1": "Image Generation", "5.2": "Text Generation", "5.3": "Audio & Video",
        "6.1": "Local File Control", "6.2": "Command Execution", "6.3": "Memory & Cognition",
        "6.4": "Other Utilities"}
FIELDS = ["major_category_id", "major_category_name", "sub_category_id", "sub_category_name", "reasoning"]
SCHEMA = {"type": "object", "properties": {f: {"type": "string"} for f in FIELDS}, "required": FIELDS,
          "additionalProperties": False}


def prompt_for(name, description):
    return PROMPT.replace("{{SKILL_NAME}}", name).replace("{{SKILL_DESCRIPTION}}", description)


def cache_path(repo, path):
    return CACHE / (hashlib.sha1(f"{repo}\n{path}".encode("utf-8")).hexdigest() + ".json")


def classify(client, repo, path, name, description):
    """Returns the cached record {status, text, stop_reason, usage} (status 'ok' or 'failed')."""
    cp = cache_path(repo, path)
    if cp.exists():
        return json.loads(cp.read_text(encoding="utf-8"))
    last = None
    for attempt in range(6):
        try:
            r = client.messages.create(
                model=MODEL, max_tokens=1024, temperature=0,
                messages=[{"role": "user", "content": prompt_for(name, description)}],
                output_config={"format": {"type": "json_schema", "schema": SCHEMA}})
            text = "".join(b.text for b in r.content if b.type == "text")
            rec = {"repo_full_name": repo, "path": path, "status": "ok", "stop_reason": r.stop_reason, "text": text,
                   "input_tokens": r.usage.input_tokens, "output_tokens": r.usage.output_tokens, "model": r.model}
            break
        except (anthropic.RateLimitError, anthropic.InternalServerError, anthropic.APIConnectionError) as e:
            last = e
            time.sleep(min(60, 5 * 2 ** attempt))
        except anthropic.BadRequestError as e:  # not retryable; cached so it is reported, not re-sent
            rec = {"repo_full_name": repo, "path": path, "status": "failed", "stop_reason": None,
                   "text": f"BadRequestError: {e.message}"}
            break
    else:
        return {"repo_full_name": repo, "path": path, "status": "failed", "stop_reason": None,
                "text": f"{type(last).__name__}: {last}", "uncached": True}
    cp.write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")
    return rec


def norm(s):
    return " ".join(str(s).split()).casefold()


def validate(rec):
    """Returns (major_id, sub_id, reasoning, problem); problem is None for a valid label."""
    if rec["status"] != "ok":
        return None, None, None, "failed: " + rec["text"][:200]
    if rec.get("stop_reason") not in ("end_turn", "stop_sequence"):
        return None, None, None, f"invalid: stop_reason {rec.get('stop_reason')}"
    try:
        j = json.loads(rec["text"])
    except json.JSONDecodeError:
        return None, None, None, "invalid: not JSON"
    sub, major = str(j.get("sub_category_id", "")).strip(), str(j.get("major_category_id", "")).strip()
    if sub not in SUBS:
        return None, None, j.get("reasoning"), f"invalid: sub_category_id {sub!r}"
    if major != sub.split(".")[0]:
        return None, None, j.get("reasoning"), f"invalid: major_category_id {major!r} does not match {sub}"
    if norm(j.get("sub_category_name", "")) != norm(SUBS[sub]) or norm(j.get("major_category_name", "")) != norm(MAJORS[major]):
        return None, None, j.get("reasoning"), (f"invalid: names {j.get('major_category_name')!r} / "
                                                 f"{j.get('sub_category_name')!r} do not match {sub}")
    return major, sub, j.get("reasoning"), None


def load_key():
    if os.environ.get("ANTHROPIC_API_KEY"):
        return
    env = HERE / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.startswith("ANTHROPIC_API_KEY="):
                os.environ["ANTHROPIC_API_KEY"] = line.split("=", 1)[1].strip().strip('"')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=None, help="label only the first N skills (test run)")
    args = ap.parse_args()
    load_key()
    CACHE.mkdir(exist_ok=True)
    d = pd.read_parquet(OUT / "sample_canonical_v3.parquet", columns=["repo_full_name", "path", "name", "description"])
    if args.limit:
        d = d.head(args.limit)
    client = anthropic.Anthropic(max_retries=2)
    recs, done = [], 0
    with ThreadPoolExecutor(args.workers) as pool:
        futs = [pool.submit(classify, client, r.repo_full_name, r.path, r.name, r.description)
                for r in d.itertuples(index=False)]
        for f in as_completed(futs):
            recs.append(f.result())
            done += 1
            if done % 500 == 0 or done == len(futs):
                print(f"{done:,}/{len(futs):,} skills labelled", flush=True)
    r = pd.DataFrame(recs)
    v = r.apply(validate, axis=1, result_type="expand")
    v.columns = ["major_id", "sub_id", "reasoning", "problem"]
    r = pd.concat([r[["repo_full_name", "path"]], v], axis=1)
    r["major_category"] = r["major_id"].map(MAJORS)
    r["sub_category"] = r["sub_id"].map(SUBS)
    out = d[["repo_full_name", "path", "name", "description"]].merge(r, on=["repo_full_name", "path"], validate="one_to_one")
    out.to_parquet(OUT / "skilltype_labels.parquet", index=False)
    bad = out[out["problem"].notna()]
    bad.to_csv(OUT / "skilltype_label_failures.csv", index=False)
    tok = pd.DataFrame([x for x in recs if "input_tokens" in x])
    print(f"valid labels: {out['problem'].isna().sum():,} of {len(out):,}; failed or invalid: {len(bad):,}")
    if len(tok):
        print(f"tokens: input {tok['input_tokens'].sum():,}, output {tok['output_tokens'].sum():,}")


if __name__ == "__main__":
    main()
