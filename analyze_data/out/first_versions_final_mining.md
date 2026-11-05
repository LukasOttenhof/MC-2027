### First-version mining

Edited skills (v3 sample, age_days >= 60, commit_count > 1): 35,266. First version retrieved: **34,490**. Failures: 776 (out/first_versions_final_failures.csv).

| reason                                                     |   skills |
|:-----------------------------------------------------------|---------:|
| commits 404: repo not found                                |      549 |
| no commits for this path (history rewritten or path moved) |      222 |
| content not inline (directory, symlink or too large)       |        5 |

rename_mismatch (oldest commit on the current path more than 1 day from first_commit_at): 114 of 34,490. Commits listed by the API for the path vs DB commit_count: equal for 22,978, fewer for 8, more for 11,504.

