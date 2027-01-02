# Turbo

Turbo is a human-gated agentic software factory, shipped as a plugin with sibling editions for Claude Code and Codex. The human decides what to build and judges the result, and skills shape, build, try, polish, learn, and ship in between. Skills connect into larger pipelines like `/finalize` and `/review-pr`. See [README.md](README.md) for an introduction and [docs/workflows.md](docs/workflows.md) for workflow details and diagrams.

Each `docs/` guide answers one reader question: `workflows.md` (how it works), `examples.md` (what to type), `requirements.md` (what you need and what setup changes), `claude-code-mod.md` (what the Claude Code mod adds while Turbo runs), `customization.md` (how to adapt and update). Place new doc content by the question it answers. Before writing `README.md` or a guide, read [`docs/CLAUDE.md`](docs/CLAUDE.md).

## Project Structure

```
.claude-plugin/           # Claude Code marketplace (one plugin, `turbo`, sourced from claude/)
.agents/plugins/          # Codex marketplace (one plugin, `turbo`, sourced from codex/)
claude/                   # Claude Code edition and plugin root (canonical Claude tree)
├── .claude-plugin/       # Plugin manifest
├── skills/<skill-name>/
│   ├── SKILL.md          # Skill definition (YAML frontmatter + markdown body)
│   ├── scripts/          # Optional supporting scripts
│   ├── references/       # Optional reference documentation
│   └── assets/           # Optional templates or boilerplate
├── hooks/                # Plugin mod: rules injection, status entry, startup checks, context, compact, and clear tools, open items
├── tests/                # Mod tests
├── types/                # Mod state contract, named in the plugin manifest
├── SETUP.md
├── UPDATE.md             # One-time migration from a copy install to the plugin
├── ADDITIONS.md          # Turbo rules the mod injects into every session
└── SKILL-CONVENTIONS.md
codex/                    # Codex edition and plugin root (parallel tree; hooks/ holds the session and prompt hooks)
tests/                    # Tests for scripts that skills ship, outside both plugin roots
```

Each skill is self-contained. Skills compose other skills to any depth via `/skill-name` invocations. The key distinction is between analysis skills (return structured findings without acting) and workflow skills (compose analysis skills and act on results).

In every file here, write a placeholder in angle brackets, such as `<project-name>`, in place of a realistic name, and keep personal and project-specific details out of examples. Skill descriptions use square brackets.

After editing `checkout-snapshot.sh`, keep its four copies (polish-code and evaluate-findings, both editions) identical and run `bash tests/checkout-snapshot-harness.sh`. After editing `step-copy.sh`, run `bash tests/step-copy-harness.sh`.

After editing the plugin mod, run `claude plugin validate claude` and `claude plugin test claude`. The test kit asserts the drawn tree and lays nothing out, so check a change to wrapping, alignment, or spacing in a live session before handing it over. When the edit changes what users see, update `docs/claude-code-mod.md` and re-capture the affected `assets/mod-*.svg` as `assets/terminal-captures.md` describes.

`/smoke-test`, `/create-test-plan`, and `/exploratory-test` share one testing domain. An execution rule (launching and driving the running app, and cleaning up after it) goes into `/test-run-rules` alone, which both test-running skills and `/assess-performance` load. A scenario-design rule (what a test covers and what counts as a pass) that lands in `/smoke-test` also goes into `/create-test-plan`.

Before creating, editing, or reviewing a skill, its conventions, or text the plugin mod shows the user, read `claude/SKILL-CONVENTIONS.md`. For the Codex edition, read `codex/SKILL-CONVENTIONS.md`.

## Key Files

- `~/.turbo/config.json` — User-level configuration. Top-level `oracle` is shared, and top-level `checkout` names a Turbo clone or fork that `/route-lessons` hands Turbo skill lessons to. `codex.sharedClaudeAutoMemory` is the Codex edition's shared-memory preference.

A setting Turbo requires goes into `SETUP.md`. When the harness lets the plugin observe it, as the Claude mod observes an environment variable, the mod or the Codex `SessionStart` hook also checks it at startup and tells the user what is missing. A setting the plugin cannot observe, such as a Codex `config.toml` key, lives in `SETUP.md` alone. A retired key or setting is dropped from `SETUP.md` and left behind on existing installs.

Turbo supports Windows through WSL; native Windows is best-effort. Fix a Windows defect inside the script or repo config where it occurs, such as an explicit encoding or a `.gitattributes` rule. Skills and the injected rules load in every session on every platform, so they carry no Windows-only prose. A rules file injected only on Windows waits until a Windows rule appears that no script can carry.

When working inside `claude/`, also see [`claude/CLAUDE.md`](claude/CLAUDE.md) for edition-specific rules.
