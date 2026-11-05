# Naturalness (naturalness.py)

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

