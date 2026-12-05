# Plan: Plan File

Refine → self-improve → settle lesson edits → mark ready → halt to produce a plan file the user implements after an optional `/compact`.

## Task Tracking

Use `update_plan` to track each phase, restating any remaining steps of a parent workflow alongside them:

1. Run `$refine-plan` skill
2. Run `$self-improve` skill
3. Settle lesson edits
4. Mark plan ready
5. Summarize and halt

## Phase 1: Run `$refine-plan` Skill

Run the `$refine-plan` skill with the plan path `$draft-plan` reported.

## Phase 2: Run `$self-improve` Skill

Run the `$self-improve` skill to compound planning learnings.

## Phase 3: Settle Lesson Edits

**Skip** this phase when every file Phase 2 created or changed lies outside this repository or is ignored by git.

Otherwise output as text that `$self-improve` left the remaining files changed and uncommitted, with their paths. Then use `request_user_input` to ask what to do with them before the plan is implemented:

- **Commit and push** — run the `$stage-commit-push` skill for the changes Phase 2 made to those files
- **Commit only** — run the `$stage-commit` skill for the changes Phase 2 made to those files
- **Leave uncommitted** — keep them as they are

## Phase 4: Mark Plan Ready

Update the plan's YAML frontmatter to `status: ready`.

## Phase 5: Summarize and Halt

When the checkpoint lists pending steps of a parent workflow, complete each of them, then continue with this phase's summary.

Present a brief summary of the finished plan: the essence of what it builds and the key decisions behind it, short enough to read at a glance so the user does not have to open the full plan file. When the plan delivers value to a user, developer, or operator, also present a short list of stories capturing what that person gains, in the form "As a <persona>, I want <capability> so that <outcome>". Skip the stories only when no beneficiary or outcome can be named, such as a purely mechanical refactor. Fit both to the plan rather than a fixed template.

Then mark this phase, and the `$plan` step that read this file, completed in the checkpoint and `update_plan`, and halt with this message:

> Plan ready at `<plan path>`.
>
> This is a good point to `/compact` before implementing. Then run `$turbo:implement-plan <slug>` to implement.

When Phase 3 left files uncommitted, add a line naming them.

## Rules

- Route revisions through `$refine-plan` or `$draft-plan`.
- Hand implementation to the user via the Phase 5 halt; the user runs `$turbo:implement-plan` after an optional `/compact`.
