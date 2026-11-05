## RQ1 v3: naturalness and spread

Sample out/sample_canonical_v3.parquet (30,902 skills). Produced by spread_v2.py --tag v3; seed 2027. Spread measures as in "RQ1: naturalness and spread" (out/spread.parquet). Changes from v1: cross-entropy and prose tokens from out/naturalness_v3.parquet (cleaned skill bodies); Model B is a zero-truncated negative binomial (glmmTMB truncated_nbinom2) on spread > 0, and its LRT uses the same family. Model A, the population-average check (glm.nb, not truncated, cluster-robust SEs by repo), centring, z-scaling and the Holm family (8 cross-entropy Wald tests + 4 LRTs per sample) are as in v1. near_spread is the primary measure.

Rows per model: skills with both cross-entropies and age_days >= 0 (1 skill has a first commit after the collection end).

#### near_spread, canonical, all (primary)

Model A, odds ratios; n = 30,901 skills, 6,270 repos; converged = True

| term         |     ratio |   ratio_ci_low |   ratio_ci_high |          p |      p_holm |
|:-------------|----------:|---------------:|----------------:|-----------:|------------:|
| (Intercept)  | 0.0004585 |      0.0003054 |       0.0006883 | 3.777e-301 | nan         |
| z_body_ce    | 0.75      |      0.6965    |       0.8076    | 2.545e-14  |   2.036e-13 |
| z_desc_ce    | 1.003     |      0.9356    |       1.075     | 0.9348     |   0.9348    |
| agent        | 0.5705    |      0.4735    |       0.6874    | 3.599e-09  | nan         |
| c_log_tokens | 1.516     |      1.42      |       1.619     | 1.063e-35  | nan         |
| c_log_stars  | 1.127     |      0.9208    |       1.379     | 0.2461     | nan         |
| has_scripts  | 1.715     |      1.407     |       2.091     | 9.61e-08   | nan         |
| c_log_age    | 2.825     |      2.462     |       3.242     | 1.634e-49  | nan         |

Model B (zero-truncated NB), rate ratios; n = 7,500 skills, 1,376 repos; converged = True

| term         |    ratio |   ratio_ci_low |   ratio_ci_high |         p |      p_holm |
|:-------------|---------:|---------------:|----------------:|----------:|------------:|
| (Intercept)  | 0.005475 |       0.004383 |        0.006838 | 0         | nan         |
| z_body_ce    | 0.6826   |       0.6492   |        0.7178   | 3.681e-50 |   4.049e-49 |
| z_desc_ce    | 0.7888   |       0.7521   |        0.8273   | 1.623e-22 |   1.623e-21 |
| agent        | 1.123    |       0.948    |        1.331    | 0.1792    | nan         |
| c_log_tokens | 1.197    |       1.139    |        1.258    | 1.847e-12 | nan         |
| c_log_stars  | 0.7405   |       0.6731   |        0.8147   | 6.821e-10 | nan         |
| has_scripts  | 2.249    |       1.958    |        2.582    | 1.756e-30 | nan         |

Check (glm.nb, clustered SE), rate ratios; n = 7,500 skills, 1,376 repos; converged = True

| term         |   ratio |   ratio_ci_low |   ratio_ci_high |         p |   p_holm |
|:-------------|--------:|---------------:|----------------:|----------:|---------:|
| (Intercept)  |  0.1591 |         0.131  |          0.1932 | 8.516e-77 |      nan |
| z_body_ce    |  0.7152 |         0.5871 |          0.8712 | 0.0008693 |      nan |
| z_desc_ce    |  0.858  |         0.6617 |          1.113  | 0.2482    |      nan |
| agent        |  0.6008 |         0.4111 |          0.8781 | 0.008506  |      nan |
| c_log_tokens |  1.291  |         1.103  |          1.512  | 0.001466  |      nan |
| c_log_stars  |  0.7767 |         0.7015 |          0.8601 | 1.178e-06 |      nan |
| has_scripts  |  2.697  |         1.98   |          3.673  | 3.114e-10 |      nan |

LRT, with vs without z_body_ce + z_desc_ce:

| model          |     n |   chisq |   df |          p |     p_holm | converged_both   |
|:---------------|------:|--------:|-----:|-----------:|-----------:|:-----------------|
| A_any_spread   | 30901 |   79.53 |    2 | 5.374e-18  | 4.837e-17  | True             |
| B_spread_count |  7500 |  678.4  |    2 | 4.791e-148 | 5.749e-147 | True             |

#### exact_spread, canonical, all (primary)

Model A, odds ratios; n = 30,901 skills, 6,270 repos; converged = True

| term         |     ratio |   ratio_ci_low |   ratio_ci_high |          p |   p_holm |
|:-------------|----------:|---------------:|----------------:|-----------:|---------:|
| (Intercept)  | 0.0001064 |      5.609e-05 |       0.0002018 | 1.273e-172 | nan      |
| z_body_ce    | 0.9651    |      0.89      |       1.046     | 0.3897     |   0.8368 |
| z_desc_ce    | 1.097     |      1.015     |       1.185     | 0.01958    |   0.1371 |
| agent        | 0.6556    |      0.5264    |       0.8165    | 0.0001629  | nan      |
| c_log_tokens | 0.7033    |      0.6537    |       0.7567    | 4.262e-21  | nan      |
| c_log_stars  | 1.216     |      0.8933    |       1.656     | 0.2137     | nan      |
| has_scripts  | 3.223     |      2.606     |       3.986     | 3.953e-27  | nan      |
| c_log_age    | 2.26      |      1.926     |       2.652     | 1.719e-23  | nan      |

Model B (zero-truncated NB), rate ratios; n = 7,370 skills, 1,404 repos; converged = True

| term         |    ratio |   ratio_ci_low |   ratio_ci_high |         p |   p_holm |
|:-------------|---------:|---------------:|----------------:|----------:|---------:|
| (Intercept)  | 0.007646 |       0.006627 |        0.008821 | 0         | nan      |
| z_body_ce    | 0.9775   |       0.944    |        1.012    | 0.1996    |   0.7984 |
| z_desc_ce    | 1.024    |       0.9917   |        1.057    | 0.1483    |   0.7414 |
| agent        | 0.6543   |       0.5696   |        0.7517   | 2.047e-09 | nan      |
| c_log_tokens | 0.8958   |       0.8664   |        0.9261   | 9.311e-11 | nan      |
| c_log_stars  | 0.9222   |       0.8673   |        0.9805   | 0.009656  | nan      |
| has_scripts  | 0.9851   |       0.897    |        1.082    | 0.7525    | nan      |

Check (glm.nb, clustered SE), rate ratios; n = 7,370 skills, 1,404 repos; converged = True

| term         |   ratio |   ratio_ci_low |   ratio_ci_high |         p |   p_holm |
|:-------------|--------:|---------------:|----------------:|----------:|---------:|
| (Intercept)  | 0.07361 |        0.05334 |          0.1016 | 8.911e-57 |      nan |
| z_body_ce    | 1.248   |        1.112   |          1.4    | 0.0001676 |      nan |
| z_desc_ce    | 0.8592  |        0.7093  |          1.041  | 0.1208    |      nan |
| agent        | 1.167   |        0.6063  |          2.247  | 0.6438    |      nan |
| c_log_tokens | 0.8811  |        0.7654  |          1.014  | 0.0781    |      nan |
| c_log_stars  | 0.8161  |        0.7242  |          0.9198 | 0.0008637 |      nan |
| has_scripts  | 1.782   |        1.058   |          3      | 0.02975   |      nan |

LRT, with vs without z_body_ce + z_desc_ce:

| model          |     n |   chisq |   df |       p |   p_holm | converged_both   |
|:---------------|------:|--------:|-----:|--------:|---------:|:-----------------|
| A_any_spread   | 30901 |   5.807 |    2 | 0.05483 |   0.329  | True             |
| B_spread_count |  7370 |   2.554 |    2 | 0.2789  |   0.8368 | True             |

#### near_spread, canonical, batch_size < 10

Model A, odds ratios; n = 21,224 skills, 6,110 repos; converged = True

| term         |     ratio |   ratio_ci_low |   ratio_ci_high |          p |      p_holm |
|:-------------|----------:|---------------:|----------------:|-----------:|------------:|
| (Intercept)  | 0.0003639 |      0.0002336 |        0.000567 | 2.071e-268 | nan         |
| z_body_ce    | 0.6035    |      0.5434    |        0.6702   | 3.571e-21  |   3.214e-20 |
| z_desc_ce    | 0.895     |      0.8144    |        0.9836   | 0.02125    |   0.06374   |
| agent        | 0.7331    |      0.582     |        0.9234   | 0.008383   | nan         |
| c_log_tokens | 1.618     |      1.473     |        1.776    | 5.475e-24  | nan         |
| c_log_stars  | 1.121     |      0.9016    |        1.393    | 0.3047     | nan         |
| has_scripts  | 1.353     |      1.042     |        1.757    | 0.02351    | nan         |
| c_log_age    | 2.973     |      2.489     |        3.551    | 2.643e-33  | nan         |

Model B (zero-truncated NB), rate ratios; n = 3,045 skills, 1,255 repos; converged = True

| term         |    ratio |   ratio_ci_low |   ratio_ci_high |         p |      p_holm |
|:-------------|---------:|---------------:|----------------:|----------:|------------:|
| (Intercept)  | 0.006423 |       0.004994 |        0.008262 | 0         | nan         |
| z_body_ce    | 0.7525   |       0.6655   |        0.8508   | 5.71e-06  |   4.568e-05 |
| z_desc_ce    | 0.4857   |       0.4371   |        0.5396   | 3.742e-41 |   4.117e-40 |
| agent        | 0.8966   |       0.6545   |        1.228    | 0.497     | nan         |
| c_log_tokens | 1.407    |       1.253    |        1.579    | 6.96e-09  | nan         |
| c_log_stars  | 0.7332   |       0.6652   |        0.8082   | 4.162e-10 | nan         |
| has_scripts  | 1.435    |       1.052    |        1.96     | 0.02282   | nan         |

Check (glm.nb, clustered SE), rate ratios; n = 3,045 skills, 1,255 repos; converged = True

| term         |   ratio |   ratio_ci_low |   ratio_ci_high |         p |   p_holm |
|:-------------|--------:|---------------:|----------------:|----------:|---------:|
| (Intercept)  |  0.1416 |         0.1116 |          0.1796 | 1.835e-58 |      nan |
| z_body_ce    |  0.6115 |         0.5006 |          0.7471 | 1.479e-06 |      nan |
| z_desc_ce    |  0.7347 |         0.5687 |          0.9492 | 0.01832   |      nan |
| agent        |  0.5884 |         0.4026 |          0.86   | 0.006163  |      nan |
| c_log_tokens |  1.556  |         1.357  |          1.784  | 2.479e-10 |      nan |
| c_log_stars  |  0.7774 |         0.7066 |          0.8553 | 2.4e-07   |      nan |
| has_scripts  |  1.638  |         1.072  |          2.503  | 0.02263   |      nan |

LRT, with vs without z_body_ce + z_desc_ce:

| model          |     n |   chisq |   df |         p |    p_holm | converged_both   |
|:---------------|------:|--------:|-----:|----------:|----------:|:-----------------|
| A_any_spread   | 21224 |   181   |    2 | 4.966e-40 | 4.966e-39 | True             |
| B_spread_count |  3045 |   428.2 |    2 | 1.032e-93 | 1.239e-92 | True             |

#### exact_spread, canonical, batch_size < 10

Model A, odds ratios; n = 21,224 skills, 6,110 repos; converged = True

| term         |     ratio |   ratio_ci_low |   ratio_ci_high |          p |     p_holm |
|:-------------|----------:|---------------:|----------------:|-----------:|-----------:|
| (Intercept)  | 0.0001043 |      5.289e-05 |       0.0002059 | 4.377e-154 | nan        |
| z_body_ce    | 0.8304    |      0.7443    |       0.9265    | 0.0008765  |   0.005259 |
| z_desc_ce    | 1.043     |      0.9401    |       1.157     | 0.4285     |   0.8228   |
| agent        | 0.7458    |      0.5674    |       0.9803    | 0.03553    | nan        |
| c_log_tokens | 0.8123    |      0.7326    |       0.9007    | 7.982e-05  | nan        |
| c_log_stars  | 1.195     |      0.8619    |       1.657     | 0.2853     | nan        |
| has_scripts  | 1.248     |      0.9278    |       1.679     | 0.1431     | nan        |
| c_log_age    | 3.27      |      2.658     |       4.023     | 4.004e-29  | nan        |

Model B (zero-truncated NB), rate ratios; n = 3,698 skills, 1,308 repos; converged = True

| term         |    ratio |   ratio_ci_low |   ratio_ci_high |        p |     p_holm |
|:-------------|---------:|---------------:|----------------:|---------:|-----------:|
| (Intercept)  | 0.006603 |       0.005654 |        0.007711 | 0        | nan        |
| z_body_ce    | 0.9701   |       0.9024   |        1.043    | 0.4114   |   0.8228   |
| z_desc_ce    | 0.9021   |       0.8447   |        0.9635   | 0.002148 |   0.008591 |
| agent        | 0.8339   |       0.6928   |        1.004    | 0.05485  | nan        |
| c_log_tokens | 0.996    |       0.9292   |        1.068    | 0.9111   | nan        |
| c_log_stars  | 0.9191   |       0.8629   |        0.9788   | 0.008648 | nan        |
| has_scripts  | 0.9106   |       0.7543   |        1.099    | 0.3293   | nan        |

Check (glm.nb, clustered SE), rate ratios; n = 3,698 skills, 1,308 repos; converged = True

| term         |   ratio |   ratio_ci_low |   ratio_ci_high |         p |   p_holm |
|:-------------|--------:|---------------:|----------------:|----------:|---------:|
| (Intercept)  | 0.06092 |        0.04051 |         0.09162 | 3.579e-41 |      nan |
| z_body_ce    | 1.062   |        0.9431  |         1.196   | 0.3209    |      nan |
| z_desc_ce    | 0.7403  |        0.6246  |         0.8775  | 0.000528  |      nan |
| agent        | 0.572   |        0.3555  |         0.9205  | 0.02138   |      nan |
| c_log_tokens | 1.142   |        0.8676  |         1.504   | 0.3432    |      nan |
| c_log_stars  | 0.8961  |        0.7767  |         1.034   | 0.1326    |      nan |
| has_scripts  | 0.5945  |        0.4284  |         0.8248  | 0.001855  |      nan |

LRT, with vs without z_body_ce + z_desc_ce:

| model          |     n |   chisq |   df |         p |    p_holm | converged_both   |
|:---------------|------:|--------:|-----:|----------:|----------:|:-----------------|
| A_any_spread   | 21224 |   13.12 |    2 | 0.001416  | 0.007082  | True             |
| B_spread_count |  3698 |   19.3  |    2 | 6.456e-05 | 0.0004519 | True             |

### Holm-adjusted tests

| sample               | measure      | test                               |          p |     p_holm | sig_holm_0.05   |
|:---------------------|:-------------|:-----------------------------------|-----------:|-----------:|:----------------|
| all_canonical        | near_spread  | A_any_spread z_body_ce             | 2.545e-14  | 2.036e-13  | True            |
| all_canonical        | near_spread  | A_any_spread z_desc_ce             | 0.9348     | 0.9348     | False           |
| all_canonical        | near_spread  | B_spread_count z_body_ce           | 3.681e-50  | 4.049e-49  | True            |
| all_canonical        | near_spread  | B_spread_count z_desc_ce           | 1.623e-22  | 1.623e-21  | True            |
| all_canonical        | near_spread  | A_any_spread LRT (both CE terms)   | 5.374e-18  | 4.837e-17  | True            |
| all_canonical        | near_spread  | B_spread_count LRT (both CE terms) | 4.791e-148 | 5.749e-147 | True            |
| all_canonical        | exact_spread | A_any_spread z_body_ce             | 0.3897     | 0.8368     | False           |
| all_canonical        | exact_spread | A_any_spread z_desc_ce             | 0.01958    | 0.1371     | False           |
| all_canonical        | exact_spread | B_spread_count z_body_ce           | 0.1996     | 0.7984     | False           |
| all_canonical        | exact_spread | B_spread_count z_desc_ce           | 0.1483     | 0.7414     | False           |
| all_canonical        | exact_spread | A_any_spread LRT (both CE terms)   | 0.05483    | 0.329      | False           |
| all_canonical        | exact_spread | B_spread_count LRT (both CE terms) | 0.2789     | 0.8368     | False           |
| canonical_batch_lt10 | near_spread  | A_any_spread z_body_ce             | 3.571e-21  | 3.214e-20  | True            |
| canonical_batch_lt10 | near_spread  | A_any_spread z_desc_ce             | 0.02125    | 0.06374    | False           |
| canonical_batch_lt10 | near_spread  | B_spread_count z_body_ce           | 5.71e-06   | 4.568e-05  | True            |
| canonical_batch_lt10 | near_spread  | B_spread_count z_desc_ce           | 3.742e-41  | 4.117e-40  | True            |
| canonical_batch_lt10 | near_spread  | A_any_spread LRT (both CE terms)   | 4.966e-40  | 4.966e-39  | True            |
| canonical_batch_lt10 | near_spread  | B_spread_count LRT (both CE terms) | 1.032e-93  | 1.239e-92  | True            |
| canonical_batch_lt10 | exact_spread | A_any_spread z_body_ce             | 0.0008765  | 0.005259   | True            |
| canonical_batch_lt10 | exact_spread | A_any_spread z_desc_ce             | 0.4285     | 0.8228     | False           |
| canonical_batch_lt10 | exact_spread | B_spread_count z_body_ce           | 0.4114     | 0.8228     | False           |
| canonical_batch_lt10 | exact_spread | B_spread_count z_desc_ce           | 0.002148   | 0.008591   | True            |
| canonical_batch_lt10 | exact_spread | A_any_spread LRT (both CE terms)   | 0.001416   | 0.007082   | True            |
| canonical_batch_lt10 | exact_spread | B_spread_count LRT (both CE terms) | 6.456e-05  | 0.0004519  | True            |

### v2 vs v3 (Holm-family tests)

v2 = out/spread_v2_*.csv (same models, previous sample/cross-entropy); v3 = this section. Ratios are per 1 SD of cross-entropy; significance at Holm p < 0.05.

| sample               | measure      | model          | term      |   ratio_v2 |   p_holm_v2 |   ratio_v3 |   p_holm_v3 | change                          |
|:---------------------|:-------------|:---------------|:----------|-----------:|------------:|-----------:|------------:|:--------------------------------|
| all_canonical        | near_spread  | A_any_spread   | z_body_ce |     0.7507 |  6.028e-14  |     0.75   |  2.036e-13  | same direction and significance |
| all_canonical        | near_spread  | A_any_spread   | z_desc_ce |     0.9996 |  0.9917     |     1.003  |  0.9348     | direction reversed              |
| all_canonical        | near_spread  | A_any_spread   | LRT       |   nan      |  7.418e-18  |   nan      |  4.837e-17  | same direction and significance |
| all_canonical        | near_spread  | B_spread_count | z_body_ce |     0.6689 |  3.644e-53  |     0.6826 |  4.049e-49  | same direction and significance |
| all_canonical        | near_spread  | B_spread_count | z_desc_ce |     0.7851 |  6.3e-22    |     0.7888 |  1.623e-21  | same direction and significance |
| all_canonical        | near_spread  | B_spread_count | LRT       |   nan      |  1.893e-153 |   nan      |  5.749e-147 | same direction and significance |
| all_canonical        | exact_spread | A_any_spread   | z_body_ce |     0.927  |  0.2504     |     0.9651 |  0.8368     | same direction and significance |
| all_canonical        | exact_spread | A_any_spread   | z_desc_ce |     1.109  |  0.05592    |     1.097  |  0.1371     | same direction and significance |
| all_canonical        | exact_spread | A_any_spread   | LRT       |   nan      |  0.1212     |   nan      |  0.329      | same direction and significance |
| all_canonical        | exact_spread | B_spread_count | z_body_ce |     0.9654 |  0.231      |     0.9775 |  0.7984     | same direction and significance |
| all_canonical        | exact_spread | B_spread_count | z_desc_ce |     1.026  |  0.3164     |     1.024  |  0.7414     | same direction and significance |
| all_canonical        | exact_spread | B_spread_count | LRT       |   nan      |  0.3164     |   nan      |  0.8368     | same direction and significance |
| canonical_batch_lt10 | near_spread  | A_any_spread   | z_body_ce |     0.5902 |  2.954e-21  |     0.6035 |  3.214e-20  | same direction and significance |
| canonical_batch_lt10 | near_spread  | A_any_spread   | z_desc_ce |     0.8987 |  0.0814     |     0.895  |  0.06374    | same direction and significance |
| canonical_batch_lt10 | near_spread  | A_any_spread   | LRT       |   nan      |  2.849e-40  |   nan      |  4.966e-39  | same direction and significance |
| canonical_batch_lt10 | near_spread  | B_spread_count | z_body_ce |     0.7577 |  9.273e-05  |     0.7525 |  4.568e-05  | same direction and significance |
| canonical_batch_lt10 | near_spread  | B_spread_count | z_desc_ce |     0.4804 |  1.299e-40  |     0.4857 |  4.117e-40  | same direction and significance |
| canonical_batch_lt10 | near_spread  | B_spread_count | LRT       |   nan      |  3.288e-92  |   nan      |  1.239e-92  | same direction and significance |
| canonical_batch_lt10 | exact_spread | A_any_spread   | z_body_ce |     0.7976 |  0.0003129  |     0.8304 |  0.005259   | same direction and significance |
| canonical_batch_lt10 | exact_spread | A_any_spread   | z_desc_ce |     1.061  |  0.2937     |     1.043  |  0.8228     | same direction and significance |
| canonical_batch_lt10 | exact_spread | A_any_spread   | LRT       |   nan      |  0.0004079  |   nan      |  0.007082   | same direction and significance |
| canonical_batch_lt10 | exact_spread | B_spread_count | z_body_ce |     0.9494 |  0.2937     |     0.9701 |  0.8228     | same direction and significance |
| canonical_batch_lt10 | exact_spread | B_spread_count | z_desc_ce |     0.8989 |  0.004508   |     0.9021 |  0.008591   | same direction and significance |
| canonical_batch_lt10 | exact_spread | B_spread_count | LRT       |   nan      |  2.595e-05  |   nan      |  0.0004519  | same direction and significance |

