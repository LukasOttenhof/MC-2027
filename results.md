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

## Validation

Canonical sample (31,631 skills). Produced by validation.py; seed 2027.

### Shuffle test

1,000 random canonical skills with prose tokens, each scored by the order-3 prose model of the fold that held it out (retrained with the naturalness.py folds and settings), before and after shuffling its tokens within the skill (line lengths kept). Max |rescored - stored| cross-entropy: 0.00e+00.

| version         |   median_ce |   mean_ce |
|:----------------|------------:|----------:|
| original        |       6.783 |     6.840 |
| tokens shuffled |      11.466 |    11.496 |

Skills whose cross-entropy rose after shuffling: 1,000 of 1,000; median paired difference (shuffled - original): 4.656 bits/token.

### Cross-entropy extremes

20 lowest and 20 highest prose cross-entropy skills written to out/ce_extremes.md. Lowest range 2.802-3.277 bits/token (median prose tokens 757); highest range 10.751-16.181 (median prose tokens 308).

### Label validation sheet

out/label_validation.csv: 200 agent-labelled and 200 human-labelled skills, drawn at random (seed 2027) from the canonical sample, rows shuffled; column "correct" is empty for manual coding.

## RQ2: convergence over time

Canonical sample (31,631 skills). Produced by temporal.py; pool subsample seeds 2027-2031, MinHash seed 2027. Seed cohort 2025Q4 = first commits 2025-10 to 2025-12; evaluation months 2026-01 to 2026-07 (collection ended 2026-07-23, so 2026-07 is a partial month).

### Cohorts

| cohort   |    n |   agent_share |   median_body_tokens |   median_prose_tokens |   median_desc_tokens |   prose_tokens_total |   empty_description |
|:---------|-----:|--------------:|---------------------:|----------------------:|---------------------:|---------------------:|--------------------:|
| 2025Q4   | 1337 |         0.349 |             1688.000 |               987.000 |               39.000 |              1832917 |                   0 |
| 2026-01  | 2929 |         0.368 |             1353.000 |               943.000 |               36.000 |              3379377 |                   0 |
| 2026-02  | 3484 |         0.413 |             1204.500 |               798.500 |               32.000 |              3989024 |                   0 |
| 2026-03  | 5388 |         0.368 |             1286.500 |               856.500 |               37.000 |              7038381 |                   0 |
| 2026-04  | 4986 |         0.324 |             1319.500 |               944.500 |               45.000 |              7153424 |                   0 |
| 2026-05  | 4892 |         0.353 |             1514.000 |              1081.500 |               54.000 |              8030020 |                   0 |
| 2026-06  | 6301 |         0.263 |             1583.000 |              1082.000 |               60.000 |              9990174 |                   0 |
| 2026-07  | 2314 |         0.377 |             1667.000 |              1366.000 |               72.000 |              4428857 |                   0 |

Pool budgets: (a) 1,832,917 prose tokens; (b), (c) 1,337 skills.

Near-duplicate pairs within the sample (MinHash Jaccard >= 0.8): 1,828; skills with at least one: 1,683.

### Pools

pool_skills_unique = pool after removing near-duplicates of any month-t skill (lexical 'unique'). Training docs/tokens are means over the 5 seeds.

| month   |   pool_skills |   pool_skills_unique |   skills_scored |   skills_scored_lexical |   lex_train_docs_all |   lex_train_docs_unique |   lex_train_tokens_all |   lex_train_tokens_unique |   doc_pool_size |
|:--------|--------------:|---------------------:|----------------:|------------------------:|---------------------:|------------------------:|-----------------------:|--------------------------:|----------------:|
| 2026-01 |          1337 |                 1292 |            2929 |                    2929 |                 1337 |                    1292 |                1832917 |                   1684624 |            1337 |
| 2026-02 |          4266 |                 4226 |            3484 |                    3484 |                 1508 |                    1507 |                1834095 |                   1833844 |            1337 |
| 2026-03 |          7750 |                 7659 |            5388 |                    5388 |                 1548 |                    1526 |                1833491 |                   1833563 |            1337 |
| 2026-04 |         13138 |                13026 |            4986 |                    4986 |                 1483 |                    1523 |                1834594 |                   1834376 |            1337 |
| 2026-05 |         18124 |                17924 |            4892 |                    4892 |                 1439 |                    1449 |                1834562 |                   1835949 |            1337 |
| 2026-06 |         23016 |                22683 |            6301 |                    6301 |                 1342 |                    1357 |                1834196 |                   1834429 |            1337 |
| 2026-07 |         29317 |                29207 |            2314 |                    2314 |                 1314 |                    1292 |                1836183 |                   1833605 |            1337 |

### Monthly values

Central value = median over skills of the seed-averaged value (share for cloning); [min, max] = range of the per-seed monthly medians (shares) across the 5 seeds.

| month   | lexical_all          | lexical_unique       | cloning_all          | semantic_all         | semantic_unique      |
|:--------|:---------------------|:---------------------|:---------------------|:---------------------|:---------------------|
| 2026-01 | 7.015 [7.015, 7.015] | 7.022 [7.022, 7.022] | 0.015 [0.015, 0.015] | 0.543 [0.543, 0.543] | 0.543 [0.543, 0.543] |
| 2026-02 | 7.169 [7.162, 7.180] | 7.171 [7.159, 7.196] | 0.006 [0.003, 0.007] | 0.536 [0.530, 0.535] | 0.536 [0.529, 0.535] |
| 2026-03 | 7.239 [7.238, 7.250] | 7.238 [7.237, 7.252] | 0.003 [0.002, 0.003] | 0.534 [0.531, 0.534] | 0.534 [0.531, 0.534] |
| 2026-04 | 7.388 [7.385, 7.399] | 7.385 [7.384, 7.399] | 0.002 [0.002, 0.003] | 0.518 [0.515, 0.518] | 0.518 [0.515, 0.518] |
| 2026-05 | 7.510 [7.502, 7.531] | 7.506 [7.504, 7.525] | 0.003 [0.001, 0.003] | 0.520 [0.515, 0.517] | 0.519 [0.515, 0.517] |
| 2026-06 | 7.784 [7.768, 7.798] | 7.783 [7.770, 7.789] | 0.004 [0.003, 0.005] | 0.504 [0.498, 0.503] | 0.503 [0.498, 0.503] |
| 2026-07 | 7.778 [7.768, 7.805] | 7.770 [7.764, 7.773] | 0.003 [0.002, 0.003] | 0.503 [0.500, 0.505] | 0.503 [0.499, 0.504] |

Cloning: skills whose near_copy differs across seeds: 297 of 30,294.

### Trend tests

Slope per month (month_index centred) from value ~ month_index + log_tokens + agent + (1 | repo); lmer for lexical (bits/token) and semantic (cosine), glmer binomial for cloning (log-odds; seed-averaged near_copy as response). Wald 95% CI. Holm over the 5 slopes.

| series          |   estimate |    ci_low |   ci_high |          p |     p_holm |     n |   n_repos | converged   | singular   |
|:----------------|-----------:|----------:|----------:|-----------:|-----------:|------:|----------:|:------------|:-----------|
| lexical_all     |   0.1037   |  0.0961   |  0.1114   | 3.295e-156 | 1.647e-155 | 30294 |      6144 | True        | False      |
| lexical_unique  |   0.09941  |  0.092    |  0.1068   | 2.961e-152 | 1.184e-151 | 30294 |      6144 | True        | False      |
| cloning_all     |  -0.8083   | -0.9865   | -0.6301   | 6.045e-19  | 6.045e-19  | 30294 |      6144 | False       | False      |
| semantic_all    |  -0.007505 | -0.008347 | -0.006664 | 1.908e-68  | 4.319e-68  | 30294 |      6144 | True        | False      |
| semantic_unique |  -0.007361 | -0.008185 | -0.006536 | 1.44e-68   | 4.319e-68  | 30294 |      6144 | True        | False      |

Note (cloning_all): non-integer #successes in a binomial glm!

Cloning slope as odds ratio per month: 0.446 [0.373, 0.533].

Figure: out/fig_temporal.png.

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

## Naturalness v2 (cleaned skill bodies)

Canonical sample (31,631 skills). Produced by naturalness_v2.py; seed 2027. As naturalness.py, but skill bodies get the baseline cleaning (HTML comments/tags and inline images stripped; badge, image and link-only lines dropped; fenced code untouched) before the prose/code split. KenLM order 3 only. Fold groups recomputed on the cleaned bodies. Output: out/naturalness_v2.parquet.

Cleaning dropped 91,409 lines in 17,683 skills. Fold groups: 2,016 near-duplicate pairs, 5,969 groups, largest 4,860 skills (15.4%); v1: 2,027 pairs, 5,971 groups, largest 4,781 (15.1%). Skills with prose tokens: v1 31,631, v2 31,631.

Median cross-entropy (bits/token), v1 (naturalness.py) vs v2 (cleaned); Spearman over skills scored in both.

| field   | group   |   n_v1 |   n_v2 |   median_v1 |   median_v2 |   median_change |   median_per_skill_diff |   spearman_v1_v2 |   tokens_median_v1 |   tokens_median_v2 |
|:--------|:--------|-------:|-------:|------------:|------------:|----------------:|------------------------:|-----------------:|-------------------:|-------------------:|
| prose   | all     |  31631 |  31631 |       6.819 |       6.995 |       0.176     |               0.05356   |           0.9374 |                993 |                942 |
| prose   | agent   |  10839 |  10839 |       6.787 |       6.974 |       0.1869    |               0.05619   |         nan      |               1026 |                970 |
| prose   | human   |  20792 |  20792 |       6.838 |       7.005 |       0.167     |               0.05222   |         nan      |                977 |                929 |
| desc    | all     |  31631 |  31631 |       7.832 |       7.837 |       0.004096  |              -0.001082  |           0.995  |                 45 |                 45 |
| desc    | agent   |  10839 |  10839 |       7.814 |       7.819 |       0.00562   |              -0.001161  |         nan      |                 45 |                 45 |
| desc    | human   |  20792 |  20792 |       7.846 |       7.846 |       0.0007423 |              -0.001062  |         nan      |                 45 |                 45 |
| code    | all     |  25327 |  25481 |       6.955 |       6.959 |       0.004148  |              -0.0005685 |           0.9945 |                220 |                222 |
| code    | agent   |   8868 |   8980 |       6.905 |       6.904 |      -0.001419  |              -0.0007732 |         nan      |                230 |                235 |
| code    | human   |  16459 |  16501 |       6.984 |       6.986 |       0.001954  |              -0.0004184 |         nan      |                215 |                216 |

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

## CE extremes v2 and filter proposal

The 20 highest prose cross-entropy skills under naturalness_v2, with excerpts in out/ce_extremes_v2.md. `heuristic` = automatic label from extremes_v2.py (base64, minified, table, non-English via lingua, other); `guess` = manual label from reading the excerpt; nonlatin_share = share of prose letters outside the Latin script.

|   rank |   ce_v2 |   prose_tokens | skill                                                                                             | heuristic   |   nonlatin_share | guess       | note                                                         |
|-------:|--------:|---------------:|:--------------------------------------------------------------------------------------------------|:------------|-----------------:|:------------|:-------------------------------------------------------------|
|      1 |  13.658 |           1282 | thomasmartinoa/ai_shop_assistance / .claude/skills/malayalam-i18n/SKILL.md                        | table       |            0.135 | non-English | Malayalam strings and voice examples mixed into English text |
|      2 |  12.765 |             19 | WenJunDuan/Rlues / vibeCoding/old-version/config-agent_v9.1.8/.claude/skills/quickstart/SKILL.md  | other       |            0.217 | non-English | Chinese, 19 tokens                                           |
|      3 |  12.359 |           3214 | revfactory/webtoon-harness / .claude/skills/webtoon-orchestrator/SKILL.md                         | table       |            0.375 | non-English | Korean                                                       |
|      4 |  12.207 |            143 | Bobsilvio/ha-claude / .claude/skills/swiss-army-knife-card/SKILL.md                               | other       |            0.000 | non-English | Italian                                                      |
|      5 |  11.902 |             12 | WenJunDuan/Rlues / vibeCoding/old-version/config-agent_v9.1.8/.claude/skills/e2e-testing/SKILL.md | other       |            0.143 | non-English | Chinese, 12 tokens                                           |
|      6 |  11.848 |            193 | whchoi98/mcp-tool-forge / .claude/skills/aws-ai/SKILL.md                                          | other       |            0.281 | non-English | Korean/English bilingual                                     |
|      7 |  11.682 |             19 | habuma/spring-ai-examples / spring-ai-skills/src/main/resources/.claude/skills/joke/SKILL.md      | other       |            0.000 | other       | very short (19 tokens)                                       |
|      8 |  11.593 |            506 | gonzalezpazmonica/pm-workspace / .claude/skills/dag-scheduling/SKILL.md                           | other       |            0.000 | other       | English; status codes and agent-workflow jargon              |
|      9 |  11.557 |           1734 | kwakseongjae/oh-my-design / .claude/skills/omd-migrate/SKILL.md                                   | non-english |            0.285 | non-English | Korean                                                       |
|     10 |  11.484 |           1429 | Arman-Kudaibergenov/1c-ai-development-kit / .claude/skills/validate/SKILL.md                      | table       |            0.522 | non-English | Russian                                                      |
|     11 |  11.450 |           1244 | paulrobello/voxel-world / .claude/skills/layer-viz/SKILL.md                                       | other       |            0.000 | other       | English; nothing obvious in the first 300 characters         |
|     12 |  11.386 |            179 | konjoai/vectro / .claude/skills/konjo-philosophy/SKILL.md                                         | table       |            0.036 | table       | multi-script word table (Amharic, Japanese, Chinese, Hindi)  |
|     13 |  11.313 |           1675 | hang-in/tunaFlow / .claude/skills/tunaflow-release-cycle/SKILL.md                                 | other       |            0.287 | non-English | Korean                                                       |
|     14 |  11.176 |            296 | charlieviettq/awesome-agent-skill / .claude/skills/tw-ecom-invoice-void/SKILL.md                  | other       |            0.083 | non-English | Chinese/English mix, skeleton body                           |
|     15 |  11.170 |            351 | gabrielserrao/Claude-for-reservoir-engineering / .claude/skills/reservoir-engineering/SKILL.md    | other       |            0.000 | other       | English; domain abbreviations (PVT, VLP, DCA)                |
|     16 |  11.132 |            880 | obsidianmd/obsidian-help / .claude/skills/obsidian-ko-style/SKILL.md                              | other       |            0.207 | non-English | Korean style-guide examples                                  |
|     17 |  11.052 |           1209 | mangowhoiscloud/geode / .claude/skills/long-task-watcher/SKILL.md                                 | other       |            0.214 | other       | English excerpt; non-Latin share 0.21 later in the body      |
|     18 |  11.051 |            182 | whchoi98/mcp-tool-forge / .claude/skills/aws-security/SKILL.md                                    | other       |            0.268 | non-English | Korean/English bilingual                                     |
|     19 |  10.849 |           1162 | ranxi2001/zero2Agent / .claude/skills/mermaid-check/SKILL.md                                      | non-english |            0.494 | non-English | Chinese                                                      |
|     20 |  10.839 |             28 | anton-abyzov/vskill / .claude/skills/stub-skill-76f6713e/SKILL.md                                 | other       |            0.000 | other       | stub skill (28 tokens) with a hex id                         |

Manual guesses: non-English 13, other 6, table 1. The automatic heuristics flag nothing as base64 or minified in the top 20. Over all 31,631 skills: base64 64, minified 417, table 2,573, lingua non-English 9 (the sample was already English-filtered on the whole document, and lingua returns English for most mixed-language skills).

### Candidate filter (not applied)

Non-English content accounts for most of the top 20. Candidate rules and how many skills each would remove (top-k = among the k highest-CE skills; bottom100 = among the 100 lowest):

| rule                                   |   skills_removed |   pct_of_sample |   top20_flagged |   top100_flagged |   bottom100_flagged |   median_ce_flagged |   median_ce_kept |
|:---------------------------------------|-----------------:|----------------:|----------------:|-----------------:|--------------------:|--------------------:|-----------------:|
| nonlatin_share >= 0.05                 |              267 |           0.844 |              13 |               36 |                   0 |               8.782 |            6.988 |
| nonlatin_share >= 0.10                 |              174 |           0.550 |              12 |               35 |                   0 |               9.033 |            6.989 |
| english_conf < 0.5                     |              102 |           0.322 |               3 |                7 |                  15 |               6.420 |            6.996 |
| nonlatin >= 0.05 OR english_conf < 0.5 |              355 |           1.122 |              13 |               40 |                  15 |               8.306 |            6.989 |

Proposed rule: exclude skills whose body prose has a non-Latin letter share >= 0.05. It would remove 267 skills (0.84%); it flags 13 of the top 20, 36 of the top 100 and none of the bottom 100. It does not catch Latin-script non-English text (rank 4, Italian). lingua English confidence < 0.5 flags 15 of the bottom 100 and 3 of the top 20. Per-skill flags: out/ce_filter_flags_v2.csv.

## Sample v3 (filters)

Produced by build_sample_v3.py from out/sample_canonical.parquet. Cleaned body prose = baseline README cleaning, then the prose/code split (as naturalness_v2). Exclusion rules: non-Latin letter share >= 0.05 OR fewer than 50 prose tokens. Output: out/sample_canonical_v3.parquet.

| rule                        |   removed |
|:----------------------------|----------:|
| nonlatin_share >= 0.05      |       267 |
| prose tokens < 50           |       466 |
| both rules                  |         4 |
| either rule (total removed) |       729 |

| sample            |   skills |   agent |   human |   agent_share |   repos |
|:------------------|---------:|--------:|--------:|--------------:|--------:|
| canonical (v1/v2) |    31631 |   10839 |   20792 |         0.343 |    6367 |
| canonical v3      |    30902 |   10618 |   20284 |         0.344 |    6271 |

Removed skills: 221 agent, 508 human; repos losing all their skills: 96.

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

## Naturalness v3 (cleaned skill bodies)

Sample out/sample_canonical_v3.parquet (30,902 skills). Produced by naturalness_v2.py --tag v3; seed 2027. As naturalness.py, but skill bodies get the baseline cleaning (HTML comments/tags and inline images stripped; badge, image and link-only lines dropped; fenced code untouched) before the prose/code split. KenLM order 3 only. Fold groups recomputed on the cleaned bodies. Output: out/naturalness_v3.parquet. Compared with out/naturalness_v2.parquet (v2) on the 30,902 skills in both.

Cleaning dropped 90,115 lines in 17,495 skills. Fold groups: 1,864 near-duplicate pairs, 5,880 groups, largest 4,814 skills (15.6%); v2: 5,969 groups, largest 4,860 (15.4%). Skills with prose tokens: v3 30,902 of 30,902.

Median cross-entropy (bits/token), v2 vs v3, on skills present in both samples; Spearman over skills scored in both.

| field   | group   |   n_v2 |   n_v3 |   median_v2 |   median_v3 |   median_change |   median_per_skill_diff |   spearman_v2_v3 |   tokens_median_v2 |   tokens_median_v3 |
|:--------|:--------|-------:|-------:|------------:|------------:|----------------:|------------------------:|-----------------:|-------------------:|-------------------:|
| prose   | all     |  30902 |  30902 |       6.993 |       6.994 |       0.001301  |              -0.0007665 |           0.9968 |              959   |              959   |
| prose   | agent   |  10618 |  10618 |       6.971 |       6.972 |       0.0004352 |              -0.0007172 |         nan      |              985   |              985   |
| prose   | human   |  20284 |  20284 |       7.003 |       7.007 |       0.003836  |              -0.0007867 |         nan      |              949   |              949   |
| desc    | all     |  30902 |  30902 |       7.822 |       7.824 |       0.001765  |              -0.004287  |           0.994  |               46   |               46   |
| desc    | agent   |  10618 |  10618 |       7.808 |       7.808 |       0.000426  |              -0.003365  |         nan      |               46   |               46   |
| desc    | human   |  20284 |  20284 |       7.832 |       7.831 |      -0.0003567 |              -0.004662  |         nan      |               45.5 |               45.5 |
| code    | all     |  25179 |  25179 |       6.955 |       6.957 |       0.002206  |              -0.002484  |           0.9945 |              229   |              229   |
| code    | agent   |   8884 |   8884 |       6.895 |       6.906 |       0.01059   |              -0.001853  |         nan      |              241   |              241   |
| code    | human   |  16295 |  16295 |       6.983 |       6.988 |       0.004446  |              -0.002814  |         nan      |              222   |              222   |

Full v3 sample medians (bits/token): prose 6.994 (n = 30,902), desc 7.824 (n = 30,902), code 6.957 (n = 25,179).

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

## RQ2 final: leave-one-month-out

Robustness only (no Holm correction). Each temporal v3 trend model refitted with one evaluation month dropped; per-skill values from out/temporal_v3_skill_values.parquet (pools unchanged). Slope per month, Wald 95% CI, unadjusted p. Flag = sign differs from the full v3 slope, or p < 0.05 differs from the full v3 fit (unadjusted p: lexical_gap 0.0016, cloning 0.58, semantic 8.6e-43).

| series      | dropped_month   |   estimate |    ci_low |    ci_high |         p |     n | attempt   | converged   | singular   | flag                           |
|:------------|:----------------|-----------:|----------:|-----------:|----------:|------:|:----------|:------------|:-----------|:-------------------------------|
| lexical_gap | 2026-01         |  0.0005292 | -0.007382 |  0.00844   | 0.8957    | 26719 | default   | True        | False      | sign flip; significance change |
| lexical_gap | 2026-02         | -0.005309  | -0.013    |  0.002381  | 0.176     | 26210 | default   | True        | False      | significance change            |
| lexical_gap | 2026-03         | -0.007286  | -0.01477  |  0.0002019 | 0.0565    | 24378 | default   | True        | False      | significance change            |
| lexical_gap | 2026-04         | -0.01074   | -0.018    | -0.003483  | 0.003722  | 24766 | default   | True        | False      |                                |
| lexical_gap | 2026-05         | -0.0184    | -0.02569  | -0.01111   | 7.483e-07 | 24832 | default   | True        | False      |                                |
| lexical_gap | 2026-06         | -0.01711   | -0.02518  | -0.009045  | 3.212e-05 | 23368 | default   | True        | False      |                                |
| lexical_gap | 2026-07         | -0.01902   | -0.02733  | -0.0107    | 7.341e-06 | 27321 | default   | True        | False      |                                |
| cloning     | 2026-01         | -0.02653   | -0.2438   |  0.1908    | 0.8109    | 26719 | default   | True        | False      |                                |
| cloning     | 2026-02         | -0.08296   | -0.274    |  0.1081    | 0.3947    | 26210 | default   | True        | False      |                                |
| cloning     | 2026-03         |  0.002576  | -0.1985   |  0.2036    | 0.98      | 24378 | default   | True        | False      | sign flip                      |
| cloning     | 2026-04         | -0.1622    | -0.3604   |  0.03605   | 0.1088    | 24766 | default   | True        | False      |                                |
| cloning     | 2026-05         | -0.0245    | -0.227    |  0.178     | 0.8126    | 24832 | default   | True        | False      |                                |
| cloning     | 2026-06         | -0.001768  | -0.2333   |  0.2298    | 0.9881    | 23368 | default   | True        | False      |                                |
| cloning     | 2026-07         | -0.02913   | -0.2483   |  0.19      | 0.7945    | 27321 | default   | True        | False      |                                |
| semantic    | 2026-01         | -0.002027  | -0.002494 | -0.00156   | 1.839e-17 | 26719 | default   | True        | False      |                                |
| semantic    | 2026-02         | -0.003024  | -0.00347  | -0.002577  | 2.912e-40 | 26210 | default   | True        | False      |                                |
| semantic    | 2026-03         | -0.002877  | -0.00331  | -0.002444  | 9.567e-39 | 24378 | default   | True        | False      |                                |
| semantic    | 2026-04         | -0.002828  | -0.003246 | -0.00241   | 4.222e-40 | 24766 | default   | True        | False      |                                |
| semantic    | 2026-05         | -0.002773  | -0.003195 | -0.00235   | 6.629e-38 | 24832 | default   | True        | False      |                                |
| semantic    | 2026-06         | -0.002952  | -0.003418 | -0.002485  | 2.76e-35  | 23368 | default   | True        | False      |                                |
| semantic    | 2026-07         | -0.003371  | -0.00385  | -0.002893  | 2.114e-43 | 27321 | default   | True        | False      |                                |

Flagged refits: 4 of 21. lexical_gap without 2026-01: sign flip; significance change; lexical_gap without 2026-02: significance change; lexical_gap without 2026-03: significance change; cloning without 2026-03: sign flip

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

## Final summary table

Headline tests from the final runs (v3 sample: out/sample_canonical_v3.parquet; RQ1 = "RQ1 v3", all canonical; RQ2 = "RQ2 v3"). RQ1 estimates are odds ratios (Model A) or rate ratios (Model B, zero-truncated NB) per 1 SD of cross-entropy; RQ2 estimates are slopes per month. 95% Wald CIs; Holm p from the families defined in those sections. Robustness: "yes" = same direction and same significance at 0.05 as the main result (value and p in brackets). batch_lt10 = canonical batch_size < 10 (Holm p); population_average = glm.nb with repo-clustered SEs (unadjusted p, Model B rows only); without_july = refit without 2026-07 (Holm p over 3 slopes); leave_one_month_out = all 7 single-month-dropped refits keep the sign and the p < 0.05 status (unadjusted). n/a = check not applicable.

| RQ   | test                                                   |   estimate |    ci_low |   ci_high |    p_holm | batch_lt10                  | population_average     | without_july                   | leave_one_month_out                                     |
|:-----|:-------------------------------------------------------|-----------:|----------:|----------:|----------:|:----------------------------|:-----------------------|:-------------------------------|:--------------------------------------------------------|
| RQ1  | near_spread A (any spread, OR) body CE                 |   0.75     |  0.6965   |  0.8076   | 2.036e-13 | yes (0.603, p_holm 3.2e-20) | n/a                    | n/a                            | n/a                                                     |
| RQ1  | near_spread A (any spread, OR) description CE          |   1.003    |  0.9356   |  1.075    | 0.9348    | no (0.895, p_holm 0.064)    | n/a                    | n/a                            | n/a                                                     |
| RQ1  | near_spread B (count | spread > 0, RR) body CE         |   0.6826   |  0.6492   |  0.7178   | 4.049e-49 | yes (0.752, p_holm 4.6e-05) | yes (0.715, p 0.00087) | n/a                            | n/a                                                     |
| RQ1  | near_spread B (count | spread > 0, RR) description CE  |   0.7888   |  0.7521   |  0.8273   | 1.623e-21 | yes (0.486, p_holm 4.1e-40) | no (0.858, p 0.25)     | n/a                            | n/a                                                     |
| RQ1  | exact_spread A (any spread, OR) body CE                |   0.9651   |  0.89     |  1.046    | 0.8368    | no (0.83, p_holm 0.0053)    | n/a                    | n/a                            | n/a                                                     |
| RQ1  | exact_spread A (any spread, OR) description CE         |   1.097    |  1.015    |  1.185    | 0.1371    | yes (1.04, p_holm 0.82)     | n/a                    | n/a                            | n/a                                                     |
| RQ1  | exact_spread B (count | spread > 0, RR) body CE        |   0.9775   |  0.944    |  1.012    | 0.7984    | yes (0.97, p_holm 0.82)     | no (1.25, p 0.00017)   | n/a                            | n/a                                                     |
| RQ1  | exact_spread B (count | spread > 0, RR) description CE |   1.024    |  0.9917   |  1.057    | 0.7414    | no (0.902, p_holm 0.0086)   | no (0.859, p 0.12)     | n/a                            | n/a                                                     |
| RQ2  | lexical novelty gap (bits/token per month)             |  -0.01123  | -0.01821  | -0.004242 | 0.003265  | n/a                         | n/a                    | yes (-0.019, p_holm 1.5e-05)   | no (4/7 refits unflagged; slopes -0.019 to 0.000529)    |
| RQ2  | cloning (log-odds per month)                           |  -0.05118  | -0.2304   |  0.1281   | 0.5757    | n/a                         | n/a                    | yes (-0.0291, p_holm 0.79)     | no (6/7 refits unflagged; slopes -0.162 to 0.00258)     |
| RQ2  | semantic mean cosine (per month)                       |  -0.002842 | -0.003248 | -0.002436 | 2.566e-42 | n/a                         | n/a                    | yes (-0.00337, p_holm 6.3e-43) | yes (7/7 refits unflagged; slopes -0.00337 to -0.00203) |

## Final2 Part 1: first versions

Edited skills = v3 sample, age_days >= 60, commit_count > 1. First version = file content at the oldest commit the GitHub API lists for the skill's current path (mine_first_versions.py; responses cached in out/first_version_cache/). Cleaned, filtered (English via lingua as build_sample.py; non-Latin share < 0.05; >= 50 prose tokens) and tokenized as v3; description from the first version's front matter. Each first version is scored with the v3 fold model (order 3, modified KN) that held out its skill.

### Mining

Edited skills (v3 sample, age_days >= 60, commit_count > 1): 10,834. First version retrieved: **10,610**. Failures: 224 (out/first_versions_final2_failures.csv).

| reason                                                     |   skills |
|:-----------------------------------------------------------|---------:|
| commits 404: repo not found                                |      160 |
| no commits for this path (history rewritten or path moved) |       62 |
| content not inline (directory, symlink or too large)       |        2 |

rename_mismatch (oldest commit on the current path more than 1 day from first_commit_at): 8 of 10,610. Commits listed by the API for the path vs DB commit_count: equal for 6,394, fewer for 8, more for 4,208.

### Usable first versions

| first-version status                                                      |   skills |
|:--------------------------------------------------------------------------|---------:|
| ok                                                                        |    10038 |
| no front-matter description                                               |      386 |
| not retrieved: commits 404: repo not found                                |      160 |
| fails v3 filter: not English                                              |      114 |
| not retrieved: no commits for this path (history rewritten or path moved) |       62 |
| fails v3 filter: < 50 prose tokens                                        |       61 |
| fails v3 filter: non-Latin share >= 0.05                                  |       11 |
| not retrieved: content not inline (directory, symlink or too large)       |        2 |

Usable first versions with rename_mismatch: 8.

### First version vs current text (usable first versions)

| text          |     n |   median_body_ce |   median_desc_ce |   median_prose_tokens |
|:--------------|------:|-----------------:|-----------------:|----------------------:|
| first version | 10038 |            6.771 |            7.636 |               852.500 |
| current (v3)  | 10038 |            6.889 |            7.671 |              1099.000 |

Spearman, first-version vs current CE: body prose 0.909, description 0.926.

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

## Final2 Part 5: robustness

Refits of the final2 main models (repo controls included) for the headline CE terms; no Holm correction. main = Part 4 (RQ1 near_spread, all canonical) or Part 3 (RQ2 edits, first-version CE), Holm p. Refit p is unadjusted. holds = same sign and same p < 0.05 status. Ratios are OR (A) or RR (B) per 1 SD of CE.

| rq              | check                         | model   | term      |   ratio |   ci_low |   ci_high |         p |     n | converged   |   main_ratio |   main_p_holm | holds   |
|:----------------|:------------------------------|:--------|:----------|--------:|---------:|----------:|----------:|------:|:------------|-------------:|--------------:|:--------|
| RQ1 near_spread | a. template exclusion         | A       | z_body_ce |  0.72   |   0.6556 |    0.7906 | 5.991e-12 | 25932 | True        |       0.7485 |     1.339e-13 | yes     |
| RQ1 near_spread | a. template exclusion         | A       | z_desc_ce |  0.901  |   0.825  |    0.984  | 0.02041   | 25932 | True        |       1.002  |     0.9544    | no      |
| RQ1 near_spread | a. template exclusion         | B       | z_body_ce |  0.6563 |   0.5945 |    0.7246 | 7.32e-17  |  3495 | True        |       0.6822 |     2.611e-49 | yes     |
| RQ1 near_spread | a. template exclusion         | B       | z_desc_ce |  0.8655 |   0.7899 |    0.9483 | 0.001942  |  3495 | True        |       0.7895 |     2.287e-21 | yes     |
| RQ2 edits       | a. template exclusion         | A       | z_body_ce |  0.9864 |   0.9238 |    1.053  | 0.683     | 17535 | True        |       0.9688 |     0.6564    | yes     |
| RQ2 edits       | a. template exclusion         | A       | z_desc_ce |  0.9558 |   0.896  |    1.02   | 0.1705    | 17535 | True        |       0.9731 |     0.6564    | yes     |
| RQ2 edits       | a. template exclusion         | B       | z_body_ce |  1.058  |   1.019  |    1.099  | 0.003289  |  9005 | True        |       1.07   |     0.0007644 | yes     |
| RQ2 edits       | a. template exclusion         | B       | z_desc_ce |  0.904  |   0.8716 |    0.9376 | 5.773e-08 |  9005 | True        |       0.906  |     5.796e-08 | yes     |
| RQ1 near_spread | b. trim bottom 5% body CE     | A       | z_body_ce |  0.8685 |   0.8067 |    0.9349 | 0.0001771 | 29355 | True        |       0.7485 |     1.339e-13 | yes     |
| RQ1 near_spread | b. trim bottom 5% body CE     | A       | z_desc_ce |  1.052  |   0.981  |    1.128  | 0.1553    | 29355 | True        |       1.002  |     0.9544    | yes     |
| RQ1 near_spread | b. trim bottom 5% body CE     | B       | z_body_ce |  0.7538 |   0.7179 |    0.7914 | 5.882e-30 |  6942 | True        |       0.6822 |     2.611e-49 | yes     |
| RQ1 near_spread | b. trim bottom 5% body CE     | B       | z_desc_ce |  0.8378 |   0.7997 |    0.8779 | 1.063e-13 |  6942 | True        |       0.7895 |     2.287e-21 | yes     |
| RQ2 edits       | b. trim bottom 5% body CE     | A       | z_body_ce |  0.9262 |   0.8699 |    0.986  | 0.01642   | 19273 | True        |       0.9688 |     0.6564    | no      |
| RQ2 edits       | b. trim bottom 5% body CE     | A       | z_desc_ce |  0.9774 |   0.9191 |    1.039  | 0.4654    | 19273 | True        |       0.9731 |     0.6564    | yes     |
| RQ2 edits       | b. trim bottom 5% body CE     | B       | z_body_ce |  1.039  |   1.004  |    1.075  | 0.02934   |  9572 | True        |       1.07   |     0.0007644 | yes     |
| RQ2 edits       | b. trim bottom 5% body CE     | B       | z_desc_ce |  0.9038 |   0.8747 |    0.9339 | 1.428e-09 |  9572 | True        |       0.906  |     5.796e-08 | yes     |
| RQ1 near_spread | c. family folds (Jaccard 0.5) | A       | z_body_ce |  0.8557 |   0.7939 |    0.9222 | 4.536e-05 | 30901 | True        |       0.7485 |     1.339e-13 | yes     |
| RQ1 near_spread | c. family folds (Jaccard 0.5) | A       | z_desc_ce |  1.019  |   0.9517 |    1.091  | 0.5884    | 30901 | True        |       1.002  |     0.9544    | yes     |
| RQ1 near_spread | c. family folds (Jaccard 0.5) | B       | z_body_ce |  0.7323 |   0.6959 |    0.7706 | 4.312e-33 |  7500 | True        |       0.6822 |     2.611e-49 | yes     |
| RQ1 near_spread | c. family folds (Jaccard 0.5) | B       | z_desc_ce |  0.7656 |   0.7307 |    0.8023 | 3.887e-29 |  7500 | True        |       0.7895 |     2.287e-21 | yes     |
| RQ2 edits       | c. family folds (Jaccard 0.5) | A       | z_body_ce |  0.9354 |   0.8786 |    0.996  | 0.03708   | 20288 | True        |       0.9688 |     0.6564    | no      |
| RQ2 edits       | c. family folds (Jaccard 0.5) | A       | z_desc_ce |  0.9773 |   0.919  |    1.039  | 0.4645    | 20288 | True        |       0.9731 |     0.6564    | yes     |
| RQ2 edits       | c. family folds (Jaccard 0.5) | B       | z_body_ce |  1.056  |   1.02   |    1.093  | 0.002102  | 10037 | True        |       1.07   |     0.0007644 | yes     |
| RQ2 edits       | c. family folds (Jaccard 0.5) | B       | z_desc_ce |  0.9088 |   0.8791 |    0.9395 | 1.692e-08 | 10037 | True        |       0.906  |     5.796e-08 | yes     |
| RQ1 near_spread | d. threshold 0.6              | A       | z_body_ce |  0.8198 |   0.7621 |    0.8819 | 9.622e-08 | 30901 | True        |       0.7485 |     1.339e-13 | yes     |
| RQ1 near_spread | d. threshold 0.6              | A       | z_desc_ce |  0.9486 |   0.8874 |    1.014  | 0.1216    | 30901 | True        |       1.002  |     0.9544    | no      |
| RQ1 near_spread | d. threshold 0.6              | B       | z_body_ce |  0.6845 |   0.651  |    0.7199 | 2.22e-49  |  8562 | True        |       0.6822 |     2.611e-49 | yes     |
| RQ1 near_spread | d. threshold 0.6              | B       | z_desc_ce |  0.7442 |   0.7102 |    0.7798 | 3.064e-35 |  8562 | True        |       0.7895 |     2.287e-21 | yes     |
| RQ1 near_spread | d. threshold 0.7              | A       | z_body_ce |  0.7603 |   0.7065 |    0.8182 | 2.594e-13 | 30901 | True        |       0.7485 |     1.339e-13 | yes     |
| RQ1 near_spread | d. threshold 0.7              | A       | z_desc_ce |  0.9943 |   0.9292 |    1.064  | 0.8677    | 30901 | True        |       1.002  |     0.9544    | no      |
| RQ1 near_spread | d. threshold 0.7              | B       | z_body_ce |  0.6689 |   0.6357 |    0.7039 | 5.393e-54 |  8142 | True        |       0.6822 |     2.611e-49 | yes     |
| RQ1 near_spread | d. threshold 0.7              | B       | z_desc_ce |  0.7817 |   0.7453 |    0.8199 | 4.585e-24 |  8142 | True        |       0.7895 |     2.287e-21 | yes     |
| RQ1 near_spread | d. threshold 0.9              | A       | z_body_ce |  0.7345 |   0.68   |    0.7933 | 4.096e-15 | 30901 | True        |       0.7485 |     1.339e-13 | yes     |
| RQ1 near_spread | d. threshold 0.9              | A       | z_desc_ce |  1.05   |   0.9769 |    1.128  | 0.1851    | 30901 | True        |       1.002  |     0.9544    | yes     |
| RQ1 near_spread | d. threshold 0.9              | B       | z_body_ce |  0.6942 |   0.6589 |    0.7314 | 1.036e-42 |  6406 | True        |       0.6822 |     2.611e-49 | yes     |
| RQ1 near_spread | d. threshold 0.9              | B       | z_desc_ce |  0.7793 |   0.7411 |    0.8194 | 2.083e-22 |  6406 | True        |       0.7895 |     2.287e-21 | yes     |
| RQ1 near_spread | e. order 4                    | A       | z_body_ce |  0.6708 |   0.6228 |    0.7226 | 6.5e-26   | 30901 | True        |       0.7485 |     1.339e-13 | yes     |
| RQ1 near_spread | e. order 4                    | A       | z_desc_ce |  1.032  |   0.9619 |    1.108  | 0.3766    | 30901 | True        |       1.002  |     0.9544    | yes     |
| RQ1 near_spread | e. order 4                    | B       | z_body_ce |  0.6641 |   0.6317 |    0.6982 | 8.997e-58 |  7500 | True        |       0.6822 |     2.611e-49 | yes     |
| RQ1 near_spread | e. order 4                    | B       | z_desc_ce |  0.8109 |   0.7731 |    0.8506 | 8.664e-18 |  7500 | True        |       0.7895 |     2.287e-21 | yes     |
| RQ2 edits       | e. order 4                    | A       | z_body_ce |  0.9883 |   0.926  |    1.055  | 0.7235    | 20288 | True        |       0.9688 |     0.6564    | yes     |
| RQ2 edits       | e. order 4                    | A       | z_desc_ce |  0.9719 |   0.9119 |    1.036  | 0.3818    | 20288 | True        |       0.9731 |     0.6564    | yes     |
| RQ2 edits       | e. order 4                    | B       | z_body_ce |  1.09   |   1.052  |    1.131  | 3.028e-06 | 10037 | True        |       1.07   |     0.0007644 | yes     |
| RQ2 edits       | e. order 4                    | B       | z_desc_ce |  0.899  |   0.8682 |    0.9309 | 2.189e-09 | 10037 | True        |       0.906  |     5.796e-08 | yes     |
| RQ1 near_spread | e. order 5                    | A       | z_body_ce |  0.6463 |   0.6    |    0.6962 | 1.269e-30 | 30901 | True        |       0.7485 |     1.339e-13 | yes     |
| RQ1 near_spread | e. order 5                    | A       | z_desc_ce |  1.048  |   0.9762 |    1.126  | 0.1946    | 30901 | True        |       1.002  |     0.9544    | yes     |
| RQ1 near_spread | e. order 5                    | B       | z_body_ce |  0.6607 |   0.6287 |    0.6944 | 6.908e-60 |  7500 | True        |       0.6822 |     2.611e-49 | yes     |
| RQ1 near_spread | e. order 5                    | B       | z_desc_ce |  0.8186 |   0.7803 |    0.8587 | 2.568e-16 |  7500 | True        |       0.7895 |     2.287e-21 | yes     |
| RQ2 edits       | e. order 5                    | A       | z_body_ce |  0.9927 |   0.9296 |    1.06   | 0.8265    | 20288 | True        |       0.9688 |     0.6564    | yes     |
| RQ2 edits       | e. order 5                    | A       | z_desc_ce |  0.9699 |   0.9095 |    1.034  | 0.3517    | 20288 | True        |       0.9731 |     0.6564    | yes     |
| RQ2 edits       | e. order 5                    | B       | z_body_ce |  1.098  |   1.058  |    1.139  | 5.931e-07 | 10037 | True        |       1.07   |     0.0007644 | yes     |
| RQ2 edits       | e. order 5                    | B       | z_desc_ce |  0.8953 |   0.8643 |    0.9273 | 7.181e-10 | 10037 | True        |       0.906  |     5.796e-08 | yes     |
| RQ2 edits       | f. + c_log1p_near_spread      | A       | z_body_ce |  0.9575 |   0.8983 |    1.021  | 0.182     | 20288 | True        |       0.9688 |     0.6564    | yes     |
| RQ2 edits       | f. + c_log1p_near_spread      | A       | z_desc_ce |  0.9599 |   0.9019 |    1.022  | 0.198     | 20288 | True        |       0.9731 |     0.6564    | yes     |
| RQ2 edits       | f. + c_log1p_near_spread      | B       | z_body_ce |  1.061  |   1.025  |    1.099  | 0.0008573 | 10037 | True        |       1.07   |     0.0007644 | yes     |
| RQ2 edits       | f. + c_log1p_near_spread      | B       | z_desc_ce |  0.9006 |   0.871  |    0.9312 | 8.598e-10 | 10037 | True        |       0.906  |     5.796e-08 | yes     |
| RQ1 near_spread | f. + edited                   | A       | z_body_ce |  0.746  |   0.6928 |    0.8034 | 8.951e-15 | 30901 | True        |       0.7485 |     1.339e-13 | yes     |
| RQ1 near_spread | f. + edited                   | A       | z_desc_ce |  1.002  |   0.9351 |    1.074  | 0.9463    | 30901 | True        |       1.002  |     0.9544    | yes     |
| RQ1 near_spread | f. + edited                   | B       | z_body_ce |  0.6714 |   0.6394 |    0.705  | 1.189e-57 |  7500 | True        |       0.6822 |     2.611e-49 | yes     |
| RQ1 near_spread | f. + edited                   | B       | z_desc_ce |  0.7921 |   0.7561 |    0.8298 | 9.418e-23 |  7500 | True        |       0.7895 |     2.287e-21 | yes     |

a. Template rules (v3 sample, 30,902 skills): (i) near-duplicate (Jaccard >= 0.8) of a SKILL.md in an anthropics/* repo or one of the 10 repos with the most SKILL.md rows in the DB (out/final2_template_ref_repos.csv): 2,158; (ii) first commit adds >= 50 skills (batch_size >= 50): 3,698; (iii) skill-creator scaffold placeholder "[TODO" in the body: 23; any rule: 4,969.

c. Fold groups at Jaccard 0.5: largest group 18.5% of skills (cap 25%). Spearman with the 0.8-fold CE: current body 0.9684, description 0.9821; first versions body 0.9833, description 0.9821.

d. near_spread % zero by threshold: 0.6: 72.3%, 0.7: 73.7%, 0.8: 75.7%, 0.9: 79.3%; t0.8 equals the stored near_spread for 30,902 of 30,902 skills.

f. Spearman(near_spread, commit_count), age_days >= 60: 0.015 (n = 21,085).

g. Edit type (descriptive). Edited skills (age_days >= 60) with a usable first version; fix = last commit message matches fix|bug|typo|correct|patch (case-insensitive). Quartiles of first-version body prose CE.

| quartile        |    n |   fix_share |   ce_min |   ce_max |
|:----------------|-----:|------------:|---------:|---------:|
| Q1 (lowest CE)  | 2510 |       0.421 |    2.695 |    6.210 |
| Q2              | 2509 |       0.442 |    6.211 |    6.771 |
| Q3              | 2509 |       0.460 |    6.771 |    7.342 |
| Q4 (highest CE) | 2510 |       0.488 |    7.342 |   11.221 |

Overall fix share: 0.453 (n = 10,038).

## Final2 Part 6: summary table

Main estimates: RQ1 = Part 4 (v3 sample, all canonical, repo controls; OR for A, RR for zero-truncated NB B, per 1 SD of CE); RQ2 = Part 3 main (first-version CE, repo controls). Holm p from those families. Robustness columns from Part 5 (no Holm): yes/no = same sign and same p < 0.05 status (refit ratio and unadjusted p in brackets); n/a = check not run for that row (exact_spread rows; threshold check is RQ1 only).

| test                       |   estimate |   ci_low |   ci_high |    p_holm | a. template exclusion   | b. trim bottom 5% body CE   | c. family folds (Jaccard 0.5)   | d. threshold 0.6       | d. threshold 0.7       | d. threshold 0.9       | e. order 4             | e. order 5             | f. + c_log1p_near_spread   | f. + edited            |
|:---------------------------|-----------:|---------:|----------:|----------:|:------------------------|:----------------------------|:--------------------------------|:-----------------------|:-----------------------|:-----------------------|:-----------------------|:-----------------------|:---------------------------|:-----------------------|
| RQ1 near_spread A body CE  |     0.7485 |   0.6951 |    0.806  | 1.339e-13 | yes (0.72, p 6e-12)     | yes (0.868, p 0.00018)      | yes (0.856, p 4.5e-05)          | yes (0.82, p 9.6e-08)  | yes (0.76, p 2.6e-13)  | yes (0.734, p 4.1e-15) | yes (0.671, p 6.5e-26) | yes (0.646, p 1.3e-30) | n/a                        | yes (0.746, p 9e-15)   |
| RQ1 near_spread A desc CE  |     1.002  |   0.9348 |    1.074  | 0.9544    | no (0.901, p 0.02)      | yes (1.05, p 0.16)          | yes (1.02, p 0.59)              | no (0.949, p 0.12)     | no (0.994, p 0.87)     | yes (1.05, p 0.19)     | yes (1.03, p 0.38)     | yes (1.05, p 0.19)     | n/a                        | yes (1, p 0.95)        |
| RQ1 near_spread B body CE  |     0.6822 |   0.6487 |    0.7173 | 2.611e-49 | yes (0.656, p 7.3e-17)  | yes (0.754, p 5.9e-30)      | yes (0.732, p 4.3e-33)          | yes (0.685, p 2.2e-49) | yes (0.669, p 5.4e-54) | yes (0.694, p 1e-42)   | yes (0.664, p 9e-58)   | yes (0.661, p 6.9e-60) | n/a                        | yes (0.671, p 1.2e-57) |
| RQ1 near_spread B desc CE  |     0.7895 |   0.7528 |    0.828  | 2.287e-21 | yes (0.865, p 0.0019)   | yes (0.838, p 1.1e-13)      | yes (0.766, p 3.9e-29)          | yes (0.744, p 3.1e-35) | yes (0.782, p 4.6e-24) | yes (0.779, p 2.1e-22) | yes (0.811, p 8.7e-18) | yes (0.819, p 2.6e-16) | n/a                        | yes (0.792, p 9.4e-23) |
| RQ1 exact_spread A body CE |     0.9643 |   0.8894 |    1.046  | 0.8008    | n/a                     | n/a                         | n/a                             | n/a                    | n/a                    | n/a                    | n/a                    | n/a                    | n/a                        | n/a                    |
| RQ1 exact_spread A desc CE |     1.095  |   1.013  |    1.183  | 0.1531    | n/a                     | n/a                         | n/a                             | n/a                    | n/a                    | n/a                    | n/a                    | n/a                    | n/a                        | n/a                    |
| RQ1 exact_spread B body CE |     0.9763 |   0.943  |    1.011  | 0.7571    | n/a                     | n/a                         | n/a                             | n/a                    | n/a                    | n/a                    | n/a                    | n/a                    | n/a                        | n/a                    |
| RQ1 exact_spread B desc CE |     1.023  |   0.9916 |    1.056  | 0.7571    | n/a                     | n/a                         | n/a                             | n/a                    | n/a                    | n/a                    | n/a                    | n/a                    | n/a                        | n/a                    |
| RQ2 edits A body CE        |     0.9688 |   0.9092 |    1.032  | 0.6564    | yes (0.986, p 0.68)     | no (0.926, p 0.016)         | no (0.935, p 0.037)             | n/a                    | n/a                    | n/a                    | yes (0.988, p 0.72)    | yes (0.993, p 0.83)    | yes (0.957, p 0.18)        | n/a                    |
| RQ2 edits A desc CE        |     0.9731 |   0.9145 |    1.036  | 0.6564    | yes (0.956, p 0.17)     | yes (0.977, p 0.47)         | yes (0.977, p 0.46)             | n/a                    | n/a                    | n/a                    | yes (0.972, p 0.38)    | yes (0.97, p 0.35)     | yes (0.96, p 0.2)          | n/a                    |
| RQ2 edits B body CE        |     1.07   |   1.033  |    1.108  | 0.0007644 | yes (1.06, p 0.0033)    | yes (1.04, p 0.029)         | yes (1.06, p 0.0021)            | n/a                    | n/a                    | n/a                    | yes (1.09, p 3e-06)    | yes (1.1, p 5.9e-07)   | yes (1.06, p 0.00086)      | n/a                    |
| RQ2 edits B desc CE        |     0.906  |   0.8759 |    0.9371 | 5.796e-08 | yes (0.904, p 5.8e-08)  | yes (0.904, p 1.4e-09)      | yes (0.909, p 1.7e-08)          | n/a                    | n/a                    | n/a                    | yes (0.899, p 2.2e-09) | yes (0.895, p 7.2e-10) | yes (0.901, p 8.6e-10)     | n/a                    |
