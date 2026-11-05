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

