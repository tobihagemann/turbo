# Requirements

[← Back to Turbo](../README.md) · [Workflow guide](workflows.md) · [Prompt examples](examples.md) · [Claude Code mod](claude-code-mod.md) · [Customization](customization.md)

## Platforms

Turbo is developed and tested on macOS and runs on Linux. On Windows, run Claude Code or Codex inside [WSL](https://learn.microsoft.com/windows/wsl/install). Skills run POSIX shell commands and scripts, so on native Windows some of them may fail.

## Accounts and Tools

- **A coding agent plan with headroom.** Pipelines are context-heavy. Both editions work best with higher-tier plans, such as Claude Max or ChatGPT Pro.
- **The other coding agent, for peer review.** `/finalize` uses it through [`/peer-review`](../claude/skills/peer-review/SKILL.md). The Claude edition uses the Codex CLI, which needs ChatGPT Plus or higher. The Codex edition uses the Claude Code CLI, which needs a Claude subscription.
- **[GitHub CLI](https://cli.github.com/)** (required). Powers PR and issue operations.
- **Node.js and `jq`.** Setup uses Node.js to install the CLIs, and the PR comment skills use `jq` to page through review threads.
- **A Claude Code release with [mods](https://claude.com/blog/claude-code-mods)** (Claude Code edition). The plugin's mod injects Turbo's rules, lists open items above the prompt, shows a status line, compacts long workflows so they continue on their own, and clears the conversation to continue from a finished plan or a handoff. See the [Claude Code mod](claude-code-mod.md) guide.
- **ChatGPT Pro or Business** (optional). Useful for [`/consult-oracle`](../claude/skills/consult-oracle/SKILL.md), which asks ChatGPT when you're completely stuck. The Pro tier is what reliably solves very hard problems.

[`/peer-review`](../claude/skills/peer-review/SKILL.md) and [`/consult-oracle`](../claude/skills/consult-oracle/SKILL.md) are designed to be swapped. If you don't have access, [replace them](customization.md#the-puzzle-piece-philosophy) with alternatives that work for you.

## What Setup Changes

The agent asks before changing user-level configuration. Setup touches:

- The Turbo plugin, installed through your harness's plugin manager. Claude Code keeps it under `~/.claude/plugins/`, Codex under `~/.codex/plugins/`. It carries every skill and loads Turbo's rules into each session (see [Harness Instructions](customization.md#harness-instructions)); your own instruction files stay untouched
- Your global gitignore: `.turbo/` added, so plans and reports stay out of your repos
- Harness settings: the task tracking variable in `~/.claude/settings.json` (Claude Code), or opt-in feature flags and a raised subagent limit in `~/.codex/config.toml` (Codex)
- Codex users who select **Approve for me** can authorize read-only Claude reviews across repositories where they use Turbo. Setup adds this rule to the user’s full auto-review policy. [Claude review authorization](../codex/SETUP.md#approve-for-me-optional)
- `~/.turbo/config.json`, only for optional settings: the oracle, Codex's shared auto memory, and a Turbo checkout if you work on Turbo
- Optional steps you can decline: the oracle's own Chrome profile and a ChatGPT sign-in, and for Codex, importing Claude Code auto memory

The [Claude Code setup](../claude/SETUP.md) and [Codex setup](../codex/SETUP.md) guides list every step.

## Permission Rules

Deny rules that block irreversible git and GitHub commands also block a few Turbo steps:

- `gh pr merge`: [`/land-pr`](../claude/skills/land-pr/SKILL.md) merges only after you pick a merge method. Denied, it can't merge, and you merge yourself.
- `git checkout -- <file>`: [`/polish-code`](../claude/skills/polish-code/SKILL.md) restores each file it mutates to test your tests, and [`/split-and-ship`](../claude/skills/split-and-ship/SKILL.md) resets the working tree between groups. Both first save what they restore from.
- `git restore --staged`: [`/split-and-ship`](../claude/skills/split-and-ship/SKILL.md) stages each group from a saved snapshot.

Allow these forms if you deny the broader patterns, or expect those steps to fail.

## Works Best With

Turbo builds on infrastructure your project already has:

- **Tests:** The [`/polish-code`](../claude/skills/polish-code/SKILL.md) loop inside [`/finalize`](../claude/skills/finalize/SKILL.md) runs your test suite and reviews coverage gaps. Without tests, there's no safety net. If your project has none, [`/smoke-test`](../claude/skills/smoke-test/SKILL.md) can fill the gap by launching your app and driving it through the [testing tools](#browser-and-ui-testing-tools) in the same loop, but real tests are always better.
- **Linters and formatters:** The [`/polish-code`](../claude/skills/polish-code/SKILL.md) loop runs your formatter and linter before code review. If you don't have one, style issues slip through.
- **Pre-commit hooks:** When [`/ship-together`](../claude/skills/ship-together/SKILL.md) commits at the end of [`/finalize`](../claude/skills/finalize/SKILL.md), the commit triggers any pre-commit hooks you have configured, and the skill fixes hook failures before retrying. If your project uses tools like `husky`, `lint-staged`, or `pre-commit`, Turbo works with them automatically.
- **Existing analysis tools:** [`/assess-technical-debt`](../claude/skills/assess-technical-debt/SKILL.md) leans on integrated tools (`lizard`, `jscpd`) when your project already has them.

## Browser and UI Testing Tools

The [testing skills](workflows.md#browser-and-ui-testing) drive your app through these tools. The setup guides cover enabling them.

**Claude Code:**

- **[`/agent-browser`](https://github.com/vercel-labs/agent-browser) skill:** Browser automation with the most control for web app testing. Offered during setup.
- **`claude-in-chrome` MCP:** Built-in browser automation using your real Chrome browser. Used when `/agent-browser` is not installed.
- **`computer-use` MCP:** Built-in screen control for native app and UI testing on macOS.

**Codex** (both plugins ship in Codex's `openai-bundled` marketplace):

- **`browser-use@openai-bundled` plugin:** Browser automation for web app testing.
- **`computer-use@openai-bundled` plugin:** Screen control for native app and UI testing on macOS.
