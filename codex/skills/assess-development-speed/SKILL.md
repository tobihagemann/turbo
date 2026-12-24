---
name: assess-development-speed
description: "Measure where CI, build, test, lint, install, and agent-loop time goes, and rank ways to cut it. Use when the user asks to \"assess development speed\", \"why is CI slow\", or \"speed up the build\"."
---

# Assess Development Speed

Measure where the project spends development and agent time, from the agent's edit-and-check loop through hooks, builds, tests, and CI, then rank the changes that cut it without weakening any check. Project-wide, analysis-only. Writes `.turbo/development-speed.md`.

## Task Tracking

At the start, use `update_plan` to track each phase, restating any remaining steps of a parent workflow alongside them:

1. Inventory time sinks
2. Measure baselines
3. Run speed analysis agents
4. Run `$evaluate-findings` skill
5. Resolve escalated findings
6. Rank and write report
7. Offer backlog capture

## Step 1: Inventory Time Sinks

If `$ARGUMENTS` names surfaces or paths, restrict the assessment to those, mapping each to the Step 3 surfaces it touches. Otherwise assess the whole project.

List every step that costs time, from these sources:

- CI configuration: workflows, jobs, their triggers, path filters, concurrency settings, caches, and job dependencies
- Package-manager scripts, task runners, and project scripts
- Git hooks and hook managers
- Build, bundling, and type-check configuration
- Test runner configuration and test tiers, including tiers that need a database, browser, or other external resource
- Linter, formatter, and dead-code or unused-dependency checker configuration
- Container build files
- Dependency manifests and lockfiles
- Agent instruction files the harness loads automatically, with their sizes, and the check commands they direct agents to run

Record for each step its command, its trigger (each agent check, commit, push or pull request, merge, nightly, or release), and where it runs (locally, in a hook, in CI). For each CI job, also record which branches require its check to pass, or that none does, read from the repository host's API for the default branch and every other branch the project merges or releases to. Record a branch whose requirements could not be read as unread, with the reason, rather than as requiring none. Read the project's test configuration and CI workflow to mark any test tier that resets a shared external resource between tests, such as a database, a fixed port, or a cache, as contended.

If `.turbo/development-speed.md` exists, read its baseline table and keep it for the comparison in Step 6.

When the project's instructions or configuration name sibling repositories that share its CI setup or runners and are checked out on disk, read their CI configuration and `.turbo/development-speed.md`. Record in the inventory each speed change they already use and what it measured.

The step is done when every source and sibling repository above has been checked, every step found carries a command, a trigger, and a place, and every CI job carries the branches that require its check, "none", or the reason they could not be read.

## Step 2: Measure Baselines

Measure every inventoried step, recording each number with its source. When a step cannot be measured, record why.

**CI history.** Read recent runs through the CI host's CLI or API. Take at least 20 runs per workflow, or every run from the last 30 days when there are fewer, and state the run count beside each figure. For each job and step, record the p50 and p90 durations, and separate queue time (created to started), setup, and the work itself. Mark the critical path: the chain of dependent jobs that sets the run's wall-clock. Record wall-clock and runner minutes separately. Record what grew against a window of runs from about a month earlier, and against any change point inside the recent window: a run where a job's duration shifts and stays at the new level. For a job with such a change point, take its current p50 and p90, and the critical path, from the runs after it, name the commit that run built, and report the runs before it as that job's earlier window, beside the month-earlier one. Count runs that were cancelled, failed, or retried, and runs triggered by changes that touched no file any check reads. Record each job's runs per week from the same history, and the project's commits per week from git history for hooks, as the frequencies Step 6 weights savings by.

**Runner output.** From the logs of the latest successful run of each test and build job, record per-file test durations, any phase breakdown or performance hint the runner prints, the warning count, and the log line count. A fetch that exits non-zero or yields an empty log failed: read its exit status and error output and fetch the log again before recording anything from it.

**Local timings.** Time each local check that hooks or agent instructions run: formatter, linter, type check, a single targeted test, the unit suite, the build, and each hook. Time contended test tiers from CI history only. Run local timings one at a time, since concurrent runs contend for CPU and inflate each other. Measure in an isolated `git worktree` created under `$TMPDIR` with its own dependency install, and record that install as the cold install time. Time each check twice, and record both: cold is the check's first run, with no build output from an earlier check and machine-wide tool and package caches as found, warm is the run right after it. Before a check's cold run, clear the build output earlier checks left, wherever the tool keeps it for this worktree. When some of it sits in a cache shared with other checkouts, or the check needs it to run, leave it and record the cold time as not taken, with the reason. For a check that reuses earlier results, such as an incremental build or type check, the warm run has nothing to redo. Time it again after editing one function body in that worktree and after adding or changing a declaration there, record each as a row of its own that names the edit, then revert both edits. Other work on the machine, such as other sessions and their agents, contends too: read the load average before and after each run, and before it wait a bounded time for the load to fall low relative to the core count. Record the load beside each timing; when it stays high, time anyway and mark those timings with it. Record each run's CPU time too, user plus system over its whole process tree. When one of a check's runs was under high load, compare that check's runs by it, except where a daemon outside that tree does the work or the run mostly waits. Re-time once, before the next check's clear, a warm run during which the load rose high or whose tests failed on timeouts. A cold run cannot be repeated cold, so mark it with its load instead. Time a hook by invoking the command it runs directly, over the files a typical commit touches, rather than through a commit. Record the line count each check prints when it passes.

Keep the shared working tree, its git index, and the repository's shared git configuration and hooks directory unchanged: snapshot `git status --short`, `git config --local --list`, and the hooks directory's listing at the start, since an install's lifecycle scripts can write hooks or configuration that every worktree shares. Keep scratch files, such as those snapshots and timing logs, in a scratch directory of your own under `$TMPDIR`, and refer to it by absolute path. HEAD stays where it is. Refer to the worktree by absolute path in every command and for every file a command writes, never relative to an earlier `cd`, and join chained steps with `&&`, so a failed step cannot leave the rest running in the shared checkout. Run teardown and verification as their own commands. Give the worktree its own dependency install rather than reaching the shared tree's install by any route: removing a worktree deletes through symlinks, and a redirected suite writes into the shared install. Keep that install's lifecycle scripts from setting up git hooks, such as with `HUSKY=0`, since a linked worktree shares the repository's git configuration. When its own install is not possible, record the local timings as unmeasured. Every runner you start runs in its own process group under a timeout enforced from outside the runner. Each runner starts as the leader of a new process group, so its PID is also its group ID: through `setsid` where it exists, otherwise through `perl -e 'setpgrp(0,0); exec @ARGV or die "exec: $!\n"' <command>`, with the wrapper outermost, around any timeout command. Before teardown, stop the process group of every runner you started. Every server a check starts, such as a daemon, a build server, or a database, runs on an address picked for this measurement alone, such as a socket path, socket name, or port, and confirmed free before the server starts. Every command that reaches that server, its shutdown included, names that address explicitly rather than leaving it to a default or an environment variable, and you stop the server before teardown. Afterward verify that `git worktree list` no longer shows the worktree, that `git status --short`, `git config --local --list`, and the hooks directory's listing match their starting snapshots, that HEAD is still on the branch it started on, and that the shared tree's dependency directory still resolves. Confirm that no process from those groups, and none whose command line names the worktree path, is still running, and report by PID any process you could not stop. When you cannot list processes, report that check as unrun and name those process groups and the worktree path. When the shared state took damage you cannot repair, report it to the user with the exact repair command before continuing.

Write the baseline table and the critical path to a file in your scratch directory.

The step is done when every inventoried step carries a measurement with its source, or a recorded reason it is unmeasured.

## Step 3: Run Speed Analysis Agents

Resolve the absolute path of this skill's directory, the directory of the `SKILL.md` loaded for this run, and use it as `<this skill's directory>` below.

Launch one sub-agent for each surface below that Step 1 left in scope: 6 when the whole project is assessed. Issue their `spawn_agent` calls in one batch, stating the count before emitting it, then collect their results with `wait_agent` until every sub-agent has reported. Do not issue one and await its result before issuing the rest, do not begin the next step on a partial set, and do not relaunch a sub-agent that has not yet reported. Each sub-agent inherits the parent model. Pass every sub-agent the Step 1 inventory, the absolute path of the Step 2 baseline file, the full project root path, and the contended test tiers, named as off-limits. Each sub-agent's prompt instructs it to read `<this skill's directory>/references/speed-reviewer.md` for the lever taxonomy, the guardrails, the saving and effort rubric, and the finding output format before analyzing, and to treat the shared working tree and its git index as read-only — any empirical check runs in an isolated `git worktree` created under `$TMPDIR` and discarded afterward. Every sub-agent's prompt must also direct it to search the repository with a tool that skips gitignored files, such as `git grep --untracked`, and to open or search a gitignored path only when its prompt or a file its prompt directs it to read names it, or when a dependency's installed source is needed to verify a claim, never one holding local configuration or credentials. Each sub-agent keeps the scratch files it writes, such as its starting `git status` snapshot, probes, and logs, in a scratch directory of its own, uniquely named under `$TMPDIR`, and refers to it by absolute path. HEAD stays where it is: read other refs with `git show <ref>:<path>` rather than `git checkout` or `git switch`. Refer to that worktree by absolute path in every command and for every file a command writes, never relative to an earlier `cd`, and join chained steps with `&&`, so a failed step cannot leave the rest running in the shared checkout. Run teardown and verification as their own commands. Give that worktree its own dependency install rather than reaching the shared tree's install by any route: removing a worktree deletes through symlinks, and a redirected suite writes into the shared install. Keep that install's lifecycle scripts from setting up git hooks, such as with `HUSKY=0`, since a linked worktree shares the repository's git configuration. When its own install is not possible, the check is left unrun and reported as such. Every test runner the sub-agent starts, in a worktree or in the shared checkout, runs in its own process group under a timeout enforced from outside the runner. Each runner starts as the leader of a new process group, so its PID is also its group ID: through `setsid` where it exists, otherwise through `perl -e 'setpgrp(0,0); exec @ARGV or die "exec: $!\n"' <command>`, with the wrapper outermost, around any timeout command. Before teardown, the sub-agent stops the process group of every runner it started, since stopping a runner can leave the processes it spawned alive. Every server the sub-agent starts, such as a daemon, a terminal multiplexer, or a database, runs on an address picked for this check alone, such as a socket path, socket name, or port, and confirmed free before the server starts. Every command that reaches that server, its shutdown included, names that address explicitly rather than leaving it to a default or an environment variable, and the sub-agent stops the server before teardown. Afterward the sub-agent verifies that `git worktree list` no longer shows the worktree, that `git status --short` shows what it showed at the start, that HEAD is still on the branch it started on, and that the shared tree's dependency directory still resolves (a destroyed install leaves `git status` unchanged, since it is gitignored). It also confirms that no process from those groups, and none whose command line names the worktree path, if any, is still running, and reports by PID any process it could not stop. When it cannot list processes, it reports that check as unrun and names those process groups and the worktree path, if any. Damage the sub-agent cannot repair is reported with the exact repair command in place of findings. A sub-agent that installs dependencies also snapshots `git config --local --list` and the hooks directory's listing at the start and confirms afterward that both match, since an install's lifecycle scripts can write hooks or configuration that every worktree shares.

- **CI pipeline agent** — triggers, path filters, concurrency, job layout, queue time, the critical path, and CI caches.
- **Build and type-check agent** — compilation, bundling, type checking, incremental and cached builds, and container image builds, wherever they run.
- **Test agent** — test tiers, long-tail files, sleeps and real timeouts, isolation and environment overhead, serialization, shard balance, and retries.
- **Lint, format, and hooks agent** — linters, formatters, dead-code checks, hooks, and checks that run more than once across hooks, scripts, builds, and CI.
- **Dependencies and install agent** — install time, unused and heavy dependencies, lighter replacements, install scripts, and dependency caching.
- **Agent loop agent** — auto-loaded instruction files, targeted check commands, output volume, and checks that hang or wait.

## Step 4: Run `$evaluate-findings` Skill

Aggregate all findings from all sub-agents. Deduplicate findings that surface in more than one sub-agent, such as duplicated work that both the CI pipeline and the build agent flag, keeping the most precise baseline. Run the `$evaluate-findings` skill once on the combined set, naming the absolute path of the Step 2 baseline file, to verify each finding against the code, the configuration, and the baseline, and weed out false positives.

## Step 5: Resolve Escalated Findings

**Skip** when Step 4 assigned no Escalate verdict.

For each finding with an Escalate verdict, output its technical detail as text first: the measured cost, the expected saving, and the fact that forces the choice, such as money spent, a check that would leave the merge path, or a trade-off the project records deliberately. Then use `request_user_input` to state the question as the decision the user owns, offering the report outcomes the finding leaves open:

- **Rank as opportunity** — the finding enters the priority matrix with its recommended change. When the finding carries competing changes, offer each as its own option.
- **Record as accepted cost** — the finding stays out of the priority matrix and is listed with the decision
- **Get a second opinion** — run the `$consult-claude` skill for a second opinion on the choice, then ask again with that answer in hand. Offer it when the choice is costly to reverse (it establishes a pattern others will follow, defines an interface, or commits to a data shape), and whenever no option earns `(Recommended)` with conviction.

Place the strongest option first and append `(Recommended)` to its label. When the choice hinges on budget, product intent, or domain knowledge you lack, say so instead of forcing a pick. Keep the question within three options: when the outcomes exceed that, offer the ones that fit the finding best, with the consultation option among them when it applies, and resolve a freeform answer naming an outcome left out the same way as a selected one.

## Step 6: Rank and Write Report

Leave a finding recorded as an accepted cost in Step 5 out of the Priority Matrix, and list it under Accepted Costs with the decision. Assign each other surviving finding a **saving** and an **effort** per the rubric in [references/speed-reviewer.md](references/speed-reviewer.md). For the findings on the CI critical path, first recompute the wall-clock saving per run in one calculation over the Step 2 runs that path was taken from, in place of each agent's own figure, and rate the saving from the result. Compute each finding's weekly saving as the saving per run times the step's runs per week from Step 2, in the finding's own unit. Within a tier, order findings by weekly wall-clock saved, then by weekly runner minutes saved. Place a finding that saves only output lines, or one in the agent's check loop, whose frequency no history records, by its rubric rating, with its saving per run stated. Sort findings into priority tiers:

- **Quick wins** — high saving, low or medium effort
- **Strategic changes** — high saving, high effort
- **Incremental** — low-to-medium saving, low or medium effort
- **Defer** — low-to-medium saving, high effort

Then recompute each critical-path finding's saving per run with the changes ranked above it applied, and where it shrinks a lot, state beside it what remains.

Record the Step 5 decision beside each escalated finding ranked as an opportunity. When Step 1 kept a previous baseline table, fill the change column from it, matching rows by command, trigger, and any edit they name; otherwise write "first report" in it. Under each surface Step 1 left out of scope, write "Not assessed".

Output the baseline table, the critical path, and the priority matrix as text. Then write `.turbo/development-speed.md` using the template below, replacing any previous report.

### Report Template

```markdown
# Development Speed Assessment

**Date:** <date>
**Scope:** <what was assessed>

## Baseline

CI rows give p50 and p90; local rows give warm and cold. A row timed after an edit names the edit in its Step cell and gives warm alone. The Source cell names a change point's commit with the run count after it, the load average beside a local timing taken under high load, and the CPU time beside every timing of a check that has one.

| Step | Command | Trigger | Where | p50 / warm | p90 / cold | Runner minutes | Output lines | Source | Change since last report |
|---|---|---|---|---|---|---|---|---|---|

**CI critical path:** <the chain of jobs that sets wall-clock, with its p50 and p90, and queue time beside run time>
**Unmeasured:** <steps without a number, each with the reason>

## Priority Matrix

Tiers weigh saving against effort; within a tier, findings run from most weekly wall-clock saved to least, then by runner minutes. Each saving assumes that change alone, so savings do not add up. A critical-path finding whose saving shrinks a lot once the changes ranked above it land also states what remains.

### Quick Wins (high saving, low or medium effort)
| Item | Surface | Lever | Recommended change | Saves per run × runs per week |
|---|---|---|---|---|

### Strategic Changes (high saving, high effort)
| Item | Surface | Lever | Recommended change | Saves per run × runs per week |
|---|---|---|---|---|

### Incremental (low–medium saving, low or medium effort)
| Item | Surface | Lever | Recommended change | Saves per run × runs per week |
|---|---|---|---|---|

### Defer (low–medium saving, high effort)
| Item | Surface | Lever | Recommended change | Saves per run × runs per week |
|---|---|---|---|---|

## Detailed Findings

### CI Pipeline
<findings: location, baseline, expected saving, confidence, saving and effort ratings, recommended change, proof nothing weakens, re-measure command, and the recorded decision for an escalated finding>

### Build and Type Check
<findings>

### Tests
<findings>

### Lint, Format, and Hooks
<findings>

### Dependencies and Install
<findings>

### Agent Loop
<findings>

## Accepted Costs

<findings recorded as accepted, each with the decision>
```

## Step 7: Offer Backlog Capture

**Skip** the question when the Priority Matrix holds no finding.

Use `request_user_input` to ask which findings to track in the backlog:

- **All ranked findings (Recommended)** — every tier of the Priority Matrix becomes backlog entries
- **High saving only** — Quick Wins and Strategic Changes become backlog entries, and the rest stay in the report
- **Keep the report only** — the backlog stays unchanged

On either capture answer, give every chosen finding an entry of its own, so each change lands and is re-measured alone. Have every entry name the report item it covers, its baseline, its re-measure command, and its proof that nothing weakens, so it traces back to `.turbo/development-speed.md`. When the answer chose at least one finding, run the `$backlog` skill once with all of the entries. When `$backlog` wrote at least one entry, tell the user they can run `$turbo:implement-backlog` to work through them.

Then call `update_plan` to mark this step completed and continue with the next step of the active workflow.

## Rules

- Analysis-only: do not modify source code, configuration, or CI, stage files, or commit.
- Trigger no CI run, re-run, or workflow dispatch: measure from existing history.
