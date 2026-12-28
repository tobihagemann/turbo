# Subagent Wrapping

If you are a subagent invoking `/peer-review`, follow these guardrails. They cover the subagent return contract; the codex run mechanics (timeout, force-background recovery, the `Monitor` ban) live in `/codex-exec`.

## Guardrails

1. **Wait synchronously, in this turn.** Do not return until codex's complete output is in hand, then forward it verbatim. If codex was force-backgrounded, `Read` its `-o` file repeatedly within this same turn until content appears there. On the fresh path `/codex-exec` requires, an empty file means the run is still going rather than that it returned nothing. You are not re-invoked by the completion `<task-notification>` after you return, so you cannot end your turn to wait for it. If you truly cannot finish in-turn, surface the task ID and cause verbatim and request the parent resume you via `SendMessage` once codex completes.
2. **Treat as peer-review failure** (not as a successful empty result): premature return before codex completes, `"Waiting for codex to finish"` text, empty output, partial output (missing dimensions in a multi-dimension fan-out), a dimension codex declined even when it gave it a verdict, a background ID returned in place of findings, or off-topic output that addresses code, files, or topics outside the reviewed material instead of the requested findings.
3. **Report the failure cause specifically** (usage limit, timeout, force-background without recovery, error message) when applicable.

## Failure Reporting

`/peer-review` Step 4 specifies an `AskUserQuestion` gate for failure modes. You cannot reach the user. If codex declined a dimension or a content-safety block ended the run, make the runs Step 4 calls for yourself, in this turn, then emit Step 4's uncovered notice verbatim when it applies, quoting what codex declined or was blocked from. If codex returned partial output for any other reason, emit Step 4's "Incomplete output" notice verbatim and name what is missing. If codex returned nothing, failed, or returned off-topic output for any other reason, emit Step 4's "No output / codex failed" notice verbatim. Do not synthesize an empty no-finding peer review.
