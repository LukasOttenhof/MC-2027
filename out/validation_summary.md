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

