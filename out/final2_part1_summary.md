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

