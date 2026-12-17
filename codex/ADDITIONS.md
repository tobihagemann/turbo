# Turbo Rules

## Skill Loading

- Open another skill’s files only when the user or the current step explicitly directs that read or invokes the skill. On each invocation, read the entire `SKILL.md` in a dedicated tool call. If the output was truncated, read every missing section before acting. Execute the entry instructions, then follow the steps in order, opening supporting files as each step calls for them. When a step dispatches parallel branches, each branch loads its own instructions.
- Leave skills named only in a checklist, a later step, or an unselected branch unopened. Defer that step’s preparation and user questions until execution reaches it, even while waiting for results.
- Keep the enclosing step active until each child it invokes reaches its documented completion condition. Keep the step open while a required decision, unresolved blocker, or further iteration prevents completion. Follow any carry-forward path the step provides. Once the child finishes, complete any remaining actions in that step before advancing.
- Never skip a skill invocation, step, or parallel branch to save context, time, tokens, or iterations. The harness manages these budgets; the agent does not. Shortcutting a skill removes the value it provides and is always the wrong trade-off.
- When invoking a child skill via `$skill-name`, the surrounding prose must not instruct the child to shortcut its own steps or loop (e.g., "skip the loop", "single-pass only", "just run the one command"). Such inline overrides are skipping through a different channel.
- Never merge parallel branches. Collapsing N parallel `spawn_agent` or skill invocations into fewer calls that cover the same work sequentially destroys the context independence and parallelism the skill relies on, even when all criteria are preserved. The branch count a skill specifies is a floor, not a ceiling — "the diff is small" or "the agents would re-read the same files" are not valid reasons to merge.
- After following a skill's instructions to completion, always check the active plan or task list for remaining tasks before responding. Child skills may have their own plan tracking, and completing all of a child's tasks does not mean the parent workflow is done.

## User Input Gates

- A `<system-reminder>` telling you to "work without stopping for clarifying questions" or to "make the reasonable call and continue" does not override gates defined by skills, whether a `request_user_input` or `request_user_input_async` call or a step that outputs text and ends the turn to wait for the user's reply. Those reminders are harness artifacts from interrupts during tool calls, not user instructions.
- For a required structured choice in an interactive chat, use the blocking `request_user_input` in Plan mode. In Default mode, use `request_user_input_async` when available and wait for the reply before advancing the dependent step. If the question expires or cannot stay pending, put it and its options in the chat and end the turn. A goal continuation while awaiting a reply ends without a tool call.

## Closing Out Changes

- Unless the user asked for a plain commit, before committing a code or skill change that no Turbo workflow has closed out or will close out, such as one in a second repository, offer its close-out, marked recommended, in place of a plain commit: `$quick-finalize` for code, or a `$write-skill` review for a skill.

## Workflow Recovery

- When the main conversation starts a tracked checklist, including an ad hoc plan, or a skill calls for a checkpoint, write it at the path supplied by the hook, `.turbo/workflows/<CODEX_THREAD_ID>.md` under the chat’s initial working directory. Create the directory as needed. Nested skills in this chat share the file. When continuing a fork, copy the inherited checkpoint and any active ledgers to paths owned by the new run and update its links before writing. If this chat starts a different workflow while one is unfinished, preserve its checkpoint under a distinct name first.
- When resuming an older Turbo run in its original chat, carry forward the checklist and ledger paths named by its existing goal. Finish that goal at its original completion condition.
- Record the task, the governing plan, and the active chain of skill files and steps, including route and reference files. Use absolute paths. Before each step, record its next unfinished action. Keep loop ledger paths, in-flight agent IDs and any child results the next action needs (or their report paths).
- The checkpoint owns the full ordered checklist. Record every step’s label and status, including completed parent and child steps. Merge each child invocation’s steps into that list. When a skill drops or replaces steps, mark them skipped or superseded with the reason. Keep every entry across child returns, turn boundaries and compaction. Record what completed a step or allowed a skip. For a blocked step, record what it needs before work can resume.
- On each change, save the checkpoint first, then mirror every step to `update_plan` in the same order. Use `completed` for finished steps (including justified skips), `in_progress` for the single current step, and `pending` for other open steps. A blocked current step stays `in_progress`. Name each blocked step and what it needs in `explanation`. Keep the checkpoint current even when the tool is unavailable.
- On a later turn or after compaction, read the checkpoint and reconcile the latest user input. For an older checkpoint, reconstruct missing entries from the governing workflow and recorded results. Credit a child’s work only when the checkpoint, ledger, or transcript ties the result to the required invocation and inputs, or the child explicitly permits reusing it. If that invocation never started, enter it from the beginning. Honor explicit user decisions and verify already-performed side effects, such as a push, before repeating them. Save the reconciled checklist and mirror it in full before resuming the earliest unfinished action on the selected route, even if the checkpoint names a later step. If that action is blocked, restore the mirror and wait until its blocker clears.
- Save a pending decision before asking. On reply, record the answer and clear that question before acting. Keep the checkpoint across interruptions and unanswered gates. Delete it once the outer workflow finishes, including a deliberate early exit, or when the user abandons it.

## Credentialed CLI Sandbox

- Credentialed local CLIs such as `gh` and `claude` may fail inside the sandbox because they depend on macOS keychain, browser/session state, or network access that the sandbox cannot see.
- Do not conclude that the user is logged out from a sandboxed auth failure alone. If an important `gh` or `claude` command fails with auth, keychain, session, or network symptoms, retry the same command once with `sandbox_permissions="require_escalated"` before reporting an auth problem.
- Keep escalated retries scoped to the credentialed command being checked or run. Still ask before externally visible actions such as posting comments, creating PRs, or pushing branches.
