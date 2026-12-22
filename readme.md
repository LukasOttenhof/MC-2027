# Does Naturalness Matter for Agent Skills?

This directory contains the code and data needed to reproduce the results of "Do Natural Agent Skills Spread or Perform Better?".

The results in the paper can be checked from the saved notebook outputs and the files in `analyze_data/out/`, without re-running anything. Each notebook is run from the `analyze_data/` folder, and the files below should be run in the listed order.

## Execution Order Overview

1. Naturalness
2. Skill Categories
3. Spread of Skills (RQ1)
4. Skill Performance (RQ2)

## Setup

- **Python:** Python 3.13 with `pip install -r requirements.txt`.
- **GitSkills:** the `agent_skills_release.db` database (Destefanis et al., arXiv:2608.10906; v1.0.0, doi:10.5281/zenodo.21875637), in `data/` or at the path set by `GITSKILLS_DB` in `.env`. Download it with `python analyze_data/download_git_skills.py` (44.4 GB; resumable, and checked against the Zenodo MD5 checksum).
- **KenLM:** runs in WSL (`Ubuntu-24.04`) through `run_wsl.sh`, which uses a micromamba environment named `skills` with KenLM (`lmplz`, `build_binary`, and the `kenlm` Python module).
- **Keys:** copy `.env.example` to `.env`. Labelling needs an OpenAI-compatible endpoint serving gpt-oss-120b; RQ2 needs a Claude Code subscription token.
- **SWE-Skills-Bench (RQ2 only):** clone it into `swe-skills-bench/`, check out commit `4d3450d9216a590a8726fcb3604b5143daca776b`, and apply `analyze_data/swe_skills_bench_rq2.patch`. The patch lets the harness install our skill in place of the benchmark's own and fixes the task Docker images. RQ2 also needs Docker and the Claude Code CLI.

## 1. Naturalness

### 1a. naturalness.ipynb
Filters the GitSkills skills (representative copies, non-fork repositories with at least 10 stars, English), removes exact and near duplicates, and scores each skill's body with KenLM n-gram models of order 1 to 5 over 100 random 90/10 splits. Writes `out/naturalness_skills.csv`.

### 1b. kenlm_wsl.py
Trains and scores one KenLM model inside WSL. Called by `naturalness.ipynb`.

## 2. Skill Categories

### 2a. label_skill_types.ipynb
Labels each skill with the Ling et al. taxonomy using gpt-oss-120b and the prompt in `prompts/ling_fig14.txt`. Labels, with each raw model answer, are saved to `out/skilltypes_gpt-oss-120b.parquet`; when the notebook runs, responses are also cached in `out/skilltype_cache.jsonl` (not shipped).

### 2b. manual_verification_taxonomy.py
Terminal tool for the manual check of the category labels. The answers for the 100 checked skills are in `out/manual_verification.csv`.

## 3. Spread of Skills (RQ1)

### 3a. RQ1.ipynb
Computes exact and near-copy spread for each skill against all 3,742,828 SKILL.md files in GitSkills, then tests its association with cross-entropy (Spearman, partial Spearman controlling for the first-commit date, and Mann-Whitney U), overall and per category (Table I). Writes `out/spread_current_all_copies.csv` and `out/rq1_*.csv`.

## 4. Skill Performance (RQ2)

### 4a. RQ2.ipynb
Selects a natural and an unnatural skill for each SWE-Skills-Bench task (embedding search, then Claude Haiku 5.5 usefulness ratings), runs Claude Code with no skill, the natural skill and the unnatural skill five times each, and compares task scores and tokens with Wilcoxon signed-rank tests on the per-task means (Table II).

To reproduce the RQ2 results without re-running the experiment, run the setup cell, the two cells under "Skills: CE + text", and the Analysis cell (the last cell). This needs only the GitSkills database and an empty `swe-skills-bench/` folder in the repo root (the setup cell checks for it; create it with `mkdir swe-skills-bench` if you have not cloned the benchmark). Docker, the benchmark and a Claude Code token are needed only to repeat the skill selection or the agent runs.

Outputs in `out/`:
- `eval_skills_pool.parquet` and `eval_skills_emb.npz`: the skill pool and its embeddings, rebuilt from the GitSkills database when the notebook runs.
- `eval_skills_judge.jsonl`: the cached usefulness ratings.
- `eval_skills_picks.csv`: the two skills picked for each of the 53 tasks.
- `eval_skills_runs/results.csv`: one row per run (53 tasks x 3 conditions x 5 runs = 795 runs), with the task score, tokens and time of each run.
- `eval_skills_stats.csv`: the paired tests.

The runs are resumable: a finished (task, condition, run) in `results.csv` is skipped. The 795 runs took about 42 hours.

### 4b. compare_benchmark_scores.ipynb
Checks that we used the benchmark as its authors intended: compares our no-skill scores with the authors' Claude Code + Claude Haiku 4.5 no-skill scores on the 53 shared tasks. `out/claude__haiku-4-5_cells.csv` is copied from the SWE-Skills-Bench repository (`results/final_results/`, commit `4d3450d`, MIT license). This is used to ensure our no skill task scores are in line with the origional paper.


