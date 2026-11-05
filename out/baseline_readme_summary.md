## Baseline

Skill bodies vs repo READMEs vs bundled reference Markdown (canonical sample). KenLM order 3, modified Kneser-Ney, 10-fold GroupKFold within each corpus (groups = repo OR MinHash LSH near-duplicate, threshold 0.8), prose only, bits/token. Seed 2027. Produced by baseline_readmes.py; the earlier skills-vs-references comparison above (from naturalness.py, LICENSE included) is left unchanged.

### README mining

Repos in the canonical sample: 6,367. README fetched as of 2026-07-23T23:59:59Z: **6,231**. Renamed (followed redirect): 177. Failures: 136 (details in out/readme_failures.csv).

| reason                                 |   repos |
|:---------------------------------------|--------:|
| commits 404: repo not found            |      77 |
| readme 404: no README at that commit   |      34 |
| no commits before 2026-07-23T23:59:59Z |      21 |
| README content not inline              |       4 |

### Corpus preparation

READMEs: 6,231 fetched; cleaning dropped 128,054 badge/image/link-only lines; 5,910 detected as English; 5,910 with prose tokens.

Reference .md files: 33,605 found, 17 LICENSE files excluded; 32,864 English; 32,864 with prose tokens.

Prose tokens before equalizing: skills 45,842,174, readmes 12,956,714, references 33,164,070. Each corpus subsampled (seed 2027) to ~12,956,714 tokens.

### Fold groups

| corpus     |   n_docs |   n_repos |   near_duplicate_pairs |   n_groups |   largest_group |
|:-----------|---------:|----------:|-----------------------:|-----------:|----------------:|
| skills     |     9004 |      3437 |                    166 |       3348 |             605 |
| readmes    |     5910 |      5910 |                     27 |       5887 |               5 |
| references |    12887 |      1571 |                   2020 |       1415 |            2489 |

### Median prose cross-entropy

| corpus     |   n_docs |   train_tokens_total |   median_ce |
|:-----------|---------:|---------------------:|------------:|
| skills     |     9004 |             12957230 |       7.003 |
| readmes    |     5910 |             12956714 |       6.914 |
| references |    12887 |             12957213 |       7.324 |

### Tests (unpaired)

Mann-Whitney U, two-sided; r > 0 means skills have higher cross-entropy.

| comparison           |   n_skills |   n_other |   median_skills |   median_other |         U |          p |   rank_biserial_r |
|:---------------------|-----------:|----------:|----------------:|---------------:|----------:|-----------:|------------------:|
| skills vs readmes    |       9004 |      5910 |           7.003 |          6.914 | 2.806e+07 | 1.443e-08  |           0.05479 |
| skills vs references |       9004 |     12887 |           7.003 |          7.324 | 4.823e+07 | 1.862e-100 |          -0.1687  |

### Paired: per-repo median skill cross-entropy vs README cross-entropy

Repos with both a scored skill and a scored README after subsampling. Wilcoxon signed-rank, two-sided; r > 0 means skills have higher cross-entropy than the repo README.

|   n_repos |   median_skill_ce |   median_readme_ce |   median_diff |         W |      p |   matched_pairs_r |
|----------:|------------------:|-------------------:|--------------:|----------:|-------:|------------------:|
|      3189 |             6.897 |              6.906 |       0.02365 | 2.537e+06 | 0.9001 |         -0.002565 |

### Reference files by filename

| category                  |   found |   english |   scored_after_subsampling |   median_ce | note                   |
|:--------------------------|--------:|----------:|---------------------------:|------------:|:-----------------------|
| README.md in skill folder |    1082 |      1065 |                        433 |       7.173 |                        |
| CHANGELOG                 |     117 |       117 |                         51 |       7.361 |                        |
| references/*              |   17123 |     16853 |                       6598 |       7.360 |                        |
| other                     |   15266 |     14829 |                       5805 |       7.288 |                        |
| LICENSE                   |      17 |         0 |                          0 |     nan     | excluded from baseline |

