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

