# Results: naturalness of agent skill files (SKILL.md)

Results from the current notebooks (outputs saved on 2026-11-04). Unless stated otherwise, naturalness is the
cross-entropy (CE, bits per token; **higher = less natural**) of each skill's **first version** at n-gram order 3.

| Notebook | Produces |
|---|---|
| `collect_data/collect_readme.ipynb` | READMEs of the sample repos (`collect_data/readme_files/`) |
| `analyze_data/naturalness.ipynb` | first-version mining; CE of READMEs, current skills, first versions (`out/naturalness_*.csv`) |
| `analyze_data/naturalness_correlation_spread.ipynb` | agent vs human, README baseline, spread, skill type (`out/rq1_*.csv`) |
| `analyze_data/naturalness_correlation_edits.ipynb` | naturalness and editing (`out/rq2_*.csv`) |

## Sample

Skills: representative (`dedup_primary = 1`) `SKILL.md` files with valid front matter, in the canonical location,
with commit history, in non-fork repos with at least 10 stars. Collection end: 2026-07-23.

| Step | Skills | Repos |
|---|---:|---:|
| Skills in the filter | 35,266 | 6,930 |
| First version mined (text at the oldest commit of the path) | 34,490 | |
| First versions with a non-empty body | 34,486 | |
| After removing exact (527) and near (1,165) duplicates (**analysis sample**) | **32,794** | **6,694** |
| Agent-authored first commit | 11,569 (35.3%) | |

- **First-version mining failures (776):**
  - 549: repo not found
  - 222: no commits for the path (history rewritten or file moved)
  - 5: content not inline (too large, directory or symlink)
- **Possible renames:** 114 first versions are flagged `rename_mismatch`. Their oldest commit on the current path is more than one day from the database's `first_commit_at`, so the file was probably renamed. They are kept in the analysis.
- **READMEs:** 6,776 of 6,930 repos have one (README at the last commit before the collection end). The 154 failures:
  - 84: repo not found
  - 45: no README at that commit
  - 21: no commits before the collection end
  - 4: empty content

## Naturalness

The language model is KenLM (modified Kneser-Ney) on lowercased word and punctuation tokens, with each line scored as a sentence.

- **Training and scoring:** each corpus gets 100 random 90/10 train/test splits per n-gram order. Each document's score is the mean over the splits it was tested in (about 10 per document).
- **Bodies:** whole skill bodies with the YAML front matter removed (prose and code together).
- **Duplicates:** exact duplicates (identical token sequence) and near-duplicates are removed before splitting, keeping the first document in each cluster.
  - Near-duplicates follow SourcererCC / Allamanis (2019): word-token set Jaccard ≥ 0.8 and multiset Jaccard ≥ 0.7.
  - Candidate pairs come from MinHash LSH and are then checked exactly.

Median CE by n-gram order:

| n | READMEs (6,776) | Skills, current text (35,261) | Skills, first version (32,794) |
|---|---:|---:|---:|
| 1 | 9.300 | 9.320 | 9.325 |
| 2 | 7.446 | 7.639 | 7.666 |
| 3 | 6.504 | 6.592 | 6.655 |
| 4 | 6.335 | 6.309 | 6.392 |
| 5 | 6.271 | 6.199 | 6.294 |

CE drops sharply up to order 3 and changes little after it. Order 3 is used in all analyses below. The README and current-text columns were computed before deduplication was added (see Caveats).

## Models

All regressions are GLMs with standard errors clustered by repo. Controls in every model:
- agent-authored first commit
- log tokens
- log stars
- has scripts
- log repo age
- log days since the last push
- skill age: a covariate in Model A, the offset in Model B

`z_body_ce` = CE divided by its standard deviation, so ratios are per 1 SD of CE. A ratio below 1 means less natural skills have a lower value.

- **Model A (any):** logistic regression on whether the outcome is above 0. Reports odds ratios (OR).
- **Model B (how much):** zero-truncated negative binomial on rows with outcome > 0. Reports rate ratios (RR).

## RQ1: Are agent-written skills less natural, and does naturalness relate to spread?

### Agent vs human (`out/rq1_agent_vs_human.csv`)

There are 5,609 agent and 9,378 human first commits. Median CE per first commit: agent 6.732, human 6.695.

| Test | Estimate | CI | p | p (Holm) |
|---|---:|---|---:|---:|
| Mann-Whitney, per first commit (rank-biserial r) | 0.029 | [0.013, 0.045] (90%) | 0.003 | 0.006 |
| TOST, \|r\| < 0.1 | 0.029 | [0.013, 0.045] (90%) | < 0.001 | < 0.001 |
| Mixed model, repo random intercept (agent − human, bits/token) | −0.016 | [−0.052, 0.019] | 0.363 | 0.363 |

Agent-written first versions are not meaningfully different in naturalness from human-written ones.
- The rank test finds a tiny difference (r = 0.03, agents slightly less natural).
- The difference is statistically equivalent to zero within |r| < 0.1.
- Within repos (mixed model) there is no difference.

### Baseline: skills vs READMEs of the same repos (`out/rq1_readme_baseline_*.csv`)

| Comparison | n | Median skills | Median READMEs | Effect | p |
|---|---|---:|---:|---:|---:|
| Unpaired (Mann-Whitney) | 32,794 skills, 6,640 READMEs | 6.655 | 6.508 | r = 0.084, 90% CI [0.071, 0.097]; TOST \|r\| < 0.1 p = 0.019 | < 0.001 |
| Paired per repo (Wilcoxon; repo median skill vs its README) | 6,640 repos | 6.695 | 6.508 | median diff 0.196; matched-pairs r = 0.195 | < 0.001 |

Skills are slightly less natural than the READMEs of the same projects. The paired effect is small (r ≈ 0.19). The unpaired effect is within the |r| < 0.1 equivalence bound.

### Spread (`out/spread_first.csv`, `out/rq1_spread_models.csv`)

- **`exact_spread`:** other repos anywhere in the database holding a file byte-identical to the first version (git blob hash = `file_sha`).
- **`near_spread`:** other repos with a representative SKILL.md whose body has MinHash Jaccard ≥ 0.8 with the first version (5-token shingles).
- Both compare first versions against the current files of about 1.8M SKILL.md in the database.

| | Mean | Median | 90th pct | Max | % > 0 |
|---|---:|---:|---:|---:|---:|
| exact_spread | 1.48 | 0 | 2 | 564 | 21.3 |
| near_spread | 1.81 | 0 | 2 | 590 | 21.6 |

Spearman correlation between `exact_spread` and `near_spread`: 0.513.

Hurdle models, naturalness term per 1 SD of CE (Holm over the 4 tests):

| Measure | Model | Ratio | 95% CI | p | p (Holm) | n |
|---|---|---:|---|---:|---:|---:|
| near_spread | A (any spread, OR) | 0.751 | [0.664, 0.850] | < 0.001 | < 0.001 | 32,793 |
| near_spread | B (how far, RR) | 0.710 | [0.572, 0.882] | 0.002 | 0.004 | 7,087 |
| exact_spread | A (any spread, OR) | 0.839 | [0.778, 0.905] | < 0.001 | < 0.001 | 32,793 |
| exact_spread | B (how far, RR) | 1.036 | [0.824, 1.304] | 0.762 | 0.762 | 6,974 |

Less natural first versions are less likely to spread, both as exact copies (−16% odds per SD) and as near clones (−25% odds per SD). Among skills that do spread, less natural ones also reach fewer repos as near clones (RR 0.71). For exact copies there is no effect on how far they spread. **Both Model B fits did not converge** (see Caveats).

### Skill type (`out/rq1_skilltype_*.csv`)

Labels come from the taxonomy of Ling et al., assigned by gpt-oss-120b in `label_skill_types.ipynb`; 28,733 of 32,793 skills have one. Categories with fewer than 500 skills are merged into Other.

| Category | n | Median CE | % agent | % near spread | % exact spread |
|---|---:|---:|---:|---:|---:|
| Software Engineering | 16,898 | 6.481 | 33.2 | 19.5 | 20.6 |
| Productivity Tools | 3,387 | 6.401 | 36.4 | 22.9 | 20.2 |
| Utilities & Other | 3,048 | 6.685 | 35.8 | 26.6 | 20.7 |
| Content Creation | 2,296 | 6.803 | 32.6 | 27.6 | 27.6 |
| Data & Analytics | 2,153 | 7.013 | 36.0 | 34.5 | 27.4 |
| Information Retrieval | 951 | 6.664 | 40.0 | 31.8 | 29.4 |

- **Naturalness differs by category** (Kruskal-Wallis H = 781.7, p < 0.001). Productivity and software-engineering skills are the most natural; data and analytics skills are the least.
- **Category effect on spread, beyond naturalness** (joint Wald test on the category terms):

  | Measure | Model A | Model B |
  |---|---|---|
  | near_spread | χ² = 14.3, p = 0.014 | χ² = 15.0, p = 0.010 |
  | exact_spread | χ² = 11.6, p = 0.041 | χ² = 6.2, p = 0.284 |

- **Naturalness slope by category:**
  - For near-clone spread (Model A), the negative naturalness effect holds in every category except Utilities & Other. OR per SD ranges from 0.55 (Productivity Tools) to 0.75 (Software Engineering).
  - For exact copies (Model A), it is significant only in Content Creation (0.65), Data & Analytics (0.72) and Information Retrieval (0.75).
  - Information Retrieval's near-spread Model B slope is reversed (RR 2.89, p < 0.001), from a small, non-converged fit.

## RQ2: Does naturalness predict whether and how much a skill is edited?

The sample is skills at least 60 days old at the collection end: 22,546 skills in 4,940 repos, of which 11,574 (51.3%) were edited (more than one commit). Model B uses the number of edits (`commit_count − 1`) with offset log(age). Both fits converged. Output: `out/rq2_edit_models.csv`.

| Term | Model A (edited, OR) | Model B (number of edits, RR) |
|---|---|---|
| **z_body_ce** | **1.004 [0.917, 1.098], p = 0.940 (Holm 0.940)** | **1.060 [0.979, 1.147], p = 0.149 (Holm 0.299)** |
| agent | 1.327 [1.061, 1.661], p = 0.013 | 1.067 [0.901, 1.264], p = 0.454 |
| log tokens | 1.145 [1.069, 1.228], p < 0.001 | 1.251 [1.165, 1.345], p < 0.001 |
| log stars | 1.027 [0.967, 1.091], p = 0.390 | 0.971 [0.905, 1.041], p = 0.402 |
| has scripts | 1.331 [1.025, 1.729], p = 0.032 | 1.411 [1.051, 1.894], p = 0.022 |
| log repo age | 0.877 [0.793, 0.968], p = 0.010 | 0.803 [0.724, 0.891], p < 0.001 |
| log days since push | 0.578 [0.515, 0.648], p < 0.001 | 0.633 [0.579, 0.693], p < 0.001 |
| log skill age | 2.391 [1.671, 3.421], p < 0.001 | (offset) |

The naturalness of a skill's first version does not predict whether it gets edited, or how often. Editing is driven by size, scripts, and repo activity. Agent-written skills are more likely to be edited (OR 1.33), but not edited more often once edited.

**Agent × naturalness** (`out/rq2_edit_models_agent_interaction.csv`): no interaction. Model A: OR 0.938 [0.794, 1.108], p = 0.451. Model B: RR 1.016 [0.897, 1.151], p = 0.801.

**By CE quartile** (`out/rq2_edit_quartiles.csv`). `fix` = the last commit message mentions fix, bug, typo, correct or patch.

| Quartile | n | CE range | % edited | Median edits if edited | Fix share if edited |
|---|---:|---|---:|---:|---:|
| Q1 (most natural) | 5,637 | 2.71 to 5.83 | 52.9 | 2 | 0.453 |
| Q2 | 5,636 | 5.83 to 6.48 | 53.2 | 2 | 0.430 |
| Q3 | 5,636 | 6.48 to 7.23 | 50.7 | 2 | 0.443 |
| Q4 (least natural) | 5,637 | 7.23 to 17.99 | 48.5 | 2 | 0.429 |

The least natural quartile is edited slightly less often without controls. The difference disappears once the controls are included.

## Summary

| Question | Result |
|---|---|
| Are agent-written skills less natural? | No meaningful difference (r = 0.03, equivalent within \|r\| < 0.1; mixed model n.s.) |
| Are skills less natural than READMEs? | Slightly (paired median diff 0.20 bits/token, r = 0.19) |
| Does naturalness relate to spread? | Yes: less natural first versions are less likely to be copied (OR 0.84) or near-cloned (OR 0.75) |
| Does it differ by skill type? | Naturalness differs by category; the spread link holds in most categories for near clones |
| Does naturalness predict editing? | No (OR 1.00, RR 1.06, both n.s.); no agent interaction |

## Caveats

- **Non-converged models:** none of the Model B spread fits converged (truncated NB on spread counts), with or without category terms. Their ratios and p values (spread Model B rows, and the per-category Model B slopes) are unreliable. The Model A fits and both RQ2 models converged.
- **Inputs that predate deduplication:** `naturalness_readmes.csv` and `naturalness_skills.csv` were computed before deduplication was added to `naturalness.ipynb`.
  - The README baseline therefore uses non-deduplicated READMEs, while the skills are deduplicated.
  - The current-text skill scores are not used in RQ1/RQ2.
  - Re-run both cells to make them consistent.
- **Not comparable with the previous `results.md`:**
  - KenLM on whole bodies (not cleaned prose)
  - random splits (not grouped folds)
  - no subsampling of corpora to equal training size
  - GLMs with repo-clustered standard errors instead of R mixed models
  - first versions mined for all skills in the filter (not only the old v3 sample)
- **First versions:** the GitHub API does not follow renames, so the 114 `rename_mismatch` skills may have a later version as their first version.
- **Cross-corpus comparisons:** each corpus is scored by models trained on that corpus only. So CE values compare skills with READMEs only as relative positions within their own corpora.

## Between vs within category

`naturalness_correlation_spread.ipynb`, last cells; outputs `out/rq1_between_within_*.csv`, `out/fig_between_within_near.png`, `out/fig_between_within_exact.png`.

- **Sample:** all 32,793 skills of the spread sample.
  - The 4,060 skills outside the old v3 sample were labelled with the same prompt, model (gpt-oss-120b) and cache: cell 9 of `label_skill_types.ipynb`. All 4,060 answers were valid.
  - The v3-only label file is kept as `out/backup_skilltypes_gpt-oss-120b_v3.parquet`.
- **CE:** first-version CE from random, not repo-grouped, splits. No repo-grouped CE file exists yet, so the main CE fix is still pending.
- **Decomposition (Mundlak):**
  - `z_between` = the group's mean CE / overall SD of CE (1.242 bits/token).
  - `z_within` = (CE − group mean) / overall SD.
  - Model A (logistic on spread > 0) with the same controls and repo-clustered SEs as the spread models.
  - Holm over the 8 within/between tests.
- **Groupings:** 6 major categories, and 20 sub-categories. Only one sub-category has fewer than 150 skills: Live Data Streams (n = 119). It forms the group "Information Retrieval other" on its own. All other sub-categories have at least 250 skills. Group sizes, mean CE and spread shares are in `out/rq1_between_within_groups.csv`.
- **Fixed-effects check:** the fixed-effects estimate of `z_ce` matches `z_within` to within 0.002 OR in every model.
- **Pooled comparison:** pooled OR (no group terms): near 0.751, exact 0.839.

| Measure | Level | OR within (95% CI) | p within (Holm) | OR between (95% CI) | p between (Holm) | Wald p, within = between | Groups | Group-level Spearman rho (p) |
|---|---|---|---:|---|---:|---:|---:|---|
| near_spread | major | 0.725 (0.644–0.817) | < 0.001 | 2.319 (1.105–4.867) | 0.074 | 0.002 | 6 | 0.71 (0.11) |
| near_spread | sub | 0.704 (0.626–0.792) | < 0.001 | 2.347 (1.405–3.919) | 0.004 | < 0.001 | 20 | 0.58 (0.008) |
| exact_spread | major | 0.828 (0.768–0.893) | < 0.001 | 1.342 (0.755–2.385) | 0.316 | 0.106 | 6 | 0.31 (0.54) |
| exact_spread | sub | 0.814 (0.755–0.878) | < 0.001 | 1.454 (1.049–2.014) | 0.074 | < 0.001 | 20 | 0.68 (< 0.001) |

**Group-level weighted check:** a quasi-binomial GLM of each group's spread share on its mean CE, weighted by n. OR per SD of CE:
- near spread: 3.56 (major), 3.45 (sub)
- exact spread: 2.10 (major), 2.06 (sub)

All are p < 0.01. The dispersion is 5 to 15.

Between-group inference rests on the number of groups (6 or 20), not the number of skills.

Within categories, less natural skills are less likely to spread, for both measures and at both levels (OR 0.70–0.83, all Holm p < 0.001). Between categories the direction is the opposite: categories with less natural skills have more spread (OR 1.34–2.35). After Holm correction this between effect is significant only for near_spread at the sub level (p = 0.004). For near_spread at the major level and exact_spread at the sub level, between is not significant after Holm (p = 0.074), though within and between still differ (Wald p ≤ 0.002). For exact_spread at the major level, the between effect is not significant and the Wald test does not reject within = between (p = 0.106).
