---
name: ship
description: "Group the changes for review and ship them together or, with approval, separately. Use when the user asks to \"ship\", \"ship it\", \"ship changes\", \"commit push and PR\", or \"ship this\"."
---

# Ship

## Task Tracking

At the start, use `update_plan` to track each step, restating any remaining steps of a parent workflow alongside them:

1. Choose how to group the changes
2. Prepare an approved split
3. Run the selected shipping skill

## Step 1: Choose How to Group the Changes

Read `git status --short` and `git diff --cached`. Include relevant unstaged edits and untracked files in the analysis, inspecting their contents so the groups cover what will actually ship. Respect any scope the user set, including a request to ship only staged changes. If the scope is empty, report that there is nothing to ship, use `update_plan` to close this run’s steps and continue the active workflow.

Group changes by what someone can understand, test, and revert together. A feature and its tests can form one unit across several directories.

For one cohesive unit, briefly identify it and select `$ship-together`.

For several units, output an ordered list with each group's purpose, files, any shared-file hunks, and dependencies. Honor an explicit choice to ship together or to split up, or an already approved split. Without one, decide whether to split them up or ship them together. Go on with that choice without asking, and treat the groups of a split as approved: the selected shipping skill names them in its question and takes the other choice as an answer. When the grouping is uncertain or costly to reverse, use `request_user_input` instead to offer **Split up**, **Ship together**, and **Get a second opinion**, putting the stronger of the first two first. On **Get a second opinion**, run the `$consult-claude` skill on the proposed grouping, then settle the choice with the user. Leave the route pending until the user chooses.

## Step 2: Prepare an Approved Split

For a split only, compare the full staged diff with the approved groups, including hunks in shared files. If unrelated edits are already staged, leave the index intact and pause for the user to resolve the mismatch. Run the `$stage` skill for only the approved paths and hunks still missing. Verify the full staged diff again. Correct any over-staging from this step while preserving pre-existing staged edits and working-tree content. Proceed only when the index contains exactly the approved changes.

## Step 3: Run the Selected Shipping Skill

- **Ship together** — run the `$ship-together` skill with the identified scope, and with the ordered group list when Step 1 chose to keep several units together.
- **Split up** — run the `$split-and-ship` skill with the approved, ordered group list.

The selected skill owns the commit, push, branch, and PR decisions. Carry its outcome forward, including any pending PR or unshipped group.

Then call `update_plan` to mark this step completed and continue with the next step of the active workflow.
