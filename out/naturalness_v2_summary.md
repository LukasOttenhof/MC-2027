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

