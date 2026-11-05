# EDHEC Master Class — Using AI for Research

Materials for a 6-hour master class given at EDHEC (Department of Finance, Economics, and Data Science), May 2026: **"Using AI for Research: From Chatbots to Autonomous Pipelines."**

Author: [Mihail Velikov](https://github.com/velikov-mihail), Smeal College of Business, Penn State University.

## What's here

- **`morning.pdf`** / **`morning.tex`** — concept session: AI evolution, agent loop, choosing tools, working with Claude Code, prompting & pitfalls, skills, subagents, hooks.
- **`afternoon.pdf`** / **`afternoon.tex`** — demo-led session walking through six self-contained demos.
- **`demoN-*/`** — six self-contained Claude Code workspaces. Each is meant to be opened in its own Claude Code session.

## The six demos

| Folder | What it builds | Inputs you supply |
| --- | --- | --- |
| `demo1-skill/` | A custom skill (`edhec-summary-stats`) that produces summary statistics from a CSV. | None — sample data ships with the repo. |
| `demo2-voice-skill/` | A `voice-extractor` skill that reads a corpus of your own published papers and produces a `VOICE.md` style guide. | Drop your own paper PDFs into `sample-papers/`. |
| `demo3-fred-agent/` | A hand-coded Think→Act→Observe agent against the FRED API using the Anthropic SDK. | `ANTHROPIC_API_KEY`, `FRED_API_KEY` (see `.env.example`). |
| `demo4-referee-skill/` | An orchestrator skill that spawns three reviewer subagents in parallel and consolidates their reports. | Drop a working-paper PDF into `sample-paper/`. |
| `demo5-strategic-revision/` | Jukka Sihvonen's `strategic-revision` skill: manuscript + editor letter + reviewer reports → DAG-validated revision plan. | Drop manuscript PDF into `manuscript/`, reviewer comments into `reviews/`. |
| `demo6-replication-pipeline/` | A mini autonomous CAPM-replication pipeline with state-machine + JSON-schema validation + verifier subagent. | WRDS credentials (see `demo6-replication-pipeline/CLAUDE.md`). |

Each demo folder has its own `CLAUDE.md` (where applicable) and skill/agent definitions under `.claude/`. Reading the `SKILL.md` files is the fastest way to understand what each demo does.

## Building the slides

```bash
pdflatex morning.tex     # or: latexmk -pdf morning.tex
pdflatex afternoon.tex
```

The compiled PDFs are committed alongside the sources so you can read the decks without a TeX install.

## License

Materials are released for educational use. Third-party content (any working papers, reviewer reports, or proprietary data) is **not** included — drop your own inputs into the `sample-papers/`, `sample-paper/`, `manuscript/`, `reviews/`, etc. folders before running the demos.
