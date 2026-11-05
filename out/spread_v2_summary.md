## RQ1 v2: naturalness and spread

Canonical sample (31,631 skills). Produced by spread_v2.py; seed 2027. Spread measures as in "RQ1: naturalness and spread" (out/spread.parquet). Changes from v1: cross-entropy and prose tokens from out/naturalness_v2.parquet (cleaned skill bodies); Model B is a zero-truncated negative binomial (glmmTMB truncated_nbinom2) on spread > 0, and its LRT uses the same family. Model A, the population-average check (glm.nb, not truncated, cluster-robust SEs by repo), centring, z-scaling and the Holm family (8 cross-entropy Wald tests + 4 LRTs per sample) are as in v1. near_spread is the primary measure.

Rows per model: skills with both cross-entropies and age_days >= 0 (1 skill has a first commit after the collection end).

#### near_spread, canonical, all (primary)

Model A, odds ratios; n = 31,630 skills, 6,366 repos; converged = True

| term         |     ratio |   ratio_ci_low |   ratio_ci_high |          p |      p_holm |
|:-------------|----------:|---------------:|----------------:|-----------:|------------:|
| (Intercept)  | 0.0004621 |      0.0003099 |        0.000689 | 1.455e-310 | nan         |
| z_body_ce    | 0.7507    |      0.6984    |        0.807    | 7.534e-15  |   6.028e-14 |
| z_desc_ce    | 0.9996    |      0.9337    |        1.07     | 0.9917     |   0.9917    |
| agent        | 0.5702    |      0.4734    |        0.6867   | 3.192e-09  | nan         |
| c_log_tokens | 1.555     |      1.462     |        1.654    | 1.204e-44  | nan         |
| c_log_stars  | 1.128     |      0.9245    |        1.376    | 0.2354     | nan         |
| has_scripts  | 1.711     |      1.407     |        2.082    | 7.534e-08  | nan         |
| c_log_age    | 2.848     |      2.483     |        3.266    | 1.113e-50  | nan         |

Model B (zero-truncated NB), rate ratios; n = 7,580 skills, 1,380 repos; converged = True

| term         |    ratio |   ratio_ci_low |   ratio_ci_high |         p |      p_holm |
|:-------------|---------:|---------------:|----------------:|----------:|------------:|
| (Intercept)  | 0.005378 |       0.004307 |        0.006715 | 0         | nan         |
| z_body_ce    | 0.6689   |       0.6357   |        0.7038   | 3.313e-54 |   3.644e-53 |
| z_desc_ce    | 0.7851   |       0.7482   |        0.8238   | 6.3e-23   |   6.3e-22   |
| agent        | 1.155    |       0.9752   |        1.367    | 0.09515   | nan         |
| c_log_tokens | 1.203    |       1.145    |        1.264    | 2.653e-13 | nan         |
| c_log_stars  | 0.7425   |       0.675    |        0.8167   | 9.176e-10 | nan         |
| has_scripts  | 2.216    |       1.929    |        2.545    | 2.401e-29 | nan         |

Check (glm.nb, clustered SE), rate ratios; n = 7,580 skills, 1,380 repos; converged = True

| term         |   ratio |   ratio_ci_low |   ratio_ci_high |         p |   p_holm |
|:-------------|--------:|---------------:|----------------:|----------:|---------:|
| (Intercept)  |  0.1556 |         0.1279 |          0.1893 | 3.343e-77 |      nan |
| z_body_ce    |  0.7175 |         0.5946 |          0.8658 | 0.0005351 |      nan |
| z_desc_ce    |  0.8337 |         0.6577 |          1.057  | 0.1328    |      nan |
| agent        |  0.6017 |         0.4118 |          0.8793 | 0.008682  |      nan |
| c_log_tokens |  1.295  |         1.111  |          1.508  | 0.0009069 |      nan |
| c_log_stars  |  0.7767 |         0.7018 |          0.8596 | 1.036e-06 |      nan |
| has_scripts  |  2.713  |         1.959  |          3.757  | 1.852e-09 |      nan |

LRT, with vs without z_body_ce + z_desc_ce:

| model          |     n |   chisq |   df |          p |     p_holm | converged_both   |
|:---------------|------:|--------:|-----:|-----------:|-----------:|:-----------------|
| A_any_spread   | 31630 |   83.28 |    2 | 8.242e-19  | 7.418e-18  | True             |
| B_spread_count |  7580 |  708.3  |    2 | 1.578e-154 | 1.893e-153 | True             |

#### exact_spread, canonical, all (primary)

Model A, odds ratios; n = 31,630 skills, 6,366 repos; converged = True

| term         |     ratio |   ratio_ci_low |   ratio_ci_high |          p |    p_holm |
|:-------------|----------:|---------------:|----------------:|-----------:|----------:|
| (Intercept)  | 0.0001054 |       5.59e-05 |       0.0001988 | 4.424e-176 | nan       |
| z_body_ce    | 0.927     |       0.8559   |       1.004     | 0.06259    |   0.2504  |
| z_desc_ce    | 1.109     |       1.027    |       1.197     | 0.007988   |   0.05592 |
| agent        | 0.6562    |       0.5282   |       0.8152    | 0.0001413  | nan       |
| c_log_tokens | 0.7302    |       0.6817   |       0.7822    | 3.065e-19  | nan       |
| c_log_stars  | 1.213     |       0.8924   |       1.648     | 0.2177     | nan       |
| has_scripts  | 3.236     |       2.622    |       3.995     | 8.376e-28  | nan       |
| c_log_age    | 2.28      |       1.945    |       2.672     | 2.805e-24  | nan       |

Model B (zero-truncated NB), rate ratios; n = 7,573 skills, 1,423 repos; converged = True

| term         |    ratio |   ratio_ci_low |   ratio_ci_high |         p |   p_holm |
|:-------------|---------:|---------------:|----------------:|----------:|---------:|
| (Intercept)  | 0.007521 |       0.006525 |        0.008668 | 0         | nan      |
| z_body_ce    | 0.9654   |       0.9326   |        0.9994   | 0.04619   |   0.231  |
| z_desc_ce    | 1.026    |       0.9936   |        1.059    | 0.1177    |   0.3164 |
| agent        | 0.6601   |       0.5754   |        0.7573   | 3.119e-09 | nan      |
| c_log_tokens | 0.906    |       0.8776   |        0.9354   | 1.341e-09 | nan      |
| c_log_stars  | 0.9214   |       0.8668   |        0.9795   | 0.00867   | nan      |
| has_scripts  | 0.9847   |       0.8972   |        1.081    | 0.7451    | nan      |

Check (glm.nb, clustered SE), rate ratios; n = 7,573 skills, 1,423 repos; converged = True

| term         |   ratio |   ratio_ci_low |   ratio_ci_high |         p |   p_holm |
|:-------------|--------:|---------------:|----------------:|----------:|---------:|
| (Intercept)  | 0.07247 |        0.05217 |          0.1007 | 3.347e-55 |      nan |
| z_body_ce    | 1.232   |        1.099   |          1.382  | 0.0003439 |      nan |
| z_desc_ce    | 0.8604  |        0.7069  |          1.047  | 0.1336    |      nan |
| agent        | 1.142   |        0.5888  |          2.217  | 0.6938    |      nan |
| c_log_tokens | 0.9346  |        0.8304  |          1.052  | 0.2622    |      nan |
| c_log_stars  | 0.8167  |        0.7237  |          0.9217 | 0.001028  |      nan |
| has_scripts  | 1.838   |        1.064   |          3.173  | 0.02895   |      nan |

LRT, with vs without z_body_ce + z_desc_ce:

| model          |     n |   chisq |   df |      p |   p_holm | converged_both   |
|:---------------|------:|--------:|-----:|-------:|---------:|:-----------------|
| A_any_spread   | 31630 |   7.804 |    2 | 0.0202 |   0.1212 | True             |
| B_spread_count |  7573 |   4.499 |    2 | 0.1055 |   0.3164 | True             |

#### near_spread, canonical, batch_size < 10

Model A, odds ratios; n = 21,636 skills, 6,201 repos; converged = True

| term         |     ratio |   ratio_ci_low |   ratio_ci_high |         p |      p_holm |
|:-------------|----------:|---------------:|----------------:|----------:|------------:|
| (Intercept)  | 0.0003571 |      0.0002299 |       0.0005546 | 1.54e-273 | nan         |
| z_body_ce    | 0.5902    |      0.5305    |       0.6566    | 3.282e-22 |   2.954e-21 |
| z_desc_ce    | 0.8987    |      0.8175    |       0.988     | 0.02713   |   0.0814    |
| agent        | 0.7356    |      0.5843    |       0.9262    | 0.009004  | nan         |
| c_log_tokens | 1.645     |      1.502     |       1.801     | 7.297e-27 | nan         |
| c_log_stars  | 1.122     |      0.9038    |       1.392     | 0.2975    | nan         |
| has_scripts  | 1.357     |      1.046     |       1.76      | 0.02152   | nan         |
| c_log_age    | 2.974     |      2.492     |       3.549     | 1.31e-33  | nan         |

Model B (zero-truncated NB), rate ratios; n = 3,059 skills, 1,259 repos; converged = True

| term         |    ratio |   ratio_ci_low |   ratio_ci_high |         p |      p_holm |
|:-------------|---------:|---------------:|----------------:|----------:|------------:|
| (Intercept)  | 0.006378 |       0.004961 |        0.008199 | 0         | nan         |
| z_body_ce    | 0.7577   |       0.6687   |        0.8584   | 1.325e-05 |   9.273e-05 |
| z_desc_ce    | 0.4804   |       0.432    |        0.5343   | 1.181e-41 |   1.299e-40 |
| agent        | 0.9382   |       0.6867   |        1.282    | 0.689     | nan         |
| c_log_tokens | 1.403    |       1.251    |        1.573    | 6.62e-09  | nan         |
| c_log_stars  | 0.7385   |       0.6701   |        0.814    | 1.019e-09 | nan         |
| has_scripts  | 1.455    |       1.068    |        1.982    | 0.01734   | nan         |

Check (glm.nb, clustered SE), rate ratios; n = 3,059 skills, 1,259 repos; converged = True

| term         |   ratio |   ratio_ci_low |   ratio_ci_high |         p |   p_holm |
|:-------------|--------:|---------------:|----------------:|----------:|---------:|
| (Intercept)  |  0.1392 |         0.1098 |          0.1765 | 1.596e-59 |      nan |
| z_body_ce    |  0.611  |         0.4964 |          0.7521 | 3.348e-06 |      nan |
| z_desc_ce    |  0.7237 |         0.5569 |          0.9405 | 0.01557   |      nan |
| agent        |  0.5904 |         0.4049 |          0.8607 | 0.00615   |      nan |
| c_log_tokens |  1.549  |         1.35   |          1.777  | 4.512e-10 |      nan |
| c_log_stars  |  0.7821 |         0.7113 |          0.8598 | 3.722e-07 |      nan |
| has_scripts  |  1.656  |         1.089  |          2.521  | 0.01847   |      nan |

LRT, with vs without z_body_ce + z_desc_ce:

| model          |     n |   chisq |   df |         p |    p_holm | converged_both   |
|:---------------|------:|--------:|-----:|----------:|----------:|:-----------------|
| A_any_spread   | 21636 |   186.7 |    2 | 2.849e-41 | 2.849e-40 | True             |
| B_spread_count |  3059 |   426.3 |    2 | 2.74e-93  | 3.288e-92 | True             |

#### exact_spread, canonical, batch_size < 10

Model A, odds ratios; n = 21,636 skills, 6,201 repos; converged = True

| term         |     ratio |   ratio_ci_low |   ratio_ci_high |          p |      p_holm |
|:-------------|----------:|---------------:|----------------:|-----------:|------------:|
| (Intercept)  | 0.0001031 |      5.257e-05 |       0.0002021 | 2.381e-157 | nan         |
| z_body_ce    | 0.7976    |      0.7149    |       0.89      | 5.216e-05  |   0.0003129 |
| z_desc_ce    | 1.061     |      0.9583    |       1.175     | 0.2536     |   0.2937    |
| agent        | 0.7495    |      0.5723    |       0.9816    | 0.0362     | nan         |
| c_log_tokens | 0.8286    |      0.7515    |       0.9135    | 0.0001583  | nan         |
| c_log_stars  | 1.195     |      0.8642    |       1.652     | 0.2813     | nan         |
| has_scripts  | 1.272     |      0.9486    |       1.706     | 0.1079     | nan         |
| c_log_age    | 3.354     |      2.725     |       4.128     | 3.264e-30  | nan         |

Model B (zero-truncated NB), rate ratios; n = 3,786 skills, 1,326 repos; converged = True

| term         |    ratio |   ratio_ci_low |   ratio_ci_high |        p |     p_holm |
|:-------------|---------:|---------------:|----------------:|---------:|-----------:|
| (Intercept)  | 0.006532 |         0.0056 |        0.007618 | 0        | nan        |
| z_body_ce    | 0.9494   |         0.8851 |        1.018    | 0.1468   |   0.2937   |
| z_desc_ce    | 0.8989   |         0.8431 |        0.9585   | 0.001127 |   0.004508 |
| agent        | 0.8339   |         0.6951 |        1        | 0.05053  | nan        |
| c_log_tokens | 1.009    |         0.9472 |        1.075    | 0.7791   | nan        |
| c_log_stars  | 0.9176   |         0.8619 |        0.9769   | 0.007144 | nan        |
| has_scripts  | 0.8991   |         0.7479 |        1.081    | 0.2579   | nan        |

Check (glm.nb, clustered SE), rate ratios; n = 3,786 skills, 1,326 repos; converged = True

| term         |   ratio |   ratio_ci_low |   ratio_ci_high |         p |   p_holm |
|:-------------|--------:|---------------:|----------------:|----------:|---------:|
| (Intercept)  | 0.05928 |        0.03963 |         0.08868 | 5.083e-43 |      nan |
| z_body_ce    | 1.011   |        0.8981  |         1.139   | 0.8535    |      nan |
| z_desc_ce    | 0.7487  |        0.6304  |         0.8894  | 0.0009832 |      nan |
| agent        | 0.5871  |        0.3657  |         0.9425  | 0.02744   |      nan |
| c_log_tokens | 1.129   |        0.8997  |         1.418   | 0.2942    |      nan |
| c_log_stars  | 0.8964  |        0.7783  |         1.032   | 0.1291    |      nan |
| has_scripts  | 0.5945  |        0.4284  |         0.825   | 0.001867  |      nan |

LRT, with vs without z_body_ce + z_desc_ce:

| model          |     n |   chisq |   df |         p |    p_holm | converged_both   |
|:---------------|------:|--------:|-----:|----------:|----------:|:-----------------|
| A_any_spread   | 21636 |   18.83 |    2 | 8.159e-05 | 0.0004079 | True             |
| B_spread_count |  3786 |   25.28 |    2 | 3.244e-06 | 2.595e-05 | True             |

### Holm-adjusted tests

| sample               | measure      | test                               |          p |     p_holm | sig_holm_0.05   |
|:---------------------|:-------------|:-----------------------------------|-----------:|-----------:|:----------------|
| all_canonical        | near_spread  | A_any_spread z_body_ce             | 7.534e-15  | 6.028e-14  | True            |
| all_canonical        | near_spread  | A_any_spread z_desc_ce             | 0.9917     | 0.9917     | False           |
| all_canonical        | near_spread  | B_spread_count z_body_ce           | 3.313e-54  | 3.644e-53  | True            |
| all_canonical        | near_spread  | B_spread_count z_desc_ce           | 6.3e-23    | 6.3e-22    | True            |
| all_canonical        | near_spread  | A_any_spread LRT (both CE terms)   | 8.242e-19  | 7.418e-18  | True            |
| all_canonical        | near_spread  | B_spread_count LRT (both CE terms) | 1.578e-154 | 1.893e-153 | True            |
| all_canonical        | exact_spread | A_any_spread z_body_ce             | 0.06259    | 0.2504     | False           |
| all_canonical        | exact_spread | A_any_spread z_desc_ce             | 0.007988   | 0.05592    | False           |
| all_canonical        | exact_spread | B_spread_count z_body_ce           | 0.04619    | 0.231      | False           |
| all_canonical        | exact_spread | B_spread_count z_desc_ce           | 0.1177     | 0.3164     | False           |
| all_canonical        | exact_spread | A_any_spread LRT (both CE terms)   | 0.0202     | 0.1212     | False           |
| all_canonical        | exact_spread | B_spread_count LRT (both CE terms) | 0.1055     | 0.3164     | False           |
| canonical_batch_lt10 | near_spread  | A_any_spread z_body_ce             | 3.282e-22  | 2.954e-21  | True            |
| canonical_batch_lt10 | near_spread  | A_any_spread z_desc_ce             | 0.02713    | 0.0814     | False           |
| canonical_batch_lt10 | near_spread  | B_spread_count z_body_ce           | 1.325e-05  | 9.273e-05  | True            |
| canonical_batch_lt10 | near_spread  | B_spread_count z_desc_ce           | 1.181e-41  | 1.299e-40  | True            |
| canonical_batch_lt10 | near_spread  | A_any_spread LRT (both CE terms)   | 2.849e-41  | 2.849e-40  | True            |
| canonical_batch_lt10 | near_spread  | B_spread_count LRT (both CE terms) | 2.74e-93   | 3.288e-92  | True            |
| canonical_batch_lt10 | exact_spread | A_any_spread z_body_ce             | 5.216e-05  | 0.0003129  | True            |
| canonical_batch_lt10 | exact_spread | A_any_spread z_desc_ce             | 0.2536     | 0.2937     | False           |
| canonical_batch_lt10 | exact_spread | B_spread_count z_body_ce           | 0.1468     | 0.2937     | False           |
| canonical_batch_lt10 | exact_spread | B_spread_count z_desc_ce           | 0.001127   | 0.004508   | True            |
| canonical_batch_lt10 | exact_spread | A_any_spread LRT (both CE terms)   | 8.159e-05  | 0.0004079  | True            |
| canonical_batch_lt10 | exact_spread | B_spread_count LRT (both CE terms) | 3.244e-06  | 2.595e-05  | True            |

### v1 vs v2 (Holm-family tests)

v1 = spread.py (uncleaned cross-entropy, non-truncated nbinom2 for Model B); v2 = this section. Ratios are per 1 SD of cross-entropy; significance at Holm p < 0.05.

| sample               | measure      | model          | term      |   ratio_v1 |   p_holm_v1 |   ratio_v2 |   p_holm_v2 | change                          |
|:---------------------|:-------------|:---------------|:----------|-----------:|------------:|-----------:|------------:|:--------------------------------|
| all_canonical        | near_spread  | A_any_spread   | z_body_ce |     0.7612 |  9.07e-14   |     0.7507 |  6.028e-14  | same direction and significance |
| all_canonical        | near_spread  | A_any_spread   | z_desc_ce |     0.9844 |  1          |     0.9996 |  0.9917     | same direction and significance |
| all_canonical        | near_spread  | A_any_spread   | LRT       |   nan      |  1.088e-17  |   nan      |  7.418e-18  | same direction and significance |
| all_canonical        | near_spread  | B_spread_count | z_body_ce |     0.8346 |  1.649e-28  |     0.6689 |  3.644e-53  | same direction and significance |
| all_canonical        | near_spread  | B_spread_count | z_desc_ce |     0.7742 |  2.797e-56  |     0.7851 |  6.3e-22    | same direction and significance |
| all_canonical        | near_spread  | B_spread_count | LRT       |   nan      |  8.215e-166 |   nan      |  1.893e-153 | same direction and significance |
| all_canonical        | exact_spread | A_any_spread   | z_body_ce |     0.8992 |  0.03365    |     0.927  |  0.2504     | sig -> ns                       |
| all_canonical        | exact_spread | A_any_spread   | z_desc_ce |     1.122  |  0.01713    |     1.109  |  0.05592    | sig -> ns                       |
| all_canonical        | exact_spread | A_any_spread   | LRT       |   nan      |  0.01713    |   nan      |  0.1212     | sig -> ns                       |
| all_canonical        | exact_spread | B_spread_count | z_body_ce |     0.9921 |  1          |     0.9654 |  0.231      | same direction and significance |
| all_canonical        | exact_spread | B_spread_count | z_desc_ce |     1.011  |  1          |     1.026  |  0.3164     | same direction and significance |
| all_canonical        | exact_spread | B_spread_count | LRT       |   nan      |  1          |   nan      |  0.3164     | same direction and significance |
| canonical_batch_lt10 | near_spread  | A_any_spread   | z_body_ce |     0.605  |  3.34e-21   |     0.5902 |  2.954e-21  | same direction and significance |
| canonical_batch_lt10 | near_spread  | A_any_spread   | z_desc_ce |     0.8585 |  0.004411   |     0.8987 |  0.0814     | sig -> ns                       |
| canonical_batch_lt10 | near_spread  | A_any_spread   | LRT       |   nan      |  1.827e-41  |   nan      |  2.849e-40  | same direction and significance |
| canonical_batch_lt10 | near_spread  | B_spread_count | z_body_ce |     0.9112 |  0.01257    |     0.7577 |  9.273e-05  | same direction and significance |
| canonical_batch_lt10 | near_spread  | B_spread_count | z_desc_ce |     0.6119 |  1.221e-67  |     0.4804 |  1.299e-40  | same direction and significance |
| canonical_batch_lt10 | near_spread  | B_spread_count | LRT       |   nan      |  1.243e-110 |   nan      |  3.288e-92  | same direction and significance |
| canonical_batch_lt10 | exact_spread | A_any_spread   | z_body_ce |     0.7857 |  4.853e-05  |     0.7976 |  0.0003129  | same direction and significance |
| canonical_batch_lt10 | exact_spread | A_any_spread   | z_desc_ce |     1.058  |  0.5271     |     1.061  |  0.2937     | same direction and significance |
| canonical_batch_lt10 | exact_spread | A_any_spread   | LRT       |   nan      |  6.844e-05  |   nan      |  0.0004079  | same direction and significance |
| canonical_batch_lt10 | exact_spread | B_spread_count | z_body_ce |     0.9808 |  0.5271     |     0.9494 |  0.2937     | same direction and significance |
| canonical_batch_lt10 | exact_spread | B_spread_count | z_desc_ce |     0.9287 |  0.0006737  |     0.8989 |  0.004508   | same direction and significance |
| canonical_batch_lt10 | exact_spread | B_spread_count | LRT       |   nan      |  4.183e-05  |   nan      |  2.595e-05  | same direction and significance |

