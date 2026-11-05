# QE-Skills

A collection of quality-engineering [Claude Code](https://claude.com/claude-code) skills for AI-assisted software teams. Each skill encodes how a senior quality engineer approaches a recurring task — reviewing a story, finding the risks worth testing, standing up and growing an e2e suite, and reporting on quality over time — so the work is repeatable across people, repos, and context resets.

## What's in here

Six skills, spanning the quality lifecycle from refinement through automated coverage to weekly reporting. Two areas follow a **bootstrap-once → run-repeatedly** split (the same shape in both): a setup skill stands the machinery up, and a companion skill drives it day to day.

| Skill | Stage | One-time or repeatable | What it gives you |
|-------|-------|------------------------|-------------------|
| [`three-amigos`](.claude/skills/three-amigos) | Refinement | Repeatable | A story scored for testability + a Gold-standard rewrite |
| [`exploratory-testing`](.claude/skills/exploratory-testing) | Test design | Repeatable | A scored risk analysis + exploratory test charters |
| [`e2e-setup`](.claude/skills/e2e-setup) | Automation (bootstrap) | **Once per repo** | A wired Playwright suite + smoke test + coverage matrix |
| [`e2e-retrofit`](.claude/skills/e2e-retrofit) | Automation (growth) | Repeatable | Playwright specs for one coverage section + PR |
| [`quality-report-setup`](.claude/skills/quality-report-setup) | Reporting (bootstrap) | **Once per repo** | A weekly quality dashboard + its analyzers + regenerate command |
| [`quality-report-update`](.claude/skills/quality-report-update) | Reporting (weekly run) | Repeatable | A refreshed dashboard + a regressions-first read of the week |

## Installing

These are [Claude Code skills](https://docs.claude.com/en/docs/claude-code/skills). The quickest way to install all six into your project is the [`skills`](https://www.skills.sh) CLI — run this from your project root:

```bash
npx skills add cakehurstryan/QE-Skills
```

This clones the repo, discovers every skill, and installs them for Claude Code (and other supported agents) in one step. To install only specific skills, run the command without arguments for an interactive picker.

Alternatively, install manually by making the `.claude/skills/` directory available to Claude Code — either by working inside a clone of this repo, or by copying the skill folders you want into your own project's `.claude/skills/`:

```bash
git clone https://github.com/cakehurstryan/QE-Skills.git
# then copy whichever skills you want into your project
cp -R QE-Skills/.claude/skills/exploratory-testing  your-project/.claude/skills/
```

Claude Code discovers each skill from its `SKILL.md` frontmatter and invokes it when your request matches — you don't have to name the skill explicitly (though you can: "use the exploratory-testing skill against …"). The `e2e-setup` and `e2e-retrofit` skills additionally use the [Playwright MCP](https://github.com/microsoft/playwright-mcp); `e2e-setup` registers it for you.

---

## The skills

### three-amigos — story testability review

Reviews a user story as a senior quality engineer, **scores it Fail / Bronze / Silver / Gold**, runs an acceptance-criteria-level gap analysis, and — for anything below Gold — refines it to a Gold-standard rewrite (splitting joined ACs, adding negative/edge/NFR cases, flagging assumptions, pausing to ask about missing thresholds).

- **Output:** a plain-text testability report (Score · ACs that don't meet standards · Clarifying Questions), formatted to paste straight into a tracker comment, followed by the refined story when applicable.
- **Triggers:** "review this ticket", "is this story ready?", "three amigos on this story", "score this for testability", "does this meet our definition of ready?", or pasting/pointing at a story.
- **Scoring ladder:** Fail (no ACs) → Bronze (ACs present) → Silver (negative + edge cases) → Gold (all 7 testability criteria, incl. NFR coverage). Gold stops; anything lower triggers refinement.

### exploratory-testing — risk analysis & test charters

Takes the acceptance criteria from a spec, story, or ticket and surfaces **the risks worth testing** — scoring each by likelihood × impact, filtering by the team's chosen risk appetite, and turning the survivors into exploratory test charters. Each heavy step runs in a fresh sub-agent to keep the analysis sharp.

- **Output:** a markdown risk-and-charters report — feature context, a scored risks table (ID · risk · ACs · category · lens · L · I · score), [Hendrickson-format](https://pragprog.com/titles/ehxta/explore-it/) charters mapped to risk IDs, and a notes/unknowns section. Written to a `.md` file *and* shown in chat.
- **Triggers:** "what should I test here?", "what are the risks in this AC?", "risk-based testing", "what could go wrong with this feature?", "generate test charters for …".
- **How it works:** locate ACs → set appetite (Low/Medium/High) → build context → fan-out one risk-finder per AC → consolidate & de-dup → score independently via a fixed matrix → filter by appetite (impact-5 risks always surface) → write charters → assemble report. Read-and-report only; never writes to a tracker without confirmation.

### e2e-setup — Playwright bootstrap (run once)

A **one-time bootstrap** that stands up a Playwright e2e suite in a repo that has none. It copies in a reference harness, installs Playwright + browsers, registers the Playwright MCP, and — the actual work — wires the harness helpers (auth, API base, login selectors) to your *real running app* via live MCP recon. It writes exactly **one smoke test** to prove the wiring and scaffolds a coverage matrix; it deliberately does **not** write feature tests (that's `e2e-retrofit`'s job).

- **Produces:** an `e2e/` directory (`playwright.config.ts`, wired `helpers/`, `tests/smoke.spec.ts`), a `COVERAGE.md` work-list with no rows yet covered, a registered MCP, and a scoped commit.
- **Triggers:** "set up e2e", "set up playwright", "bootstrap e2e tests", "add playwright to this repo", "there's no e2e here yet".
- **Hard gate:** you must name a concrete, reachable target environment (local URLs or a running staging URL) — it won't guess. Green smoke against a live env is the success gate. Run once per repo, then use `e2e-retrofit`.

### e2e-retrofit — grow e2e coverage (run many times)

A multi-agent workflow that retrofits Playwright coverage onto **one section of the app at a time**, driving the full lifecycle: readiness gate → scope confirm → live-UI recon → implementation (sub-agent) → fresh-context review with a tri-source audit → fix application → a single confirmation run per environment → wrap-up.

- **Produces:** new specs under `tests/{slug}/` following the project's canonical conventions, updated coverage-matrix rows + recomputed summary, a pushed branch and opened PR (tracker commented if configured), and a per-test final summary with an assertion-source split.
- **Triggers:** "retrofit e2e tests for {ticket}", "add e2e coverage for {section}", "cover {section} with Playwright tests".
- **Relationship to setup:** runs *after* `e2e-setup`; its preflight detects an unset-up repo and redirects you to setup first. Companion files `patterns.md` (normative rules + anti-drift checklist) and `examples-from-the-field.md` (illustrative real-world hazards) keep specs consistent across runs and context resets.

### quality-report-setup — weekly quality dashboard (run once)

A **one-time bootstrap** that inspects a repo's real stack (languages, test/coverage tooling, security scanner, e2e matrix, a11y lint, default branch), decides which of **seven metrics** it can actually support, then *builds* the per-repo analyzers and installs a shipped, stack-invariant report generator.

- **Seven metrics:** unit coverage (blended line+branch) and maintainability (cognitive complexity), each reported **per tier** — a tier is any meaningful group (an app, a package, or the whole repo), not a fixed frontend/backend split — plus e2e coverage (from the coverage matrix), accessibility (lint violations per kLOC), and security (open vulnerabilities by severity). Coverage is read in whatever format the runner already emits (Istanbul/Cobertura/lcov/…); the security scanner is whatever the repo has (e.g. semgrep, trivy).
- **Produces:** a rotating markdown dashboard (`QUALITY_REPORT.md`) with whole-repo and new-code ("Clean-as-You-Code") lenses, A–E grades, RAG status, and week-over-week trends; the per-repo analyzers; a `collect` step normalizing everything into `metrics.json`; and a single documented regenerate command.
- **Triggers:** "set up the quality report", "add a quality dashboard", "bootstrap quality metrics".
- **Run once per repo**, then use `quality-report-update` for the weekly refresh.

### quality-report-update — weekly dashboard run (run many times)

The repeatable companion to `quality-report-setup` (same bootstrap-once → run-repeatedly split as the e2e skills). It drives the pipeline setup wired — **analyzers → collect → generator** — through the recorded execution wrapper, rotates *This week → Last week* and appends History, recomputes grades/RAG/trends, validates the dashboard is internally consistent, then **narrates what changed**.

- **Produces:** a refreshed `QUALITY_REPORT.md` (rotation + History + week-over-week trends) and a tight, **regressions-first** read of the week — what newly went red, what moved, where the new-code lens diverges from whole-repo — plus a commit if the dashboard is tracked.
- **Triggers:** "update the quality report", "regenerate the quality dashboard", "run the weekly quality report", "how does this week's quality compare to last?".
- **Honest by construction:** a tool that fails this run becomes a labelled `n/a` limitation — never a fabricated zero or last week's number carried forward. Its preflight detects an un-bootstrapped repo and redirects you to `quality-report-setup`.

---

## How they fit together

```
  refinement            test design            automation                 reporting
 ────────────         ──────────────      ─────────────────────        ──────────────────────
  three-amigos   →   exploratory-testing   →   e2e-setup (once)    →   quality-report-setup (once)
  (story → Gold)     (risks → charters)        e2e-retrofit (each       quality-report-update (weekly)
                                               section → specs/PR)       (dashboard, incl. e2e coverage)
```

A story can flow from `three-amigos` (is it testable?) to `exploratory-testing` (what are the risks?) to `e2e-retrofit` (automate the coverage), with `quality-report-update` reporting on the resulting coverage and quality trend each week. The two reporting/automation areas each **bootstrap once then run repeatedly** — `e2e-setup` → `e2e-retrofit`, and `quality-report-setup` → `quality-report-update`. Each skill also stands alone — pick the one that matches the task in front of you.

## Repository layout

```
.claude/skills/
├── three-amigos/          SKILL.md + examples/ (graded sample stories)
├── exploratory-testing/   SKILL.md + heuristics.md (risk-heuristics spine)
├── e2e-setup/             SKILL.md + harness/ (reference Playwright harness)
├── e2e-retrofit/          SKILL.md + patterns.md + examples-from-the-field.md
├── quality-report-setup/  SKILL.md + reference/ + template/ (generate.py)
└── quality-report-update/ SKILL.md (drives the pipeline setup wired)
```

## Conventions & safety

- **Read-and-report by default.** The analysis skills (`three-amigos`, `exploratory-testing`) don't write to your tracker or modify specs without explicit, per-write confirmation.
- **Bootstraps run once.** `e2e-setup` and `quality-report-setup` detect prior installs and stop rather than clobber.
- **Skill outputs are disposable.** The generated artifacts — exploratory-testing risk reports, the quality dashboard and its intermediates — are products, not source; gitignore them in whatever repo you run the skills against. The skills themselves are the thing worth tracking.

## License

See [LICENSE](LICENSE).
