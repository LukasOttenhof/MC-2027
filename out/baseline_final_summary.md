## Baseline final (v3 sample, cleaned and filtered corpora)

Skill bodies vs repo READMEs vs bundled reference Markdown (canonical sample). KenLM order 3, modified Kneser-Ney, 10-fold GroupKFold within each corpus (groups = repo OR MinHash LSH near-duplicate, threshold 0.8), prose only, bits/token. Seed 2027. Produced by baseline_readmes.py; the earlier skills-vs-references comparison above (from naturalness.py, LICENSE included) is left unchanged.

This rerun applies the README cleaning (HTML comments/tags and inline images stripped; badge, image and link-only lines dropped; fenced code untouched) to all three corpora before the prose/code split. Everything else is as in the section "Baseline". Outputs: out/baseline_final_*.

Skills: out/sample_canonical_v3.parquet; READMEs restricted to that sample's repos; reference files are those next to its skills. Filter applied to every corpus after cleaning: non-Latin letter share of the prose >= 0.05 or fewer than 50 prose tokens -> excluded.

### Corpus preparation

READMEs: 6,137 fetched; cleaning dropped 126,221 badge/image/link-only lines; 5,838 detected as English; 5,746 with prose tokens.

Reference .md files: 33,027 found, 17 LICENSE files excluded; 32,430 English; 30,939 with prose tokens.

Cleaning dropped 90,115 lines from skill bodies and 137,503 lines from reference files; 30,902 skills with prose tokens after cleaning.

Filter (after cleaning and the English check):

| corpus     |   before |   nonlatin>=0.05 |   prose_tokens<50 |   both |   after |
|:-----------|---------:|-----------------:|------------------:|-------:|--------:|
| skills     |    30902 |                0 |                 0 |      0 |   30902 |
| readmes    |     5838 |               29 |                64 |      1 |    5746 |
| references |    32430 |               41 |              1452 |      2 |   30939 |

Prose tokens before equalizing: skills 43,404,570, readmes 12,747,870, references 29,992,991. Each corpus subsampled (seed 2027) to ~12,747,870 tokens.

### Fold groups

| corpus     |   n_docs |   n_repos |   near_duplicate_pairs |   n_groups |   largest_group |
|:-----------|---------:|----------:|-----------------------:|-----------:|----------------:|
| skills     |     9286 |      3489 |                    144 |       3406 |             525 |
| readmes    |     5746 |      5746 |                     26 |       5724 |               5 |
| references |    13258 |      1605 |                   1552 |       1445 |            2895 |

### Median prose cross-entropy

| corpus     |   n_docs |   train_tokens_total |   median_ce |
|:-----------|---------:|---------------------:|------------:|
| skills     |     9286 |             12747870 |       7.172 |
| readmes    |     5746 |             12747870 |       6.906 |
| references |    13258 |             12750030 |       7.582 |

### Tests (unpaired)

Mann-Whitney U, two-sided; r > 0 means skills have higher cross-entropy. TOST: equivalence bound |r| < 0.1, DeLong SE, p_tost = max of the two one-sided p (90% CI shown); p_tost < 0.05 = equivalent.

| comparison           |   n_skills |   n_other |   median_skills |   median_other |         U |          p |   rank_biserial_r |   r_se_delong |   r_ci90_low |   r_ci90_high |   p_tost |
|:---------------------|-----------:|----------:|----------------:|---------------:|----------:|-----------:|------------------:|--------------:|-------------:|--------------:|---------:|
| skills vs readmes    |       9286 |      5746 |           7.172 |          6.906 | 3.122e+07 | 4.778e-69  |            0.1702 |      0.009436 |       0.1547 |        0.1857 |        1 |
| skills vs references |       9286 |     13258 |           7.172 |          7.582 | 4.57e+07  | 2.153e-238 |           -0.2576 |      0.007515 |      -0.27   |       -0.2452 |        1 |

### Paired: per-repo median skill cross-entropy vs README cross-entropy

Repos with both a scored skill and a scored README after subsampling. Wilcoxon signed-rank, two-sided; r > 0 means skills have higher cross-entropy than the repo README.

|   n_repos |   median_skill_ce |   median_readme_ce |   median_diff |         W |         p |   matched_pairs_r |
|----------:|------------------:|-------------------:|--------------:|----------:|----------:|------------------:|
|      3210 |             7.053 |              6.903 |        0.1581 | 2.182e+06 | 5.246e-14 |            0.1534 |

### Reference files by filename

| category                  |   found |   english |   scored_after_subsampling |   median_ce | note                   |
|:--------------------------|--------:|----------:|---------------------------:|------------:|:-----------------------|
| README.md in skill folder |    1058 |      1043 |                        449 |       7.318 |                        |
| CHANGELOG                 |     117 |       117 |                         45 |       7.382 |                        |
| references/*              |   16743 |     16579 |                       6816 |       7.652 |                        |
| other                     |   15092 |     14691 |                       5948 |       7.521 |                        |
| LICENSE                   |      17 |         0 |                          0 |     nan     | excluded from baseline |

