---
name: assess-performance
description: "Measure where the running product spends time on its hot paths and as data grows, and rank fixes. Use when the user asks to \"assess performance\", \"find what makes the app slow\", or \"will this scale\"."
---

# Assess Performance

Measure the paths where someone waits on the running product, and rank the fixes. Analysis-only. Writes `.turbo/performance.md`.

## Task Tracking

At the start, use `update_plan` to track each phase, restating any remaining steps of a parent workflow alongside them:

1. Choose hot paths
2. Run `$test-run-rules` skill
3. Measure baselines
4. Run performance analysis agents
5. Run `$evaluate-findings` skill
6. Resolve escalated findings
7. Rank and write report
8. Offer backlog capture

## Step 1: Choose Hot Paths

A hot path is one operation of the running product, from its trigger to the result someone waits for or the capacity it uses up: a request, a screen load, an interaction, a command, startup, a background job, or a library call.

When the project has nothing to run or call, present this message: "No running product to measure." Then call `update_plan` to mark this invocation's steps completed and continue with the next step of the active workflow.

Collect candidates from:

- Entry points in the code: routes, screens, commands, jobs, event handlers, and public API
- Existing benchmarks, performance tests, and performance budgets
- Usage and timing data the project records, such as analytics, traces, or slow-query logs, read through access this session already has
- Issues, backlog entries, and code comments that call something slow
- `.turbo/performance.md` from an earlier run

Output the candidates as a numbered table: the operation, who waits on it, how often it runs, and the input that makes it slower as it grows, with that input's size today. Give the source of each frequency and size, or mark it "assumed".

When `$ARGUMENTS` names a data size or load, use it as the growth target in Step 3. When it names an area or an operation, collect only the candidates in it, take those that run most often or grow fastest, and skip the question. Otherwise use `request_user_input` to ask which to measure:

- **Most used, fastest growing (Recommended)** — the candidates that run most often or grow fastest, by name
- **Every candidate** — covers everything in the table and takes longer

## Step 2: Run `$test-run-rules` Skill

Run the `$test-run-rules` skill to load the rules for launching, isolating, and cleaning up the running product. Treat each hot path as a scenario. Record one the rules leave blocked or inconclusive, or whose instance fails to start, as unmeasured with the reason, and go on with the others.

Where the rules have a run use a stub, a blocked endpoint, or fixture data with nothing to act on, name the work it replaces beside the path's timing, and give a stub the delay the real service is recorded or assumed to have.

## Step 3: Measure Baselines

Measure only instances this run started. Put no load on a shared or production environment.

**Setup.** Build with the release optimizations and the endpoints of an instance this run started. When an endpoint is fixed at build time, set it in a copy of the working tree under the run's scratch directory. Fill the instance with data of today's size and a realistic shape, and let the store finish its own upkeep after loading, such as statistics and indexes. When users run the product on slower hardware than this machine, measure on such a device where one is connected, or slow the processor down where a tool can. Otherwise mark the timings as faster than users see and rank on counts.

**Timing.** Measure one path at a time with nothing else running and no profiler, query log, or instrumentation attached. Before each repeat, restore the state the path starts from, its caches included when users meet them empty. Repeat each at least 20 times and record the p50 and p95. Run a path too slow for that as often as a stated time budget allows, and give the slowest run in place of the p95. Where users meet a first run, such as startup or a first load, record it as a row of its own. Record the load average beside each timing, and mark timings taken while it was high relative to the core count.

**Counts.** Record the queries, network round trips, bytes moved, rows read, renders, allocations, or whichever of these apply.

**Time in use.** A local instance hides network latency. For each hop that is local here and remote in use, such as user to server or server to database, multiply the round trips that wait on each other by a latency assumed for that hop. Record the p50 plus that sum as the path's time in use, and name the assumptions.

**Attribution.** Profile each path and split its wall-clock across the work it does, waiting included. Profile from outside the code, through a profiler, runtime flags, or query logs, and when that cannot attribute the time, through instrumentation in a copy of the working tree under the run's scratch directory. State the share left unattributed.

**Growth.** For each path whose work depends on data size or concurrent load, measure at the growth target. Without one, measure at about 10 and 100 times today's size. Run each under a timeout, and record a run that hits it as at least that long. Record how much the time grew beside how much the input grew. Profile and count again at the largest size that finishes, to show which work takes over. For concurrent load, record the throughput and what saturated first, and when that is the load generator or this machine, report it as the limit of the measurement.

Keep the earlier `.turbo/performance.md`, when there is one, for Step 7. Save each script and data generator a later re-measurement needs under `.turbo/performance/`. Inside a linked worktree, write these and the report under the main checkout's root, where the backlog lives. Write the baseline table, the attribution per path, and the paths to the raw profiles to a baseline file in the run's scratch directory.

The step is done when every chosen path carries timings, counts, an attribution, and a growth result or the reason it has none, or is recorded as unmeasured with the reason. When every path is unmeasured, clean up everything this run started, then skip to Step 7 and write the report with the reasons.

## Step 4: Run Performance Analysis Agents

Resolve the absolute path of this skill's directory, the directory of the `SKILL.md` loaded for this run, and use it as `<this skill's directory>` below.

Launch one sub-agent per measured hot path. Issue their `spawn_agent` calls in one batch, stating the count before emitting it, then collect their results with `wait_agent` until every sub-agent has reported. Do not issue one and await its result before issuing the rest, do not begin the next step on a partial set, and do not relaunch a sub-agent that has not yet reported. Each sub-agent inherits the parent model.

Pass every sub-agent its hot path, the absolute path of the baseline file, and the full project root path. Each sub-agent's prompt instructs it to read `<this skill's directory>/references/performance-reviewer.md` for the work inventory, the levers, the rubric, and the output format before analyzing. Every sub-agent's prompt must also direct it to:

- Treat the shared working tree and its git index as read-only, leave HEAD where it is, and read other refs with `git show <ref>:<path>`.
- Work from the code, the baseline file, and the profiles, and start no app, build, test, or benchmark. When a finding needs a number the baseline lacks, name the measurement in the finding.
- Keep any scratch files in a directory of its own, uniquely named under `$TMPDIR`, and refer to it by absolute path.
- Search the repository with a tool that skips gitignored files, such as `git grep --untracked`, and open or search a gitignored path only when its prompt or a file its prompt directs it to read names it, or when a dependency's installed source is needed to verify a claim, never one holding local configuration or credentials.

Once every sub-agent has reported, take the measurements their findings name, one at a time under the Step 3 rules, and update those findings.

## Step 5: Run `$evaluate-findings` Skill

Aggregate the findings from all sub-agents. Merge findings on code that several hot paths share into one, listing its saving on each path. Run the `$evaluate-findings` skill once on the combined set, naming the chosen hot paths as the scope, existing code included, and the absolute path of the baseline file, to verify each finding against the code and the baseline and weed out false positives. Then clean up everything this run started.

## Step 6: Resolve Escalated Findings

**Skip** when Step 5 assigned no Escalate verdict.

For each finding with an Escalate verdict, output its technical detail as text first: the measured cost, the expected saving, and the fact that forces the choice, such as a result that would arrive later or a trade-off the project records deliberately. Then use `request_user_input` to state the question as the decision the user owns, offering the report outcomes the finding leaves open:

- **Rank as opportunity** — the finding enters the priority matrix with its recommended change. When the finding carries competing changes, offer each as its own option.
- **Record as accepted cost** — the finding stays out of the priority matrix and is listed with the decision
- **Get a second opinion** — run the `$consult-claude` skill for a second opinion on the choice, then ask again with that answer in hand. Offer it when the choice is costly to reverse (it establishes a pattern others will follow, defines an interface, or commits to a data shape), and whenever no option earns `(Recommended)` with conviction.

Place the strongest option first and append `(Recommended)` to its label. When the choice hinges on product intent or domain knowledge you lack, say so instead of forcing a pick. Keep the question within three options: when the outcomes exceed that, offer the ones that fit the finding best, with the consultation option among them when it applies, and resolve a freeform answer naming an outcome left out the same way as a selected one.

## Step 7: Rank and Write Report

Leave a finding recorded as an accepted cost in Step 6 out of the Priority Matrix, and list it under Accepted Costs with the decision. Assign each other surviving finding a **saving** and an **effort** per the rubric in [references/performance-reviewer.md](references/performance-reviewer.md). Sort findings into priority tiers:

- **Quick wins** — high saving, low or medium effort
- **Strategic changes** — high saving, high effort
- **Incremental** — low-to-medium saving, low or medium effort
- **Defer** — low-to-medium saving, high effort

Within a tier, put findings on paths someone waits on first. Then order by time saved per run times how often the path runs, summed over the paths a finding covers. Use the saving at the growth target when the user named one. Record the Step 6 decision beside each escalated finding ranked as an opportunity.

Fill the change column from the earlier report, matching rows by hot path and data size. Compare timings only when the setup matches, and counts otherwise. Without an earlier row, write "first report" in it. Carry over the baseline rows, findings, and accepted costs of hot paths this run did not measure, each with the date it was measured.

Output the baseline table and the priority matrix as text. Then write `.turbo/performance.md` using the template below, replacing any previous report.

### Report Template

```markdown
# Performance Assessment

**Date:** <date>
**Scope:** <the hot paths assessed, how they were chosen, and the candidates left out>
**Setup:** <machine, build configuration, data size with its source, assumed latency per hop, and work that stubs or blocked endpoints replaced>

## Baseline

Time in use is the p50 plus the network latency users have and this setup hides. The floor is the least time in use the path could reach on this hardware for the result its consumers need. Figures marked "assumed" have no source.

| Hot path | Who waits | Runs per day | Data size | p50 | p95 | Time in use | Floor | Counts | Growth | Measured | Change since last report |
|---|---|---|---|---|---|---|---|---|---|---|---|

**Unmeasured:** <paths without a number, each with the reason>

## Priority Matrix

Each saving assumes that change alone, so savings do not add up. Each names the data size it holds for.

### Quick Wins (high saving, low or medium effort)
| Item | Hot path | Lever | Recommended change | Saves per run |
|---|---|---|---|---|

### Strategic Changes (high saving, high effort)
| Item | Hot path | Lever | Recommended change | Saves per run |
|---|---|---|---|---|

### Incremental (low–medium saving, low or medium effort)
| Item | Hot path | Lever | Recommended change | Saves per run |
|---|---|---|---|---|

### Defer (low–medium saving, high effort)
| Item | Hot path | Lever | Recommended change | Saves per run |
|---|---|---|---|---|

## Detailed Findings

### <Hot path>

<its work inventory, how its floor was computed, and its findings: location, lever, baseline, expected saving, confidence, saving and effort ratings, recommended change, proof the result holds, re-measure command, and the recorded decision for an escalated finding>

## Accepted Costs

<findings recorded as accepted, each with the decision>
```

## Step 8: Offer Backlog Capture

**Skip** the question when the Priority Matrix holds no finding.

Use `request_user_input` to ask which findings to track in the backlog:

- **All ranked findings (Recommended)** — every tier of the Priority Matrix becomes backlog entries
- **High saving only** — Quick Wins and Strategic Changes become backlog entries, and the rest stay in the report
- **Keep the report only** — the backlog stays unchanged

On either capture answer, give every chosen finding an entry of its own, so each change lands and is re-measured alone. Have every entry name the report item it covers, its baseline, its re-measure command, and its proof that the result holds, so it traces back to `.turbo/performance.md`, and state that the change stays only when the re-measurement shows the gain. When the answer chose at least one finding, run the `$backlog` skill once with all of the entries. When `$backlog` wrote at least one entry, tell the user they can run `$turbo:implement-backlog` to work through them.

Then call `update_plan` to mark this step completed and continue with the next step of the active workflow.

## Rules

- Analysis-only: do not modify source code or configuration, stage files, or commit.
