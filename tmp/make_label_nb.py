"""Writes analyze_data/label_skill_types.ipynb (cells as plain strings; no outputs)."""
import json
import sys

CELLS = []


def md(s):
    CELLS.append({"cell_type": "markdown", "metadata": {}, "source": s.strip("\n")})


def code(s):
    CELLS.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s.strip("\n")})


md("""
# Skill-type labelling (Ling et al. taxonomy)

Labels every skill in the v3 sample with the taxonomy of Ling et al. (arXiv 2602.08004): 6 major and 20 sub-categories,
using their Appendix D, Figure 14 classification prompt (`prompts/ling_fig14.txt`) with the skill's name and description.
Run order: cells 1-4, then the pilot (5), then the full run (6), then the validation sheet (7). Cell 8 is for after you
have filled in the sheet. Every response is cached in `out/skilltype_cache.jsonl`, so re-running any cell does not
re-query skills that already have a result.
""")

md("""
## 1. Imports and config

Needs these in `.env` (found by searching up from this folder, e.g. `E:\\MC-2027\\.env`):

```
VULCAN_BASE_URL=https://inference.vulcan.alliancecan.ca/v1
VULCAN_API_KEY=...
```

Packages: pandas, pyarrow, openai, python-dotenv, tqdm, scikit-learn.
""")

code("""
import os
import json
import re
import time
import hashlib
import random
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI, BadRequestError
from tqdm.auto import tqdm

load_dotenv()
_missing = [k for k in ("VULCAN_BASE_URL", "VULCAN_API_KEY") if not os.environ.get(k)]
if _missing:
    raise RuntimeError(f"Missing in .env or environment: {', '.join(_missing)} (see the markdown cell above)")
BASE_URL = os.environ["VULCAN_BASE_URL"]
API_KEY = os.environ["VULCAN_API_KEY"]

# all paths relative to E:\\MC-2027\\analyze_data (the notebook's folder)
HERE = Path.cwd()
if not (HERE / "prompts" / "ling_fig14.txt").exists():
    raise RuntimeError(f"Run this notebook from E:\\\\MC-2027\\\\analyze_data (cwd is {HERE})")
SAMPLE_PATH = HERE / "../out/sample_canonical_v3.parquet"  # the v3 sample lives in the project's out/ folder
PROMPT_PATH = HERE / "prompts/ling_fig14.txt"
OUT_DIR = HERE / "out"
CACHE_PATH = OUT_DIR / "skilltype_cache.jsonl"
MAX_WORKERS = 12
MAX_RETRIES = 5
MAX_TOKENS = 1024
SEED = 2027
PILOT_N = 200

OUT_DIR.mkdir(exist_ok=True)
print("base URL:", BASE_URL)
""")

md("## 2. Client and model list")

code("""
client = OpenAI(base_url=BASE_URL, api_key=API_KEY)
model_ids = sorted(m.id for m in client.models.list())
for m in model_ids:
    print(m)

qwen = [m for m in model_ids if "qwen2.5-32b-instruct" in m.lower()]
PRIMARY_MODEL = qwen[0] if qwen else "gpt-oss-120b"
SECONDARY_MODEL = "gpt-oss-120b" if qwen else None
print(f"\\nPRIMARY_MODEL = {PRIMARY_MODEL}" + ("  (exact match to Ling et al.)" if qwen else "  (no Qwen2.5-32B-Instruct on the server)"))
print(f"SECONDARY_MODEL = {SECONDARY_MODEL}")
""")

md("## 3. Taxonomy and prompt")

code("""
MAJOR_NAMES = {"1": "Software Engineering", "2": "Information Retrieval", "3": "Productivity Tools",
               "4": "Data & Analytics", "5": "Content Creation", "6": "Utilities & Other"}
_SUB_NAMES = {"1.1": "Code Generation", "1.2": "Debug & Analysis", "1.3": "Version Control", "1.4": "Infrastructure",
              "2.1": "Web Search", "2.2": "Academic Search", "2.3": "Live Data Streams",
              "3.1": "Team Communication", "3.2": "Document Systems", "3.3": "Task Management",
              "4.1": "Data Processing", "4.2": "Math & Calculation", "4.3": "Data Visualization",
              "5.1": "Image Generation", "5.2": "Text Generation", "5.3": "Audio & Video",
              "6.1": "Local File Control", "6.2": "Command Execution", "6.3": "Memory & Cognition",
              "6.4": "Other Utilities"}
# sub_id -> (major_id, major_name, sub_name)
TAXONOMY = {sid: (sid.split(".")[0], MAJOR_NAMES[sid.split(".")[0]], name) for sid, name in _SUB_NAMES.items()}
assert len(TAXONOMY) == 20 and len(MAJOR_NAMES) == 6

PROMPT = PROMPT_PATH.read_text(encoding="utf-8")
assert PROMPT.count("SKILL_NAME") == 1 and PROMPT.count("SKILL_DESCRIPTION") == 1
PROMPT_HASH = hashlib.sha256(PROMPT.encode("utf-8")).hexdigest()
print("prompt:", len(PROMPT), "chars; sha256", PROMPT_HASH[:16])
""")

md("## 4. Functions")

code("""
def build_prompt(name, desc):
    name = name if isinstance(name, str) else ""
    desc = desc if isinstance(desc, str) else ""
    return PROMPT.replace("SKILL_NAME", name).replace("SKILL_DESCRIPTION", desc)


def parse(content):
    \"\"\"First {...} object in the output. Valid only if sub_category_id is one of the 20 ids and major_category_id
    is its prefix. Names come from TAXONOMY, not from the model.\"\"\"
    out = {"major_id": None, "major_name": None, "sub_id": None, "sub_name": None, "reasoning": None, "status": "invalid"}
    start = (content or "").find("{")
    if start < 0:
        return out
    try:
        j, _ = json.JSONDecoder().raw_decode(content[start:])
    except json.JSONDecodeError:
        return out
    if not isinstance(j, dict):
        return out
    out["reasoning"] = j.get("reasoning")
    sub, major = str(j.get("sub_category_id", "")).strip(), str(j.get("major_category_id", "")).strip()
    if sub in TAXONOMY and major == TAXONOMY[sub][0]:
        out.update(major_id=major, major_name=TAXONOMY[sub][1], sub_id=sub, sub_name=TAXONOMY[sub][2], status="ok")
    return out


USE_REASONING_EFFORT = True  # set to False the first time the server rejects reasoning_effort


def _call(prompt, model):
    global USE_REASONING_EFFORT
    kw = dict(model=model, messages=[{"role": "user", "content": prompt}], temperature=0, max_tokens=MAX_TOKENS)
    if "gpt-oss" in model and USE_REASONING_EFFORT:
        try:
            return client.chat.completions.create(reasoning_effort="low", **kw)
        except BadRequestError:
            resp = client.chat.completions.create(**kw)  # raises if the request is bad for another reason
            USE_REASONING_EFFORT = False  # rejected only because of reasoning_effort: skip it from now on
            print("server rejected reasoning_effort; continuing without it")
            return resp
    return client.chat.completions.create(**kw)


def classify(name, desc, model):
    \"\"\"One skill. Backoff on errors and rate limits; one extra attempt if the answer does not parse.
    Returns parse() fields + raw_output; status 'error' (with the message) after MAX_RETRIES failed calls.\"\"\"
    prompt = build_prompt(name, desc)
    last_err, invalid_retry_used = "", False
    for attempt in range(MAX_RETRIES):
        try:
            resp = _call(prompt, model)
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
            time.sleep(min(60, 2 ** attempt) + random.random())
            continue
        raw = resp.choices[0].message.content or ""  # final message content only
        res = parse(raw)
        if res["status"] == "invalid" and not invalid_retry_used:
            invalid_retry_used = True
            continue
        return {**res, "raw_output": raw}
    return {"major_id": None, "major_name": None, "sub_id": None, "sub_name": None, "reasoning": None,
            "status": "error", "raw_output": last_err}


# ---- cache: append-only JSONL keyed by (file_sha, model, PROMPT_HASH) ----
_cache_lock = threading.Lock()
CACHE = {}
if CACHE_PATH.exists():
    with open(CACHE_PATH, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                r = json.loads(line)
                CACHE[(r["file_sha"], r["model"], r["prompt_hash"])] = r
print(f"cache: {len(CACHE):,} results loaded from {CACHE_PATH.name}")


def _store(rec):
    with _cache_lock:
        CACHE[(rec["file_sha"], rec["model"], rec["prompt_hash"])] = rec
        with open(CACHE_PATH, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\\n")
            fh.flush()


COLS = ["repo_full_name", "path", "file_sha", "name", "description", "major_id", "major_name", "sub_id", "sub_name",
        "reasoning", "raw_output", "status", "model"]


def run(df, model):
    \"\"\"Labels every row of df with model (skills with the same file_sha share one query). Errors are not cached as
    final: a cached 'error' is re-tried on the next run.\"\"\"
    key = lambda sha: (sha, model, PROMPT_HASH)
    todo = (df.drop_duplicates("file_sha")
              .loc[lambda x: [key(s) not in CACHE or CACHE[key(s)]["status"] == "error" for s in x["file_sha"]]])
    counts = {"ok": 0, "invalid": 0, "error": 0}
    if len(todo):
        with ThreadPoolExecutor(MAX_WORKERS) as pool, tqdm(total=len(todo), desc=model) as bar:
            futs = {pool.submit(classify, r.name, r.description, model): r.file_sha for r in todo.itertuples(index=False)}
            for f in as_completed(futs):
                res = f.result()
                _store({"file_sha": futs[f], "model": model, "prompt_hash": PROMPT_HASH, **res})
                counts[res["status"]] += 1
                bar.set_postfix(counts)
                bar.update(1)
    rows = [{**CACHE[key(s)]} for s in df["file_sha"]]
    lab = pd.DataFrame(rows)[["major_id", "major_name", "sub_id", "sub_name", "reasoning", "raw_output", "status", "model"]]
    out = pd.concat([df[["repo_full_name", "path", "file_sha", "name", "description"]].reset_index(drop=True), lab], axis=1)
    return out[COLS]


def load_sample():
    return pd.read_parquet(SAMPLE_PATH, columns=["repo_full_name", "path", "file_sha", "name", "description"])


def label_distribution(lab):
    ok = lab[lab["status"] == "ok"]
    major = ok.groupby(["major_id", "major_name"]).size().rename("n").reset_index()
    sub = ok.groupby(["sub_id", "sub_name"]).size().rename("n").reset_index()
    for t in (major, sub):
        t["pct"] = (100 * t["n"] / len(ok)).round(1)
    return major, sub
""")

md("""
## 5. Pilot

**Run this first.** Labels `PILOT_N` random skills with `PRIMARY_MODEL` and shows a sample for eyeballing. Only go on
to the full run if the invalid rate is low and the labels look right.
""")

code("""
sample = load_sample()
pilot_df = sample.sample(PILOT_N, random_state=SEED)
t0 = time.time()
n_new = sum((s, PRIMARY_MODEL, PROMPT_HASH) not in CACHE for s in pilot_df["file_sha"].unique())
pilot = run(pilot_df, PRIMARY_MODEL)
elapsed = time.time() - t0

print(pilot["status"].value_counts().to_string())
print(f"invalid rate: {100 * (pilot['status'] == 'invalid').mean():.1f}%; error rate: {100 * (pilot['status'] == 'error').mean():.1f}%")
print(f"seconds per newly queried skill: {elapsed / n_new:.2f}" if n_new else "all pilot skills were cached")
major, sub = label_distribution(pilot)
display(major)
display(sub)
pd.set_option("display.max_colwidth", 200)
display(pilot.sample(10, random_state=SEED)[["name", "description", "sub_id", "sub_name", "major_name", "reasoning"]])
""")

md("""
## 6. Full run

**Only after the pilot looks right.** Labels all skills with `PRIMARY_MODEL` (and `SECONDARY_MODEL` if set) and saves
`out/skilltypes_<model>.parquet`.
""")

code("""
def save_name(model):
    return OUT_DIR / f"skilltypes_{re.sub(r'[^A-Za-z0-9._-]+', '_', model)}.parquet"


def report(lab, seconds):
    print(lab["status"].value_counts().to_string())
    print(f"invalid: {(lab['status'] == 'invalid').sum():,}; error: {(lab['status'] == 'error').sum():,}; "
          f"runtime {seconds / 60:.1f} min")
    major, sub = label_distribution(lab)
    display(major)
    display(sub)


sample = load_sample()
results = {}
for model in [PRIMARY_MODEL] + ([SECONDARY_MODEL] if SECONDARY_MODEL else []):
    t0 = time.time()
    lab = run(sample, model)
    lab.to_parquet(save_name(model), index=False)
    results[model] = lab
    print(f"\\n=== {model} -> {save_name(model).name}")
    report(lab, time.time() - t0)

if SECONDARY_MODEL:
    from sklearn.metrics import cohen_kappa_score
    a, b = results[PRIMARY_MODEL], results[SECONDARY_MODEL]
    both = (a["status"] == "ok") & (b["status"] == "ok")
    a, b = a[both], b[both]
    print(f"\\nagreement on {both.sum():,} skills labelled ok by both models:")
    print(f"  sub-category: {100 * (a['sub_id'] == b['sub_id']).mean():.1f}% exact, "
          f"kappa {cohen_kappa_score(a['sub_id'], b['sub_id']):.3f}")
    print(f"  major category: {100 * (a['major_id'] == b['major_id']).mean():.1f}%, "
          f"kappa {cohen_kappa_score(a['major_id'], b['major_id']):.3f}")
""")

md("""
## 7. Validation sheet

200 skills stratified by the primary model's major category (at least 15 per category where possible, the rest in
proportion to size; seed `SEED`), shuffled. `out/skilltype_validation.csv` has no model labels so you code blind;
`out/skilltype_validation_key.csv` holds them. An existing sheet is never overwritten.
""")

code("""
VAL_PATH = OUT_DIR / "skilltype_validation.csv"
KEY_PATH = OUT_DIR / "skilltype_validation_key.csv"

if VAL_PATH.exists():
    print(f"{VAL_PATH.name} already exists; not overwritten (delete it to draw a new sheet)")
else:
    prim = pd.read_parquet(save_name(PRIMARY_MODEL))
    ok = prim[prim["status"] == "ok"]
    sizes = ok["major_id"].value_counts().sort_index()
    alloc = {m: min(15, int(n)) for m, n in sizes.items()}
    rest = 200 - sum(alloc.values())
    room = {m: int(sizes[m]) - alloc[m] for m in sizes.index}
    share = {m: rest * room[m] / sum(room.values()) for m in sizes.index}
    extra = {m: min(room[m], int(share[m])) for m in sizes.index}
    for m in sorted(sizes.index, key=lambda m: share[m] - int(share[m]), reverse=True):  # largest remainder
        if sum(extra.values()) >= rest:
            break
        if extra[m] < room[m]:
            extra[m] += 1
    picks = pd.concat([ok[ok["major_id"] == m].sample(alloc[m] + extra[m], random_state=SEED) for m in sizes.index])
    picks = picks.sample(frac=1, random_state=SEED).reset_index(drop=True)
    picks.insert(0, "row_id", range(1, len(picks) + 1))

    sheet = picks[["row_id", "name", "description"]].assign(my_major="", my_sub="")
    sheet.to_csv(VAL_PATH, index=False)
    key = picks[["row_id", "repo_full_name", "path", "file_sha", "major_id", "major_name", "sub_id", "sub_name"]]
    key = key.rename(columns={c: f"primary_{c}" for c in ["major_id", "major_name", "sub_id", "sub_name"]})
    if SECONDARY_MODEL:
        sec = pd.read_parquet(save_name(SECONDARY_MODEL))[["repo_full_name", "path", "major_id", "major_name", "sub_id", "sub_name"]]
        sec = sec.rename(columns={c: f"secondary_{c}" for c in ["major_id", "major_name", "sub_id", "sub_name"]})
        key = key.merge(sec, on=["repo_full_name", "path"], how="left")
    key.to_csv(KEY_PATH, index=False)
    print(f"wrote {VAL_PATH.name} ({len(sheet)} rows) and {KEY_PATH.name}")
    print((pd.Series(alloc) + pd.Series(extra)).rename(index=MAJOR_NAMES).to_string())
""")

md("""
## 8. Agreement with my labels

**Run after you have filled in `my_major` and `my_sub` in the sheet.** Codes can be ids (`1`, `1.2`) or names
(`Software Engineering`, `Debug & Analysis`).
""")

code("""
from sklearn.metrics import cohen_kappa_score

_major_by_name = {v.casefold(): k for k, v in MAJOR_NAMES.items()}
_sub_by_name = {v[2].casefold(): k for k, v in TAXONOMY.items()}


def to_id(x, by_name):
    s = str(x).strip()
    return s if s in by_name.values() else by_name.get(s.casefold())


val = pd.read_csv(VAL_PATH, dtype=str).merge(pd.read_csv(KEY_PATH, dtype=str), on="row_id")
val["my_major_id"] = val["my_major"].map(lambda x: to_id(x, _major_by_name))
val["my_sub_id"] = val["my_sub"].map(lambda x: to_id(x, _sub_by_name))
coded = val[val["my_major_id"].notna()]
print(f"coded rows: {len(coded)} of {len(val)}")

for who in ["primary"] + (["secondary"] if f"secondary_sub_id" in val else []):
    for level, mine, theirs in [("major", "my_major_id", f"{who}_major_id"), ("sub", "my_sub_id", f"{who}_sub_id")]:
        x = coded[coded[mine].notna() & coded[theirs].notna()]
        print(f"{who} vs me, {level}: n {len(x)}, agreement {100 * (x[mine] == x[theirs]).mean():.1f}%, "
              f"kappa {cohen_kappa_score(x[mine], x[theirs]):.3f}")

print("\\nconfusion matrix, major category (rows = me, columns = primary model):")
display(pd.crosstab(coded["my_major_id"].map(MAJOR_NAMES), coded["primary_major_id"].map(MAJOR_NAMES), margins=True))
""")

nb = {"cells": CELLS, "metadata": {"language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
for i, c in enumerate(nb["cells"]):
    c["id"] = f"cell-{i:02d}"
    c["source"] = c["source"].splitlines(keepends=True)
json.dump(nb, open(sys.argv[1], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("cells:", len(CELLS))
