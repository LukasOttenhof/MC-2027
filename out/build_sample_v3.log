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

