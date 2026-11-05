# plan-for-goal

A Claude Code skill that turns any brief into a structured plan ready to feed `/goal`.

> Set a condition Claude can prove. Bound the turns. Walk away.

## What it does

`/goal` (Claude Code v2.1.139+ and Codex) lets the agent work autonomously across turns until a completion condition holds. The hardest part is writing the condition. Vague conditions burn tokens. Provable conditions ship.

This skill takes any brief - a game idea, a refactor, a client deliverable, a content batch - and produces a locked-section plan plus a paste-ready `/goal` one-liner.

## Quick start

```bash
git clone https://github.com/robonuggets/plan-for-goal
```

Copy or symlink the `.claude/skills/plan-for-goal/` folder into your project's `.claude/skills/` directory. Then in Claude Code:

```
plan for goal: build a single-file pixel-art Catan clone where the four houses are reskinned as AI labs (Anthropic, Google, OpenAI, X)
```

The skill drafts the plan, saves it as a markdown file, and emits the `/goal` line you can paste straight into Claude Code or Codex.

## What's included

```
plan-for-goal/
├── .claude/skills/plan-for-goal/
│   ├── SKILL.md
│   └── examples/
│       └── catan-ai-wars.md
├── CLAUDE.md
├── README.md
└── LICENSE
```

## The locked sections

Every plan ships with the same shape:

1. **Brief** - 1-2 sentences of context
2. **Stack** - tools, frameworks, APIs, models
3. **Scope** - Visuals + Functionality (or flat for non-visual work)
4. **Out of Scope** - explicit non-goals (load-bearing - this is where /goal stops spiraling)
5. **Constraints** - what must hold throughout
6. **Definition of Done** - one verifiable sentence
7. **Acceptance Criteria** - 5-10 sub-checks that flow from DoD
8. **Verification** - exact commands or visual checks /goal runs each turn (skip when DoD is already a runnable command)
9. **Turn Budget** - the "stop after N turns" ceiling
10. **References** *(optional)*
11. **Risks / Open Questions** *(optional)*

## Why this exists

Most failed `/goal` runs fail for the same three reasons:

- The DoD has vibe words ("clean", "polished") the evaluator can't judge
- Out of Scope is undefined, so /goal explores related work until it runs out of turns
- No turn ceiling, so the safety cap (500 in Claude Code) becomes the actual budget

This skill forces all three before the run starts.

## Example output

See `.claude/skills/plan-for-goal/examples/catan-ai-wars.md` for a complete worked example (Catan game with Game-of-Thrones-themed AI-company houses, 32-bit pixel art).

The matching `/goal` one-liner:

```
/goal game.html opens in browser, plays a complete Catan match vs 3 AI bots, declares the winning house at 10 VP, zero console errors during full play, stop after 60 turns
```

## Compatible with

- Claude Code `/goal` (v2.1.139+, May 2026)
- Codex CLI `/goal` (v0.128.0+, April 2026)
- Any agent loop that takes a natural-language stop condition

## License

CC BY 4.0. Free to use with attribution.
