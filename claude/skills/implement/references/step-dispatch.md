# Implement: One Subagent per Step

Hand each Implementation Step of the plan to a subagent, run steps that don't need each other at the same time, and review and merge what each one returns.

## Work Out the Order

Use `TaskCreate` to create a task for each Implementation Step. When the "Make the change" task or a handoff names Implementation Steps to continue from, keep the Implementation Step tasks TaskList already shows, create only the missing ones among those it names, and treat every other Implementation Step as completed.

An Implementation Step builds on the earlier steps its **Builds on** line names. Where a step has no such line, derive it from the plan's text. A step builds on each earlier step whose output it needs before it can be written or checked, such as a symbol, a format, a fixture, or behavior it tests or documents. Reworking the same passage as an earlier step is also a need. Editing the same file is not one by itself, and neither is adding an entry to the same list. Count a doubtful case as a need. When the code contradicts a line, follow the code. Record the result with `TaskUpdate` (`addBlockedBy`).

A step is ready once every step it builds on is completed. Keep up to three steps running while enough are ready. When more are ready than can start, start the one with the longest chain of steps waiting on it first.

Run the steps one at a time when any of these holds:

- `git --version` is below 2.40.
- The project cannot be built or checked from a second checkout.
- Setting up a second checkout takes longer than the steps themselves.

## Decide Where a Step Runs

Steps that run at the same time each work in a copy: a git worktree of the subagent's own, which `isolation: "worktree"` on its Agent call creates.

A step that runs alone works in this checkout. Start no other step until it is completed.

Run a step alone, once every step already started is completed, when a copy cannot hold its work: it writes gitignored files, `.turbo/`, a submodule, or a nested repository, or it changes something outside the checkout.

## Start a Step

Before each spawn, or once for steps that start together, run `step-copy.sh snapshot`. It prints a commit holding this checkout as it stands, uncommitted and untracked files included, and changes nothing. That commit is the step's base. When it fails, clear the cause it names. When that is not possible, run the steps one at a time, and review each by comparing `git diff HEAD` and `git status --short` from before and after it.

Spawn one subagent per step (`model: "opus"`, no `name`). Emit the Agent tool calls for all steps starting together in one assistant message. Handle each report as it arrives while the others keep running, and do not relaunch a subagent that has not yet reported. Each prompt directs its subagent to read `step-implementer.md` by its absolute path, and gives:

- The plan's absolute path and the Implementation Step to implement
- What earlier Implementation Steps changed that this one builds on, and anything they left for it to finish
- The task-specific skills from Step 2 that this Implementation Step's work matches
- The checks it must pass
- A cap on any verification whose count the plan leaves open, such as mutation runs
- For a step with a copy, the base commit and this checkout's absolute path
- For a step with a copy, the checks to leave to this session: each one that needs something only one run at a time can use, such as a shared test database, a fixed port, a virtual machine, or the screen

Record each step's base and agent ID in its task with `TaskUpdate`.

## Settle a Step

When a subagent reports, stop it with `TaskStop` on its agent ID, which also ends any background command it left running; a reply that it is not running needs nothing further. When the step ran in a copy and another step is ready to run in one, start that step now, unless this checkout holds an unresolved conflict or a failing check. Then settle the step that reported. A subagent that ended without a report is settled the same way: its result is whatever it left behind.

### Review the Result

Take the step's result with `step-copy.sh snapshot`. For a step with a copy, pass the copy's path, the folder in `git worktree list` that ends in the agent ID.

For a step with a copy, first confirm that its subagent started from the commit its prompt named. It did not when `git merge-base --is-ancestor <commit> <result>` fails, or when it ended without a report and `git worktree list` no longer shows the copy, since an unchanged one is removed on its own. Then the copy holds nothing to keep: remove what is left of it, and spawn the subagent again with the same commit to start from.

Review `git diff <base> <result>` against the plan. When the step breaks a rule the plan states for the whole change, hold the result to that rule, unless the user chose the step's version, and tell the user where the result departs from the step. For a step that ran alone because a copy cannot hold its work, also review the files its report names directly, since a snapshot leaves them out.

### Settle What Is Open

- Make a small correction in this session. For a step with a copy, make it after the merge.
- Give larger rework, unfinished work, or a block this session can clear, to a new subagent for the same Implementation Step, passing along what the first one reported.
  - **The step has a copy that is not merged:** hand the work on before the merge, so half a step never reaches this checkout. Spawn the new subagent with a copy, name the first result as the commit to start from, review `git diff <first result> <new result>`, and merge the new result against the step's original base.
  - **The step is merged:** start the new subagent like a new step, from a fresh snapshot.
  - **The step ran alone, or a copy cannot hold what is left:** merge the copy if there is one, then start the new subagent like a new step that runs alone.
- Take a block or a deviation that changes what the plan delivers, or a reported conflict between the step and a rule the plan states for the whole change, to the user with `AskUserQuestion`, and carry out the answer through one of the two routes above. When that question turns on how a surface looks or an interaction behaves, and an answer in prose would leave the user guessing, add a **Prototype it first** option and hold the concrete options to three so the question stays within the four-option limit. It runs the `/prototype` skill on that unknown, then asks the question again with the prototype in hand.
- Carry a gap that a later Implementation Step's work closes into that step: name it in that step's prompt, and confirm it closed when reviewing what that step changed. When that step has already started, take one of the first two routes.

### Merge the Copy

Merge a step's copy into this checkout with `step-copy.sh merge <base> <result>`, one step at a time. It changes the working tree and leaves the index alone.

- **Exit 0** — the step is merged.
- **Exit 1** — nothing was written, and each `CONFLICT` line names a path. When both sides' intent settles the conflict, run the merge again with `--markers`, which writes it and still exits 1. Then resolve every `CONFLICT` path, including the ones without markers: a binary file or symlink keeps this checkout's version, and a file one side deleted keeps the other side's. When intent does not settle it, use `AskUserQuestion` to show what each side wants, and land the user's choice the same way.
- **Exit 2** — clear the cause it names, then merge again. For a submodule or nested repository, carry its changes over by hand, undo them in the copy, and merge a new snapshot of the copy.

### Check the Combined Code

Run the checks the prompt named, along with each one left to this session, in this checkout. When several reviewed results are waiting, merge them all first and run their checks once. Install any dependency a step added before running them. Keep the copies of running subagents out of these runs, and disregard a failure from a path inside one. When a check that passed in the copy fails here, the combination causes it. Settle any failure as rework of the merged step it traces to, and keep that step open until the check passes.

### Close the Step

Remove a copy once it is merged or its result is passed on to a new subagent. The subagent's completion notice names the branch. Run `git worktree remove --force <path>` and `git branch -D <branch>` via the Bash tool (`dangerouslyDisableSandbox: true`).

Mark the Implementation Step's task completed once nothing is left open. Go on to Step 4 of SKILL.md only when every Implementation Step's task is completed and no copy is left.

## Check the Context

When Implementation Steps remain, check for a context signal after each one completes. Call the `mcp__turbo__context-level` tool: a reading of 30% or less remaining is one. A request from the user to compact, arriving since the session last compacted, is the other. When the reading is 30% or less and the user has not asked to compact, use `AskUserQuestion` to ask whether to compact before the next Implementation Step: "Handoff, then compact", marked recommended, or keep going in this session.

On "Handoff, then compact", or when the user asked to compact, start no further step and settle every one still running. Then run the `/handoff` skill, or, when this session already wrote a handoff, edit that file. Point its next step at continuing `/implement` Step 3 with the Implementation Steps still open in the plan at its path, one subagent per step as this file directs, naming this file's absolute path. When none is left open, point it at Step 4 of `/implement` instead. Have it name any gap carried into a later Implementation Step. Use `TaskUpdate` to set the "Make the change" task's description to that same next step and leave that task in progress. Then call the `mcp__turbo__compact-and-continue` tool with the handoff's path, and end the turn, telling the user that the session compacts and continues on its own, and that if it does not, they should run `/compact` and then reply "continue".

## Answer the User While Steps Run

When the user asks how a running subagent is doing, take a fresh snapshot of where it works and read its progress from `git diff <base> <snapshot>`. When the user asks to change its course, message it with the SendMessage tool. After a subagent has reported, changes go through the routes under Settle What Is Open.
