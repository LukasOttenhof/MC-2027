### First-version mining

Edited skills (v3 sample, age_days >= 60, commit_count > 1): 10,834. First version retrieved: **10,610**. Failures: 224 (out/first_versions_final2_failures.csv).

| reason                                                     |   skills |
|:-----------------------------------------------------------|---------:|
| commits 404: repo not found                                |      160 |
| no commits for this path (history rewritten or path moved) |       62 |
| content not inline (directory, symlink or too large)       |        2 |

rename_mismatch (oldest commit on the current path more than 1 day from first_commit_at): 8 of 10,610. Commits listed by the API for the path vs DB commit_count: equal for 6,394, fewer for 8, more for 4,208.

