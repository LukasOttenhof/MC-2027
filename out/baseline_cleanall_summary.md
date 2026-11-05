## Baseline (cleaning applied to all corpora)

Skill bodies vs repo READMEs vs bundled reference Markdown (canonical sample). KenLM order 3, modified Kneser-Ney, 10-fold GroupKFold within each corpus (groups = repo OR MinHash LSH near-duplicate, threshold 0.8), prose only, bits/token. Seed 2027. Produced by baseline_readmes.py; the earlier skills-vs-references comparison above (from naturalness.py, LICENSE included) is left unchanged.

This rerun applies the README cleaning (HTML comments/tags and inline images stripped; badge, image and link-only lines dropped; fenced code untouched) to all three corpora before the prose/code split. Everything else is as in the section "Baseline". Outputs: out/baseline_cleanall_*.

### Corpus preparation

READMEs: 6,231 fetched; cleaning dropped 128,054 badge/image/link-only lines; 5,910 detected as English; 5,910 with prose tokens.

Reference .md files: 33,605 found, 17 LICENSE files excluded; 32,862 English; 32,862 with prose tokens.

Cleaning dropped 91,409 lines from skill bodies and 139,391 lines from reference files; 31,631 skills with prose tokens after cleaning.

Prose tokens before equalizing: skills 43,766,730, readmes 12,956,714, references 30,404,805. Each corpus subsampled (seed 2027) to ~12,956,714 tokens.

### Fold groups

| corpus     |   n_docs |   n_repos |   near_duplicate_pairs |   n_groups |   largest_group |
|:-----------|---------:|----------:|-----------------------:|-----------:|----------------:|
| skills     |     9456 |      3534 |                    181 |       3436 |             643 |
| readmes    |     5910 |      5910 |                     27 |       5887 |               5 |
| references |    14042 |      1631 |                   2260 |       1479 |            3450 |

### Median prose cross-entropy

| corpus     |   n_docs |   train_tokens_total |   median_ce |
|:-----------|---------:|---------------------:|------------:|
| skills     |     9456 |             12957023 |       7.177 |
| readmes    |     5910 |             12956714 |       6.914 |
| references |    14042 |             12962108 |       7.609 |

### Tests (unpaired)

Mann-Whitney U, two-sided; r > 0 means skills have higher cross-entropy. TOST: equivalence bound |r| < 0.1, DeLong SE, p_tost = max of the two one-sided p (90% CI shown); p_tost < 0.05 = equivalent.

| comparison           |   n_skills |   n_other |   median_skills |   median_other |        U |          p |   rank_biserial_r |   r_se_delong |   r_ci90_low |   r_ci90_high |   p_tost |
|:---------------------|-----------:|----------:|----------------:|---------------:|---------:|-----------:|------------------:|--------------:|-------------:|--------------:|---------:|
| skills vs readmes    |       9456 |      5910 |           7.177 |          6.914 | 3.26e+07 | 5.974e-68  |            0.1668 |      0.009319 |       0.1514 |        0.1821 |        1 |
| skills vs references |       9456 |     14042 |           7.177 |          7.609 | 4.95e+07 | 1.064e-240 |           -0.2545 |      0.007406 |      -0.2666 |       -0.2423 |        1 |

### Paired: per-repo median skill cross-entropy vs README cross-entropy

Repos with both a scored skill and a scored README after subsampling. Wilcoxon signed-rank, two-sided; r > 0 means skills have higher cross-entropy than the repo README.

|   n_repos |   median_skill_ce |   median_readme_ce |   median_diff |         W |         p |   matched_pairs_r |
|----------:|------------------:|-------------------:|--------------:|----------:|----------:|------------------:|
|      3279 |             7.039 |              6.902 |        0.1819 | 2.247e+06 | 3.698e-16 |            0.1643 |

### Reference files by filename

| category                  |   found |   english |   scored_after_subsampling |   median_ce | note                   |
|:--------------------------|--------:|----------:|---------------------------:|------------:|:-----------------------|
| README.md in skill folder |    1082 |      1064 |                        441 |       7.374 |                        |
| CHANGELOG                 |     117 |       117 |                         43 |       7.377 |                        |
| references/*              |   17123 |     16853 |                       7191 |       7.675 |                        |
| other                     |   15266 |     14828 |                       6367 |       7.544 |                        |
| LICENSE                   |      17 |         0 |                          0 |     nan     | excluded from baseline |

