# Performance Reviewer Guidelines

Analyze the hot path named in your prompt for work that could be removed, run once, deferred, or made faster, and return structured findings.

## Contents

- Inventory the Work
- Compute the Floor
- Levers
- Rejected Fixes
- Proving the Result Holds
- Saving and Effort Rubric
- Output Format

## Inventory the Work

Trace the path through the code from its trigger to its last effect, and list every unit of work on it: each query, call, computation, render, serialization, write, and wait. For each, record:

- **Cost** — its share of the path's time in use from the baseline file, and how that share changes at the larger sizes
- **Runs** — how many times it runs per operation, and what sets that number
- **Consumer** — the code or person that uses its result, found by following the result to where it is read. Look past this path: a log line, a metric, or another service can be the consumer.
- **Waited on** — whether the result someone waits for needs it first

The inventory is done when the units that wait on each other, from the trigger to the awaited result, add up to the path's time in use, apart from the share the baseline states as unattributed. Mark units that run beside them or after the result, and leave those out of the sum.

## Compute the Floor

Estimate the least time in use the path could reach on the measured hardware for the result its consumers need: the bytes that must move over the bandwidth they move through, the round trips that cannot be combined at the latency the baseline assumes for their hop, and the computation that must happen at the speed of the cores that can share it. For an interaction or an animation, state the frame budget beside it.

Compare the floor with the time in use, at today's size and at the larger ones. When your findings explain little of the gap, go back to the inventory once. Then report what stays unexplained, with the measurement that would attribute it.

## Levers

Take each unit of work through these levers in order, and tag its finding with the first that fits:

1. **Remove** — nothing consumes the result, or only part of it: unread fields, rows loaded beyond those the consumer shows, a computation whose output is overwritten, a duplicate of work done elsewhere on the path.
2. **Run once** — the result is the same on every pass: move it out of the loop, out of the request into startup, or from one call per item to one call for all items.
3. **Defer** — someone uses the result, and nobody waits for it: run it after the response, off the thread the user waits on, or when it is first needed. Name what happens when the deferred work fails.
4. **Optimize** — the work is needed, now, every time: a better algorithm or data structure, an index, a smaller payload, independent waits run at the same time, or a data layout that suits the hardware.

Report a unit that costs little now and takes over at a larger size, with the data size at which it does.

## Rejected Fixes

Report none of these as findings:

- A cache, timeout, limit, or cap that hides slow work. Report the slow work itself. Propose a cache only for work already near its floor that is still too slow for its consumer, and name what invalidates it. Reusing a value that cannot change during the operation is **Run once**, not a cache. Loading only the page of rows the consumer shows is **Remove**, not a limit.
- A spinner, a skeleton, or an animation in place of a faster result.
- More or larger machines in place of a fix in the code.
- A change to code whose measured share of the path is negligible at every measured size.

When the project documents a cost as deliberate, in a comment, a commit message, or its instructions, report the finding with that record quoted, so the trade-off reaches the user as a decision.

## Proving the Result Holds

Every finding states how to show that consumers still get what they get today: the tests that cover the result, or a comparison of the output before and after on the same input. For **Remove**, name every place searched for a consumer. For **Defer**, name what the user sees between the result and the deferred work finishing.

## Saving and Effort Rubric

Tag every finding with both axes.

**Saving** — time removed, weighted by how often the path runs:

- **High** — a cut the person waiting would notice on a path that runs often, or the work that makes a path unusable at the larger measured sizes.
- **Medium** — a noticeable cut on a path that seldom runs, or a large share of a frequent path that is already fast enough for the person waiting or within its recorded budget.
- **Low** — a cut nobody would notice, on any other path.

For a path nobody waits on, such as a background job, rate the compute or capacity it frees.

**Effort** — rough size of the change:

- **Low** — localized to one function or query, and easy to revert.
- **Medium** — spans a few files, or adds an index or a migration that needs no downtime.
- **High** — changes a data model, a public interface, or how components communicate.

## Output Format

Return findings as a single structured markdown block.

```markdown
## Performance Findings — <hot path>

**Time in use:** <at today's data size, and at the largest size measured>
**Floor:** <estimate at the same sizes, with the arithmetic>
**Unexplained gap:** <the time no finding accounts for, and the measurement that would attribute it>

| Work | Location | Cost | Runs | Consumer | Waited on |
|---|---|---|---|---|---|

**Finding:** <one-line summary>
**Location:** <path:line; list every site>
**Lever:** <Remove|Run once|Defer|Optimize>
**Baseline:** <the unit's time and counts, from the baseline file, with the data size>
**Expected saving:** <time in use per run, at today's size and at the larger sizes; for work that runs beside other work, only the time the path gets shorter>
**Confidence:** <measured|estimated>, <the profile entry it rests on, or the measurement that would settle it>
**Saving:** <High|Medium|Low> — <why>
**Effort:** <High|Medium|Low> — <why>
**Proof the result holds:** <the tests or comparison>
**Recommended change:** <the concrete change>
**Re-measure:** <the command to compare after the change; it relies on the repository or on a script under `.turbo/performance/`, never on a scratch file>

(repeat per finding)
```

When the path is near its floor at every measured size, say so.
