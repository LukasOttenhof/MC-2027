## RQ2 v3: convergence over time

Sample out/sample_canonical_v3.parquet (30,902 skills). Produced by temporal_v2.py --tag v3; lexical seeds 2027-2031, MinHash seed 2027. Skill bodies cleaned as in naturalness_v2 before the prose/code split and before MinHash. Pool for month t = all sample skills first committed before t. Cloning and semantic use the full pool (one value per skill); lexical uses a held-out novelty gap; the semantic model includes log(description tokens). Semantic response = mean cosine similarity to all earlier descriptions (max kept as a descriptive column, no trend test).

### Cohorts

Prose tokens after cleaning; pool_skills = full pool size for that evaluation month.

| cohort   |    n |   agent_share |   median_prose_tokens |   median_desc_tokens |   prose_tokens_total |   pool_skills |
|:---------|-----:|--------------:|----------------------:|---------------------:|---------------------:|--------------:|
| 2025Q4   | 1303 |         0.357 |               902.000 |               38.000 |              1662486 |             0 |
| 2026-01  | 2880 |         0.369 |               886.500 |               36.000 |              3149425 |          1303 |
| 2026-02  | 3389 |         0.413 |               768.000 |               32.000 |              3710996 |          4183 |
| 2026-03  | 5221 |         0.367 |               843.000 |               38.000 |              6643933 |          7572 |
| 2026-04  | 4833 |         0.327 |               928.000 |               46.000 |              6780718 |         12793 |
| 2026-05  | 4767 |         0.353 |              1059.000 |               54.000 |              7646938 |         17626 |
| 2026-06  | 6231 |         0.264 |              1052.000 |               60.000 |              9561559 |         22393 |
| 2026-07  | 2278 |         0.381 |              1346.000 |               72.000 |              4248515 |         28624 |

Lexical token budget (seed cohort cleaned prose tokens): 1,662,486; 10% of each subsample held out of training.

Near-duplicate pairs within the sample (cleaned bodies, MinHash Jaccard >= 0.8): 1,683; skills with at least one: 1,587.

### Lexical pools

Means over the 5 seeds.

| month   |   subsample_docs |   train_docs |   train_tokens |   held_docs |
|:--------|-----------------:|-------------:|---------------:|------------:|
| 2026-01 |             1303 |         1173 |        1499815 |         130 |
| 2026-02 |             1443 |         1299 |        1499808 |         144 |
| 2026-03 |             1473 |         1326 |        1495217 |         147 |
| 2026-04 |             1405 |         1264 |        1501191 |         141 |
| 2026-05 |             1339 |         1206 |        1497054 |         134 |
| 2026-06 |             1226 |         1103 |        1495410 |         123 |
| 2026-07 |             1181 |         1063 |        1510897 |         118 |

### Lexical: new vs held-out pool skills

Per seed: median CE of month-t skills (new), median CE of held-out pool skills (held), median of per-skill gaps (gap). Shown: mean over the 5 seeds [min, max]. gap_median_seed_averaged = median over skills of the seed-averaged gap (the trend-model response).

| month   | new_median           | held_median          | gap_median           |   gap_median_seed_averaged |
|:--------|:---------------------|:---------------------|:---------------------|---------------------------:|
| 2026-01 | 7.356 [7.350, 7.360] | 6.867 [6.769, 7.014] | 0.489 [0.343, 0.581] |                      0.492 |
| 2026-02 | 7.386 [7.372, 7.397] | 7.032 [6.957, 7.130] | 0.354 [0.267, 0.428] |                      0.357 |
| 2026-03 | 7.495 [7.482, 7.514] | 7.112 [6.967, 7.221] | 0.383 [0.273, 0.518] |                      0.38  |
| 2026-04 | 7.589 [7.582, 7.596] | 7.283 [7.176, 7.442] | 0.306 [0.147, 0.406] |                      0.302 |
| 2026-05 | 7.684 [7.676, 7.696] | 7.299 [7.174, 7.354] | 0.385 [0.322, 0.522] |                      0.376 |
| 2026-06 | 7.920 [7.915, 7.927] | 7.381 [7.313, 7.456] | 0.538 [0.471, 0.605] |                      0.532 |
| 2026-07 | 7.924 [7.904, 7.951] | 7.456 [7.242, 7.554] | 0.468 [0.359, 0.697] |                      0.466 |

### Cloning and semantic (full pool), with token medians

semantic_median = median mean cosine (trend-model response); semantic_max_median is descriptive only.

| month   |    n |   cloning_n |   cloning_share |   semantic_median |   semantic_max_median |   median_prose_tokens |   median_desc_tokens |   pool_skills |
|:--------|-----:|------------:|----------------:|------------------:|----------------------:|----------------------:|---------------------:|--------------:|
| 2026-01 | 2880 |          44 |         0.01528 |            0.166  |                0.5431 |                 886.5 |                   36 |          1303 |
| 2026-02 | 3389 |          67 |         0.01977 |            0.1544 |                0.5811 |                 768   |                   32 |          4183 |
| 2026-03 | 5221 |          63 |         0.01207 |            0.1557 |                0.5961 |                 843   |                   38 |          7572 |
| 2026-04 | 4833 |          69 |         0.01428 |            0.153  |                0.6008 |                 928   |                   46 |         12793 |
| 2026-05 | 4767 |         138 |         0.02895 |            0.1574 |                0.6103 |                1059   |                   54 |         17626 |
| 2026-06 | 6231 |         221 |         0.03547 |            0.1521 |                0.6022 |                1052   |                   60 |         22393 |
| 2026-07 | 2278 |          42 |         0.01844 |            0.1569 |                0.6039 |                1346   |                   72 |         28624 |

### Trend tests

Slope per month (month_index centred). lexical_gap and semantic (mean cosine): lmer, REML (semantic adds log description tokens); cloning: glmer binomial on the 0/1 near_copy (log-odds), default optimizer, refitted with bobyqa if not converged. Wald 95% CI. Holm over the 3 slopes.

All fits (convergence and singularity for every model):

| series      | attempt   | method                                                                    |   estimate |        se |         p |     n |   n_repos | converged   | singular   |   note |
|:------------|:----------|:--------------------------------------------------------------------------|-----------:|----------:|----------:|------:|----------:|:------------|:-----------|-------:|
| lexical_gap | default   | lme4::lmer (1|repo), REML                                                 |  -0.01123  | 0.003564  | 0.001633  | 29599 |      6050 | True        | False      |    nan |
| cloning     | default   | lme4::glmer binomial (1|repo), default optimizer; slope on log-odds scale |  -0.05118  | 0.09145   | 0.5757    | 29599 |      6050 | True        | False      |    nan |
| semantic    | default   | lme4::lmer (1|repo), REML                                                 |  -0.002842 | 0.0002073 | 8.555e-43 | 29599 |      6050 | True        | False      |    nan |

Reported slopes:

| series      | attempt   |   estimate |    ci_low |   ci_high |         p |    p_holm | converged   | singular   |
|:------------|:----------|-----------:|----------:|----------:|----------:|----------:|:------------|:-----------|
| lexical_gap | default   |  -0.01123  | -0.01821  | -0.004242 | 0.001633  | 0.003265  | True        | False      |
| cloning     | default   |  -0.05118  | -0.2304   |  0.1281   | 0.5757    | 0.5757    | True        | False      |
| semantic    | default   |  -0.002842 | -0.003248 | -0.002436 | 8.555e-43 | 2.566e-42 | True        | False      |

Cloning slope as odds ratio per month: 0.950 [0.794, 1.137].

### Robustness: without 2026-07

Same three models fitted without the 2026-07 cohort (partial month); Holm over these 3 slopes separately. Pools and per-skill values are unchanged (later months never enter earlier pools).

| series      |   estimate_main |   ci_low_main |   ci_high_main |   p_holm_main |   n_main | converged_main   | singular_main   |   estimate_robust |   ci_low_robust |   ci_high_robust |   p_holm_robust |   n_robust | converged_robust   | singular_robust   | attempt   |
|:------------|----------------:|--------------:|---------------:|--------------:|---------:|:-----------------|:----------------|------------------:|----------------:|-----------------:|----------------:|-----------:|:-------------------|:------------------|:----------|
| lexical_gap |       -0.01123  |     -0.01821  |      -0.004242 |     0.003265  |    29599 | True             | False           |         -0.01902  |        -0.02733 |        -0.0107   |       1.468e-05 |      27321 | True               | False             | default   |
| cloning     |       -0.05118  |     -0.2304   |       0.1281   |     0.5757    |    29599 | True             | False           |         -0.02913  |        -0.2483  |         0.19     |       0.7945    |      27321 | True               | False             | default   |
| semantic    |       -0.002842 |     -0.003248 |      -0.002436 |     2.566e-42 |    29599 | True             | False           |         -0.003371 |        -0.00385 |        -0.002893 |       6.343e-43 |      27321 | True               | False             | default   |

### v2 vs v3

| series      | series_v2   |   slope_v2 |   p_holm_v2 |   slope_v3 |   p_holm_v3 | change                          | definition_change                                  |
|:------------|:------------|-----------:|------------:|-----------:|------------:|:--------------------------------|:---------------------------------------------------|
| lexical_gap | lexical_gap |  -0.02094  |   3.013e-08 |  -0.01123  |   0.003265  | same direction and significance | same definition; filtered sample                   |
| cloning     | cloning     |  -0.0471   |   0.6065    |  -0.05118  |   0.5757    | same direction and significance | same definition; filtered sample                   |
| semantic    | semantic    |   0.009245 |   2.008e-60 |  -0.002842 |   2.566e-42 | direction reversed              | v2 = max cosine; v3 = mean cosine; filtered sample |

Figure: out/fig_temporal_v3.png.

