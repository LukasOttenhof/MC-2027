# On the Naturalness of Agent Skills: replication package

Code, intermediate data and results for the paper *On the Naturalness of Agent Skills*.

- **RQ1:** do more natural skills (lower n-gram cross-entropy) spread to more GitHub repositories?
- **RQ2:** do more natural skills improve Claude Code's performance on SWE-Skills-Bench tasks?

Every result in the paper can be checked from the saved outputs in `analyze_data/out/` and the saved notebook outputs, without re-running anything. Re-running everything needs the GitSkills database, WSL with KenLM, Docker, and a Claude Code subscription (see below).

## Repository layout

```
readme.md                 this file
requirements.txt          Python packages (Windows side)
.env.example              settings and keys the notebooks read from .env
run_wsl.sh                runs a command inside the WSL "skills" environment (used for KenLM)
analyze_data/
  naturalness.ipynb       dataset filtering, deduplication, n-gram training and scoring  -> out/naturalness_skills.csv
  kenlm_wsl.py            trains and scores one KenLM model per split (called from naturalness.ipynb through WSL)
  label_skill_types.ipynb Ling et al. category labels with gpt-oss-120b                  -> out/skilltypes_gpt-oss-120b.parquet
  RQ1.ipynb               exact and near-copy spread, Spearman / Mann-Whitney tests     -> out/rq1_*.csv, Table I
  RQ2.ipynb               skill selection, agent runs, analysis                          -> out/eval_skills_*, Table II
  manual_verification_taxonomy.py  terminal tool for the manual check of the category labels
  prompts/ling_fig14.txt  labelling prompt (Ling et al., Fig. 14)
  swe_skills_bench_rq2.patch  changes to SWE-Skills-Bench needed for the RQ2 runs
  out/                    all intermediate data and results (see below)
```

## Results in the paper and where they come from

| Paper | Source |
|---|---|
| Dataset counts (35,261 -> 31,368 -> 30,298 skills, 6,243 repos), CE by n-gram order | `naturalness.ipynb` outputs |
| Category labels; manual check (98/100 correct) | `label_skill_types.ipynb`, `out/manual_verification.csv` (first 100 rows are the checked sample) |
| RQ1 spread percentages, medians, r, rho, Table I | `RQ1.ipynb` outputs, `out/rq1_spread_tests.csv`, `out/rq1_spread_tests_by_category.csv` |
| RQ2 skill selection (53 of 95 tasks), CE / length of the picked skills | `RQ2.ipynb` outputs, `out/eval_skills_picks.csv` |
| Table II, Wilcoxon / Holm tests for pass rate, tokens and time | `RQ2.ipynb` analysis cell, `out/eval_skills_runs/results.csv`, `out/eval_skills_stats.csv` |
| Judge usefulness rates (6.7% vs 3.0%) and chi-square test | `RQ2.ipynb` (cells after "Relevant skills per task"), `out/eval_skills_judge.jsonl` |

## Data in `analyze_data/out/`

| File | Contents |
|---|---|
| `naturalness_skills.csv` | per skill and n-gram order (1-5): mean cross-entropy (bits/token) over its test splits, its std, number of scores, token count |
| `skilltype_cache.jsonl` | every raw gpt-oss-120b labelling response, keyed by (file_sha, model, prompt hash) |
| `skilltypes_gpt-oss-120b.parquet` | parsed major and sub category per skill |
| `manual_verification.csv` | manual check of the category labels (`correct` = y/n) |
| `spread_current_all_copies.csv` | exact and near-copy spread per skill (number of other repositories) |
| `rq1_spread_tests*.csv` | RQ1 test results, overall and per category |
| `eval_skills_pool.parquet` | the 27,714 skills eligible for RQ2 (100-5,000 tokens, with name and description), with text and CE |
| `eval_skills_emb.npz` | BAAI/bge-m3 embeddings of the pool |
| `eval_skills_judge.jsonl` | every Claude Haiku 5.5 relevance judgement (score 1-5 and its one-sentence reason) |
| `eval_skills_picks.csv` | the natural and unnatural skill picked for each of the 53 tasks |
| `eval_skills_runs/results.csv` | one row per run (159 = 53 tasks x 3 conditions): tests passed, score, tokens, time |
| `eval_skills_runs/<task>/<condition>/rep0/` | per run: harness logs, hidden-test report, and the Claude Code session transcripts (`trajectory/`, the source of the token counts) |
| `eval_skills_runs/skills/` | the skill files as installed for each run (copied from public GitHub repositories; each keeps its own license) |
| `eval_skills_stats.csv` | RQ2 paired tests |

Token counts are summed from `message.usage` of the assistant messages in the session transcripts (each message id counted once): input + output + cache read + cache creation tokens.

## Setup

### 1. Data

- **GitSkills** (Destefanis et al., arXiv:2608.10906): download the release database `agent_skills_release.db` and either put it in `data/` in the repo root or set `GITSKILLS_DB` in `.env` to its path.
- **SWE-Skills-Bench** (Han et al., arXiv:2603.15401), only for re-running RQ2:
  ```
  git clone https://github.com/ControllableModel/SWE-Skills-Bench swe-skills-bench
  cd swe-skills-bench
  git checkout 4d3450d9216a590a8726fcb3604b5143daca776b
  git apply ../analyze_data/swe_skills_bench_rq2.patch
  ```
  The patch changes 12 files.
  - **Dockerfiles (9):** the task images run as the `dev` user. Their main process is a plain shell, because the base image's command ran `sudo claude update` and then exited, which stopped the container mid-run. The `pytorch` image also clears the base image's `ENTRYPOINT`. The `node-ext` image adds `python` → `python3` and `pnpm` 10.30.2, which its hidden tests need. Claude Code 2.1.168 is already pinned in the upstream Dockerfiles.
  - **Harness (3 files, 4 edits):** `SWE_SKILL_DIR` (the skill folder to install) and `SWE_SKILL_INVOKE_NAME` (its name and `/name` slash command) let a run install a skill other than the benchmark's own. With both unset, the harness behaves as upstream. Two fixes make the installed skill readable in the container: the copied file is named after its destination (`SKILL.md`), and `~/.claude` is owned by `dev`. `RQ2.ipynb` applies these four harness edits itself if they are missing.

### 2. Python (Windows side)

Python 3.13 with `pip install -r requirements.txt`. The notebooks were run on Windows 11; run each notebook with `analyze_data/` as the working directory (all paths are relative to the repo root).

### 3. KenLM (WSL)

KenLM's `lmplz` only runs on Linux, so `naturalness.ipynb` trains and scores each model in WSL (`Ubuntu-24.04`) through `run_wsl.sh`, which expects a micromamba environment named `skills` in `~/micromamba/envs/skills` with Python 3.12, the KenLM binaries (`lmplz`, `build_binary`) and the `kenlm` Python module (0.2.0), plus pandas. Any Linux install of KenLM works if `run_wsl.sh` puts it on `PATH`.

### 4. Keys (`.env`)

Copy `.env.example` to `.env` and fill in what you need:
- `VULCAN_BASE_URL`, `VULCAN_API_KEY`: an OpenAI-compatible endpoint serving `openai/gpt-oss-120b` (labelling only).
- `CLAUDE_CODE_OAUTH_TOKEN`: a Claude Code subscription token (`claude setup-token`) for the RQ2 runs and the judge. The notebook refuses to run if an `ANTHROPIC_*` key or base URL is set.

### 5. RQ2 only

Docker, the Claude Code CLI on the host (`npm install -g @anthropic-ai/claude-code`, used for the judge), and a CUDA GPU for the bge-m3 embeddings (CPU works, slowly). `RQ2.ipynb` builds the task images it needs (`BUILD_IMAGES = True`).

## Running

Run the notebooks top to bottom, in this order:

1. `naturalness.ipynb`: the slowest step (5 n-gram orders x 100 splits, each a KenLM train and score).
2. `label_skill_types.ipynb`: responses are cached in `out/skilltype_cache.jsonl`, so a re-run with the cache makes no model calls.
3. `RQ1.ipynb`: builds a MinHash index over all 3.7M SKILL.md files in GitSkills for near-copy spread.
4. `RQ2.ipynb`: the skill pool, embeddings and judge scores are cached in `out/`, so these steps make no model calls (one judge call failed in the original run and is not cached; a re-run retries it). The runs are resumable: a (task, condition) already in `results.csv` is skipped, so with the shipped `results.csv` only the analysis re-runs. The 159 runs in the paper took about 8.5 hours of wall time, run one at a time.

`python manual_verification_taxonomy.py` (from `analyze_data/`) repeats the manual label check; it reuses the saved sample and answers.

## Notes

- Claude Haiku 5.5 has no temperature setting, so a fresh judge or agent run will not reproduce the scores exactly; the cached judgements and the saved transcripts are the ones used in the paper.
- Seeds: 42 for the n-gram splits and the RQ1 bootstraps; 2027 for RQ2 (task sampling and selection), the labelling notebook and the manual-check sample.
