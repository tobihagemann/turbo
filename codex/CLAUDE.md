# Codex Edition (Cross-Edition Lookup)

You are working in the Codex edition tree. The default Codex instructions in this directory live in [`AGENTS.md`](AGENTS.md), which Claude Code does not auto-load. Read it before editing.

## Read Before Editing

- [`AGENTS.md`](AGENTS.md) — Codex edition rules and overlay
- [`SKILL-CONVENTIONS.md`](SKILL-CONVENTIONS.md) — Codex skill conventions
- [`skills/write-skill/references/harness.md`](skills/write-skill/references/harness.md) — harness facts: tool names, sandbox and approval modes, sub-agent limits, skill and AGENTS.md hierarchies
- [`docs/harness-vocabulary.md`](docs/harness-vocabulary.md) — table translating Claude Code terms into Codex equivalents
- [`docs/edition-divergences.md`](docs/edition-divergences.md) — behaviors this edition keeps different from the Claude edition on purpose
- [`ADDITIONS.md`](ADDITIONS.md) — Turbo rules the plugin's `SessionStart` hook injects into every Codex session

## Vocabulary

Use Codex vocabulary in `codex/skills/`: `update_plan` instead of `TaskCreate`, `apply_patch` instead of Edit, `AGENTS.md` instead of `CLAUDE.md`, `$skill-name` invocation form, `<this skill's directory>` instead of `${CLAUDE_SKILL_DIR}`. The full mapping is in [`docs/harness-vocabulary.md`](docs/harness-vocabulary.md). Do not introduce Claude Code primitives here.

## Cross-Edition Sync

When changing a skill, convention, addition, plugin hook, or setup/update file here, check whether the parallel file in [`../claude/`](../claude/) needs the same change. The two editions track each other behaviorally; vocabulary differs but principles stay aligned. Drift between editions is the most common failure mode.
