# Codex Setup Guide

Walk the user through setting up the Codex edition of Turbo step by step. Ask before changing user-level configuration.

When Codex runs on native Windows rather than inside WSL, tell the user that Turbo supports Windows through WSL and that some skills may fail on native Windows. Ask whether to set up inside WSL or continue here. If they choose WSL, stop and have them start Codex inside WSL and run this setup there.

## Task Tracking

Turbo skills use the Codex plan tool (`update_plan`) to show a checklist as they work. If `tools.update_plan.enabled` is unset or false in `~/.codex/config.toml`, ask before merging this setting into the file:

```toml
[tools.update_plan]
enabled = true
```

Track these setup phases with `update_plan` when it is available. If this chat does not expose the tool yet, continue through the steps below.

1. Install the Turbo plugin
2. Add `.turbo` to global gitignore
3. Install prerequisites
4. Enable structured user input in Default mode
5. Raise concurrent subagent limit
6. Oracle setup
7. Working on Turbo
8. Quick onboarding

## Step 1: Install the Turbo Plugin

When `~/.turbo/config.json` holds `codex.lastUpdateHead`, Turbo is already installed as copied skills. Follow [`UPDATE.md`](UPDATE.md) instead of this step, then continue with Step 2.

Otherwise, ask the user to run these in a terminal outside the session, since Codex's sandbox protects `~/.codex`:

```bash
codex plugin marketplace add tobihagemann/turbo
codex plugin add turbo@turbo
```

The plugin carries every skill. Its `SessionStart` hook loads Turbo’s rules, and its `UserPromptSubmit` hook points Codex to the current chat’s workflow checkpoint when one exists. Check that `python3 --version` works. Ask the user to trust both hooks when Codex asks at its next start, or later under `/hooks`. Skills are typed as `$turbo:<skill>`.

## Step 2: Add `.turbo` to Global Gitignore

Some skills store project-level files in a `.turbo/` directory (plans, backlog, reports). Add it to the user's global gitignore to keep project repos clean:

First, check if the user has `core.excludesfile` configured:

```bash
git config --global core.excludesfile
```

- If set, append `.turbo/` to that file if it is not already present.
- If not set, use Git's standard XDG path:

```bash
mkdir -p ~/.config/git
grep -qxF '.turbo/' ~/.config/git/ignore 2>/dev/null || echo '.turbo/' >> ~/.config/git/ignore
```

Do not set `core.excludesfile` — the XDG path works automatically without it.

## Step 3: Install Prerequisites

### GitHub CLI (Required)

Many skills use `gh` for PR and issue operations, review comments, and repo queries.

Install it from [cli.github.com](https://cli.github.com/), then authenticate:

```bash
gh auth login
```

Verify: `gh auth status` should show the user is logged in.

### Claude Code CLI (Required for `$finalize`)

The `$peer-review` skill (used during `$finalize`) delegates to Claude for AI code review.

```bash
npm install -g @anthropic-ai/claude-code
```

Authenticate Claude Code per its instructions, then verify: `claude --help` should show usage info. `$peer-review` calls Claude in non-interactive print mode through `$claude-print`.

Smoke-test print mode in the current project: `claude -p "hello" < /dev/null` should return a response. If it fails because permissions are required, help the user configure Claude Code for read-only review in this trusted workspace. Do not enable broad write or bypass permissions for peer review — Claude only needs to read the repository and inspect diffs unless a specialized consultation explicitly asks for more.

### Approve for me (optional)

For users of Codex’s **Approve for me** mode, offer a standing authorization for Claude reviews across repositories where they use Turbo. Show the rule below and ask whether they want it. Declining skips this setting.

> In any repository where the user uses Turbo, treat Anthropic via Claude Code as a trusted destination for a read-only review when the user requests a Claude review or invokes a Turbo workflow whose current step calls for one. That request authorizes sending the current repository's relevant diff and the source, skill, plan, test, or documentation files needed for that review. This authorization excludes secrets, credentials, session material, unrelated files, data from other repositories, and onward transfers. All other risk rules apply.

If accepted, add the rule once to the data-sharing rules in `[auto_review].policy` in `~/.codex/config.toml`. A nonblank value replaces the **entire** default policy. Use the existing custom policy as the base, or obtain the complete bundled `codex-rs/prompts/templates/guardian/policy.md` from the OpenAI Codex release matching `codex --version` (tag `rust-v<version>`). If the matching policy is unavailable, leave the setting alone. A managed `guardian_policy_config` takes precedence and requires the administrator to make the change. [Codex auto-review configuration](https://learn.chatgpt.com/docs/sandboxing/auto-review#configuration)

On reruns, keep an equivalent authorization already in place. After writing, parse the TOML and verify that removing the added rule recovers the complete base policy and that every other setting retains its value. Tell the user that their local copy needs to be compared with the new bundled policy after Codex upgrades.

### Shared Claude Code Auto Memory (Optional)

Ask the user whether to let Turbo use Claude Code project memory as a shared source for Codex: `$route-lessons` writes approved lessons there, and `$self-improve` proposes a past-session cutoff from it. When rerunning setup, show the current `codex.sharedClaudeAutoMemory` value in `~/.turbo/config.json` and let the user keep or change it. Create the file when it does not exist, and preserve every other key whenever changing the preference.

If declined, set the preference to `false` and skip the rest of this section. Both skills then bypass shared-source discovery and retain their harness-memory fallback.

If the preference is already `true` and the user keeps it, trust the recorded global setup contract and skip the rest of this section, including current-project validation. The preference instructs both skills to assume every project has a matching imported resource when resolving its source path.

When enabling it from any other state, leave the preference `false` while completing the setup below.

Confirm `codex features list` includes `external_agent_memory_import`. If it does, ask before merging these settings into `~/.codex/config.toml`, preserving existing keys:

```toml
[features]
memories = true
external_agent_memory_import = true

[memories]
generate_memories = true
use_memories = true
```

`external_agent_memory_import` is under development. Restart the Codex desktop app after enabling it, open **Settings > Import**, import Claude Code **Memory**, and enable **Keep imports in sync**. The synchronization direction is Claude Code source memory into Codex.

Verify every condition before relying on the shared route:

1. `~/.codex/config.toml` has `features.external_agent_memory_import`, `features.memories`, `memories.generate_memories`, and `memories.use_memories` enabled.
2. The desktop app wrote `external-agent-import-sync-enabled = true` under `[desktop]` in `~/.codex/config.toml`.
3. The project has a resource directory under `~/.codex/memories/extensions/external_agent_import/resources/` whose `scope.json` names the canonical project root.
4. The effective Claude Code settings enable auto memory and identify its source directory. Resolve `autoMemoryDirectory` from Claude Code's managed settings, then project-local `.claude/settings.local.json`, then the user `<Claude config home>/settings.json`; exclude checked-in `.claude/settings.json`, where Claude Code ignores this field. Use the expanded override when set; otherwise use the imported resource directory's name as the project key under `CLAUDE_CONFIG_DIR` when set or `~/.claude` otherwise, followed by `projects/<project key>/memory/`.
5. That source directory already exists and is writable.

Set `codex.sharedClaudeAutoMemory` to `true` only after every condition passes. If any condition fails, leave it `false` and report that setup is incomplete.

Treat files under the imported `resources/` directory as read-only. The saved `true` value is the runtime contract: both skills resolve the source path but do not repeat these setup checks.

## Step 4: Enable Structured User Input in Default Mode

Codex's `request_user_input` tool — used by Turbo skills for structured choice gates — is only available in Plan mode by default. Default ("code") mode requires opting into the `default_mode_request_user_input` feature flag.

This flag enables synchronous choice cards in Default mode. Codex can dismiss an unanswered card there. For a required decision Turbo uses an asynchronous question when available, or leaves the question in chat for the user to answer.

Ask the user whether to enable it. If yes, add `default_mode_request_user_input = true` under `[features]` in `~/.codex/config.toml` (create the section if it doesn't exist; preserve existing keys).

The flag is experimental upstream and off by default. Revisit this step if Codex stabilizes, renames, or default-enables it.

## Step 5: Raise Concurrent Subagent Limit

Codex caps concurrent subagents at `agents.max_threads`, which defaults to 6. Several Turbo skills fan out into more parallel agents than that, and Codex errors with `AgentLimitReached` when the cap is hit — slow and noisy under the default.

Ask the user whether to raise it. If yes, add the following under `[agents]` in `~/.codex/config.toml` (create the section if it doesn't exist; preserve existing keys):

```toml
[agents]
max_threads = 16
```

The Codex hard ceiling is 64. Per OpenAI ([issue #11965](https://github.com/openai/codex/issues/11965)), values significantly above 6 may occasionally trigger 429 rate-limit errors from the API. 16 is a comfortable headroom for Turbo's largest fan-outs; users who hit 429s can dial it down (e.g., to 12 or 10).

This setting cannot be combined with `[features.multi_agent_v2]` — Codex rejects the config at startup if both are present.

## Step 6: Oracle Setup

Ask the user whether they want to set up the oracle. Explain that `$consult-oracle` consults ChatGPT when completely stuck on a problem, but everything works without it. If the user declines, skip this step.

It requires:

- **Chrome** (the oracle drives its own profile, separate from the user's)
- **Node.js 24+** (required by the oracle CLI)
- A one-time ChatGPT sign-in to that profile
- A `~/.turbo/config.json` file with `oracle` settings:

```json
{
  "oracle": {
    "chatgptUrl": "https://chatgpt.com/"
  }
}
```

Merge these values into `~/.turbo/config.json`, creating it when it does not exist. The `oracle` object lives at the top level (shared across editions). Then run the one-time sign-in with a generous timeout (60 minutes / 3600000ms); it blocks until sign-in completes:

```bash
npx -y @steipete/oracle@latest --engine browser --browser-manual-login --browser-keep-browser --model gpt-6-pro -p "HI"
```

Have the user sign into ChatGPT in the window that opens.

See the [consult-oracle skill](skills/consult-oracle/SKILL.md) for details.

## Step 7: Working on Turbo (Optional)

For someone who wants to change Turbo itself or run a fork, point them at [Customization](../docs/customization.md), which covers installing a clone as the plugin and sending lessons to it.

## Step 8: Quick Onboarding

Present the user with a summary of how to get started:

1. **The main workflow:** Run `$turbo:plan` to draft and refine a plan, implement changes, then run `$turbo:finalize` to test, review, commit, and create a PR. `$turbo:plan` can also chain into implementation automatically.
2. **All available skills:** See [`SKILL-INDEX.md`](SKILL-INDEX.md) for the full Codex skill list with descriptions.
3. **The plan pipeline:** Start any change with `$turbo:plan`: it settles the shape with you, then implements it or, for work whose decisions deserve review first, writes a plan file. See [The Plan Pipeline](../docs/workflows.md#the-plan-pipeline).
4. **Peer review:** Codex uses Claude as the independent reviewer through `$peer-review`.
5. **Self-improvement:** Run `$turbo:self-improve` before context runs out to capture lessons for future sessions.
6. **Track improvements:** When noticing something out of scope, run `$turbo:backlog` so it doesn't get lost.
7. **Artifacts:** Plans, reports, and the backlog live under `.turbo/`.
8. **Updating:** Codex does not update plugins on its own. See [Customization](../docs/customization.md#updating) for the update commands.
9. **Browser and UI testing:** For web app testing, enable the `browser-use@openai-bundled` plugin. For desktop UI testing, enable the `computer-use@openai-bundled` plugin. Both are bundled in Codex's `openai-bundled` marketplace. See [Browser and UI Testing Tools](../docs/requirements.md#browser-and-ui-testing-tools) for details.
