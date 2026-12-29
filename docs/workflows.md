# Workflows

[← Back to Turbo](../README.md) · [Prompt examples](examples.md) · [Requirements](requirements.md) · [Claude Code mod](claude-code-mod.md) · [Customization](customization.md)

Turbo runs a change through the six stages of a human-gated software factory, mapped to their skills in the [README](../README.md#the-factory). This guide follows a change through those stages from your side first: what happens, and where you step in. Then it opens up the pipelines that carry a change through several stages in one run. Skills appear here as `/<skill-name>`. In Claude Code you type one as `/turbo:<skill-name>`, and in Codex as `$turbo:<skill-name>`. Each edition’s skill index ([Claude Code](../claude/SKILL-INDEX.md), [Codex](../codex/SKILL-INDEX.md)) links to its implementation.

## The Stages

In Claude Code, anything a stage leaves for you to decide or do stays listed [above the prompt](claude-code-mod.md#open-items) until you settle it. Long planning and polish loops, plan steps handed to subagents, the steps before a plan review, a smoke test, and QA, `/dream`'s routing of your notes, and each round of a pull request's feedback check how much context is left and offer to [compact and continue](claude-code-mod.md#compaction-that-continues) when it runs low. A finished plan comes with an offer to [clear the conversation and implement it](claude-code-mod.md#clearing-that-continues).

### Shape

You start with the change you want, typed after `/turbo:plan`. It weighs the change's scope, stakes, and unknowns, surveys the codebase when a decision turns on how it already does comparable work, and settles the open questions with you in a short interview. Once the shape is clear, it recommends implementing it right away or, when the decisions deserve review before any code exists, writing a plan. Either way, nothing gets built until you approve the agreed shape or the plan. When a question turns on how something looks or feels, [`/prototype`](../claude/skills/prototype/SKILL.md) builds a page you can try before you answer. [The Plan Pipeline](#the-plan-pipeline) covers both routes.

### Build

The agreed change gets made. [`/implement`](../claude/skills/implement/SKILL.md) loads [`/code-style`](../claude/skills/code-style/SKILL.md) plus any skills that match the work, applies the change, runs the checks a plan names, and smoke tests a user-facing change in the live app. A plan file is built by [`/implement-plan`](../claude/skills/implement-plan/SKILL.md) in a fresh session.

In the Claude Code edition, `/implement-plan` projects how much of the context window reading the plan's files will take before it reads most of them. Above a quarter of the window it shows you the figure and asks how to implement: in this session, which then likely needs a compaction before QA, or through one fresh subagent per plan step.

With subagents, steps that don't need each other can be built at the same time, up to three at once, each in a temporary copy of your checkout that includes your uncommitted work. The session checks each result and merges it back before anything that builds on it starts. When two steps conflict in a way it can't settle, it asks you. When a step raises a question about how something looks or behaves, you can have it prototyped before you answer.

### Try

You judge a user-facing change firsthand. [`/preview`](../claude/skills/preview/SKILL.md) stands up the live app, lists the scenarios worth trying, and ends its turn so you can try it at your own pace. Reply that it looks good, or describe what needs changing. `/implement` runs it automatically before closing out a user-facing change, once `/smoke-test` has driven the flow and cleared what it could. [Browser and UI Testing](#browser-and-ui-testing) covers the testing skills behind it.

### Polish

[`/polish-code`](../claude/skills/polish-code/SKILL.md) checks and reviews the change until it holds still. It formats, lints, and tests, then reviews the change with internal reviewers and the other coding agent as an independent peer reviewer. It weighs each finding, applies what survives, and re-runs. In Claude Code, it stops after the third iteration that still changed something to ask whether another round is worth it. For changes that don't warrant the deep loop, [`/quick-finalize`](../claude/skills/quick-finalize/SKILL.md) runs the project's checks once and closes out.

### Learn

[`/self-improve`](../claude/skills/self-improve/SKILL.md) carries what the session taught into the places future sessions read: project instructions, auto memory, and skills. Ideas that fall outside the change go to the backlog instead. [Self-Improvement](#self-improvement) covers both.

### Ship

[`/ship`](../claude/skills/ship/SKILL.md) groups the changes for review. A cohesive change goes straight to [`/ship-together`](../claude/skills/ship-together/SKILL.md), which asks how it should land. If several changes can be reviewed independently, it picks between keeping them together and an ordered split, and the question about landing names the groups so you can switch. It asks you first when the grouping is uncertain. [`/split-and-ship`](../claude/skills/split-and-ship/SKILL.md) can then ship the groups as separate pull requests, or as sequential commits on one branch, optionally under a single pull request.

Once a pull request is open, [`/land-pr`](../claude/skills/land-pr/SKILL.md) follows it to merge. When no human has reviewed it or been asked to, it first offers to request a review from GitHub's suggested reviewers or the people who reviewed the repository's recent pull requests. Then it waits for the checks and for AI reviewers such as CodeRabbit and Copilot. When an AI reviewer skipped the pull request because of its labels, it offers to add one, and to post the reviewer's own command when it still skips after that. Whenever feedback or a failing check comes in, it runs [`/resolve-pr-feedback`](../claude/skills/resolve-pr-feedback/SKILL.md) and waits again after the pushed fix. After the third round of fixes, it asks whether another is worth it. In Claude Code, it also offers to hand off and compact when feedback awaits and the context runs low. Once the checks pass and nothing blocks the merge, it offers to merge, then deletes the branch. Claude Code also removes the worktree, and Codex lists the commands that remove it. A pull request still waiting on a human review comes back to you, with the branch and worktree kept for the changes it may bring.

## The Pipelines

### The Plan Pipeline

`/plan` covers Shape. When the change is implemented right away, it carries on through Build and Try, then offers the close-out.

Claude Code's built-in plan mode tends to produce plans that miss existing patterns, skip edge cases, or propose approaches that don't hold up under scrutiny, and it can feel too restrictive for iterative planning. Turbo replaces it with [`/plan`](../claude/skills/plan/SKILL.md) as a universal entry point: whatever the size of the task, you start there by typing `/turbo:plan`. It settles the unknowns with you first and decides whether a plan file is worth writing only once the shape is clear, with no need for plan mode to be active.

![How Plan Connects](../assets/how-plan-connects.svg)

[`/plan`](../claude/skills/plan/SKILL.md) runs in three stages:

1. **Assess.** It judges the task's scope, stakes, and unknowns from what the conversation and a quick read of the code show, and runs [`/survey-patterns`](../claude/skills/survey-patterns/SKILL.md) only when a decision turns on how the codebase already handles comparable work, or the work spans subsystems or sets a pattern.
2. **Discuss.** [`/discuss-change`](../claude/skills/discuss-change/SKILL.md) grounds the decisions in any matching skills and docs, escalates open product decisions, and agrees the implementation shape with you, starting from outcomes and bounds when they matter. A decision that turns out to need a survey, research, or a quick experiment gets one on the spot.
3. **Route.** With the shape, it recommends where it goes next, and your approval picks the route:
   - **Implement here** — the default. [`/implement`](../claude/skills/implement/SKILL.md) loads [`/code-style`](../claude/skills/code-style/SKILL.md) plus any task-specific skills, applies the change, smoke tests any UI/UX change and previews it for you to try. On an unpushed branch whose base moved, it rebases onto the default branch and re-runs its checks. Then it offers [`/finalize`](../claude/skills/finalize/SKILL.md), a quick close, or stopping, recommending full QA when it can name a risk the quick checks leave open, and a quick close when the checks or your own try cover the risks.
   - **Write a plan file** — recommended when the shape is complex enough that reviewing its decisions before any code exists earns its cost. Runs [`/draft-plan`](../claude/skills/draft-plan/SKILL.md) → [`/refine-plan`](../claude/skills/refine-plan/SKILL.md) → [`/self-improve`](../claude/skills/self-improve/SKILL.md), then asks whether to commit any repository files the lessons changed. [`/implement-plan`](../claude/skills/implement-plan/SKILL.md) then builds the plan in a fresh conversation. In Claude Code, `/plan` offers to clear the conversation and start it for you, in your checkout or in a git worktree. In Codex, you run it yourself after an optional `/compact`.

When part of the work has to wait on something outside the change, such as a verified deploy, the rest lands on its own and the waiting part goes to the backlog with its gate. When nothing is worth building before then, the discussion stops there and names the gate.

A plan states the deployment's bounds and, where the change has observable behavior, its acceptance criteria alongside the implementation steps. That gives [`/review-plan`](../claude/skills/review-plan/SKILL.md) something concrete to judge proportionality against, so it can tell machinery the system needs from machinery it doesn't. Each step also names the earlier steps it builds on, so the plan shows what depends on what. The discussion also takes a background document — a design doc, an issue, a written proposal — and treats decisions that document already settles as answered, while still confirming the deployment's bounds with you.

The discussion offers [`/prototype`](../claude/skills/prototype/SKILL.md) when a question turns on how a surface looks or whether an interaction reads the way you expect. It builds a self-contained page under `.turbo/prototypes/`, drives every control itself, and hands you the file, ending its turn so you can try it at your own pace. Reply that it settled your questions, or describe what to change. The decisions that follow then rest on something you've used instead of on faith. [`/draft-plan`](../claude/skills/draft-plan/SKILL.md) and [`/discuss-change`](../claude/skills/discuss-change/SKILL.md) also end their turn on the summary they present for approval. Reply to approve it, describe what to change, or ask to prototype an unknown you only spot while reading it.

Every sub-skill works standalone too. Run [`/turbo:discuss-change`](../claude/skills/discuss-change/SKILL.md) to go straight to the discussion. Run [`/turbo:draft-plan`](../claude/skills/draft-plan/SKILL.md) directly if you want to draft a plan without the rest of the pipeline. Run [`/turbo:refine-plan`](../claude/skills/refine-plan/SKILL.md) on a plan you wrote yourself. Run [`/turbo:implement-plan`](../claude/skills/implement-plan/SKILL.md) in a fresh session on any plan file.

### The Finalize Pipeline

`/finalize` covers Polish, Learn, and Ship in one run.

[`/finalize`](../claude/skills/finalize/SKILL.md) is the QA and commit side of the loop. Run it when you're done implementing, or let [`/implement`](../claude/skills/implement/SKILL.md) / [`/implement-plan`](../claude/skills/implement-plan/SKILL.md) chain into it automatically once a plan file's steps are done. Without a plan file, `/implement` asks first, offering [`/quick-finalize`](../claude/skills/quick-finalize/SKILL.md) as a quick close or stopping instead. One command runs tests, iterative code polishing, documentation cleanup, changelog updates, self-improvement, commit, and following the pull request to merge.

![How Finalize Connects](../assets/how-finalize-connects.svg)

`/finalize` runs through these phases automatically:

1. **Polish Code** — Iterative loop: stage → format → lint → test → review → evaluate → apply → smoke test → re-run until stable
2. **Simplify Docs** — Strip unnecessary comments and documentation noise from the changed files
3. **Update Changelog** — Add entries to the Unreleased section of CHANGELOG.md (skipped if no changelog exists)
4. **Self-Improve** — Extract learnings, route to CLAUDE.md / AGENTS.md / memory / skills
5. **Ship** — Run `/ship` to group the changes and carry out the selected shipping path
6. **Land PR** — Follow the PR through AI review and checks, resolving feedback until it is green, then offer to merge and clean up

[`/quick-finalize`](../claude/skills/quick-finalize/SKILL.md) is the sibling for changes that don't warrant the deep review loop. It stages, simplifies code and docs, reviews any new production code the simplification led to, runs the project's checks via [`/run-checks`](../claude/skills/run-checks/SKILL.md), smoke tests, updates the changelog, self-improves, ships, and lands the pull request. Same close-out, without the iterative bug hunt.

## Self-Improvement

[`/self-improve`](../claude/skills/self-improve/SKILL.md) makes each session teach the next. Run it anytime before ending your session (it's also part of [`/finalize`](../claude/skills/finalize/SKILL.md) Phase 4). It scans the conversation for corrections, repeated guidance, failure modes, and preferences. Ask it to distill past sessions and it sweeps the project's earlier transcripts instead, skipping what a previous run already covered and treating guidance repeated across sessions as a documentation gap rather than one-off steering. Then [`/route-lessons`](../claude/skills/route-lessons/SKILL.md) sends each lesson to the right place: project `CLAUDE.md`/`AGENTS.md`, auto memory, or existing/new skills. A rule for your code that a tool could enforce becomes a backlog item to build that check. Where your project's instructions say where a kind of knowledge goes, such as a knowledge base, lessons of that kind go there. Over time, Turbo gets better at your specific project.

Memory notes pile up, and some go stale. In the Claude Code edition, [`/dream`](../claude/skills/dream/SKILL.md) consolidates the project's auto memory when you ask: it checks notes against the code, the documents they take facts from, and the behavior of the tools they describe, merges duplicates, corrects or removes what the evidence contradicts, removes what your project's instructions, docs, or skills already record, and tidies the index. Where a note and a project file disagree and neither that evidence nor a read-only project command settles it, it reports the conflict for you to settle. It reads every note in full first, so the session transcript keeps the original text. Next, `/route-lessons` routes the remaining notes the way it routes session lessons. Once you approve, each fact that moved to the repo, a skill, a Turbo lesson handoff, or a filed upstream issue leaves memory. Then it reads your `CLAUDE.md`, `AGENTS.md`, and rules files, lists the trims it proposes, and asks once which to apply: moving what only one kind of task needs into a file of its own or a path-scoped rules file, cutting history and rationale down to the instruction, restating all-caps emphasis as plain sentences, sending rules a linter could enforce to the backlog as checks, and deleting what is stale or what the code already states. Finally, it lists what finished work left behind in `.turbo/` and asks what to delete, keeping your plans and prototypes.

[`/backlog`](../claude/skills/backlog/SKILL.md) captures improvement opportunities that surface during work but fall out of scope: review findings you skipped, refactoring ideas, missing tests, and deliberate simplifications that accept a known ceiling. They're tracked in `.turbo/backlog.md` (gitignored, so they don't clutter the repo), each tagged `direct`, `investigate`, or `plan` for later routing.

Backlogs collect entries that turn out not to matter. [`/triage-backlog`](../claude/skills/triage-backlog/SKILL.md) clears them out with you: it merges duplicates, keeps what you asked for, what serves a real goal, what fixes a problem someone hit, and what simplifies the code, and asks you about each entry it would drop or cannot judge. It lists what it kept, so you can still drop any of those.

When you're ready to act, [`/implement-backlog`](../claude/skills/implement-backlog/SKILL.md) validates each entry against the current codebase, drops stale ones, and runs one lane per session. Each entry it finds still active or deferred records what that verdict rested on: a commit, the files read, and any search or outside fact such as a release tag. A later run that finds none of it changed reuses the verdict instead of reading the code again. When only the files changed, it re-judges what those changes touch. `/triage-backlog` clears those records so the next run validates every entry anew. When no entry is ready to work on, it names the ones whose wait a check could settle right away, such as a live probe, and offers to run that check. The lanes:

- **`direct`** → [`/implement`](../claude/skills/implement/SKILL.md) for a clear-scope fix
- **`investigate`** → [`/investigate`](../claude/skills/investigate/SKILL.md), then [`/implement`](../claude/skills/implement/SKILL.md)
- **`plan`** → [`/plan`](../claude/skills/plan/SKILL.md)

It recommends a working set that leads with what users of the project gain, such as a new capability or a fix for a problem someone hit, ahead of internal refactors and tidies. Small direct fixes join a planned set in their area or batch into one sweep. When an entry's main fix belongs in another repository, it notes the fix in that repository's backlog, and the entry waits for it with the part that remains in yours. The Claude Code edition also offers to brief an extra session there.

In the Claude Code edition, it also names working sets that can run at the same time as the one it recommends. They may share files, as long as no two change the same code. Pick the parallel option, and it briefs an extra session for each set to run. Inside tmux, it opens those sessions itself in panes beside its own; elsewhere, it asks you to open them. A session that changes code works in a worktree of its own, on its own branch, and a session that only plans stays in the main checkout. Each session prunes its own entries from the backlog. A session in a worktree offers to leave it when done, and removes it once its commits are on the default branch or in a merged pull request. While its pull request is open, it recommends staying, since review may still bring changes. Each session's gates still come to you.

## Browser and UI Testing

[`/smoke-test`](../claude/skills/smoke-test/SKILL.md) and [`/exploratory-test`](../claude/skills/exploratory-test/SKILL.md) (Claude) / [`$smoke-test`](../codex/skills/smoke-test/SKILL.md) and [`$exploratory-test`](../codex/skills/exploratory-test/SKILL.md) (Codex) automate manual testing — the kind of hands-on verification you'd normally do yourself. See [Browser and UI Testing Tools](requirements.md#browser-and-ui-testing-tools) for what drives them in each edition. [`/preview`](../claude/skills/preview/SKILL.md) / [`$preview`](../codex/skills/preview/SKILL.md) is the hand-over for the [Try](#try) stage, and you can run it standalone any time you want to poke at the running app.

When a smoke test has enough scenarios that don't depend on each other, two or three agents work through them at the same time. Each one runs its own copy of the app, and you get one combined report. Quick tests, native apps, tests in your own browser, and apps that can't run twice at once stay with one agent. So do web apps tested through Codex's browser plugin.
