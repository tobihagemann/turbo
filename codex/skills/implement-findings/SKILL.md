---
name: implement-findings
description: "Implement evaluated findings: apply the accepted fixes, then close out with full QA, a review of the fixes, or quick QA. Use when the user asks to \"implement findings\" or \"resolve findings\"."
---

# Implement Findings

Apply evaluated findings and close out the change.

## Task Tracking

At the start, use `update_plan` to track each step, restating any remaining steps of a parent workflow alongside them:

1. Run `$code-style` skill
2. Run `$apply-findings` skill
3. Choose the close-out
4. Run `$review-code` skill
5. Run `$evaluate-findings` skill
6. Run `$apply-findings` skill on the review findings
7. Close out the change

## Step 1: Run `$code-style` Skill

Run the `$code-style` skill to load existence, reuse, mirror, and symmetry rules before editing.

## Step 2: Run `$apply-findings` Skill

Capture `git status --short` and run `git stash create`, which snapshots the working tree without changing it and prints nothing when the tree is clean. Then run the `$apply-findings` skill on the evaluated findings.

## Step 3: Choose the Close-Out

If no changes were made, call `update_plan` to mark this step and Steps 4 through 7 completed and continue with the next step of the active workflow.

Use `request_user_input` to choose how to close out the change:

- **Full QA** — run the full review loop and ship
- **Review fixes** — review only the fixes once for correctness, then quick close
- **Quick close** — simplify, run checks, smoke test, and ship

Mark **Full QA** recommended when a fix reworks a design or widens the change past what the findings asked for, such as a pre-existing defect the user chose to fix. Otherwise mark **Review fixes** recommended when any fix changes behavior rather than only tests, comments, naming, or formatting. Otherwise mark **Quick close** recommended.

Unless the user picked **Review fixes**, call `update_plan` to mark Steps 4 through 6 completed.

## Step 4: Run `$review-code` Skill

Run the `$review-code` skill with the `correctness` type, scoped to `git diff <snapshot>` with the snapshot Step 2 captured, or `git diff HEAD` when it printed nothing, plus each untracked file `git status --short` now lists that the capture did not. Supply each finding Step 2 handled as the already-adjudicated list, one line each: the finding, its outcome (an escalated one carries the user's resolution), and the recorded reason.

When the review returns no findings, call `update_plan` to mark Steps 5 and 6 completed.

## Step 5: Run `$evaluate-findings` Skill

Run the `$evaluate-findings` skill on the review findings.

## Step 6: Run `$apply-findings` Skill on the Review Findings

Run the `$apply-findings` skill on the evaluated review findings.

## Step 7: Close Out the Change

When the user picked **Full QA**, run the `$finalize` skill. Otherwise, run the `$quick-finalize` skill.

Then call `update_plan` to mark this step completed and continue with the next step of the active workflow.
