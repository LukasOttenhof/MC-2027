# Naturalness of agent skills: results and methods summary

Snapshot of the final analysis (December 2026). All numbers come from the notebook outputs in `analyze_data/`:
`naturalness.ipynb`, `naturalness_correlation_spread.ipynb`, `naturalness_correlation_edits.ipynb`, `eval_skills.ipynb`.
Output files are in `analyze_data/out/`.

---

## 1. One-paragraph summary

We measured how *natural* (predictable to an n-gram language model) the text of agent skill files (SKILL.md) is, and
asked whether naturalness relates to (RQ1) how far a skill spreads to other repositories, (RQ2) whether and how
often it is edited after creation, and (RQ3) whether it helps a coding agent solve tasks. **Natural skills spread slightly
more, but naturalness is not related to maintenance and makes no difference to agent task success.** Skills of either
kind, even ones an LLM judge rated relevant, did not improve the agent's hidden-test scores. They only added cost.
Message: *natural-sounding skills travel a bit further, but they are not better skills.*

---

## 2. Main results

### 2.1 Data after filtering

| Step | Current versions (`naturalness_skills.csv`) | First versions (`naturalness_og_skills.csv`) |
|---|---|---|
| Input (non-empty body) | 35,261 | 34,486 |
| After removing non-English | 31,368 (−3,893) | 30,686 (−3,800) |
| After removing exact duplicates | 31,148 (−220) | 30,209 (−477) |
| After removing near duplicates | 30,298 (−850) | 29,506 (−703) |
| Scored (final) | **30,298** in 6,243 repos | **29,503** in 6,128 repos |
| Cross-entropy, mean / median / SD (bits/token, n = 5) | 6.05 / 6.14 / 1.24 | 6.05 / 6.14 / 1.25 |
| Agent-authored (first commit) | 10,347 (34.2%) | 10,000 (33.9%) |

- Non-English removed, current versions: Chinese 1,859; Japanese 549; Korean 383; Russian 307; Portuguese 214;
  English with >5% non-Latin letters 185; Spanish 162; French 71; German 45; Polish 39; others.
- Near-duplicate pairs, current versions: 862 pairs with 5-gram Jaccard ≥ 0.8; of those, 850 also have edit similarity > 0.8.
- 3 first-version documents passed dedup but had no scorable tokens: 29,506 → 29,503.

**Sanity check on deduplication** (old CSV, duplicates kept, vs the new one):
- Skills in both CSVs keep almost the same scores: median CE 6.143 → 6.136, Spearman between old and new scores 0.971.
- The 4,963 dropped skills were a mix of two groups:
  - non-English skills, with high CE;
  - duplicates, with suspiciously low CE: 15% had CE < 3, compared with 3% of kept skills. That is train/test leakage.

  Removing them took out artificial scores in both directions and did not change the ranking of the rest.

### 2.2 RQ1: naturalness and spread (current versions, n = 5)

- **Spread measures:** the number of *other* repositories holding an exact copy (same git blob) or a near copy
  (MinHash Jaccard ≥ 0.8) of the skill.
- **Distribution:** both measures have median 0 and 90th percentile 2. The maximum is 137 (exact) and 592 (near).
- **Share that spread:** 23.2% of skills have exact copies elsewhere and 21.6% have near copies.
- **Agreement between measures:** Spearman(exact, near) = 0.39.

| Measure | n | Skills that spread | Median CE, spread | Median CE, never spread | Spearman ρ [95% CI] | Rank-biserial r [95% CI] | AUC | p (Holm) |
|---|---|---|---|---|---|---|---|---|
| Near spread | 30,297 | 6,547 | 5.99 | 6.17 | −0.070 [−0.081, −0.057] | −0.097 [−0.113, −0.081] | 0.452 | < 0.001 |
| Exact spread | 30,297 | 7,043 | 6.00 | 6.18 | −0.061 [−0.072, −0.049] | −0.096 [−0.112, −0.081] | 0.452 | < 0.001 |

**Reading:**
- Negative values mean more natural skills (lower CE) spread more.
- The result is consistent and significant, but **small**: if you pick a skill that spread and one that did not, the
  one that spread is the more natural of the two about 55% of the time.

**By skill category** (Ling et al. taxonomy; Spearman ρ with Holm-adjusted p across all 12 rows):

| Category | n | ρ, near spread | p (Holm) | ρ, exact spread | p (Holm) |
|---|---|---|---|---|---|
| Software Engineering | 17,754 | −0.093 | < 0.001 | −0.049 | < 0.001 |
| Productivity Tools | 3,556 | **−0.198** | < 0.001 | −0.059 | 0.002 |
| Utilities & Other | 3,265 | −0.033 | 0.18 | −0.071 | < 0.001 |
| Content Creation | 2,394 | −0.080 | 0.001 | −0.138 | < 0.001 |
| Data & Analytics | 2,272 | −0.022 | 0.58 | −0.113 | < 0.001 |
| Information Retrieval | 1,009 | 0.007 | 0.83 | −0.088 | 0.020 |

- **Exact spread:** significant and negative in all 6 categories.
- **Near spread:** mixed.
  - Strongest in Productivity Tools: median CE 5.56 for skills that spread vs 6.08 for skills that never spread.
  - Null in Data & Analytics, Information Retrieval and Utilities & Other.
- The direction never reverses where an effect is significant.
- 30,250 of 30,297 skills have a category label.

### 2.3 RQ2: naturalness of the first version and later editing (n = 5)

- **Sample:** skills at least 60 days old at the end of collection: **20,177** in 4,530 repos.
- **Edited:** 10,246 (50.8%), meaning more than one commit.
- **Predictor:** z_body_ce, the cross-entropy of the *first* version divided by its SD. An odds or rate ratio above 1
  means less natural skills are edited more.

| Model | Term | Ratio | 95% CI | p | p (Holm) |
|---|---|---|---|---|---|
| A: edited at all (logistic, odds ratio) | z_body_ce | **0.95** | 0.82–1.10 | 0.48 | 0.96 |
| B: number of edits among edited skills (zero-truncated NB, rate ratio) | z_body_ce | **0.99** | 0.92–1.07 | 0.87 | 0.96 |

Controls in the same models, for context:

| Control | Model A (OR) | Model B (RR) |
|---|---|---|
| Agent-authored | 1.24 [0.98, 1.58], p = 0.08 | 0.98, p = 0.82 |
| log tokens (length) | 1.17 [1.09, 1.26], p < 0.001 | 1.30 [1.21, 1.41], p < 0.001 |
| log stars | 1.03, p = 0.39 | 0.95, p = 0.22 |
| has scripts | 1.18, p = 0.20 | 1.22, p = 0.053 |
| log repo age | 0.91, p = 0.085 | 0.83, p = 0.001 |
| log days since last push | 0.60 [0.53, 0.67], p < 0.001 | 0.65 [0.60, 0.71], p < 0.001 |
| log skill age (A only; offset in B) | 2.40 [1.66, 3.46], p < 0.001 | n/a |

**Agent × naturalness interaction:** null in both models.
- Model A: OR for z_body_ce:agent = 0.92 [0.72, 1.17], p = 0.51.
- Model B: RR = 0.93 [0.80, 1.07], p = 0.29.

**Editing by CE quartile (descriptive):**

| Quartile | CE range | % edited | Median edits if edited | Share of fix commits if edited |
|---|---|---|---|---|
| Q1 (most natural) | 0.97–5.20 | 53.1 | 2 | 0.45 |
| Q2 | 5.20–5.96 | 52.5 | 2 | 0.44 |
| Q3 | 5.96–6.68 | 51.3 | 2 | 0.45 |
| Q4 (least natural) | 6.68–16.23 | 46.2 | 2 | 0.46 |

- The raw gap between Q1 and Q4 (53% vs 46%) disappears once length, age and repo activity are controlled for.
- "Fix" means the last commit message matches `fix|bug|typo|correct|patch`.

**Skill category in the edits models:**
- Adding category does not change the CE effect: it stays between 0.96 and 1.02 and is never significant.
- Category itself:
  - **Major categories:** joint Wald test p = 0.37 (A) and 0.071 (B).
  - **Sub-categories:** joint Wald test p = 0.009 (A) and 0.002 (B). Version Control, Infrastructure and Task
    Management skills are edited more. This is an effect of skill type, not of naturalness.
- **Separate models within each category:** a few CE effects have p < 0.05 on their own, but **none survive Holm
  correction**, and their directions conflict (Information Retrieval OR 1.47; Productivity Tools OR 0.81; Content
  Creation OR 0.84). Treat them as noise.

**Result:** the naturalness of the first version does not predict maintenance. The old analysis (n = 3, duplicates
included) reached the same conclusion.

### 2.4 RQ3: does naturalness change how much a skill helps an agent? (eval)

- **Setup:** 53 SWE-Skills-Bench tasks × 3 conditions = 159 runs, all finished (status ok, no timeouts).
- **Skill loading:** the skill was loaded in 100% of natural and unnatural runs, with no load errors.

**Selected skills:**

| | Natural | Unnatural |
|---|---|---|
| Median CE | 5.19 | 7.01 |
| Median judge relevance | 3 | 3 |
| Median embedding similarity | 0.675 | 0.677 |
| Distinct skills | 44 | 45 |

- Median CE gap per task (unnatural − natural): 1.75 bits/token.

**Outcomes, means per condition:**

| Condition | Hidden-test pass rate (mean) | Fully solved | Total tokens (mean) | Agent time, s (mean) |
|---|---|---|---|---|
| No skill | 0.714 | 32.1% | 1.32 M | 169.5 |
| Natural | 0.710 | 34.0% | 1.32 M | 169.0 |
| Unnatural | 0.715 | 34.0% | 1.41 M | 172.1 |

**Paired tests by task** (n = 53; median paired difference with 95% bootstrap CI; Wilcoxon signed-rank with `zsplit`;
matched-pairs rank-biserial; Holm within each measure):

| Measure | Comparison | Median diff [95% CI] | Rank-biserial | p | p (Holm) |
|---|---|---|---|---|---|
| Pass rate | natural − no skill | 0 [0, 0] | −0.14 | 0.64 | 1.00 |
| Pass rate | unnatural − no skill | 0 [0, 0] | 0.33 | 0.62 | 1.00 |
| Pass rate | unnatural − natural | 0 [0, 0] | 1.00* | 0.31 | 0.93 |
| Total tokens | natural − no skill | +122k [+8k, +194k] | 0.26 | 0.097 | 0.19 |
| Total tokens | unnatural − no skill | +120k [+33k, +294k] | 0.39 | 0.014 | **0.043** |
| Total tokens | unnatural − natural | +36k [−88k, +128k] | 0.05 | 0.77 | 0.77 |
| Agent time (s) | natural − no skill | +15.7 [+4.7, +23.4] | 0.47 | 0.003 | **0.010** |
| Agent time (s) | unnatural − no skill | +10.5 [−2.3, +20.5] | 0.26 | 0.099 | 0.20 |
| Agent time (s) | unnatural − natural | +0.5 [−12.9, +6.6] | −0.09 | 0.56 | 0.56 |

\* Only 4 tasks differ between natural and unnatural, and all 4 favour unnatural, by small amounts: rag-implementation
−0.125, pytest-plugin −0.046, vector-index −0.040, mcp-builder −0.029. The rank-biserial of 1.0 rests on those 4 tasks.

**Other findings:**
- **45 of 53 tasks score exactly the same in all three conditions.**
  - 16 tasks are solved in every condition and 2 fail in every condition.
  - 36 of 53 tasks are *not* fully solved without a skill, so this is **not a ceiling effect**: there was room to
    improve and the skills did not use it.
- **CE gap vs score difference** (unnatural − natural): Spearman ρ = 0.19, p = 0.17.
- **Judge relevance vs benefit:**
  - 94 of the 106 picked skills were rated 3, "somewhat useful", the lowest passing score. Ten were rated 4 and two
    were rated 5.
  - The 12 skills rated 4 or 5 did not help either: mean score change vs no skill was 0.00.
- **Retrieval/judge asymmetry:** of the 9,500 judged (task, skill) pairs, natural-half skills were judged useful
  (≥ 3) **320 times vs 142** for unnatural-half skills.
  - Overall judge scores: 1 = 6,146; 2 = 2,891; 3 = 397; 4 = 63; 5 = 2; 1 failed.
  - The judge, or the pool, finds natural skills relevant more often, even though using them does not help more.
  - 42 of 95 tasks could not be paired: 20 had no useful natural skill, 33 had no useful unnatural skill, 13 had
    neither.

**Result:**
- Naturalness makes no detectable difference to whether the agent solves the task.
- Adding any retrieved skill, even one the judge rated relevant, does not improve success and costs extra tokens and
  time: about +120k tokens (median) and +10–16 s.
- Most of the extra tokens are the skill text being re-read as cached context on each turn. Total tokens = input +
  output + cache read + cache creation.

### 2.5 Combined message for the paper

| | Related to naturalness? |
|---|---|
| Spread (copied to other repos) | Yes: small, consistent effect (ρ ≈ −0.07; AUC 0.45) |
| Maintenance (edited, number of edits) | No (OR 0.95, RR 0.99, tight CIs) |
| Agent task success | No (45 of 53 ties; no paired difference) |
| Agent cost | Not by naturalness; any skill adds tokens and time |

Natural-sounding skills are copied slightly more often, but neither surface naturalness nor LLM-judged relevance
predicts whether a skill actually helps. The signals people and LLMs can see on the surface come apart from real usefulness.

---

## 3. Methodology (complete)

### 3.1 Data source and sample

- **Dataset:** the skills database `agent_skills_release.db`, the GitSkills release. (TODO: citation.) It holds GitHub
  repositories with agent artifacts, plus per-file commit history. Collection end: **2026-07-23**.
- **Skill filter**, the same in every notebook:
  - `filename = 'SKILL.md'`;
  - `dedup_primary = 1`: the database's representative copy of each file;
  - `frontmatter_valid = 1`;
  - `location_class = 'canonical'`: the file sits in a standard skills location;
  - `history_fetched = 1` and `commit_count ≥ 1`;
  - repository has **≥ 10 stars** and is **not a fork**.
- **Text analysed:** the **body** only. The YAML front matter (`--- ... ---`) is stripped, and skills with an empty
  body are dropped.
- **Two versions of each skill:**
  - **Current version:** the SKILL.md content in the database, identified by (repo, path, file_sha). Used for RQ1 and RQ3.
  - **First version:** the file text at the **oldest commit of its path**, mined from the GitHub REST API (list commits
    for the path, 100 per page, last page = oldest commit, then raw file content at that SHA). Used for RQ2, so that
    naturalness is measured *before* the edits it is meant to predict.
    - 34,490 skills were mined successfully and 776 failed. 34,486 had a non-empty body.
    - `rename_mismatch` flags skills whose oldest commit on the current path is more than 1 day from the skill's
      first commit date; the file was probably renamed or moved. These are kept, and the flag is available for a
      robustness check.

### 3.2 Language filter

- **Why:** non-English text (for example Chinese characters) would look unnatural to an English-dominated model just
  because of its language.
- **Detector:** lingua (`LanguageDetectorBuilder.from_all_languages()`, preloaded models). It runs on the **prose only**:
  fenced code blocks, inline code and URLs are removed, and the first 3,000 characters are used.
- **Kept if:** the language is detected as English (or undetermined) **and** at most **5%** of letters are non-Latin.
  The second rule catches English skills with large embedded non-Latin passages.

### 3.3 Deduplication (before any n-gram model)

- **Why:** duplicates inflate naturalness. If two copies of the same text exist, one often lands in the training split
  and the other in the test split, so the model has effectively seen the test document. Allamanis (2019), *The adverse
  effects of code duplication in machine learning models of code*, shows this effect for code.
- **Tokenisation for dedup:** identical to the language model's: lowercased word and punctuation tokens.
- **1. Exact duplicates:** documents with an identical token sequence. The first copy is kept.
- **2. Near duplicates:** NearDup from **Lee et al. (2022)**, *Deduplicating Training Data Makes Language Models Better*
  (Sec. 4.2 and App. A).
  - Each document is represented by its **set of token 5-grams**.
  - Two documents are near duplicates if **both** hold:
    - **Jaccard** similarity of their 5-gram sets ≥ **0.8**: |A ∩ B| / |A ∪ B|;
    - **edit similarity** over token sequences > **0.8**: 1 − Levenshtein(x, y) / max(|x|, |y|).
  - **Difference from Lee et al.:** Lee et al. find candidate pairs with MinHash LSH. Here **all pairs are compared
    exactly**, so there are no missed or false candidates.
    - Shared 5-gram counts come from a sparse document × 5-gram matrix multiplied by its transpose, block by block.
    - Pairs whose 5-gram set sizes make Jaccard ≥ 0.8 impossible are skipped.
    - Edit distance uses rapidfuzz.
  - Near-duplicate pairs are joined into **clusters (connected components, union-find)**, and **one document per
    cluster** is kept (the first). Clustering assumes transitivity, as Allamanis (2019) does.
  - Documents with fewer than 5 tokens have no 5-grams and are kept.
- **Why 5-grams rather than whole documents:** Jaccard needs a set of elements. Overlapping 5-grams capture word
  order and local phrasing, so two texts that only share vocabulary are not flagged as duplicates.

### 3.4 Naturalness (cross-entropy)

- **Model:** **KenLM** n-gram model with **modified Kneser-Ney smoothing**, interpolated with lower orders.
  - Built with `lmplz --discount_fallback` and scored with the KenLM Python module.
  - **Order n = 5.** Interpolated Kneser-Ney already backs off to orders 4–1, so separate lower-order models are not needed.
- **Tokens:** lowercased words and punctuation (`\w+|[^\w\s]`).
  - Each non-empty line is a sentence, scored with a start-of-sentence token and without an end-of-sentence token.
  - `n_words` in the output is the number of tokens.
- **Cross-validation:**
  - **100 random 90/10 splits** (scikit-learn `ShuffleSplit`, `random_state = 42`), run separately for the current and
    first-version corpora.
  - For each split, a model is trained on 90% of the documents and every document in the 10% is scored.
  - A document's **cross-entropy** = −(1/N) Σ log₂ P(token | context), in **bits per token**. **Lower = more natural.**
  - Each document is tested in about 10 splits, and its final score is the **mean** over those splits (the SD is also saved).
- **Outputs:** `naturalness_skills.csv` (current) and `naturalness_og_skills.csv` (first versions).

### 3.5 Covariates

- **Agent-authored:** the skill's first commit is attributed to a coding agent if any of these holds:
  - a `Co-authored-by` trailer names an assistant (Claude, Anthropic, Copilot, Cursor, Codex, OpenAI, Devin, Gemini,
    Jules, Aider, Windsurf, Cline, Amp);
  - the author login is a known agent bot (for example `copilot-swe-agent[bot]`, `claude[bot]`, `cursor[bot]`, …);
  - the commit message contains a marker: "Made-with: Cursor", a `claude.ai/code/session` link, or "Generated with
    Claude Code".
- **Other covariates:** skill age, repo age and days since the repo's last push, all measured to the collection end;
  stars; `has_scripts` (the skill folder contains scripts); length in tokens.
- **Skill type:** the taxonomy of **Ling et al. (arXiv 2602.08004)**: 6 major and 20 sub-categories.
  - Labels come from their Appendix D, Figure 14 classification prompt, applied to the skill's name and description.
  - **gpt-oss-120b** was used (via the Alliance Canada inference server), because Qwen2.5-32B-Instruct, the model
    Ling et al. used, was not available.
  - Categories with fewer than 500 skills are merged into "Other". (TODO: report the manual label validation if it was done.)

### 3.6 RQ1 analysis: spread

- **Unit:** current versions with a naturalness score (30,297; one skill with a missing date is excluded).
- **Exact spread:** the number of *other* repositories containing any file with the same git blob SHA as the skill
  (across the whole database).
- **Near spread:** the number of *other* repositories containing a SKILL.md with estimated Jaccard ≥ 0.8.
  - Uses MinHash (128 permutations) over token 5-grams of the body (front matter removed, at least 25 tokens).
  - Candidates come from an LSH index over **all representative SKILL.md files in the database**, about 1.78 M
    indexed, with no star filter. Each candidate's estimated Jaccard is then checked against 0.8.
- **Tests**, for each measure:
  - **Spearman ρ** between CE and spread, with a 95% CI from 1,000 paired bootstrap resamples;
  - **Mann–Whitney U**, comparing the CE of skills with spread > 0 against skills with spread = 0;
  - effect sizes: rank-biserial r and AUC = (r + 1)/2, with CIs from 1,000 bootstrap resamples per group;
  - **Holm** correction across the measures. The per-category runs use Holm across all category × measure rows.

### 3.7 RQ2 analysis: editing

- **Unit:** skills with a first-version naturalness score that were **at least 60 days old** at collection end (20,177).
- **Outcome:** edits = commit_count − 1. "Edited" means edits > 0.
- **Hurdle model:**
  - **Model A:** logistic regression for edited (yes/no). Odds ratios.
  - **Model B:** edited skills only, a **zero-truncated negative binomial** on the number of edits, with offset
    log(age in days). Rate ratios.
  - Predictor: z_body_ce = first-version CE / SD.
  - Controls: agent, log tokens, log stars, has_scripts, log repo age, log(days since push + 1), all centred.
    Model A also includes centred log age.
- **Standard errors:** clustered by repository. These GLMs replace the random-intercept mixed models of the earlier
  R analysis.
- **Multiple testing:** Holm across the two CE coefficients.
- **Extensions:**
  - an agent × CE interaction;
  - adding major or sub-category as a factor, with a joint Wald test;
  - separate models within each category, with Holm across categories.

### 3.8 RQ3: agent evaluation

- **Benchmark:** **SWE-Skills-Bench**, with 98 benchmark skills, each with requirement batches.
  - A task = one benchmark skill × one requirement batch. One batch was sampled per skill (seed 2027).
  - 95 tasks had a usable Docker image; 3 were unavailable.
- **Skill pool:**
  - current-version skills with an n = 5 CE score, a valid front matter with a non-empty name and description, and
    100–5,000 tokens: **27,714 skills**;
  - split at the **median CE (6.130)** into a natural half (CE ≤ median) and an unnatural half (13,857 each).
- **Retrieval:**
  - Each task's full requirement text and each skill (name + description + body) are embedded with **BAAI/bge-m3**
    (dense, CLS pooling, normalised). Texts over 8,192 tokens are embedded in chunks and the vectors averaged.
  - The **50 most similar skills from each half** become candidates: 9,500 pairs.
  - Excluded: the benchmark's own skill for the task, and any candidate with 5-gram Jaccard ≥ 0.3 to it.
- **Relevance judge:**
  - The **agent's own model (Claude Haiku 5.5)**, called through the `claude` CLI in print mode with no tools,
    settings, MCP servers, skills or saved session.
  - It rates each pair from 1 (unrelated) to 5 (directly covers the core of the task). It writes a one-sentence reason
    first and the score last.
  - "Useful" = score **≥ 3**. Scores are cached.
- **Pairing:**
  - For each task, find the highest relevance level that both halves reach (at least 3). At that level, natural = the
    **lowest-CE** skill from the natural half and unnatural = the **highest-CE** skill from the unnatural half.
  - Relevance is therefore held equal within each task.
  - 53 of 95 tasks could be paired. Median CE was 5.19 vs 7.01; median relevance 3 vs 3; similarity 0.675 vs 0.677.
- **Agent:**
  - **Claude Code CLI 2.1.168** with **Claude Haiku 5.5**, run headless by the benchmark harness in a **fresh Docker
    container per run**.
  - The container is removed before and after each run. Nothing is mounted from the host, so there is no memory or
    session carry-over between runs.
- **Conditions:**
  - **no skill;**
  - **natural:** one skill installed in `~/.claude/skills/` and force-loaded through its slash command, the same way
    the benchmark loads its own skill;
  - **unnatural:** the same procedure with the unnatural skill.

  The installed skill is the original SKILL.md, with three changes:
  - its `name:` is changed to a safe folder name;
  - `user-invocable: false` / `disable-model-invocation: true` are removed;
  - `paths:` is removed, so the skill cannot be conditional.

  A small harness patch (two environment variables) lets us install our skill instead of the benchmark's own.
- **Run settings:** one run per task × condition (159 in total). Wall-clock timeout 60 minutes; a timeout would score 0
  (none happened).
- **Measures:**
  - **Pass rate:** the fraction of the task's hidden unit tests that pass, from the benchmark's `eval.py`. "Fully
    solved" means all tests pass.
  - **Total tokens:** input + output + cache read + cache creation, summed over unique assistant messages in Claude
    Code's session logs, which are copied out of the container.
  - **Agent time:** from the first to the last session timestamp.
  - **Skill loaded:** whether the session shows the skill's slash command or files being read.
- **Analysis:**
  - Paired by task.
  - **Wilcoxon signed-rank** (`zero_method = "zsplit"`, because many differences are 0).
  - Median paired difference with a 95% bootstrap CI (tasks resampled).
  - Matched-pairs rank-biserial correlation.
  - **Holm** correction within each measure.

### 3.9 Software and settings

| Item | Setting |
|---|---|
| Python | 3.13 |
| Libraries | pandas, statsmodels (GLM, `TruncatedLFNegativeBinomialP`), scipy, scikit-learn, datasketch (MinHash LSH), rapidfuzz, lingua, sentence-transformers |
| KenLM | run in WSL (Ubuntu 24.04) |
| Seeds | 42 (CV splits, spread bootstrap), 2027 (task sampling, eval) |
| Bootstrap | 1,000 resamples |

---

## 4. Threats to validity / limitations (for the discussion)

- **Naturalness ≠ quality:** cross-entropy measures predictability relative to the corpus. Boilerplate and templates
  are very natural. Deduplication removes copies but not shared templates.
- **Spread is correlational:** the analyses compare two variables at a time, with no controls for length, popularity,
  authorship or templates. Common phrasing is both predictable and easy to copy.
- **Eval power:** 53 tasks and one run per condition. With 45 of 53 ties, the eval rules out large effects, not small
  ones. Haiku is not deterministic, so some of the 8 differing tasks may be run-to-run noise.
- **Weak matches:** most picked skills were rated 3 of 5 ("somewhat useful"). Even so, the 12 rated 4–5 did not help,
  and 36 of 53 tasks had room to improve.
- **Same model for judge and agent:** this keeps it consistent with how an agent would pick a skill, but the judge's
  view of relevance is not independent of the agent.
- **First-version mining:** renamed or moved files can make the "first version" a later one (`rename_mismatch` flag).
  776 skills could not be mined.
- **Agent authorship:** detection relies on commit metadata and misses agent-written text committed by humans
  without a trailer.
- **Taxonomy labels:** from gpt-oss-120b, not the model Ling et al. used.
- **Scope:** one model (Haiku 5.5) and one benchmark (SWE-Skills-Bench); English skills only; repos with ≥ 10 stars only.

---

## 5. Possible extensions (if time allows)

1. **Benchmark skill as a fourth condition** (53 runs). Shows whether the benchmark can detect *any* skill effect, which
   makes the null result much stronger.
2. **A second run per condition,** to estimate run-to-run noise.
3. **Dedup threshold sensitivity** (0.7 / 0.9) for the RQ1 spread results.
4. **RQ2 robustness check** excluding `rename_mismatch` skills.

---

## 6. Key citations

- Hindle et al. (2012), *On the Naturalness of Software*, ICSE: the naturalness and cross-entropy idea.
- Heafield (2011), *KenLM: Faster and Smaller Language Model Queries*, WMT. Chen & Goodman (1999): modified Kneser-Ney.
- Lee et al. (2022), *Deduplicating Training Data Makes Language Models Better*, ACL: NearDup thresholds (5-gram
  Jaccard ≥ 0.8, edit similarity > 0.8).
- Allamanis (2019), *The Adverse Effects of Code Duplication in Machine Learning Models of Code*, Onward!: why
  deduplication matters before measuring naturalness.
- Broder (1997), *On the resemblance and containment of documents*: MinHash, used for the near-spread measure.
- Ling et al. (arXiv 2602.08004): the skill taxonomy and classification prompt.
- SWE-Skills-Bench: the agent benchmark. (TODO: exact citation.)
- Chen et al. (2024), *BGE M3-Embedding*: the retriever.
- Holm (1979): multiple-testing correction.
- GitSkills / agent skills dataset. (TODO: exact citation.)
