## RQ1: naturalness and spread

Canonical sample (31,631 skills). Produced by spread.py; seed 2027. Cross-entropy (bits/token, KenLM order 3, 10-fold GroupKFold) reused from out/naturalness.parquet.

### Spread measures

exact_spread: distinct repos anywhere in the DB (all artifact rows, any location/stars) with the same file_sha, minus the skill's own repo. near_spread: distinct other repos with a representative SKILL.md (dedup_primary = 1, >= 50 tokens) whose body has MinHash Jaccard >= 0.8 with the skill body (5-token shingles, 128 permutations, LSH candidates verified by the MinHash Jaccard estimate). Representative SKILL.md rows with content: 1,842,600; with >= 50 tokens (indexed): 1,803,164. Because only one row per file_sha is representative, near_spread does not count other repos holding a byte-identical copy (those are counted by exact_spread).

Sample skills with < 50 body tokens (queried, but not themselves in the index): 376. LSH candidate rows over all sample skills: 156,099; kept after the Jaccard check: 150,119.

| sample                     | measure      |     n |   pct_zero |   median |   p90 |   max |   mean |
|:---------------------------|:-------------|------:|-----------:|---------:|------:|------:|-------:|
| canonical, all (primary)   | exact_spread | 31631 |      76.06 |     0.00 |  2.00 |   283 |   1.46 |
| canonical, all (primary)   | near_spread  | 31631 |      76.04 |     0.00 |  3.00 |   589 |   3.40 |
| canonical, batch_size < 10 | exact_spread | 21637 |      82.50 |     0.00 |  1.00 |   283 |   0.61 |
| canonical, batch_size < 10 | near_spread  | 21637 |      85.86 |     0.00 |  1.00 |   589 |   2.07 |

Spearman correlation between the two measures (all canonical): 0.394.

### Hurdle models

Model A: glmer binomial, (spread > 0) ~ z_body_ce + z_desc_ce + agent + log_tokens + log_stars + has_scripts + log_age + (1 | repo). Model B (spread > 0 only): glmmTMB nbinom2, spread ~ same predictors + offset(log_age) instead of log_age + (1 | repo); not zero-truncated. Check: glm.nb of Model B without the random intercept, cluster-robust SEs by repo. LRT: each of A and B with vs without z_body_ce and z_desc_ce (same rows, ML). All continuous predictors centred on each model's rows; z_* = cross-entropy / SD (SD on the Model A rows). log_tokens = log(prose tokens); log_age = log(age_days + 1). Rows with both cross-entropies only. Holm within each sample over the 8 cross-entropy Wald tests and 4 LRTs (check excluded).

Excluded from the models: 1 skill(s) with first_commit_at after the 2026-07-23 collection end (negative age).

#### exact_spread, canonical, all (primary)

Model A, odds ratios; n = 31,630 skills, 6,366 repos; converged = True

| term         |     ratio |   ratio_ci_low |   ratio_ci_high |          p |    p_holm |
|:-------------|----------:|---------------:|----------------:|-----------:|----------:|
| (Intercept)  | 0.0001057 |      5.607e-05 |       0.0001993 | 3.369e-176 | nan       |
| z_body_ce    | 0.8992    |      0.8327    |       0.971     | 0.006731   |   0.03365 |
| z_desc_ce    | 1.122     |      1.042     |       1.209     | 0.002448   |   0.01713 |
| agent        | 0.6552    |      0.5274    |       0.8139    | 0.0001335  | nan       |
| c_log_tokens | 0.7365    |      0.6882    |       0.7883    | 1.129e-18  | nan       |
| c_log_stars  | 1.213     |      0.8929    |       1.648     | 0.2167     | nan       |
| has_scripts  | 3.228     |      2.614     |       3.985     | 1.169e-27  | nan       |
| c_log_age    | 2.268     |      1.935     |       2.659     | 5.727e-24  | nan       |

Model B, rate ratios; n = 7,573 skills, 1,423 repos; converged = True

| term         |   ratio |   ratio_ci_low |   ratio_ci_high |         p |   p_holm |
|:-------------|--------:|---------------:|----------------:|----------:|---------:|
| (Intercept)  | 0.02076 |        0.01922 |         0.02243 | 0         |      nan |
| z_body_ce    | 0.9921  |        0.9683  |         1.016   | 0.5226    |        1 |
| z_desc_ce    | 1.011   |        0.9879  |         1.035   | 0.3519    |        1 |
| agent        | 0.7777  |        0.7105  |         0.8512  | 4.931e-08 |      nan |
| c_log_tokens | 0.9428  |        0.9209  |         0.9653  | 9.422e-07 |      nan |
| c_log_stars  | 0.9636  |        0.9306  |         0.9977  | 0.03657   |      nan |
| has_scripts  | 0.9659  |        0.9008  |         1.036   | 0.3297    |      nan |

Check (glm.nb, clustered SE), rate ratios; n = 7,573 skills, 1,423 repos; converged = True

| term         |   ratio |   ratio_ci_low |   ratio_ci_high |         p |   p_holm |
|:-------------|--------:|---------------:|----------------:|----------:|---------:|
| (Intercept)  | 0.07193 |        0.05203 |         0.09943 | 3.767e-57 |      nan |
| z_body_ce    | 1.256   |        1.099   |         1.436   | 0.000832  |      nan |
| z_desc_ce    | 0.8655  |        0.7109  |         1.054   | 0.15      |      nan |
| agent        | 1.162   |        0.5927  |         2.277   | 0.6624    |      nan |
| c_log_tokens | 0.9296  |        0.8268  |         1.045   | 0.222     |      nan |
| c_log_stars  | 0.816   |        0.7231  |         0.9208  | 0.0009746 |      nan |
| has_scripts  | 1.832   |        1.048   |         3.202   | 0.03364   |      nan |

LRT, with vs without z_body_ce + z_desc_ce:

| model          |     n |   chisq |   df |       p |   p_holm | converged_both   |
|:---------------|------:|--------:|-----:|--------:|---------:|:-----------------|
| A_any_spread   | 31630 |  11.93  |    2 | 0.00257 |  0.01713 | True             |
| B_spread_count |  7573 |   0.948 |    2 | 0.6225  |  1       | True             |

#### near_spread, canonical, all (primary)

Model A, odds ratios; n = 31,630 skills, 6,366 repos; converged = True

| term         |     ratio |   ratio_ci_low |   ratio_ci_high |          p |     p_holm |
|:-------------|----------:|---------------:|----------------:|-----------:|-----------:|
| (Intercept)  | 0.0004772 |      0.0003208 |       0.0007099 | 1.338e-311 | nan        |
| z_body_ce    | 0.7612    |      0.7102    |       0.8158    | 1.134e-14  |   9.07e-14 |
| z_desc_ce    | 0.9844    |      0.9209    |       1.052     | 0.643      |   1        |
| agent        | 0.5778    |      0.4798    |       0.6958    | 7.208e-09  | nan        |
| c_log_tokens | 1.535     |      1.444     |       1.632     | 4.849e-43  | nan        |
| c_log_stars  | 1.131     |      0.9278    |       1.378     | 0.2236     | nan        |
| has_scripts  | 1.69      |      1.389     |       2.056     | 1.576e-07  | nan        |
| c_log_age    | 2.807     |      2.448     |       3.22      | 2.686e-49  | nan        |

Model B, rate ratios; n = 7,580 skills, 1,380 repos; converged = True

| term         |   ratio |   ratio_ci_low |   ratio_ci_high |         p |      p_holm |
|:-------------|--------:|---------------:|----------------:|----------:|------------:|
| (Intercept)  | 0.03182 |        0.02862 |         0.03539 | 0         | nan         |
| z_body_ce    | 0.8346  |        0.8088  |         0.8613  | 1.649e-29 |   1.649e-28 |
| z_desc_ce    | 0.7742  |        0.7502  |         0.7989  | 2.542e-57 |   2.797e-56 |
| agent        | 0.9568  |        0.8615  |         1.063   | 0.4089    | nan         |
| c_log_tokens | 1.114   |        1.079   |         1.15    | 2.35e-11  | nan         |
| c_log_stars  | 0.8595  |        0.8184  |         0.9027  | 1.368e-09 | nan         |
| has_scripts  | 1.866   |        1.711   |         2.035   | 3.901e-45 | nan         |

Check (glm.nb, clustered SE), rate ratios; n = 7,580 skills, 1,380 repos; converged = True

| term         |   ratio |   ratio_ci_low |   ratio_ci_high |         p |   p_holm |
|:-------------|--------:|---------------:|----------------:|----------:|---------:|
| (Intercept)  |  0.1611 |         0.1318 |          0.1967 | 1.776e-71 |      nan |
| z_body_ce    |  0.78   |         0.6517 |          0.9335 | 0.00672   |      nan |
| z_desc_ce    |  0.788  |         0.6116 |          1.015  | 0.06537   |      nan |
| agent        |  0.6029 |         0.4152 |          0.8755 | 0.007851  |      nan |
| c_log_tokens |  1.268  |         1.09   |          1.474  | 0.002082  |      nan |
| c_log_stars  |  0.7838 |         0.7074 |          0.8685 | 3.251e-06 |      nan |
| has_scripts  |  2.53   |         1.899  |          3.37   | 2.227e-10 |      nan |

LRT, with vs without z_body_ce + z_desc_ce:

| model          |     n |   chisq |   df |          p |     p_holm | converged_both   |
|:---------------|------:|--------:|-----:|-----------:|-----------:|:-----------------|
| A_any_spread   | 31630 |   82.51 |    2 | 1.209e-18  | 1.088e-17  | True             |
| B_spread_count |  7580 |  765.2  |    2 | 6.846e-167 | 8.215e-166 | True             |

#### exact_spread, canonical, batch_size < 10

Model A, odds ratios; n = 21,636 skills, 6,201 repos; converged = True

| term         |     ratio |   ratio_ci_low |   ratio_ci_high |         p |      p_holm |
|:-------------|----------:|---------------:|----------------:|----------:|------------:|
| (Intercept)  | 0.0001041 |      5.313e-05 |       0.0002038 | 1.79e-157 | nan         |
| z_body_ce    | 0.7857    |      0.7073    |       0.8728    | 6.933e-06 |   4.853e-05 |
| z_desc_ce    | 1.058     |      0.9582    |       1.169     | 0.2635    |   0.5271    |
| agent        | 0.7494    |      0.5721    |       0.9817    | 0.03625   | nan         |
| c_log_tokens | 0.8314    |      0.7553    |       0.9153    | 0.0001661 | nan         |
| c_log_stars  | 1.197     |      0.8658    |       1.654     | 0.2769    | nan         |
| has_scripts  | 1.269     |      0.9464    |       1.702     | 0.1114    | nan         |
| c_log_age    | 3.328     |      2.704     |       4.097     | 8.389e-30 | nan         |

Model B, rate ratios; n = 3,786 skills, 1,326 repos; converged = True

| term         |   ratio |   ratio_ci_low |   ratio_ci_high |         p |      p_holm |
|:-------------|--------:|---------------:|----------------:|----------:|------------:|
| (Intercept)  | 0.01855 |        0.01711 |         0.02012 | 0         | nan         |
| z_body_ce    | 0.9808  |        0.9416  |         1.022   | 0.352     |   0.5271    |
| z_desc_ce    | 0.9287  |        0.8941  |         0.9647  | 0.0001347 |   0.0006737 |
| agent        | 0.9292  |        0.8349  |         1.034   | 0.1787    | nan         |
| c_log_tokens | 1.029   |        0.9906  |         1.07    | 0.1395    | nan         |
| c_log_stars  | 0.9652  |        0.9316  |         1       | 0.05017   | nan         |
| has_scripts  | 0.8875  |        0.7901  |         0.9969  | 0.04418   | nan         |

Check (glm.nb, clustered SE), rate ratios; n = 3,786 skills, 1,326 repos; converged = True

| term         |   ratio |   ratio_ci_low |   ratio_ci_high |         p |   p_holm |
|:-------------|--------:|---------------:|----------------:|----------:|---------:|
| (Intercept)  | 0.05917 |         0.04   |         0.08752 | 1.755e-45 |      nan |
| z_body_ce    | 1.146   |         1.013  |         1.296   | 0.03046   |      nan |
| z_desc_ce    | 0.7091  |         0.5878 |         0.8553  | 0.0003257 |      nan |
| agent        | 0.5903  |         0.3729 |         0.9344  | 0.02449   |      nan |
| c_log_tokens | 1.095   |         0.8706 |         1.377   | 0.4382    |      nan |
| c_log_stars  | 0.8938  |         0.7783 |         1.026   | 0.1118    |      nan |
| has_scripts  | 0.5939  |         0.4286 |         0.8228  | 0.001735  |      nan |

LRT, with vs without z_body_ce + z_desc_ce:

| model          |     n |   chisq |   df |         p |    p_holm | converged_both   |
|:---------------|------:|--------:|-----:|----------:|----------:|:-----------------|
| A_any_spread   | 21636 |   22.76 |    2 | 1.141e-05 | 6.844e-05 | True             |
| B_spread_count |  3786 |   24.32 |    2 | 5.228e-06 | 4.183e-05 | True             |

#### near_spread, canonical, batch_size < 10

Model A, odds ratios; n = 21,636 skills, 6,201 repos; converged = True

| term         |     ratio |   ratio_ci_low |   ratio_ci_high |          p |     p_holm |
|:-------------|----------:|---------------:|----------------:|-----------:|-----------:|
| (Intercept)  | 0.0003734 |      0.0002414 |       0.0005778 | 3.028e-275 | nan        |
| z_body_ce    | 0.605     |      0.5465    |       0.6698    | 3.711e-22  |   3.34e-21 |
| z_desc_ce    | 0.8585    |      0.7833    |       0.9409    | 0.001103   |   0.004411 |
| agent        | 0.7403    |      0.5877    |       0.9324    | 0.01063    | nan        |
| c_log_tokens | 1.603     |      1.466     |       1.753     | 4.225e-25  | nan        |
| c_log_stars  | 1.125     |      0.9083    |       1.393     | 0.2807     | nan        |
| has_scripts  | 1.352     |      1.041     |       1.755     | 0.02369    | nan        |
| c_log_age    | 2.876     |      2.411     |       3.431     | 8.572e-32  | nan        |

Model B, rate ratios; n = 3,059 skills, 1,259 repos; converged = True

| term         |   ratio |   ratio_ci_low |   ratio_ci_high |         p |      p_holm |
|:-------------|--------:|---------------:|----------------:|----------:|------------:|
| (Intercept)  | 0.03465 |        0.03088 |         0.03888 | 0         | nan         |
| z_body_ce    | 0.9112  |        0.8549  |         0.9711  | 0.004191  |   0.01257   |
| z_desc_ce    | 0.6119  |        0.5792  |         0.6465  | 1.11e-68  |   1.221e-67 |
| agent        | 0.9387  |        0.8029  |         1.098   | 0.4276    | nan         |
| c_log_tokens | 1.205   |        1.133   |         1.281   | 2.525e-09 | nan         |
| c_log_stars  | 0.8615  |        0.8196  |         0.9055  | 4.586e-09 | nan         |
| has_scripts  | 1.261   |        1.069   |         1.487   | 0.005984  | nan         |

Check (glm.nb, clustered SE), rate ratios; n = 3,059 skills, 1,259 repos; converged = True

| term         |   ratio |   ratio_ci_low |   ratio_ci_high |         p |   p_holm |
|:-------------|--------:|---------------:|----------------:|----------:|---------:|
| (Intercept)  |  0.1478 |         0.1157 |          0.189  | 1.348e-52 |      nan |
| z_body_ce    |  0.7192 |         0.5823 |          0.8884 | 0.002224  |      nan |
| z_desc_ce    |  0.654  |         0.5057 |          0.8458 | 0.001208  |      nan |
| agent        |  0.584  |         0.3934 |          0.8671 | 0.007648  |      nan |
| c_log_tokens |  1.453  |         1.267  |          1.668  | 9.985e-08 |      nan |
| c_log_stars  |  0.7787 |         0.7055 |          0.8595 | 6.778e-07 |      nan |
| has_scripts  |  1.634  |         1.072  |          2.49   | 0.0223    |      nan |

LRT, with vs without z_body_ce + z_desc_ce:

| model          |     n |   chisq |   df |          p |     p_holm | converged_both   |
|:---------------|------:|--------:|-----:|-----------:|-----------:|:-----------------|
| A_any_spread   | 21636 |   192.2 |    2 | 1.827e-42  | 1.827e-41  | True             |
| B_spread_count |  3059 |   511.1 |    2 | 1.035e-111 | 1.243e-110 | True             |

### Holm-adjusted tests

| sample               | measure      | test                               |          p |     p_holm | sig_holm_0.05   |
|:---------------------|:-------------|:-----------------------------------|-----------:|-----------:|:----------------|
| all_canonical        | exact_spread | A_any_spread z_body_ce             | 0.006731   | 0.03365    | True            |
| all_canonical        | exact_spread | A_any_spread z_desc_ce             | 0.002448   | 0.01713    | True            |
| all_canonical        | exact_spread | B_spread_count z_body_ce           | 0.5226     | 1          | False           |
| all_canonical        | exact_spread | B_spread_count z_desc_ce           | 0.3519     | 1          | False           |
| all_canonical        | near_spread  | A_any_spread z_body_ce             | 1.134e-14  | 9.07e-14   | True            |
| all_canonical        | near_spread  | A_any_spread z_desc_ce             | 0.643      | 1          | False           |
| all_canonical        | near_spread  | B_spread_count z_body_ce           | 1.649e-29  | 1.649e-28  | True            |
| all_canonical        | near_spread  | B_spread_count z_desc_ce           | 2.542e-57  | 2.797e-56  | True            |
| canonical_batch_lt10 | exact_spread | A_any_spread z_body_ce             | 6.933e-06  | 4.853e-05  | True            |
| canonical_batch_lt10 | exact_spread | A_any_spread z_desc_ce             | 0.2635     | 0.5271     | False           |
| canonical_batch_lt10 | exact_spread | B_spread_count z_body_ce           | 0.352      | 0.5271     | False           |
| canonical_batch_lt10 | exact_spread | B_spread_count z_desc_ce           | 0.0001347  | 0.0006737  | True            |
| canonical_batch_lt10 | near_spread  | A_any_spread z_body_ce             | 3.711e-22  | 3.34e-21   | True            |
| canonical_batch_lt10 | near_spread  | A_any_spread z_desc_ce             | 0.001103   | 0.004411   | True            |
| canonical_batch_lt10 | near_spread  | B_spread_count z_body_ce           | 0.004191   | 0.01257    | True            |
| canonical_batch_lt10 | near_spread  | B_spread_count z_desc_ce           | 1.11e-68   | 1.221e-67  | True            |
| all_canonical        | exact_spread | A_any_spread LRT (both CE terms)   | 0.00257    | 0.01713    | True            |
| all_canonical        | exact_spread | B_spread_count LRT (both CE terms) | 0.6225     | 1          | False           |
| all_canonical        | near_spread  | A_any_spread LRT (both CE terms)   | 1.209e-18  | 1.088e-17  | True            |
| all_canonical        | near_spread  | B_spread_count LRT (both CE terms) | 6.846e-167 | 8.215e-166 | True            |
| canonical_batch_lt10 | exact_spread | A_any_spread LRT (both CE terms)   | 1.141e-05  | 6.844e-05  | True            |
| canonical_batch_lt10 | exact_spread | B_spread_count LRT (both CE terms) | 5.228e-06  | 4.183e-05  | True            |
| canonical_batch_lt10 | near_spread  | A_any_spread LRT (both CE terms)   | 1.827e-42  | 1.827e-41  | True            |
| canonical_batch_lt10 | near_spread  | B_spread_count LRT (both CE terms) | 1.035e-111 | 1.243e-110 | True            |

