## Final2 Part 4: RQ1 spread with repo controls

As "RQ1 v3" (v3 sample, v3 CE, zero-truncated NB for Model B, glm.nb check, LRTs) with c_log_repo_age_days and c_log_days_since_push added to every model. log_age = log(age_days + 1); 1 skill with negative age excluded. Holm within each sample over the 8 CE Wald tests + 4 LRTs. near_spread primary.

#### near_spread, all_canonical

Model A, odds ratios; n = 30,901 skills, 6,270 repos; converged = True; singular = False

| term                  |     ratio |    ci_low |   ci_high |         p |
|:----------------------|----------:|----------:|----------:|----------:|
| (Intercept)           | 0.0005244 | 0.0003502 | 0.0007853 | 3.49e-294 |
| z_body_ce             | 0.7485    | 0.6951    | 0.806     | 1.674e-14 |
| z_desc_ce             | 1.002     | 0.9348    | 1.074     | 0.9544    |
| agent                 | 0.563     | 0.4673    | 0.6784    | 1.538e-09 |
| c_log_tokens          | 1.517     | 1.421     | 1.62      | 8.598e-36 |
| c_log_stars           | 1.228     | 0.9871    | 1.527     | 0.06524   |
| has_scripts           | 1.709     | 1.402     | 2.084     | 1.15e-07  |
| c_log_repo_age_days   | 0.7593    | 0.5371    | 1.073     | 0.119     |
| c_log_days_since_push | 1.035     | 0.7184    | 1.49      | 0.8543    |
| c_log_age             | 2.841     | 2.474     | 3.262     | 1.446e-49 |

Model B (zero-truncated NB), rate ratios; n = 7,500 skills, 1,376 repos; converged = True

| term                  |    ratio |   ci_low |   ci_high |         p |
|:----------------------|---------:|---------:|----------:|----------:|
| (Intercept)           | 0.005847 | 0.004617 |  0.007405 | 0         |
| z_body_ce             | 0.6822   | 0.6487   |  0.7173   | 2.374e-50 |
| z_desc_ce             | 0.7895   | 0.7528   |  0.828    | 2.287e-22 |
| agent                 | 1.124    | 0.9491   |  1.332    | 0.175     |
| c_log_tokens          | 1.196    | 1.138    |  1.257    | 2.33e-12  |
| c_log_stars           | 0.731    | 0.6595   |  0.8102   | 2.429e-09 |
| has_scripts           | 2.251    | 1.96     |  2.585    | 1.401e-30 |
| c_log_repo_age_days   | 0.9508   | 0.8097   |  1.117    | 0.5384    |
| c_log_days_since_push | 0.8311   | 0.7001   |  0.9866   | 0.03455   |

Population-average check (glm.nb, clustered SE), rate ratios; n = 7,500 skills, 1,376 repos; converged = True

| term                  |   ratio |   ci_low |   ci_high |         p |
|:----------------------|--------:|---------:|----------:|----------:|
| (Intercept)           |  0.1506 |   0.1261 |    0.1798 | 2.228e-97 |
| z_body_ce             |  0.6951 |   0.5724 |    0.844  | 0.000241  |
| z_desc_ce             |  0.8428 |   0.6758 |    1.051  | 0.129     |
| agent                 |  0.658  |   0.4641 |    0.9328 | 0.01873   |
| c_log_tokens          |  1.254  |   1.085  |    1.45   | 0.002194  |
| c_log_stars           |  0.8012 |   0.7243 |    0.8862 | 1.637e-05 |
| has_scripts           |  2.498  |   1.903  |    3.279  | 4.271e-11 |
| c_log_repo_age_days   |  0.8263 |   0.6976 |    0.9787 | 0.02714   |
| c_log_days_since_push |  0.7349 |   0.6259 |    0.8631 | 0.0001724 |

LRT, with vs without z_body_ce + z_desc_ce:

| model   |   chisq |   df |          p | converged_both   |     n |
|:--------|--------:|-----:|-----------:|:-----------------|------:|
| A       |    80.9 |    2 | 2.706e-18  | True             | 30901 |
| B       |   678.3 |    2 | 5.205e-148 | True             |  7500 |

#### exact_spread, all_canonical

Model A, odds ratios; n = 30,901 skills, 6,270 repos; converged = True; singular = False

| term                  |     ratio |    ci_low |   ci_high |          p |
|:----------------------|----------:|----------:|----------:|-----------:|
| (Intercept)           | 0.0001138 | 5.889e-05 | 0.0002199 | 7.959e-161 |
| z_body_ce             | 0.9643    | 0.8894    | 1.046     | 0.379      |
| z_desc_ce             | 1.095     | 1.013     | 1.183     | 0.02187    |
| agent                 | 0.643     | 0.5165    | 0.8006    | 7.879e-05  |
| c_log_tokens          | 0.7062    | 0.6564    | 0.7598    | 1.081e-20  |
| c_log_stars           | 1.389     | 0.9929    | 1.944     | 0.05506    |
| has_scripts           | 3.193     | 2.582     | 3.948     | 8.583e-27  |
| c_log_repo_age_days   | 0.8206    | 0.4731    | 1.424     | 0.4818     |
| c_log_days_since_push | 1.477     | 0.8564    | 2.546     | 0.1608     |
| c_log_age             | 2.195     | 1.871     | 2.574     | 4.451e-22  |

Model B (zero-truncated NB), rate ratios; n = 7,370 skills, 1,404 repos; converged = True

| term                  |    ratio |   ci_low |   ci_high |         p |
|:----------------------|---------:|---------:|----------:|----------:|
| (Intercept)           | 0.008719 | 0.007536 |   0.01009 | 0         |
| z_body_ce             | 0.9763   | 0.943    |   1.011   | 0.1764    |
| z_desc_ce             | 1.023    | 0.9916   |   1.056   | 0.1514    |
| agent                 | 0.6451   | 0.5619   |   0.7407  | 5.002e-10 |
| c_log_tokens          | 0.8941   | 0.8649   |   0.9244  | 4.211e-11 |
| c_log_stars           | 0.9481   | 0.8874   |   1.013   | 0.1143    |
| has_scripts           | 0.9863   | 0.8983   |   1.083   | 0.7725    |
| c_log_repo_age_days   | 0.7656   | 0.6843   |   0.8567  | 3.188e-06 |
| c_log_days_since_push | 0.8264   | 0.7426   |   0.9198  | 0.0004811 |

Population-average check (glm.nb, clustered SE), rate ratios; n = 7,370 skills, 1,404 repos; converged = True

| term                  |   ratio |   ci_low |   ci_high |         p |
|:----------------------|--------:|---------:|----------:|----------:|
| (Intercept)           | 0.06475 |  0.04939 |    0.0849 | 2.858e-87 |
| z_body_ce             | 1.148   |  1.028   |    1.282  | 0.01438   |
| z_desc_ce             | 0.867   |  0.7337  |    1.025  | 0.09392   |
| agent                 | 1.106   |  0.6429  |    1.904  | 0.7151    |
| c_log_tokens          | 0.9355  |  0.8268  |    1.058  | 0.2896    |
| c_log_stars           | 0.9128  |  0.8211  |    1.015  | 0.09142   |
| has_scripts           | 1.521   |  1.065   |    2.172  | 0.02108   |
| c_log_repo_age_days   | 0.5928  |  0.4546  |    0.7731 | 0.0001135 |
| c_log_days_since_push | 0.6307  |  0.5359  |    0.7424 | 2.995e-08 |

LRT, with vs without z_body_ce + z_desc_ce:

| model   |   chisq |   df |       p | converged_both   |     n |
|:--------|--------:|-----:|--------:|:-----------------|------:|
| A       |   5.572 |    2 | 0.06166 | True             | 30901 |
| B       |   2.642 |    2 | 0.2669  | True             |  7370 |

#### near_spread, canonical_batch_lt10

Model A, odds ratios; n = 21,224 skills, 6,110 repos; converged = True; singular = False

| term                  |     ratio |    ci_low |   ci_high |          p |
|:----------------------|----------:|----------:|----------:|-----------:|
| (Intercept)           | 0.0003929 | 0.0002526 | 0.0006111 | 1.981e-265 |
| z_body_ce             | 0.6017    | 0.5418    | 0.6682    | 2.149e-21  |
| z_desc_ce             | 0.8938    | 0.8132    | 0.9823    | 0.01974    |
| agent                 | 0.7206    | 0.5719    | 0.9078    | 0.00542    |
| c_log_tokens          | 1.618     | 1.473     | 1.776     | 5.46e-24   |
| c_log_stars           | 1.218     | 0.9629    | 1.541     | 0.09995    |
| has_scripts           | 1.347     | 1.037     | 1.75      | 0.02555    |
| c_log_repo_age_days   | 0.7472    | 0.5106    | 1.093     | 0.1334     |
| c_log_days_since_push | 0.9948    | 0.6653    | 1.488     | 0.9799     |
| c_log_age             | 3.006     | 2.513     | 3.595     | 1.804e-33  |

Model B (zero-truncated NB), rate ratios; n = 3,045 skills, 1,255 repos; converged = True

| term                  |    ratio |   ci_low |   ci_high |         p |
|:----------------------|---------:|---------:|----------:|----------:|
| (Intercept)           | 0.006588 | 0.005124 |   0.00847 | 0         |
| z_body_ce             | 0.7497   | 0.6632   |   0.8475  | 4.132e-06 |
| z_desc_ce             | 0.4895   | 0.4406   |   0.5437  | 1.527e-40 |
| agent                 | 0.9062   | 0.6621   |   1.24    | 0.5383    |
| c_log_tokens          | 1.397    | 1.245    |   1.567   | 1.299e-08 |
| c_log_stars           | 0.7165   | 0.6452   |   0.7957  | 4.602e-10 |
| has_scripts           | 1.451    | 1.064    |   1.98    | 0.01868   |
| c_log_repo_age_days   | 0.9691   | 0.8211   |   1.144   | 0.7103    |
| c_log_days_since_push | 0.785    | 0.6558   |   0.9395  | 0.008282  |

Population-average check (glm.nb, clustered SE), rate ratios; n = 3,045 skills, 1,255 repos; converged = True

| term                  |   ratio |   ci_low |   ci_high |         p |
|:----------------------|--------:|---------:|----------:|----------:|
| (Intercept)           |  0.1339 |   0.1078 |    0.1662 | 4.832e-74 |
| z_body_ce             |  0.6074 |   0.4985 |    0.7401 | 7.631e-07 |
| z_desc_ce             |  0.7318 |   0.5814 |    0.9212 | 0.007841  |
| agent                 |  0.5811 |   0.4107 |    0.8221 | 0.00217   |
| c_log_tokens          |  1.43   |   1.237  |    1.653  | 1.359e-06 |
| c_log_stars           |  0.7802 |   0.7067 |    0.8613 | 8.605e-07 |
| has_scripts           |  1.686  |   1.146  |    2.478  | 0.007925  |
| c_log_repo_age_days   |  0.8873 |   0.7437 |    1.059  | 0.184     |
| c_log_days_since_push |  0.6625 |   0.5605 |    0.783  | 1.373e-06 |

LRT, with vs without z_body_ce + z_desc_ce:

| model   |   chisq |   df |         p | converged_both   |     n |
|:--------|--------:|-----:|----------:|:-----------------|------:|
| A       |   183.4 |    2 | 1.533e-40 | True             | 21224 |
| B       |   424.8 |    2 | 5.736e-93 | True             |  3045 |

#### exact_spread, canonical_batch_lt10

Model A, odds ratios; n = 21,224 skills, 6,110 repos; converged = True; singular = False

| term                  |     ratio |    ci_low |   ci_high |          p |
|:----------------------|----------:|----------:|----------:|-----------:|
| (Intercept)           | 0.0001071 | 5.315e-05 | 0.0002159 | 3.779e-144 |
| z_body_ce             | 0.83      | 0.744     | 0.9258    | 0.0008336  |
| z_desc_ce             | 1.041     | 0.9384    | 1.154     | 0.4504     |
| agent                 | 0.7217    | 0.5492    | 0.9484    | 0.01929    |
| c_log_tokens          | 0.8177    | 0.7376    | 0.9065    | 0.0001301  |
| c_log_stars           | 1.381     | 0.9686    | 1.97      | 0.07449    |
| has_scripts           | 1.225     | 0.9113    | 1.647     | 0.1787     |
| c_log_repo_age_days   | 0.7628    | 0.4207    | 1.383     | 0.3727     |
| c_log_days_since_push | 1.391     | 0.7762    | 2.493     | 0.2676     |
| c_log_age             | 3.183     | 2.59      | 3.913     | 4.072e-28  |

Model B (zero-truncated NB), rate ratios; n = 3,698 skills, 1,308 repos; converged = True

| term                  |    ratio |   ci_low |   ci_high |         p |
|:----------------------|---------:|---------:|----------:|----------:|
| (Intercept)           | 0.006922 |  0.00594 |  0.008065 | 0         |
| z_body_ce             | 0.9661   |  0.8989  |  1.038    | 0.3475    |
| z_desc_ce             | 0.903    |  0.8458  |  0.9641   | 0.002245  |
| agent                 | 0.8147   |  0.6776  |  0.9795   | 0.02919   |
| c_log_tokens          | 0.9893   |  0.9233  |  1.06     | 0.7613    |
| c_log_stars           | 0.9358   |  0.8744  |  1.002    | 0.05556   |
| has_scripts           | 0.9157   |  0.7592  |  1.105    | 0.3577    |
| c_log_repo_age_days   | 0.7947   |  0.7067  |  0.8935   | 0.0001223 |
| c_log_days_since_push | 0.8197   |  0.7333  |  0.9162   | 0.0004661 |

Population-average check (glm.nb, clustered SE), rate ratios; n = 3,698 skills, 1,308 repos; converged = True

| term                  |   ratio |   ci_low |   ci_high |         p |
|:----------------------|--------:|---------:|----------:|----------:|
| (Intercept)           |  0.0505 |  0.03833 |   0.06654 | 5.61e-100 |
| z_body_ce             |  0.9616 |  0.866   |   1.068   | 0.4639    |
| z_desc_ce             |  0.7772 |  0.6726  |   0.898   | 0.0006261 |
| agent                 |  0.553  |  0.4104  |   0.7451  | 9.88e-05  |
| c_log_tokens          |  1.07   |  0.895   |   1.279   | 0.4577    |
| c_log_stars           |  0.9345 |  0.8337  |   1.047   | 0.2441    |
| has_scripts           |  0.7534 |  0.5766  |   0.9844  | 0.03797   |
| c_log_repo_age_days   |  0.6907 |  0.53    |   0.9002  | 0.006182  |
| c_log_days_since_push |  0.5893 |  0.4767  |   0.7285  | 1.012e-06 |

LRT, with vs without z_body_ce + z_desc_ce:

| model   |   chisq |   df |         p | converged_both   |     n |
|:--------|--------:|-----:|----------:|:-----------------|------:|
| A       |   13.34 |    2 | 0.001269  | True             | 21224 |
| B       |   20.11 |    2 | 4.305e-05 | True             |  3698 |

### Holm-adjusted tests: v3 (no repo controls) vs final2 (with repo controls)

| sample               | measure      | test                  |   ratio_v3 |   p_holm_v3 |   ratio_final2 |   ci_low |   ci_high |   p_holm_final2 | change   |
|:---------------------|:-------------|:----------------------|-----------:|------------:|---------------:|---------:|----------:|----------------:|:---------|
| all_canonical        | near_spread  | A z_body_ce           |     0.75   |  2.036e-13  |         0.7485 |   0.6951 |    0.806  |      1.339e-13  | same     |
| all_canonical        | near_spread  | A z_desc_ce           |     1.003  |  0.9348     |         1.002  |   0.9348 |    1.074  |      0.9544     | same     |
| all_canonical        | near_spread  | B z_body_ce           |     0.6826 |  4.049e-49  |         0.6822 |   0.6487 |    0.7173 |      2.611e-49  | same     |
| all_canonical        | near_spread  | B z_desc_ce           |     0.7888 |  1.623e-21  |         0.7895 |   0.7528 |    0.828  |      2.287e-21  | same     |
| all_canonical        | near_spread  | A LRT (both CE terms) |   nan      |  4.837e-17  |       nan      | nan      |  nan      |      2.435e-17  | same     |
| all_canonical        | near_spread  | B LRT (both CE terms) |   nan      |  5.749e-147 |       nan      | nan      |  nan      |      6.246e-147 | same     |
| all_canonical        | exact_spread | A z_body_ce           |     0.9651 |  0.8368     |         0.9643 |   0.8894 |    1.046  |      0.8008     | same     |
| all_canonical        | exact_spread | A z_desc_ce           |     1.097  |  0.1371     |         1.095  |   1.013  |    1.183  |      0.1531     | same     |
| all_canonical        | exact_spread | B z_body_ce           |     0.9775 |  0.7984     |         0.9763 |   0.943  |    1.011  |      0.7571     | same     |
| all_canonical        | exact_spread | B z_desc_ce           |     1.024  |  0.7414     |         1.023  |   0.9916 |    1.056  |      0.7571     | same     |
| all_canonical        | exact_spread | A LRT (both CE terms) |   nan      |  0.329      |       nan      | nan      |  nan      |      0.3699     | same     |
| all_canonical        | exact_spread | B LRT (both CE terms) |   nan      |  0.8368     |       nan      | nan      |  nan      |      0.8008     | same     |
| canonical_batch_lt10 | near_spread  | A z_body_ce           |     0.6035 |  3.214e-20  |         0.6017 |   0.5418 |    0.6682 |      1.934e-20  | same     |
| canonical_batch_lt10 | near_spread  | A z_desc_ce           |     0.895  |  0.06374    |         0.8938 |   0.8132 |    0.9823 |      0.05921    | same     |
| canonical_batch_lt10 | near_spread  | B z_body_ce           |     0.7525 |  4.568e-05  |         0.7497 |   0.6632 |    0.8475 |      3.306e-05  | same     |
| canonical_batch_lt10 | near_spread  | B z_desc_ce           |     0.4857 |  4.117e-40  |         0.4895 |   0.4406 |    0.5437 |      1.68e-39   | same     |
| canonical_batch_lt10 | near_spread  | A LRT (both CE terms) |   nan      |  4.966e-39  |       nan      | nan      |  nan      |      1.68e-39   | same     |
| canonical_batch_lt10 | near_spread  | B LRT (both CE terms) |   nan      |  1.239e-92  |       nan      | nan      |  nan      |      6.883e-92  | same     |
| canonical_batch_lt10 | exact_spread | A z_body_ce           |     0.8304 |  0.005259   |         0.83   |   0.744  |    0.9258 |      0.005002   | same     |
| canonical_batch_lt10 | exact_spread | A z_desc_ce           |     1.043  |  0.8228     |         1.041  |   0.9384 |    1.154  |      0.695      | same     |
| canonical_batch_lt10 | exact_spread | B z_body_ce           |     0.9701 |  0.8228     |         0.9661 |   0.8989 |    1.038  |      0.695      | same     |
| canonical_batch_lt10 | exact_spread | B z_desc_ce           |     0.9021 |  0.008591   |         0.903  |   0.8458 |    0.9641 |      0.008981   | same     |
| canonical_batch_lt10 | exact_spread | A LRT (both CE terms) |   nan      |  0.007082   |       nan      | nan      |  nan      |      0.006347   | same     |
| canonical_batch_lt10 | exact_spread | B LRT (both CE terms) |   nan      |  0.0004519  |       nan      | nan      |  nan      |      0.0003014  | same     |

