# Eigenfeed

A personal recommendation agent that builds a taste profile from your reading
behavior, discovers articles you'd love but haven't found, and serves them back
as an RSS feed you can subscribe to in any reader.

Your own algorithm, your own data, running on your machine.

## How it works

Eigenfeed scans your configured sources (RSS reader databases, personal notes,
browser history), distills them into a taste profile and interest graph, then
uses that profile to find and score new articles from across the web.
Recommendations are written to a standard RSS feed you can subscribe to —
closing the loop inside your reader.

```
Sources ──→ Taste Profile ──→ Reflect ──→ Explore ──→ Score ──→ RSS Feed
(RSS, notes,  (profile.md,    (salient     (web        (relevance,  (feed.xml)
 browser)      topics/)        questions)   search)     novelty, …)     |
    ^                                                                   |
    └──────────── read, star, skip in your reader <─────────────────────┘
```

## Requirements

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) — Eigenfeed
  runs as a set of Claude Code skills. Support for other coding agents is
  planned.
- Python 3.11+
- Node.js (for `npx defuddle`, used to parse articles)
- [uv](https://github.com/astral-sh/uv) (Python script runner)

## Quick start

```bash
# Clone the repo
git clone https://github.com/bellowswang/eigenfeed.git
cd eigenfeed

# Create your config
cp config.example.md config.md
# Edit config.md to list your sources (RSS reader, notes folder, browser, etc.)

# First-time setup: build profile → reflect → explore → score
/coldstart

# After that, get fresh recommendations any time
/eigenfeed
```

### Skill commands

Run these inside Claude Code from the repo directory:

| Command | What it does |
|---|---|
| `/coldstart` | Full first-time pipeline: taste → reflect → explore → score |
| `/eigenfeed` | Refresh: update profile and topics → reflect → explore → score |
| `/taste` | Rebuild your taste profile from configured sources |
| `/reflect` | Generate salient questions and search queries from your interests |
| `/explore` | Discover candidate articles via web search |
| `/score` | Score candidates and publish top picks to the feed |
| `/serve` | Start a local HTTP server for the feed |
| `/reset` | Clear all state and start fresh |

## Configuration

Create a `config.md` in the project root (gitignored):

```markdown
---
picks_per_run: 7
sources:
  - NetNewsWire feeds and reading behavior
  - "Personal notes: ~/my-vault"
  - Chrome browsing history
coldstart_lookback_days: 28
lookback_days: 7
---
```

Sources are natural-language descriptions. The agent figures out how to read
each one — finding databases, parsing note directories, querying browser
history. See the taste skill for guidance on supported source types.

## Subscribing to your feed

**Option A — Local file** (simplest)

Point your reader at the generated file directly:

```
file:///path/to/eigenfeed/local/feed.xml
```

**Option B — HTTP server** (works with any reader)

```bash
/serve
# → http://127.0.0.1:8463/feed.xml
```

Add `http://localhost:8463/feed.xml` as a new feed in your reader.

**Option C — Persistent host**

For always-on recommendations, deploy to a VPS. Run the server behind a reverse
proxy (Caddy, nginx) so your reader can poll it on a schedule. This also lets
you set up a cron job or scheduled agent to run `/eigenfeed` periodically.

## The Obsidian vault

The `vault/` directory is structured as an
[Obsidian](https://obsidian.md/) vault. Open it in Obsidian to browse and edit
your taste profile as a linked knowledge graph:

```
vault/
├── profile.md              <- taste profile
├── signals/
│   ├── 2026-03-28-netnewswire.md
│   ├── 2026-03-28-notes.md
│   └── ...
├── topics/
│   ├── ai-agent-architecture.md
│   ├── personal-infrastructure.md
│   └── ...
├── questions/
│   ├── memory-beyond-rag.md
│   └── ...
└── recommendations/
    ├── 2026-03-28-stop-calling-it-memory.md
    ├── 2026-03-28-ai-coding-slowdown.md
    └── ...

local/
├── eigenfeed.db            <- SQLite (scores, dedup)
└── feed.xml                <- generated RSS
```

- **profile.md** — writing-style preferences, anti-preferences, and curiosity
  edges (intersections between topics).
- **signals/** — point-in-time snapshots of reading behavior from each source,
  date-stamped. Your reading history over time.
- **topics/** — one file per interest area. Active topics have `status: active`,
  stale ones decay to `status: expired`. Tags enable Obsidian graph coloring.
- **questions/** — salient questions generated each run, capturing the edge of
  your understanding. Old questions are expired but preserved for graph history.
- **recommendations/** — date-stamped articles with active/expired tags. Current
  batch is `active`, previous runs are `expired`. Full history accumulates.

Open **Graph View** in Obsidian to see how your interests, questions, and
recommendations connect. Edit any file directly — changes are picked up on the
next run.

## Philosophy

Eigenfeed is a *tertiary retention* device in Stiegler's sense: a technical
apparatus that externalizes your reading memory and taste, then uses that
externalized knowledge to shape what enters your attention next. Unlike platform
recommendation algorithms that optimize for engagement metrics, you own and
configure every part of this one — the sources, the scoring criteria, the taste
profile. You decide what "good" means.

## License

MIT
