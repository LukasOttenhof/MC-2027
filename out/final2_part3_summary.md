## Final2 Part 3: RQ2 edits

v3 sample, age_days >= 60. Edited = commit_count > 1. CE (body prose, description) and log_tokens use the first version for edited skills (final2_part1.py) and the current v3 text for unedited skills; edited skills without a usable first version are excluded. Model A: glmer binomial edited ~ z_body_ce + z_desc_ce + agent + c_log_tokens + c_log_stars + has_scripts + c_log_age + c_log_repo_age_days + c_log_days_since_push + (1 | repo). Model B: edited only, glmmTMB truncated_nbinom2 on commit_count - 1, same predictors with offset(log_age) instead of c_log_age. Check: glm.nb of Model B without the random intercept, repo-clustered SEs. LRT: A and B with vs without both CE terms (ML). Continuous predictors centred per model; z = CE / SD on the Model A rows; log_age = log(age_days). Holm within each run over the 4 CE Wald tests + 2 LRTs.

#### first-version CE (main) (n = 20,288; edited 10,037)

Model A, odds ratios; n = 20,288 skills, 4,552 repos; converged = True; singular = False

| term                  |   ratio |   ci_low |   ci_high |          p |
|:----------------------|--------:|---------:|----------:|-----------:|
| (Intercept)           |  0.7888 |   0.7064 |    0.8809 | 2.534e-05  |
| z_body_ce             |  0.9688 |   0.9092 |    1.032  | 0.3282     |
| z_desc_ce             |  0.9731 |   0.9145 |    1.036  | 0.3906     |
| agent                 |  1.317  |   1.145  |    1.515  | 0.0001192  |
| c_log_tokens          |  1.7    |   1.6    |    1.806  | 3.507e-66  |
| c_log_stars           |  1.121  |   1.057  |    1.189  | 0.0001396  |
| has_scripts           |  1.148  |   0.9531 |    1.383  | 0.1459     |
| c_log_repo_age_days   |  0.6479 |   0.5924 |    0.7086 | 2.174e-21  |
| c_log_days_since_push |  0.3474 |   0.3163 |    0.3815 | 1.923e-108 |
| c_log_age             | 14.33   |  11.61   |   17.69   | 6.251e-136 |

Model B (zero-truncated NB), rate ratios; n = 10,037 skills, 2,770 repos; converged = True

| term                  |   ratio |   ci_low |   ci_high |         p |
|:----------------------|--------:|---------:|----------:|----------:|
| (Intercept)           | 0.01218 |  0.01143 |   0.01297 | 0         |
| z_body_ce             | 1.07    |  1.033   |   1.108   | 0.0001911 |
| z_desc_ce             | 0.906   |  0.8759  |   0.9371  | 9.661e-09 |
| agent                 | 1.041   |  0.9702  |   1.117   | 0.2647    |
| c_log_tokens          | 1.269   |  1.231   |   1.309   | 8.614e-52 |
| c_log_stars           | 0.992   |  0.9616  |   1.023   | 0.6134    |
| has_scripts           | 1.223   |  1.115   |   1.342   | 2.117e-05 |
| c_log_repo_age_days   | 0.7967  |  0.7587  |   0.8366  | 8.199e-20 |
| c_log_days_since_push | 0.702   |  0.6662  |   0.7396  | 3.343e-40 |

Population-average check (glm.nb, clustered SE), rate ratios; n = 10,037 skills, 2,770 repos; converged = True

| term                  |   ratio |   ci_low |   ci_high |         p |
|:----------------------|--------:|---------:|----------:|----------:|
| (Intercept)           | 0.03035 |  0.02766 |   0.03329 | 0         |
| z_body_ce             | 1.079   |  1.03    |   1.131   | 0.00148   |
| z_desc_ce             | 0.9736  |  0.9191  |   1.031   | 0.3634    |
| agent                 | 0.9653  |  0.8576  |   1.086   | 0.5579    |
| c_log_tokens          | 1.188   |  1.132   |   1.246   | 1.844e-12 |
| c_log_stars           | 0.9717  |  0.9232  |   1.023   | 0.2732    |
| has_scripts           | 1.059   |  0.9213  |   1.217   | 0.4196    |
| c_log_repo_age_days   | 0.8724  |  0.8044  |   0.9462  | 0.0009831 |
| c_log_days_since_push | 0.756   |  0.7181  |   0.7959  | 1.707e-26 |

LRT, with vs without z_body_ce + z_desc_ce:

| model   |   chisq |   df |         p | converged_both   |     n |
|:--------|--------:|-----:|----------:|:-----------------|------:|
| A       |   3.285 |    2 | 0.1935    | True             | 20288 |
| B       |  33.74  |    2 | 4.721e-08 | True             | 10037 |

#### current-text CE, same rows (n = 20,289; edited 10,038)

Model A, odds ratios; n = 20,289 skills, 4,552 repos; converged = True; singular = False

| term                  |   ratio |   ci_low |   ci_high |          p |
|:----------------------|--------:|---------:|----------:|-----------:|
| (Intercept)           |  0.7904 |   0.704  |    0.8875 | 6.905e-05  |
| z_body_ce             |  1.129  |   1.056  |    1.206  | 0.0003429  |
| z_desc_ce             |  0.9251 |   0.866  |    0.9883 | 0.02096    |
| agent                 |  1.349  |   1.164  |    1.563  | 6.683e-05  |
| c_log_tokens          |  2.782  |   2.606  |    2.969  | 4.965e-208 |
| c_log_stars           |  1.117  |   1.05   |    1.188  | 0.0004344  |
| has_scripts           |  1.039  |   0.8565 |    1.259  | 0.7003     |
| c_log_repo_age_days   |  0.6518 |   0.5933 |    0.7161 | 4.649e-19  |
| c_log_days_since_push |  0.3522 |   0.3191 |    0.3886 | 9.4e-96    |
| c_log_age             | 20.83   |  16.7    |   25.98   | 6.955e-160 |

Model B (zero-truncated NB), rate ratios; n = 10,038 skills, 2,770 repos; converged = True

| term                  |   ratio |   ci_low |   ci_high |         p |
|:----------------------|--------:|---------:|----------:|----------:|
| (Intercept)           | 0.01238 |   0.0117 |    0.0131 | 0         |
| z_body_ce             | 1.148   |   1.111  |    1.185  | 3.533e-17 |
| z_desc_ce             | 0.9049  |   0.8786 |    0.932  | 3.24e-11  |
| agent                 | 1.04    |   0.9791 |    1.104  | 0.2027    |
| c_log_tokens          | 1.779   |   1.733  |    1.827  | 0         |
| c_log_stars           | 0.9914  |   0.9641 |    1.019  | 0.542     |
| has_scripts           | 1.118   |   1.034  |    1.209  | 0.005255  |
| c_log_repo_age_days   | 0.8259  |   0.7905 |    0.863  | 1.256e-17 |
| c_log_days_since_push | 0.7717  |   0.7365 |    0.8086 | 1.637e-27 |

Population-average check (glm.nb, clustered SE), rate ratios; n = 10,038 skills, 2,770 repos; converged = True

| term                  |   ratio |   ci_low |   ci_high |         p |
|:----------------------|--------:|---------:|----------:|----------:|
| (Intercept)           | 0.02742 |  0.02542 |   0.02958 | 0         |
| z_body_ce             | 1.158   |  1.101   |   1.218   | 1.175e-08 |
| z_desc_ce             | 0.9609  |  0.9124  |   1.012   | 0.1321    |
| agent                 | 0.9815  |  0.8874  |   1.086   | 0.7173    |
| c_log_tokens          | 1.551   |  1.458   |   1.649   | 2.425e-44 |
| c_log_stars           | 0.9789  |  0.9401  |   1.019   | 0.3009    |
| has_scripts           | 1.017   |  0.8949  |   1.156   | 0.7946    |
| c_log_repo_age_days   | 0.8847  |  0.8271  |   0.9463  | 0.0003598 |
| c_log_days_since_push | 0.821   |  0.7841  |   0.8596  | 4.166e-17 |

LRT, with vs without z_body_ce + z_desc_ce:

| model   |   chisq |   df |         p | converged_both   |     n |
|:--------|--------:|-----:|----------:|:-----------------|------:|
| A       |   12.47 |    2 | 0.001958  | True             | 20289 |
| B       |   80.15 |    2 | 3.932e-18 | True             | 10038 |

#### first-version CE, excluding rename_mismatch (n = 20,280; edited 10,029)

Model A, odds ratios; n = 20,280 skills, 4,549 repos; converged = True; singular = False

| term                  |   ratio |   ci_low |   ci_high |          p |
|:----------------------|--------:|---------:|----------:|-----------:|
| (Intercept)           |  0.7864 |   0.7042 |    0.8782 | 1.998e-05  |
| z_body_ce             |  0.9675 |   0.908  |    1.031  | 0.3078     |
| z_desc_ce             |  0.9729 |   0.9142 |    1.035  | 0.3863     |
| agent                 |  1.316  |   1.144  |    1.515  | 0.0001219  |
| c_log_tokens          |  1.701  |   1.601  |    1.807  | 3.02e-66   |
| c_log_stars           |  1.121  |   1.057  |    1.189  | 0.0001407  |
| has_scripts           |  1.149  |   0.9539 |    1.384  | 0.1435     |
| c_log_repo_age_days   |  0.6475 |   0.592  |    0.7082 | 1.878e-21  |
| c_log_days_since_push |  0.3473 |   0.3163 |    0.3814 | 1.579e-108 |
| c_log_age             | 14.3    |  11.59   |   17.65   | 9.653e-136 |

Model B (zero-truncated NB), rate ratios; n = 10,029 skills, 2,767 repos; converged = True

| term                  |   ratio |   ci_low |   ci_high |         p |
|:----------------------|--------:|---------:|----------:|----------:|
| (Intercept)           | 0.01215 |   0.0114 |   0.01295 | 0         |
| z_body_ce             | 1.069   |   1.031  |   1.107   | 0.0002462 |
| z_desc_ce             | 0.9058  |   0.8757 |   0.937   | 9.726e-09 |
| agent                 | 1.041   |   0.9704 |   1.117   | 0.2616    |
| c_log_tokens          | 1.269   |   1.231  |   1.309   | 1.092e-51 |
| c_log_stars           | 0.9919  |   0.9615 |   1.023   | 0.6106    |
| has_scripts           | 1.224   |   1.115  |   1.343   | 2.02e-05  |
| c_log_repo_age_days   | 0.7958  |   0.7577 |   0.8357  | 5.869e-20 |
| c_log_days_since_push | 0.7013  |   0.6656 |   0.739   | 2.415e-40 |

Population-average check (glm.nb, clustered SE), rate ratios; n = 10,029 skills, 2,767 repos; converged = True

| term                  |   ratio |   ci_low |   ci_high |         p |
|:----------------------|--------:|---------:|----------:|----------:|
| (Intercept)           | 0.03033 |  0.02763 |   0.03328 | 0         |
| z_body_ce             | 1.079   |  1.029   |   1.13    | 0.001604  |
| z_desc_ce             | 0.9734  |  0.9187  |   1.031   | 0.3604    |
| agent                 | 0.9657  |  0.8578  |   1.087   | 0.5631    |
| c_log_tokens          | 1.188   |  1.133   |   1.247   | 1.925e-12 |
| c_log_stars           | 0.9717  |  0.923   |   1.023   | 0.2725    |
| has_scripts           | 1.059   |  0.9216  |   1.218   | 0.4168    |
| c_log_repo_age_days   | 0.8717  |  0.8035  |   0.9458  | 0.0009639 |
| c_log_days_since_push | 0.7559  |  0.718   |   0.7958  | 1.626e-26 |

LRT, with vs without z_body_ce + z_desc_ce:

| model   |   chisq |   df |         p | converged_both   |     n |
|:--------|--------:|-----:|----------:|:-----------------|------:|
| A       |   3.468 |    2 | 0.1766    | True             | 20280 |
| B       |  33.6   |    2 | 5.066e-08 | True             | 10029 |

### Holm-adjusted tests, side by side

ratio = OR (A) or RR (B) per 1 SD of CE; LRT rows have no ratio.

| test                  |   ratio_main |   p_holm_main |   ratio_current |   p_holm_current |   ratio_no_mismatch |   p_holm_no_mismatch |
|:----------------------|-------------:|--------------:|----------------:|-----------------:|--------------------:|---------------------:|
| A LRT (both CE terms) |     nan      |     0.5805    |        nan      |        0.003916  |            nan      |            0.5297    |
| A z_body_ce           |       0.9688 |     0.6564    |          1.129  |        0.001029  |              0.9675 |            0.6155    |
| A z_desc_ce           |       0.9731 |     0.6564    |          0.9251 |        0.02096   |              0.9729 |            0.6155    |
| B LRT (both CE terms) |     nan      |     2.36e-07  |        nan      |        2.359e-17 |            nan      |            2.533e-07 |
| B z_body_ce           |       1.07   |     0.0007644 |          1.148  |        1.767e-16 |              1.069  |            0.000985  |
| B z_desc_ce           |       0.906  |     5.796e-08 |          0.9049 |        1.296e-10 |              0.9058 |            5.836e-08 |

Edited skills excluded for lack of a usable first version: 796 of 10,834.

