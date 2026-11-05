## Notes on surprises

Hand-written after reviewing the run. Numbers refer to the filtered set (n = 61,083) unless noted.

1. **Commit history is not uniform across location classes.** History was fetched for ~100% of
   representative `canonical` skills but for only ~11% of `skills-dir` and `other` ones. Within repos,
   the pattern looks like independent random sampling of artifacts: repos with 1 skill are fully
   covered ~11% of the time, and repos with 2 skills ~1.1% (≈ 0.11²). As a result the step-7 drop
   (262,767 → 61,083) is mostly a sampling artefact, and the filtered set is about 58% canonical by
   construction. Any comparison across location classes, or any population estimate, needs weights
   or has to be restricted to canonical skills (35,266).
2. **Authors are pseudonymized, bots are not.** Human logins are 16-hex hashes, and trailer emails and
   human co-author names are `<redacted>`. Bot logins (`Copilot`, `devin-ai-integration[bot]`, …) and
   agent names in trailers (`Claude Opus 4.6`, `Cursor`, …) are kept. This is enough for the agent
   label, but per-person analyses can only use the hashes.
3. **Agent authorship is dominated by Claude.** About 94% of agent-labelled first commits match
   `Claude`. Cursor, Copilot and Codex follow far behind, and Anthropic, Windsurf, Cline and Amp
   never match. Any agent-vs-human result is in practice a Claude-vs-human result.
4. **The label misses some agent commits.** Some messages carry agent markers but no
   Co-authored-by trailer: `Made-with: Cursor`, `claude.ai/code/session` links, and
   `Generated with [Claude Code]`. Together these add 702 skills (+1.1 pp; see the "Agent markers the
   rule misses" table), so the go/no-go result does not depend on them, but they are worth folding into
   the rule. Also outside the label: `ecc-tools[bot]` and `clawdhub[bot]` (skill-generator and registry bots
   in the full DB), and `cubic-dev-ai[bot]` / `github-actions[bot]` co-authors, which are not
   assistants.
5. **Heavy clustering by repo and by bulk commit.** The top 10 repos hold ~18% of skills.
   `Klotzkette/claude-fuer-deutsches-recht` alone has 2,953 (~4.8%), and it explains most of the
   German share in Step 6. ~36% of skills were added by a commit that added ≥10 skills at once
   (e.g. "Generate marketplace plugins"). The effective sample size is closer to the number of
   distinct first commits than to n. Modelling should cluster or cap by repo.
6. **Agents are not one-shot writers.** Agent-first skills have *fewer* single-commit cases than
   human-first ones (47% vs 54%), with median 2 vs 1 commits. Humans have the longer >10 tail.
7. **Very young corpus.** 99.98% of first commits date from Oct 2025 or later, with a peak in
   Mar–Jun 2026. A few skills date to 2024 or earlier, before the SKILL.md format existed (e.g.
   `besoeasy/open-skills`, `dtyq/magic`). These are probably renamed files or rewritten history. Only
   2/3 of skills are older than 60 days at the end of the window, so a 60-day follow-up drops a third
   of the set.
8. **Forks are already excluded.** `repos.is_fork = 1` for only 3 repos in the whole DB, so step 6
   removes nothing in practice.
