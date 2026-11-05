# Claude Code Setup

This repository is a configuration library for AI-assisted Node.js/JavaScript development with Fastify. It provides **skills**, **commands**, and **agents** that guide Claude Code to write correct, idiomatic, and secure code for this stack.

---

## How it works

Claude Code reads three types of artifacts from the `.claude/` directory:

| Type | Location | Purpose |
|------|----------|---------|
| **Skills** | `.claude/skills/` | Loaded as context when Claude works in a relevant area. Teach Claude *how* to write code correctly. |
| **Commands** | `.claude/commands/` | Invoked manually by the user with `/command-name`. Automate common workflows. |
| **Agents** | `.claude/agents/` | Autonomous subprocesses that run automatically or on demand to enforce quality gates. |

---

## Skills

Skills are reference guides Claude reads before writing code in a given domain. Each skill has a main `SKILL.md` and a set of focused rule files.

### `fastify` — [`.claude/skills/fastify/`](.claude/skills/fastify/SKILL.md)

Correct Fastify patterns for building HTTP APIs.

| Rule | Covers |
|------|--------|
| `plugins` | Plugin authoring, `fastify-plugin`, encapsulation, registration order |
| `routes` | Route definitions, shorthand methods, async handlers |
| `schemas` | JSON Schema for request validation and reply serialization with `$ref` |
| `hooks` | Lifecycle hooks, execution order, async usage |
| `error-handling` | `setErrorHandler`, `httpErrors`, safe error propagation |

### `nodejs` — [`.claude/skills/nodejs/`](.claude/skills/nodejs/SKILL.md)

Idiomatic Node.js/JavaScript conventions for this project.

| Rule | Covers |
|------|--------|
| `esm` | ESM-only modules, import paths, `node:` prefix |
| `async` | Async/await patterns, error propagation, avoiding common pitfalls |
| `error-handling` | Structured error handling in services and controllers |
| `project-structure` | Feature-based folder layout: router, controller, service, repository, swagger |
| `swagger` | JSDoc-based API documentation with swagger-jsdoc |

### `pino` — [`.claude/skills/pino/`](.claude/skills/pino/SKILL.md)

Structured logging with Pino via `fastify.log`.

| Rule | Covers |
|------|--------|
| `levels` | When to use `trace`, `debug`, `info`, `warn`, `error`, `fatal` |
| `structured-logging` | Logging objects instead of strings, consistent field names |
| `child-loggers` | Creating child loggers with bound context (e.g. `requestId`, `userId`) |
| `fastify-integration` | Using `request.log` and `fastify.log` correctly |

### `documentation` — [`.claude/skills/documentation/`](.claude/skills/documentation/SKILL.md)

Producing accurate, well-structured technical documentation.

| Rule | Covers |
|------|--------|
| `markdown-conventions` | Headings, lists, code blocks, tables |
| `mermaid-diagrams` | Flowcharts, sequence diagrams, and architecture diagrams in Markdown |
| `documentation-workflow` | How to structure docs: audience, scope, examples |

### `security` — [`.claude/skills/security/`](.claude/skills/security/SKILL.md)

Writing secure Fastify/Node.js code across all features.

| Rule | Covers |
|------|--------|
| `input-validation` | JSON Schema on all routes, `additionalProperties: false`, length constraints |
| `injection` | SQL, NoSQL and path traversal |
| `auth` | JWT verification, password hashing, ownership checks, role-based access |
| `error-handling` | Safe error responses that never leak internals or stack traces |
| `headers` | `@fastify/helmet`, CORS allowlists |

---

## Commands

Commands are invoked in Claude Code with `/command-name [arguments]`.

### Git workflow

| Command | Usage | What it does |
|---------|-------|--------------|
| `/git-commit` | `/git-commit` or `/git-commit feat: add login` | Stages all changes and commits. If no message is provided, generates one from the diff. |
| `/git-push` | `/git-push` | Pushes the current branch to origin with `-u`. Refuses to force-push. |
| `/git-pull` | `/git-pull` | Pulls from origin for the current branch. Stops safely on conflicts. |
| `/git-pr` | `/git-pr Add login endpoint \| Implements POST /auth/login` | Commits any pending changes (auto-generating the message), pushes, and opens a PR. |
| `/git-new-branch` | `/git-new-branch feat/user-login` | Creates and switches to a new branch. |
| `/git-switch-to-main` | `/git-switch-to-main` | Switches to `main` and pulls the latest changes. |

### Development

| Command | Usage | What it does |
|---------|-------|--------------|
| `/test` | `/test` or `/test users` or `/test "should return 400"` | Runs all tests, a specific feature file, or a name pattern. Reports pass/fail with file:line references. |
| `/translate` | `/translate README.md \| Spanish` | Translates a file to the target language and saves it as `README.es.md`. Preserves code blocks, URLs, and markup. |

---

## Agents

Agents are autonomous processes that run automatically in response to events, or can be invoked on demand.

### `pre-commit-linter`

**Triggers automatically before every git commit.**

Runs `npm run lintfix` (ESLint + Prettier), attempts to fix remaining errors manually, and either proceeds with the commit or cancels it with a detailed error report. Never commits code with unresolved linting errors.

### `swagger-validator`

**Triggers after changes to `*.router.js` or `*.swagger.js` files.**

Audits all routes against their swagger documentation and reports:
- Undocumented routes (in router, missing swagger)
- Orphan docs (swagger exists, no matching route)
- Incomplete documentation (missing `summary`, `tags`, `parameters`, `responses`)

### `dependency-auditor`

**Triggers after `npm install`, `npm uninstall`, or `npm update`.**

Runs `npm audit` and `npm outdated` to detect:
- Vulnerabilities grouped by severity (critical / high / moderate / low)
- Packages significantly behind their latest major version

Reports recommended fix commands but never applies them without user confirmation.

---

## Repository structure

```
.claude/
  agents/
    pre-commit-linter.md     # Quality gate before every commit
    swagger-validator.md     # Route documentation auditor
    dependency-auditor.md    # Vulnerability and outdated package scanner
  commands/
    git-commit.md            # Stage and commit
    git-push.md              # Push to origin
    git-pull.md              # Pull from origin
    git-pr.md                # Commit + push + open PR
    git-new-branch.md        # Create and switch branch
    git-switch-to-main.md    # Switch to main and pull
    test.md                  # Run tests with summary output
    translate.md             # Translate a file to another language
  skills/
    fastify/                 # Fastify patterns
    nodejs/                  # Node.js conventions
    pino/                    # Structured logging
    documentation/           # Markdown and diagrams
    security/                # Secure coding practices
CLAUDE.md                    # Project-level instructions for Claude Code
```

---

## Adding new skills, commands, or agents

- **New skill:** Create `.claude/skills/<name>/SKILL.md` with a frontmatter `name` and `description`, and add rule files under `.claude/skills/<name>/rules/`. Register it in `CLAUDE.md`.
- **New command:** Create `.claude/commands/<name>.md` describing arguments and steps in plain language.
- **New agent:** Create `.claude/agents/<name>.md` with frontmatter (`name`, `description`, `tools`, `model`, `color`) and a detailed workflow. The `description` field controls when Claude auto-triggers the agent — write it carefully with examples.
