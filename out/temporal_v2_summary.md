## RQ2 v2: convergence over time

Canonical sample (31,631 skills). Produced by temporal_v2.py; lexical seeds 2027-2031, MinHash seed 2027. Skill bodies cleaned as in naturalness_v2 before the prose/code split and before MinHash. Pool for month t = all sample skills first committed before t. Changes from v1: cloning and semantic use the full pool (no subsampling, one value per skill); lexical uses a held-out novelty gap; the semantic model adds log(description tokens); no 'unique' variants.

### Cohorts

Prose tokens after cleaning; pool_skills = full pool size for that evaluation month.

| cohort   |    n |   agent_share |   median_prose_tokens |   median_desc_tokens |   prose_tokens_total |   pool_skills |
|:---------|-----:|--------------:|----------------------:|---------------------:|---------------------:|--------------:|
| 2025Q4   | 1337 |         0.349 |               919.000 |               39.000 |              1731809 |             0 |
| 2026-01  | 2929 |         0.368 |               872.000 |               36.000 |              3173534 |          1337 |
| 2026-02  | 3484 |         0.413 |               753.500 |               32.000 |              3740009 |          4266 |
| 2026-03  | 5388 |         0.368 |               814.500 |               37.000 |              6666836 |          7750 |
| 2026-04  | 4986 |         0.324 |               904.000 |               45.000 |              6831385 |         13138 |
| 2026-05  | 4892 |         0.353 |              1038.000 |               54.000 |              7714511 |         18124 |
| 2026-06  | 6301 |         0.263 |              1045.000 |               60.000 |              9637915 |         23016 |
| 2026-07  | 2314 |         0.377 |              1338.500 |               72.000 |              4270731 |         29317 |

Lexical token budget (seed cohort cleaned prose tokens): 1,731,809; 10% of each subsample held out of training.

Near-duplicate pairs within the sample (cleaned bodies, MinHash Jaccard >= 0.8): 1,816; skills with at least one: 1,679.

### Lexical pools

Means over the 5 seeds.

| month   |   subsample_docs |   train_docs |   train_tokens |   held_docs |
|:--------|-----------------:|-------------:|---------------:|------------:|
| 2026-01 |             1337 |         1203 |        1561626 |         134 |
| 2026-02 |             1515 |         1364 |        1566596 |         152 |
| 2026-03 |             1558 |         1402 |        1571131 |         156 |
| 2026-04 |             1488 |         1339 |        1556877 |         149 |
| 2026-05 |             1435 |         1292 |        1543751 |         144 |
| 2026-06 |             1332 |         1199 |        1549346 |         133 |
| 2026-07 |             1301 |         1171 |        1573600 |         130 |

### Lexical: new vs held-out pool skills

Per seed: median CE of month-t skills (new), median CE of held-out pool skills (held), median of per-skill gaps (gap). Shown: mean over the 5 seeds [min, max]. gap_median_seed_averaged = median over skills of the seed-averaged gap (the trend-model response).

| month   | new_median           | held_median          | gap_median           |   gap_median_seed_averaged |
|:--------|:---------------------|:---------------------|:---------------------|---------------------------:|
| 2026-01 | 7.359 [7.356, 7.362] | 6.827 [6.663, 6.947] | 0.533 [0.412, 0.698] |                      0.532 |
| 2026-02 | 7.398 [7.380, 7.414] | 7.029 [6.918, 7.178] | 0.369 [0.228, 0.472] |                      0.362 |
| 2026-03 | 7.486 [7.480, 7.491] | 7.052 [6.964, 7.168] | 0.434 [0.323, 0.523] |                      0.427 |
| 2026-04 | 7.581 [7.574, 7.588] | 7.221 [7.128, 7.295] | 0.360 [0.293, 0.450] |                      0.356 |
| 2026-05 | 7.685 [7.675, 7.696] | 7.308 [7.211, 7.392] | 0.377 [0.290, 0.469] |                      0.365 |
| 2026-06 | 7.925 [7.909, 7.938] | 7.331 [7.202, 7.535] | 0.594 [0.388, 0.727] |                      0.589 |
| 2026-07 | 7.934 [7.924, 7.953] | 7.512 [7.465, 7.607] | 0.422 [0.319, 0.471] |                      0.413 |

### Cloning and semantic (full pool), with token medians

| month   |    n |   cloning_n |   cloning_share |   semantic_median |   median_prose_tokens |   median_desc_tokens |   pool_skills |
|:--------|-----:|------------:|----------------:|------------------:|----------------------:|---------------------:|--------------:|
| 2026-01 | 2929 |          44 |         0.01502 |            0.5431 |                 872   |                   36 |          1337 |
| 2026-02 | 3484 |          67 |         0.01923 |            0.5807 |                 753.5 |                   32 |          4266 |
| 2026-03 | 5388 |          68 |         0.01262 |            0.597  |                 814.5 |                   37 |          7750 |
| 2026-04 | 4986 |          72 |         0.01444 |            0.6001 |                 904   |                   45 |         13138 |
| 2026-05 | 4892 |         139 |         0.02841 |            0.6098 |                1038   |                   54 |         18124 |
| 2026-06 | 6301 |         221 |         0.03507 |            0.6022 |                1045   |                   60 |         23016 |
| 2026-07 | 2314 |          42 |         0.01815 |            0.6041 |                1338   |                   72 |         29317 |

### Trend tests

Slope per month (month_index centred). lexical_gap and semantic: lmer, REML (semantic adds log description tokens); cloning: glmer binomial on the 0/1 near_copy (log-odds), default optimizer, refitted with bobyqa if not converged. Wald 95% CI. Holm over the 3 slopes.

All fits (convergence and singularity for every model):

| series      | attempt   | method                                                                    |   estimate |        se |         p |     n |   n_repos | converged   | singular   |   note |
|:------------|:----------|:--------------------------------------------------------------------------|-----------:|----------:|----------:|------:|----------:|:------------|:-----------|-------:|
| lexical_gap | default   | lme4::lmer (1|repo), REML                                                 |  -0.02094  | 0.003699  | 1.506e-08 | 30294 |      6144 | True        | False      |    nan |
| cloning     | default   | lme4::glmer binomial (1|repo), default optimizer; slope on log-odds scale |  -0.0471   | 0.09144   | 0.6065    | 30294 |      6144 | True        | False      |    nan |
| semantic    | default   | lme4::lmer (1|repo), REML                                                 |   0.009245 | 0.0005615 | 6.693e-61 | 30294 |      6144 | True        | False      |    nan |

Reported slopes:

| series      | attempt   |   estimate |    ci_low |   ci_high |         p |    p_holm | converged   | singular   |
|:------------|:----------|-----------:|----------:|----------:|----------:|----------:|:------------|:-----------|
| lexical_gap | default   |  -0.02094  | -0.02819  |  -0.01369 | 1.506e-08 | 3.013e-08 | True        | False      |
| cloning     | default   |  -0.0471   | -0.2263   |   0.1321  | 0.6065    | 0.6065    | True        | False      |
| semantic    | default   |   0.009245 |  0.008144 |   0.01035 | 6.693e-61 | 2.008e-60 | True        | False      |

Cloning slope as odds ratio per month: 0.954 [0.797, 1.141].

### v1 vs v2

| series_v2   | series_v1    |   slope_v1 |   p_holm_v1 |   slope_v2 |   p_holm_v2 | change             | definition_change                                                       |
|:------------|:-------------|-----------:|------------:|-----------:|------------:|:-------------------|:------------------------------------------------------------------------|
| lexical_gap | lexical_all  |   0.1037   |  1.647e-155 |  -0.02094  |   3.013e-08 | direction reversed | v1 response = raw CE vs a subsampled pool; v2 = held-out gap            |
| cloning     | cloning_all  |  -0.8083   |  6.045e-19  |  -0.0471   |   0.6065    | sig -> ns          | v1 = subsampled pool (1,337 skills), seed-averaged; v2 = full pool, 0/1 |
| semantic    | semantic_all |  -0.007505 |  4.319e-68  |   0.009245 |   2.008e-60 | direction reversed | v1 = subsampled pool; v2 = full pool + log(desc tokens)                 |

Figure: out/fig_temporal_v2.png.

