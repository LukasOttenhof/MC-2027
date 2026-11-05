# Results: naturalness of agent-authored vs developer-written skills

Cross-entropy from naturalness.py (KenLM order 3, 10-fold grouped CV, bits/token). Seed 2027. Holm correction within each sample over the 10 tests in the Holm table (RQ1: Mann-Whitney, TOST and mixed model for prose and description; RQ2: body and description cross-entropy in Model 1 and Model 2).

## Samples

| sample                               |   skills |   agent |   human |   first_commits |   repos |   age_days>=60 |   with body_ce |   with desc_ce |
|:-------------------------------------|---------:|--------:|--------:|----------------:|--------:|---------------:|---------------:|---------------:|
| canonical, copy_count == 1 (primary) |    21259 |    7817 |   13442 |           11237 |    5348 |          14637 |          21259 |          21259 |
| canonical, all                       |    31631 |   10839 |   20792 |           14082 |    6367 |          21683 |          31631 |          31631 |
| canonical, batch_size < 10           |    21637 |    7797 |   13840 |           13622 |    6202 |          15637 |          21637 |          21637 |
| skills-dir, all                      |    19838 |    4917 |   14921 |            9171 |    5583 |          13965 |          19838 |          19838 |

## canonical, copy_count == 1 (primary)

### RQ1: agent vs human cross-entropy

Mann-Whitney and TOST use one value per first commit; the mixed model uses skills. Medians are of per-commit medians, in bits/token.

| test                          | unit                              |   n_agent |      n_human |   median_agent |   median_human |   estimate |     ci_low |   ci_high |         p |    p_holm |
|:------------------------------|:----------------------------------|----------:|-------------:|---------------:|---------------:|-----------:|-----------:|----------:|----------:|----------:|
| RQ1 prose Mann-Whitney        | rank-biserial r (agent > human)   |      4133 | 7104         |          6.818 |          6.774 |    0.02304 |  0.0009749 |   0.0451  | 0.0414    | 0.0828    |
| RQ1 prose TOST |r|<0.1        | r, 90% CI; p < alpha = equivalent |      4133 | 7104         |          6.818 |          6.774 |    0.02304 |  0.004521  |   0.04155 | 4.034e-12 | 3.227e-11 |
| RQ1 prose mixed model (agent) | bits/token (agent - human)        |      7817 |    1.344e+04 |        nan     |        nan     |   -0.06841 | -0.09961   |  -0.03721 | 1.724e-05 | 8.62e-05  |
| RQ1 desc Mann-Whitney         | rank-biserial r (agent > human)   |      4133 | 7104         |          7.713 |          7.586 |    0.05125 |  0.02928   |   0.07323 | 5.698e-06 | 3.988e-05 |
| RQ1 desc TOST |r|<0.1         | r, 90% CI; p < alpha = equivalent |      4133 | 7104         |          7.713 |          7.586 |    0.05125 |  0.03281   |   0.06969 | 6.866e-06 | 4.12e-05  |
| RQ1 desc mixed model (agent)  | bits/token (agent - human)        |      7817 |    1.344e+04 |        nan     |        nan     |   -0.02134 | -0.07613   |   0.03345 | 0.4452    | 0.4452    |

Mixed models (lme4::lmer, REML, Wald z): RQ1 prose mixed model (agent): converged=True, repo sd 0.627, residual sd 0.692, singular=False; RQ1 desc mixed model (agent): converged=True, repo sd 1.135, residual sd 1.201, singular=False

### RQ2: naturalness and editing (age_days >= 60)

**Model 1: P(edited), odds ratios** (n = 14,637 skills, 3,865 repos; lme4::glmer binomial (1|repo); converged = True)

| term        |   estimate |      se |      ratio |   ratio_ci_low |   ratio_ci_high |          p |
|:------------|-----------:|--------:|-----------:|---------------:|----------------:|-----------:|
| (Intercept) |   -22.81   | 0.7322  |  1.241e-10 |      2.955e-11 |       5.214e-10 | 4.911e-213 |
| z_body_ce   |     0.145  | 0.03984 |  1.156     |      1.069     |       1.25      | 0.000274   |
| z_desc_ce   |    -0.1062 | 0.03877 |  0.8993    |      0.8335    |       0.9703    | 0.006172   |
| agent       |     0.1732 | 0.08558 |  1.189     |      1.005     |       1.406     | 0.04297    |
| log_tokens  |     1.049  | 0.03745 |  2.855     |      2.653     |       3.072     | 1.146e-172 |
| log_stars   |     0.126  | 0.0319  |  1.134     |      1.066     |       1.207     | 7.789e-05  |
| has_scripts |     0.2132 | 0.1235  |  1.238     |      0.9715    |       1.577     | 0.08432    |
| log_age     |     3.236  | 0.1301  | 25.43      |     19.71      |      32.82      | 1.633e-136 |

**Model 2: extra commits among edited skills, rate ratios** (n = 8,166 skills, 2,493 repos; glmmTMB nbinom2 (1|repo); converged = True)

| term        |   estimate |       se |    ratio |   ratio_ci_low |   ratio_ci_high |        p |
|:------------|-----------:|---------:|---------:|---------------:|----------------:|---------:|
| (Intercept) |   -6.834   | 0.08621  | 0.001076 |      0.0009088 |        0.001274 | 0        |
| z_body_ce   |    0.1357  | 0.0125   | 1.145    |      1.118     |        1.174    | 1.86e-27 |
| z_desc_ce   |   -0.08136 | 0.01164  | 0.9219   |      0.9011    |        0.9431   | 2.76e-12 |
| agent       |    0.03459 | 0.02402  | 1.035    |      0.9876    |        1.085    | 0.1498   |
| log_tokens  |    0.4393  | 0.01033  | 1.552    |      1.521     |        1.583    | 0        |
| log_stars   |   -0.02042 | 0.009358 | 0.9798   |      0.962     |        0.9979   | 0.02911  |
| has_scripts |    0.09221 | 0.03517  | 1.097    |      1.024     |        1.175    | 0.008748 |

**Model 2 check (not in Holm family): population-average NB, rate ratios** (n = 8,166 skills, 2,493 repos; MASS::glm.nb, cluster-robust SE by repo (check); converged = True)

| term        |   estimate |      se |    ratio |   ratio_ci_low |   ratio_ci_high |          p |
|:------------|-----------:|--------:|---------:|---------------:|----------------:|-----------:|
| (Intercept) |   -6.507   | 0.1976  | 0.001493 |       0.001013 |        0.002199 | 8.507e-238 |
| z_body_ce   |    0.1503  | 0.02422 | 1.162    |       1.108    |        1.219    | 5.459e-10  |
| z_desc_ce   |   -0.01145 | 0.02651 | 0.9886   |       0.9386   |        1.041    | 0.6658     |
| agent       |    0.0145  | 0.04966 | 1.015    |       0.9205   |        1.118    | 0.7703     |
| log_tokens  |    0.4502  | 0.02888 | 1.569    |       1.482    |        1.66     | 8.724e-55  |
| log_stars   |   -0.03805 | 0.01569 | 0.9627   |       0.9335   |        0.9927   | 0.01534    |
| has_scripts |    0.06807 | 0.0713  | 1.07     |       0.9308   |        1.231    | 0.3398     |

### Holm-adjusted tests

| test                          | unit                              |   estimate |     ci_low |   ci_high |         p |    p_holm |
|:------------------------------|:----------------------------------|-----------:|-----------:|----------:|----------:|----------:|
| RQ1 prose Mann-Whitney        | rank-biserial r (agent > human)   |    0.02304 |  0.0009749 |   0.0451  | 0.0414    | 0.0828    |
| RQ1 prose TOST |r|<0.1        | r, 90% CI; p < alpha = equivalent |    0.02304 |  0.004521  |   0.04155 | 4.034e-12 | 3.227e-11 |
| RQ1 prose mixed model (agent) | bits/token (agent - human)        |   -0.06841 | -0.09961   |  -0.03721 | 1.724e-05 | 8.62e-05  |
| RQ1 desc Mann-Whitney         | rank-biserial r (agent > human)   |    0.05125 |  0.02928   |   0.07323 | 5.698e-06 | 3.988e-05 |
| RQ1 desc TOST |r|<0.1         | r, 90% CI; p < alpha = equivalent |    0.05125 |  0.03281   |   0.06969 | 6.866e-06 | 4.12e-05  |
| RQ1 desc mixed model (agent)  | bits/token (agent - human)        |   -0.02134 | -0.07613   |   0.03345 | 0.4452    | 0.4452    |
| RQ2 model1_logistic z_body_ce | OR                                |    1.156   |  1.069     |   1.25    | 0.000274  | 0.001096  |
| RQ2 model1_logistic z_desc_ce | OR                                |    0.8993  |  0.8335    |   0.9703  | 0.006172  | 0.01852   |
| RQ2 model2_negbin z_body_ce   | RR                                |    1.145   |  1.118     |   1.174   | 1.86e-27  | 1.86e-26  |
| RQ2 model2_negbin z_desc_ce   | RR                                |    0.9219  |  0.9011    |   0.9431  | 2.76e-12  | 2.484e-11 |

## canonical, all

### RQ1: agent vs human cross-entropy

Mann-Whitney and TOST use one value per first commit; the mixed model uses skills. Medians are of per-commit medians, in bits/token.

| test                          | unit                              |      n_agent |      n_human |   median_agent |   median_human |   estimate |    ci_low |   ci_high |         p |    p_holm |
|:------------------------------|:----------------------------------|-------------:|-------------:|---------------:|---------------:|-----------:|----------:|----------:|----------:|----------:|
| RQ1 prose Mann-Whitney        | rank-biserial r (agent > human)   | 5110         | 8972         |          6.778 |          6.745 |   0.02198  |  0.002213 |   0.04174 | 0.02988   | 0.06015   |
| RQ1 prose TOST |r|<0.1        | r, 90% CI; p < alpha = equivalent | 5110         | 8972         |          6.778 |          6.745 |   0.02198  |  0.005389 |   0.03856 | 5.025e-15 | 4.522e-14 |
| RQ1 prose mixed model (agent) | bits/token (agent - human)        |    1.084e+04 |    2.079e+04 |        nan     |        nan     |  -0.0558   | -0.08442  |  -0.02718 | 0.0001329 | 0.0005318 |
| RQ1 desc Mann-Whitney         | rank-biserial r (agent > human)   | 5110         | 8972         |          7.71  |          7.59  |   0.04991  |  0.03019  |   0.06964 | 8.109e-07 | 4.054e-06 |
| RQ1 desc TOST |r|<0.1         | r, 90% CI; p < alpha = equivalent | 5110         | 8972         |          7.71  |          7.59  |   0.04991  |  0.03336  |   0.06647 | 3.241e-07 | 2.269e-06 |
| RQ1 desc mixed model (agent)  | bits/token (agent - human)        |    1.084e+04 |    2.079e+04 |        nan     |        nan     |  -0.009982 | -0.06013  |   0.04016 | 0.6964    | 0.6964    |

Mixed models (lme4::lmer, REML, Wald z): RQ1 prose mixed model (agent): converged=True, repo sd 0.614, residual sd 0.733, singular=False; RQ1 desc mixed model (agent): converged=True, repo sd 1.127, residual sd 1.261, singular=False

### RQ2: naturalness and editing (age_days >= 60)

**Model 1: P(edited), odds ratios** (n = 21,683 skills, 4,712 repos; lme4::glmer binomial (1|repo); converged = True)

| term        |   estimate |      se |      ratio |   ratio_ci_low |   ratio_ci_high |          p |
|:------------|-----------:|--------:|-----------:|---------------:|----------------:|-----------:|
| (Intercept) | -20.97     | 0.6026  |  7.776e-10 |      2.387e-10 |       2.533e-09 | 1.882e-265 |
| z_body_ce   |   0.1606   | 0.0315  |  1.174     |      1.104     |       1.249     | 3.408e-07  |
| z_desc_ce   |  -0.07423  | 0.03192 |  0.9285    |      0.8722    |       0.9884    | 0.02005    |
| agent       |   0.2724   | 0.07324 |  1.313     |      1.138     |       1.516     | 0.0001996  |
| log_tokens  |   0.9661   | 0.0302  |  2.628     |      2.477     |       2.788     | 1.258e-224 |
| log_stars   |   0.1526   | 0.02862 |  1.165     |      1.101     |       1.232     | 9.774e-08  |
| has_scripts |   0.007591 | 0.09519 |  1.008     |      0.8361    |       1.214     | 0.9364     |
| log_age     |   2.845    | 0.1063  | 17.21      |     13.97      |      21.2       | 8.917e-158 |

**Model 2: extra commits among edited skills, rate ratios** (n = 11,097 skills, 2,926 repos; glmmTMB nbinom2 (1|repo); converged = True)

| term        |   estimate |       se |    ratio |   ratio_ci_low |   ratio_ci_high |         p |
|:------------|-----------:|---------:|---------:|---------------:|----------------:|----------:|
| (Intercept) |   -6.807   | 0.07634  | 0.001106 |      0.0009522 |        0.001284 | 0         |
| z_body_ce   |    0.14    | 0.01075  | 1.15     |      1.126     |        1.175    | 8.889e-39 |
| z_desc_ce   |   -0.07184 | 0.01021  | 0.9307   |      0.9122    |        0.9495   | 1.963e-12 |
| agent       |    0.03087 | 0.02167  | 1.031    |      0.9885    |        1.076    | 0.1543    |
| log_tokens  |    0.4267  | 0.00902  | 1.532    |      1.505     |        1.56     | 0         |
| log_stars   |   -0.02063 | 0.008575 | 0.9796   |      0.9633    |        0.9962   | 0.01615   |
| has_scripts |    0.06338 | 0.02851  | 1.065    |      1.008     |        1.127    | 0.02619   |

**Model 2 check (not in Holm family): population-average NB, rate ratios** (n = 11,097 skills, 2,926 repos; MASS::glm.nb, cluster-robust SE by repo (check); converged = True)

| term        |   estimate |      se |    ratio |   ratio_ci_low |   ratio_ci_high |          p |
|:------------|-----------:|--------:|---------:|---------------:|----------------:|-----------:|
| (Intercept) | -6.303     | 0.2092  | 0.001831 |       0.001215 |        0.002759 | 2.333e-199 |
| z_body_ce   |  0.1808    | 0.02323 | 1.198    |       1.145    |        1.254    | 6.978e-15  |
| z_desc_ce   | -0.02555   | 0.02311 | 0.9748   |       0.9316   |        1.02     | 0.2689     |
| agent       |  0.007075  | 0.05135 | 1.007    |       0.9107   |        1.114    | 0.8904     |
| log_tokens  |  0.4181    | 0.02892 | 1.519    |       1.435    |        1.608    | 2.336e-47  |
| log_stars   | -0.03798   | 0.01639 | 0.9627   |       0.9323   |        0.9942   | 0.02047    |
| has_scripts |  0.0006199 | 0.06429 | 1.001    |       0.8821   |        1.135    | 0.9923     |

### Holm-adjusted tests

| test                          | unit                              |   estimate |    ci_low |   ci_high |         p |    p_holm |
|:------------------------------|:----------------------------------|-----------:|----------:|----------:|----------:|----------:|
| RQ1 prose Mann-Whitney        | rank-biserial r (agent > human)   |   0.02198  |  0.002213 |   0.04174 | 0.02988   | 0.06015   |
| RQ1 prose TOST |r|<0.1        | r, 90% CI; p < alpha = equivalent |   0.02198  |  0.005389 |   0.03856 | 5.025e-15 | 4.522e-14 |
| RQ1 prose mixed model (agent) | bits/token (agent - human)        |  -0.0558   | -0.08442  |  -0.02718 | 0.0001329 | 0.0005318 |
| RQ1 desc Mann-Whitney         | rank-biserial r (agent > human)   |   0.04991  |  0.03019  |   0.06964 | 8.109e-07 | 4.054e-06 |
| RQ1 desc TOST |r|<0.1         | r, 90% CI; p < alpha = equivalent |   0.04991  |  0.03336  |   0.06647 | 3.241e-07 | 2.269e-06 |
| RQ1 desc mixed model (agent)  | bits/token (agent - human)        |  -0.009982 | -0.06013  |   0.04016 | 0.6964    | 0.6964    |
| RQ2 model1_logistic z_body_ce | OR                                |   1.174    |  1.104    |   1.249   | 3.408e-07 | 2.269e-06 |
| RQ2 model1_logistic z_desc_ce | OR                                |   0.9285   |  0.8722   |   0.9884  | 0.02005   | 0.06015   |
| RQ2 model2_negbin z_body_ce   | RR                                |   1.15     |  1.126    |   1.175   | 8.889e-39 | 8.889e-38 |
| RQ2 model2_negbin z_desc_ce   | RR                                |   0.9307   |  0.9122   |   0.9495  | 1.963e-12 | 1.571e-11 |

## canonical, batch_size < 10

### RQ1: agent vs human cross-entropy

Mann-Whitney and TOST use one value per first commit; the mixed model uses skills. Medians are of per-commit medians, in bits/token.

| test                          | unit                              |   n_agent |      n_human |   median_agent |   median_human |   estimate |    ci_low |   ci_high |         p |    p_holm |
|:------------------------------|:----------------------------------|----------:|-------------:|---------------:|---------------:|-----------:|----------:|----------:|----------:|----------:|
| RQ1 prose Mann-Whitney        | rank-biserial r (agent > human)   |      4961 | 8661         |          6.775 |          6.742 |   0.02258  |  0.00251  |   0.04265 | 0.02806   | 0.08418   |
| RQ1 prose TOST |r|<0.1        | r, 90% CI; p < alpha = equivalent |      4961 | 8661         |          6.775 |          6.742 |   0.02258  |  0.005736 |   0.03942 | 2.004e-14 | 1.803e-13 |
| RQ1 prose mixed model (agent) | bits/token (agent - human)        |      7797 |    1.384e+04 |        nan     |        nan     |  -0.003723 | -0.0336   |   0.02615 | 0.807     | 0.807     |
| RQ1 desc Mann-Whitney         | rank-biserial r (agent > human)   |      4961 | 8661         |          7.702 |          7.577 |   0.05185  |  0.0318   |   0.0719  | 4.575e-07 | 2.745e-06 |
| RQ1 desc TOST |r|<0.1         | r, 90% CI; p < alpha = equivalent |      4961 | 8661         |          7.702 |          7.577 |   0.05185  |  0.03502  |   0.06867 | 1.253e-06 | 6.264e-06 |
| RQ1 desc mixed model (agent)  | bits/token (agent - human)        |      7797 |    1.384e+04 |        nan     |        nan     |   0.03886  | -0.01498  |   0.09271 | 0.1572    | 0.3144    |

Mixed models (lme4::lmer, REML, Wald z): RQ1 prose mixed model (agent): converged=True, repo sd 0.615, residual sd 0.685, singular=False; RQ1 desc mixed model (agent): converged=True, repo sd 1.107, residual sd 1.234, singular=False

### RQ2: naturalness and editing (age_days >= 60)

**Model 1: P(edited), odds ratios** (n = 15,637 skills, 4,594 repos; lme4::glmer binomial (1|repo); converged = True)

| term        |   estimate |      se |     ratio |   ratio_ci_low |   ratio_ci_high |          p |
|:------------|-----------:|--------:|----------:|---------------:|----------------:|-----------:|
| (Intercept) |  -17.66    | 0.591   | 2.137e-08 |       6.71e-09 |       6.806e-08 | 3.308e-196 |
| z_body_ce   |    0.1768  | 0.03409 | 1.193     |       1.116    |       1.276     | 2.165e-07  |
| z_desc_ce   |   -0.09964 | 0.0339  | 0.9052    |       0.847    |       0.9673    | 0.003291   |
| agent       |    0.2195  | 0.07263 | 1.245     |       1.08     |       1.436     | 0.002507   |
| log_tokens  |    0.9228  | 0.03229 | 2.516     |       2.362    |       2.681     | 1.183e-179 |
| log_stars   |    0.1153  | 0.02529 | 1.122     |       1.068    |       1.179     | 5.156e-06  |
| has_scripts |    0.0588  | 0.1032  | 1.061     |       0.8664   |       1.298     | 0.5687     |
| log_age     |    2.269   | 0.1034  | 9.67      |       7.896    |      11.84      | 1.134e-106 |

**Model 2: extra commits among edited skills, rate ratios** (n = 8,700 skills, 2,855 repos; glmmTMB nbinom2 (1|repo); converged = True)

| term        |   estimate |       se |     ratio |   ratio_ci_low |   ratio_ci_high |         p |
|:------------|-----------:|---------:|----------:|---------------:|----------------:|----------:|
| (Intercept) |   -6.914   | 0.08621  | 0.0009941 |      0.0008395 |        0.001177 | 0         |
| z_body_ce   |    0.1425  | 0.01254  | 1.153     |      1.125     |        1.182    | 6.55e-30  |
| z_desc_ce   |   -0.08206 | 0.01178  | 0.9212    |      0.9002    |        0.9427   | 3.225e-12 |
| agent       |    0.0263  | 0.02361  | 1.027     |      0.9802    |        1.075    | 0.2652    |
| log_tokens  |    0.4437  | 0.01061  | 1.558     |      1.526     |        1.591    | 0         |
| log_stars   |   -0.0205  | 0.008696 | 0.9797    |      0.9631    |        0.9965   | 0.01838   |
| has_scripts |    0.06507 | 0.03348  | 1.067     |      0.9994    |        1.14     | 0.05196   |

**Model 2 check (not in Holm family): population-average NB, rate ratios** (n = 8,700 skills, 2,855 repos; MASS::glm.nb, cluster-robust SE by repo (check); converged = True)

| term        |   estimate |      se |    ratio |   ratio_ci_low |   ratio_ci_high |          p |
|:------------|-----------:|--------:|---------:|---------------:|----------------:|-----------:|
| (Intercept) |   -6.49    | 0.2003  | 0.001518 |       0.001025 |        0.002248 | 2.089e-230 |
| z_body_ce   |    0.1869  | 0.02554 | 1.206    |       1.147    |        1.267    | 2.497e-13  |
| z_desc_ce   |   -0.02439 | 0.02841 | 0.9759   |       0.923    |        1.032    | 0.3907     |
| agent       |    0.02419 | 0.05097 | 1.024    |       0.9271   |        1.132    | 0.6352     |
| log_tokens  |    0.4379  | 0.02933 | 1.549    |       1.463    |        1.641    | 2.197e-50  |
| log_stars   |   -0.02978 | 0.01557 | 0.9707   |       0.9415   |        1.001    | 0.05574    |
| has_scripts |   -0.02099 | 0.06937 | 0.9792   |       0.8548   |        1.122    | 0.7622     |

### Holm-adjusted tests

| test                          | unit                              |   estimate |    ci_low |   ci_high |         p |    p_holm |
|:------------------------------|:----------------------------------|-----------:|----------:|----------:|----------:|----------:|
| RQ1 prose Mann-Whitney        | rank-biserial r (agent > human)   |   0.02258  |  0.00251  |   0.04265 | 0.02806   | 0.08418   |
| RQ1 prose TOST |r|<0.1        | r, 90% CI; p < alpha = equivalent |   0.02258  |  0.005736 |   0.03942 | 2.004e-14 | 1.803e-13 |
| RQ1 prose mixed model (agent) | bits/token (agent - human)        |  -0.003723 | -0.0336   |   0.02615 | 0.807     | 0.807     |
| RQ1 desc Mann-Whitney         | rank-biserial r (agent > human)   |   0.05185  |  0.0318   |   0.0719  | 4.575e-07 | 2.745e-06 |
| RQ1 desc TOST |r|<0.1         | r, 90% CI; p < alpha = equivalent |   0.05185  |  0.03502  |   0.06867 | 1.253e-06 | 6.264e-06 |
| RQ1 desc mixed model (agent)  | bits/token (agent - human)        |   0.03886  | -0.01498  |   0.09271 | 0.1572    | 0.3144    |
| RQ2 model1_logistic z_body_ce | OR                                |   1.193    |  1.116    |   1.276   | 2.165e-07 | 1.515e-06 |
| RQ2 model1_logistic z_desc_ce | OR                                |   0.9052   |  0.847    |   0.9673  | 0.003291  | 0.01316   |
| RQ2 model2_negbin z_body_ce   | RR                                |   1.153    |  1.125    |   1.182   | 6.55e-30  | 6.55e-29  |
| RQ2 model2_negbin z_desc_ce   | RR                                |   0.9212   |  0.9002   |   0.9427  | 3.225e-12 | 2.58e-11  |

## skills-dir, all

### RQ1: agent vs human cross-entropy

Mann-Whitney and TOST use one value per first commit; the mixed model uses skills. Medians are of per-commit medians, in bits/token.

| test                          | unit                              |   n_agent |      n_human |   median_agent |   median_human |   estimate |    ci_low |   ci_high |         p |    p_holm |
|:------------------------------|:----------------------------------|----------:|-------------:|---------------:|---------------:|-----------:|----------:|----------:|----------:|----------:|
| RQ1 prose Mann-Whitney        | rank-biserial r (agent > human)   |      2148 | 7023         |          7.088 |          7.119 |  0.0001704 | -0.02746  |   0.0278  | 0.9905    | 0.9905    |
| RQ1 prose TOST |r|<0.1        | r, 90% CI; p < alpha = equivalent |      2148 | 7023         |          7.088 |          7.119 |  0.0001704 | -0.02302  |   0.02336 | 7.072e-13 | 6.365e-12 |
| RQ1 prose mixed model (agent) | bits/token (agent - human)        |      4917 |    1.492e+04 |        nan     |        nan     |  0.03543   | -0.007099 |   0.07796 | 0.1025    | 0.252     |
| RQ1 desc Mann-Whitney         | rank-biserial r (agent > human)   |      2148 | 7023         |          8.162 |          8.113 |  0.03043   |  0.002657 |   0.0582  | 0.03257   | 0.1954    |
| RQ1 desc TOST |r|<0.1         | r, 90% CI; p < alpha = equivalent |      2148 | 7023         |          8.162 |          8.113 |  0.03043   |  0.00712  |   0.05374 | 4.552e-07 | 3.642e-06 |
| RQ1 desc mixed model (agent)  | bits/token (agent - human)        |      4917 |    1.492e+04 |        nan     |        nan     |  0.08739   |  0.01521  |   0.1596  | 0.01764   | 0.1235    |

Mixed models (lme4::lmer, REML, Wald z): RQ1 prose mixed model (agent): converged=True, repo sd 0.589, residual sd 0.784, singular=False; RQ1 desc mixed model (agent): converged=True, repo sd 0.911, residual sd 1.384, singular=False

### RQ2: naturalness and editing (age_days >= 60)

**Model 1: P(edited), odds ratios** (n = 13,965 skills, 4,066 repos; lme4::glmer binomial (1|repo); converged = True)

| term        |   estimate |      se |      ratio |   ratio_ci_low |   ratio_ci_high |         p |
|:------------|-----------:|--------:|-----------:|---------------:|----------------:|----------:|
| (Intercept) |  -16.74    | 0.8209  |  5.378e-08 |      1.076e-08 |       2.688e-07 | 2.048e-92 |
| z_body_ce   |    0.07977 | 0.04617 |  1.083     |      0.9893    |       1.186     | 0.08401   |
| z_desc_ce   |   -0.09111 | 0.04741 |  0.9129    |      0.8319    |       1.002     | 0.05462   |
| agent       |    0.2019  | 0.1119  |  1.224     |      0.9827    |       1.524     | 0.07118   |
| log_tokens  |    0.7984  | 0.04187 |  2.222     |      2.047     |       2.412     | 4.495e-81 |
| log_stars   |    0.2032  | 0.03737 |  1.225     |      1.139     |       1.318     | 5.369e-08 |
| has_scripts |    0.3227  | 0.1305  |  1.381     |      1.069     |       1.783     | 0.01336   |
| log_age     |    2.357   | 0.1527  | 10.56      |      7.827     |      14.24      | 9.917e-54 |

**Model 2: extra commits among edited skills, rate ratios** (n = 6,692 skills, 2,492 repos; glmmTMB nbinom2 (1|repo); converged = True)

| term        |   estimate |      se |   ratio |   ratio_ci_low |   ratio_ci_high |          p |
|:------------|-----------:|--------:|--------:|---------------:|----------------:|-----------:|
| (Intercept) |   -5.893   | 0.09377 | 0.00276 |       0.002296 |        0.003316 | 0          |
| z_body_ce   |    0.1108  | 0.0133  | 1.117   |       1.088    |        1.147    | 7.981e-17  |
| z_desc_ce   |   -0.02843 | 0.01386 | 0.972   |       0.9459   |        0.9987   | 0.04029    |
| agent       |   -0.01121 | 0.03324 | 0.9888  |       0.9265   |        1.055    | 0.7358     |
| log_tokens  |    0.3019  | 0.01177 | 1.352   |       1.322    |        1.384    | 3.549e-145 |
| log_stars   |    0.03242 | 0.01069 | 1.033   |       1.012    |        1.055    | 0.002423   |
| has_scripts |    0.07088 | 0.03694 | 1.073   |       0.9985   |        1.154    | 0.05499    |

**Model 2 check (not in Holm family): population-average NB, rate ratios** (n = 6,692 skills, 2,492 repos; MASS::glm.nb, cluster-robust SE by repo (check); converged = False)

| term        |   estimate |      se |   ratio |   ratio_ci_low |   ratio_ci_high |         p |
|:------------|-----------:|--------:|--------:|---------------:|----------------:|----------:|
| (Intercept) |    -0.3953 | 3.177   |  0.6735 |        0.00133 |         341.1   | 0.901     |
| z_body_ce   |     0.3316 | 0.04363 |  1.393  |        1.279   |           1.518 | 2.941e-14 |
| z_desc_ce   |     0.1745 | 0.1355  |  1.191  |        0.9129  |           1.553 | 0.1979    |
| agent       |    -0.6099 | 0.4428  |  0.5434 |        0.2282  |           1.294 | 0.1684    |
| log_tokens  |    -0.172  | 0.302   |  0.842  |        0.4658  |           1.522 | 0.5691    |
| log_stars   |    -0.2188 | 0.1748  |  0.8035 |        0.5704  |           1.132 | 0.2106    |
| has_scripts |    -0.4604 | 0.3273  |  0.631  |        0.3323  |           1.199 | 0.1595    |

Fit messages: glm.fit: algorithm did not converge | alternation limit reached

### Holm-adjusted tests

| test                          | unit                              |   estimate |    ci_low |   ci_high |         p |    p_holm |
|:------------------------------|:----------------------------------|-----------:|----------:|----------:|----------:|----------:|
| RQ1 prose Mann-Whitney        | rank-biserial r (agent > human)   |  0.0001704 | -0.02746  |   0.0278  | 0.9905    | 0.9905    |
| RQ1 prose TOST |r|<0.1        | r, 90% CI; p < alpha = equivalent |  0.0001704 | -0.02302  |   0.02336 | 7.072e-13 | 6.365e-12 |
| RQ1 prose mixed model (agent) | bits/token (agent - human)        |  0.03543   | -0.007099 |   0.07796 | 0.1025    | 0.252     |
| RQ1 desc Mann-Whitney         | rank-biserial r (agent > human)   |  0.03043   |  0.002657 |   0.0582  | 0.03257   | 0.1954    |
| RQ1 desc TOST |r|<0.1         | r, 90% CI; p < alpha = equivalent |  0.03043   |  0.00712  |   0.05374 | 4.552e-07 | 3.642e-06 |
| RQ1 desc mixed model (agent)  | bits/token (agent - human)        |  0.08739   |  0.01521  |   0.1596  | 0.01764   | 0.1235    |
| RQ2 model1_logistic z_body_ce | OR                                |  1.083     |  0.9893   |   1.186   | 0.08401   | 0.252     |
| RQ2 model1_logistic z_desc_ce | OR                                |  0.9129    |  0.8319   |   1.002   | 0.05462   | 0.2185    |
| RQ2 model2_negbin z_body_ce   | RR                                |  1.117     |  1.088    |   1.147   | 7.981e-17 | 7.981e-16 |
| RQ2 model2_negbin z_desc_ce   | RR                                |  0.972     |  0.9459   |   0.9987  | 0.04029   | 0.2014    |

## Sensitivity: sign and significance across samples

Significant = Holm-adjusted p < 0.05. Sign: r or coefficient > 0, or ratio > 1 → '+'. For TOST, significant means equivalence within |r| < 0.1 and the sign column is not used. `holds` = same sign and same significance as the primary sample.

| test                          | primary                         | all_canonical                   | all_canonical holds   | canonical_batch_lt10           | canonical_batch_lt10 holds   | skills_dir                    | skills_dir holds   |
|:------------------------------|:--------------------------------|:--------------------------------|:----------------------|:-------------------------------|:-----------------------------|:------------------------------|:-------------------|
| RQ1 prose Mann-Whitney        | + ns (0.023, p_holm=0.083)      | + ns (0.022, p_holm=0.06)       | yes                   | + ns (0.0226, p_holm=0.084)    | yes                          | + ns (0.00017, p_holm=0.99)   | yes                |
| RQ1 prose TOST |r|<0.1        | sig (0.023, p_holm=3.2e-11)     | sig (0.022, p_holm=4.5e-14)     | yes                   | sig (0.0226, p_holm=1.8e-13)   | yes                          | sig (0.00017, p_holm=6.4e-12) | yes                |
| RQ1 prose mixed model (agent) | - sig (-0.0684, p_holm=8.6e-05) | - sig (-0.0558, p_holm=0.00053) | yes                   | - ns (-0.00372, p_holm=0.81)   | no                           | + ns (0.0354, p_holm=0.25)    | no                 |
| RQ1 desc Mann-Whitney         | + sig (0.0513, p_holm=4e-05)    | + sig (0.0499, p_holm=4.1e-06)  | yes                   | + sig (0.0518, p_holm=2.7e-06) | yes                          | + ns (0.0304, p_holm=0.2)     | no                 |
| RQ1 desc TOST |r|<0.1         | sig (0.0513, p_holm=4.1e-05)    | sig (0.0499, p_holm=2.3e-06)    | yes                   | sig (0.0518, p_holm=6.3e-06)   | yes                          | sig (0.0304, p_holm=3.6e-06)  | yes                |
| RQ1 desc mixed model (agent)  | - ns (-0.0213, p_holm=0.45)     | - ns (-0.00998, p_holm=0.7)     | yes                   | + ns (0.0389, p_holm=0.31)     | no                           | + ns (0.0874, p_holm=0.12)    | no                 |
| RQ2 model1_logistic z_body_ce | + sig (1.16, p_holm=0.0011)     | + sig (1.17, p_holm=2.3e-06)    | yes                   | + sig (1.19, p_holm=1.5e-06)   | yes                          | + ns (1.08, p_holm=0.25)      | no                 |
| RQ2 model1_logistic z_desc_ce | - sig (0.899, p_holm=0.019)     | - ns (0.928, p_holm=0.06)       | no                    | - sig (0.905, p_holm=0.013)    | yes                          | - ns (0.913, p_holm=0.22)     | no                 |
| RQ2 model2_negbin z_body_ce   | + sig (1.15, p_holm=1.9e-26)    | + sig (1.15, p_holm=8.9e-38)    | yes                   | + sig (1.15, p_holm=6.5e-29)   | yes                          | + sig (1.12, p_holm=8e-16)    | yes                |
| RQ2 model2_negbin z_desc_ce   | - sig (0.922, p_holm=2.5e-11)   | - sig (0.931, p_holm=1.6e-11)   | yes                   | - sig (0.921, p_holm=2.6e-11)  | yes                          | - ns (0.972, p_holm=0.2)      | no                 |

## Naturalness outputs (from naturalness.py)


Seed 2027; 10-fold GroupKFold; KenLM modified Kneser-Ney (lmplz --discount_fallback); MinHash LSH threshold 0.8, 5-token shingles, 128 permutations. Cross-entropy = mean bits/token per document, lines as sentences, <s> scored, </s> not.

## Leakage control: fold groups

| sample     |   n_skills |   n_repos |   near_duplicate_pairs |   n_groups |   largest_group |   largest_group_pct |
|:-----------|-----------:|----------:|-----------------------:|-----------:|----------------:|--------------------:|
| canonical  |      31631 |      6367 |                   2027 |       5971 |            4781 |                15.1 |
| skills-dir |      19838 |      5583 |                  25601 |       5425 |            4878 |                24.6 |

## Cross-entropy by n-gram order (bits/token, held-out)

Median cross-entropy per document:

| sample     | field   |   order |   agent |   all |   human |
|:-----------|:--------|--------:|--------:|------:|--------:|
| canonical  | code    |       1 |   9.253 | 9.279 |   9.295 |
| canonical  | code    |       2 |   7.814 | 7.857 |   7.887 |
| canonical  | code    |       3 |   6.905 | 6.955 |   6.984 |
| canonical  | code    |       4 |   6.684 | 6.728 |   6.749 |
| canonical  | code    |       5 |   6.584 | 6.638 |   6.664 |
| canonical  | desc    |       1 |   9.708 | 9.724 |   9.731 |
| canonical  | desc    |       2 |   8.164 | 8.175 |   8.181 |
| canonical  | desc    |       3 |   7.814 | 7.832 |   7.846 |
| canonical  | desc    |       4 |   7.776 | 7.794 |   7.808 |
| canonical  | desc    |       5 |   7.765 | 7.785 |   7.799 |
| canonical  | prose   |       1 |   9.153 | 9.179 |   9.193 |
| canonical  | prose   |       2 |   7.498 | 7.532 |   7.546 |
| canonical  | prose   |       3 |   6.787 | 6.819 |   6.838 |
| canonical  | prose   |       4 |   6.644 | 6.684 |   6.705 |
| canonical  | prose   |       5 |   6.594 | 6.633 |   6.656 |
| skills-dir | code    |       3 |   7.857 | 7.472 |   7.365 |
| skills-dir | desc    |       3 |   8.623 | 8.314 |   8.226 |
| skills-dir | prose   |       3 |   7.525 | 7.176 |   7.092 |

Note: order 1: kenlm modified Kneser-Ney (unigram ARPA scored in Python)

## Code blocks (order 3, reported separately)

| sample     | group   |   n_with_code |   median_code_tokens |   median_ce_code |
|:-----------|:--------|--------------:|---------------------:|-----------------:|
| canonical  | agent   |          8868 |              333.000 |            6.905 |
| canonical  | human   |         16459 |              345.000 |            6.984 |
| skills-dir | agent   |          3504 |              169.500 |            7.857 |
| skills-dir | human   |         10053 |              204.000 |            7.365 |

## Baseline: skill bodies vs bundled reference Markdown (canonical sample)

Reference .md files found: 33,605; English with prose: see table. Prose tokens before equalizing: skills 45,842,174, references 33,172,239. Larger corpus subsampled (seed 2027) to ~33,172,239 tokens.

| corpus     |   n_docs |   train_tokens_total |   median_ce_bits |
|:-----------|---------:|---------------------:|-----------------:|
| skills     |    22883 |             33174333 |            6.859 |
| references |    32881 |             33172239 |            7.215 |

Mann-Whitney U (skills vs references, order 3 prose): U = 304,475,489, p = 0, rank-biserial r = -0.191 (r > 0: skills have higher cross-entropy).


## Figures

- `out/fig_violin_ce.png`: agent vs human cross-entropy (primary sample, per first commit)
- `out/fig_pred_edit.png`: Model 1 predicted probability of editing across body prose cross-entropy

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

