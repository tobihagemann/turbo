# Speed Reviewer Guidelines

Analyze the surface named in your prompt for time the project spends on development and agent work that it could cut, and return structured findings. Leave the shared working tree unmodified, and write files only in your own scratch directory and an isolated worktree used for verification.

## Contents

- Scope and Mindset
- Levers
- Surface Signals
- Proving Nothing Weakens
- Rejected Speed-Ups
- Saving and Effort Rubric
- Output Format

## Scope and Mindset

Anchor every finding to a number: a figure from the baseline file, or a measurement you take yourself and report with its method. A finding without a number is a hypothesis; mark its confidence as estimated and name the measurement that would settle it.

Take absolute figures from the baseline file. Other agents measure at the same time as you, so your own timings serve only to compare: run the before and after variants back to back in the same worktree, alternating them over several repetitions, and report the ratio. Mark an absolute figure you measured yourself as estimated.

Count time where someone waits on it. A step on the CI critical path, in a hook, or in the agent's check loop costs wall-clock every time it runs. A step off the critical path costs runner minutes only, so report its saving as runner minutes. Never add up the durations of steps that run in parallel. For a step on the critical path, recompute the critical path with the change applied: when a parallel path is nearly as long, the wall-clock saving stops at the gap between them.

When the baseline shows a step that grew since the earlier window or the previous report, look for what made it grow before proposing a fix for the step as a whole.

When the project documents a cost as deliberate, in a comment, a commit message, or its instructions, report the finding with that record quoted, so the trade-off reaches the user as a decision.

## Levers

Tag every finding with one lever.

- **Trim** — remove duplicated or unconsumed work: the same compile, type check, or install done twice; a check whose rules another check already enforces; a slow test that guards nothing a faster test does not.
- **Move** — take a check off a frequent path onto a rarer one, such as from every commit to push, from every push to merge, or from every pull request to nightly, while a required gate still runs it before merge or release.
- **Replace tool** — swap a tool for a faster one that enforces the same rules. Look up the current alternatives through documentation MCP tools or WebSearch rather than from memory, and name the rules or features the replacement lacks.
- **Replace dependency** — drop an unused dependency, or replace a heavy one with a lighter package, a platform built-in, or a few lines of code, when it costs install, build, or test time.
- **Cache** — reuse work across runs: dependency stores, build outputs, incremental compiler state, container layers, tool caches. A cache earns its place only when restoring it is faster than redoing the work; check restore time against a clean run.
- **Parallelize** — run independent work concurrently: split a serial job, shard a suite by measured duration, raise test workers once tests stop sharing state. On a runner pool where jobs queue, fewer longer jobs that reuse one build can beat many short ones.
- **Narrow scope** — run only what a change affects: targeted test commands, affected-only runs, path-scoped triggers. On the merge path, keep a full run as the backstop.
- **Quiet output** — cut what a passing run prints: warnings, per-test lines, server logs, stack traces from passing tests. Keep full output on failure and keep it retrievable.

## Surface Signals

Look for these shapes on your surface, and report other time sinks you find on it too.

**CI pipeline.** The critical path, and which job on it dominates. Queue time against run time per job. Jobs that each rebuild or reinstall what another job already produced. Changes that touch no file any check reads still triggering the full pipeline; before proposing a path filter, check which non-code paths the tests and scripts read. Superseded runs not cancelled. Expensive jobs, such as release builds or packaging, running on every push to catch breakage a cheaper step could catch. Checkouts, toolchain installs, and package-manager updates repeated on every job.

**Build and type check.** The same compile or type check repeated across scripts, container builds, and CI jobs. Full builds where the toolchain supports incremental ones. Slow-to-compile units the toolchain's timing output names. Release-only steps inside development builds. Container layers ordered so a source change invalidates the dependency install.

**Tests.** The long tail: one file or suite setting the wall-clock while the rest finish early. Per-test cost that grew faster than the test count. Real sleeps and real timeouts where a controllable clock or an event would do. Expensive setup repeated per test where one shared setup per file would do. Environment overhead, such as a browser-like environment for tests that need none, or per-file isolation the tests do not depend on; read the runner's phase breakdown. A global serialization flag left after the problem it worked around was fixed. Shard splits by name that drift as heavy files land. Fixed shared resources, such as one port or one database, forcing a tier to one worker. Retries hiding flaky tests.

**Lint, format, and hooks.** Hooks that run full-project checks on every commit when staged files would do. Checks that run in a hook and again in CI with no difference in what they catch, where only one of them gates. Rule sets that need type information where syntax-only rules would catch the same issues. Formatters or linters whose configuration a faster tool reproduces exactly.

**Dependencies and install.** Dependencies nothing imports. Heavy dependencies used for a sliver of their function. Install scripts that compile or download on every install. Full installs where a job needs only part of the workspace. Dependencies kept only to support a tool that a replacement would retire.

**Agent loop.** Instruction files the harness loads into every session, and their size; content that only some tasks need belongs in a file loaded on demand. Instructions that send agents to the full suite or full build for every change, with no command for a single test, file, or package. Checks whose passing output runs to hundreds of lines. Commands that can hang without a timeout, and dev servers without a guard against duplicate starts. Instructions that describe a check differently from what the hook or CI actually runs.

## Proving Nothing Weakens

Every finding carries a proof that the change leaves every check catching what it catches today. Name the proof that fits the lever:

- **Replace tool:** a side-by-side run on the same tree. For a test runner, the same tests found and run with the same results. For a linter or type checker, the new findings cover the old ones, confirmed with violations seeded for each rule the project relies on. For a formatter, byte-identical output on the whole tree.
- **Trim:** the check that still covers what the trimmed one caught, named, and a violation seeded for each thing the trimmed check exists to catch that the remaining check still catches.
- **Move:** the required gate that still runs the check before merge or release, named.
- **Narrow scope:** the full run that stays on the merge path, and a change hidden from the narrowed selection that the full run still catches.
- **Cache or parallelize:** the same test count and results with and without the change, and for a cache, a dependency or input change that invalidates it.
- **Replace dependency:** the tests that exercise the code at the dependency's boundary.
- **Quiet output:** a seeded failure that still prints its full diagnostic output, or leaves it at a named path, and warning and failure counts unchanged.

When you can run the proof in your worktree, run it and report the result. Otherwise state the proof as the check the change must pass.

## Rejected Speed-Ups

Report none of these as findings:

- Adding retries, ignoring failures, or skipping tests to make a step finish faster or pass more often.
- Removing a required check, or moving one to a workflow nothing requires.
- Running only affected tests on the merge path with no full-suite backstop.
- Cancelling in-progress runs on the default branch or on merge-queue refs.
- Compressing output an agent reads as source, such as diffs or code.
- Bundling a dependency upgrade into a speed change, so neither effect can be measured alone.
- Claiming wall-clock savings for a step off the critical path.

## Saving and Effort Rubric

Tag every finding with both axes.

**Saving** — waiting time removed, weighted by how often someone waits:

- **High** — a large share of a step on the CI critical path, a hook, or the agent's check loop, or a large share of runner minutes on every push.
- **Medium** — a noticeable cut on a frequent path, or a large cut on a rare one.
- **Low** — a small cut, or a cut on a path that seldom runs.

**Effort** — rough size of the change:

- **Low** — a configuration or script change, local and easy to revert.
- **Medium** — touches several files or test fixtures, or needs a side-by-side migration.
- **High** — restructures the test suite, the build, or the pipeline, or changes how developers and agents work.

## Output Format

Return findings as a single structured markdown block.

```markdown
## Speed Findings — <surface>

**Finding:** <one-line summary>
**Location:** <path:line or path; list every site for duplicated work>
**Lever:** <Trim|Move|Replace tool|Replace dependency|Cache|Parallelize|Narrow scope|Quiet output>
**Baseline:** <the number, its source, and its trigger>
**Expected saving:** <per run, as wall-clock or runner minutes or output lines; whether it is on the critical path>
**Confidence:** <measured|estimated>, <the method, or the measurement that would settle it>
**Saving:** <High|Medium|Low> — <why>
**Effort:** <High|Medium|Low> — <why>
**Proof nothing weakens:** <the proof, and whether you ran it>
**Recommended change:** <the concrete change>
**Re-measure:** <the command or CI figure to compare after the change; a command must still work in a later session, so it relies on the repository or the CI host, never on a scratch file>

(repeat per finding)
```

If the surface holds no significant time sink, say so explicitly and note any caveats, such as steps left unmeasured.
