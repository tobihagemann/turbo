# Turbo

Turbo is a human-gated agentic software factory, shipped as a plugin with sibling editions for Claude Code and Codex. The human decides what to build and judges the result, and skills shape, build, try, polish, learn, and ship in between. Skills connect into larger pipelines like `$finalize` and `$review-pr`. See [README.md](README.md) for an introduction and [docs/workflows.md](docs/workflows.md) for workflow details and diagrams.

Each `docs/` guide answers one reader question: `workflows.md` (how it works), `examples.md` (what to type), `requirements.md` (what you need and what setup changes), `customization.md` (how to adapt and update). Place new doc content by the question it answers. Before writing `README.md` or a guide, read [`docs/CLAUDE.md`](docs/CLAUDE.md).

## Project Structure

```
.agents/plugins/          # Codex marketplace (one plugin, `turbo`, sourced from codex/)
.claude-plugin/           # Claude Code marketplace (one plugin, `turbo`, sourced from claude/)
codex/                    # Codex edition and plugin root (canonical Codex tree)
├── .codex-plugin/        # Plugin manifest
├── skills/<skill-name>/
│   ├── SKILL.md          # Skill definition (YAML frontmatter + markdown body)
│   ├── scripts/          # Optional supporting scripts
│   ├── references/       # Optional reference documentation
│   └── assets/           # Optional templates or boilerplate
├── hooks/                # Session rules and per-chat workflow recovery hooks
├── SETUP.md
├── UPDATE.md             # One-time migration from a copy install to the plugin
├── ADDITIONS.md          # Turbo rules the hook injects
└── SKILL-CONVENTIONS.md
claude/                   # Claude Code edition and plugin root (parallel tree; hooks/, tests/, and types/ hold the mod)
tests/                    # Tests for scripts that skills ship, outside both plugin roots
```

Each skill is self-contained. Skills compose other skills to any depth via `$skill-name` invocations. The key distinction is between analysis skills (return structured findings without acting) and workflow skills (compose analysis skills and act on results).

In every file here, write a placeholder in angle brackets, such as `<project-name>`, in place of a realistic name, and keep personal and project-specific details out of examples. Skill descriptions use square brackets.

`$smoke-test`, `$create-test-plan`, and `$exploratory-test` share one testing domain. An execution rule (launching and driving the running app, and cleaning up after it) goes into `$test-run-rules` alone, which both test-running skills and `$assess-performance` load. A scenario-design rule (what a test covers and what counts as a pass) that lands in `$smoke-test` also goes into `$create-test-plan`.

After editing `checkout-snapshot.sh`, keep its four copies (polish-code and evaluate-findings, both editions) identical and run `bash tests/checkout-snapshot-harness.sh`. After editing `step-copy.sh`, run `bash tests/step-copy-harness.sh`.

Before creating, editing, or reviewing a skill, its conventions, or text a plugin hook shows the user, read [`codex/SKILL-CONVENTIONS.md`](codex/SKILL-CONVENTIONS.md). For the Claude Code edition, read [`claude/SKILL-CONVENTIONS.md`](claude/SKILL-CONVENTIONS.md). General skill-authoring principles live in [`codex/skills/write-skill/references/`](codex/skills/write-skill/references/), split by topic and indexed in that skill's SKILL.md.

## Key Files

- `~/.turbo/config.json` — User-level configuration. Top-level `oracle` is shared, and top-level `checkout` names a Turbo clone or fork that `$route-lessons` hands Turbo skill lessons to. `codex.sharedClaudeAutoMemory` is this edition's shared-memory preference.

A setting Turbo requires goes into `SETUP.md`. When the harness lets the plugin observe it, as the Claude mod observes an environment variable, the mod or the Codex `SessionStart` hook also checks it at startup and tells the user what is missing. A setting the plugin cannot observe, such as a Codex `config.toml` key, lives in `SETUP.md` alone. A retired key or setting is dropped from `SETUP.md` and left behind on existing installs.

Turbo supports Windows through WSL; native Windows is best-effort. Fix a Windows defect inside the script or repo config where it occurs, such as an explicit encoding or a `.gitattributes` rule. Skills and the injected rules load in every session on every platform, so they carry no Windows-only prose. A rules file injected only on Windows waits until a Windows rule appears that no script can carry.

When working inside `codex/`, also see [`codex/AGENTS.md`](codex/AGENTS.md) for edition-specific rules.
