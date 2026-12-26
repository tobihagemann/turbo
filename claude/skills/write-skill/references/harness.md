# Harness Reference

Quick reference for the Claude Code harness: canonical tool names, limits, and discovery paths.

**Tools (canonical names):**

- `TaskCreate` / `TaskUpdate` / `TaskList` / `TaskGet` — task tracking. Statuses: `pending`, `in_progress`, `completed`, plus `deleted` for removal. Tasks support `owner`, `blocks` / `blockedBy`, and arbitrary `metadata`.
- `AskUserQuestion` — structured user prompts. 1-4 questions per call, 2-4 options per question, a header of at most 12 characters, option labels of 1-5 words, "Other" free-form option appended automatically.
- `Edit` / `Write` / `Read` / `NotebookEdit` — file operations. `Edit` requires the file to be read first.
- `Bash` — shell execution; supports `run_in_background` for long-running commands.
- `Skill tool` — invoke an installed skill by name.
- `Agent tool` — spawn a sub-agent. The `subagent_type` field selects a specialized agent (built-ins include `Explore`, `Plan`, `general-purpose`, plus user-defined types). Generic sub-agents accept a `model` override. The `name` field makes the sub-agent an addressable teammate, which changes how its result is delivered; see Never Name a Spawned Agent in `tools.md`. `isolation: "worktree"` gives the sub-agent a git worktree of its own.
- `SendMessage` — message another agent by name, or by the raw `agent_id` from its spawn result when it has no name. Background sub-agents can also message `main`.

**Sub-agents:** By default, 64 can run at once, or 32 on a machine with 4 GB of memory or less (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`), and they nest up to three layers below the main conversation (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`). A spawn past the count limit is refused; a sub-agent at the depth limit cannot spawn another. Sub-agents inherit the parent model unless `model` is specified. Specialized agents have restricted tool subsets defined per agent type.

**Scratch files:** The system prompt names a session-specific scratchpad directory. A skill that needs scratch space names that directory rather than building a `mktemp` template. Keep `$TMPDIR` for an isolated `git worktree` and for temporary files a bundled script creates, since a script cannot see the system prompt.

**Worktree isolation:** The worktree lands under `.claude/worktrees/` in the main checkout. By default it starts from the remote's default branch, without unpushed commits, the session's branch, or uncommitted work. A prompt that depends on any of these names a commit that holds it for the sub-agent to check out first. The completion notice names the worktree's path and branch. An unchanged worktree is removed on its own. One with changes stays after the sub-agent ends or is stopped, and the main checkout lists it as untracked unless `.claude/worktrees/` is ignored.

**Permission modes:** `default`, `acceptEdits`, `plan`, `bypassPermissions`, `dontAsk`. Set via `--permission-mode`, `/permissions`, or per-tool allow-lists. `plan` mode blocks writes until plan approval.

**Skill discovery:**

- User-scope: `~/.claude/skills/`.
- Project-scope: `.claude/skills/` (cwd).
- Plugin-scope: a plugin's `skills/` folder, named `<plugin>:<skill>`. Typed by the user, a plugin skill resolves only as `/<plugin>:<skill>`. Invoked from a sibling skill in the same plugin, the bare `/<skill>` name also reaches it, and a same-named user or project skill takes that bare name. `${CLAUDE_SKILL_DIR}` in a plugin `SKILL.md` expands to that skill's own folder.
- Skills invoked as `/skill-name`; `SKILL.md` frontmatter requires `name` and `description`.

**CLAUDE.md hierarchy:** Auto-loaded from each ancestor of the cwd up through the home directory. Project-root `CLAUDE.md` is the canonical project instruction file; `~/.claude/CLAUDE.md` is the user-global file.

**Hook system:** `PreToolUse`, `PostToolUse`, `UserPromptSubmit`, `Stop`, and others. Configured under `hooks` in `~/.claude/settings.json` or `.claude/settings.json`.

**Config:** `~/.claude/settings.json` (user) and `.claude/settings.json` (project, with `.local` variants for gitignored overrides).
