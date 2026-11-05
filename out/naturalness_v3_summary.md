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

