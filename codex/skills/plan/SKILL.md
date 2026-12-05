---
name: plan
description: "Universal planning entry: assess the task, settle its shape, then implement it or write a plan file. Use when the user asks to \"plan this task\", \"plan and implement\", or \"run $turbo:plan\"."
---

# Plan

Assess the task, survey the codebase when the task warrants it, settle the shape in discussion, then implement it here or carry a plan file through review.

Open or continue this chat’s [workflow checkpoint](../../ADDITIONS.md#workflow-recovery).

## Task Tracking

At the start, use `update_plan` to track each step, restating any remaining steps of a parent workflow alongside them:

1. Assess the task
2. Run `$survey-patterns` skill
3. Run `$discuss-change` skill
4. Refine the plan file

## Step 1: Assess the Task

Take the task from the user's request, or from conversation context when the task was already established. Judge it from what the conversation and a quick read of the code already show:

- **Scope**: single feature / single subsystem vs multi-feature / multi-subsystem
- **Stakes**: one-off change vs long-lived project with architectural implications
- **Unknowns**: open decisions the user or a code read can settle in conversation vs decisions that turn on how the codebase already handles comparable work

A survey is warranted when a decision turns on how the codebase already handles comparable work, or the work spans subsystems or sets a pattern other code will follow. A decision a throwaway prototype settles by sight or feel, such as how a surface looks or how an interaction feels, warrants none: the discussion offers prototyping it first.

Output the assessment as text: whether a survey is warranted, and a line or two on why. Record it in the checkpoint. When none is warranted, call `update_plan` to mark Step 2 completed.

## Step 2: Run `$survey-patterns` Skill

Run the `$survey-patterns` skill with the task description. Keep the findings in conversation context for the discussion.

## Step 3: Run `$discuss-change` Skill

Run the `$discuss-change` skill with the task and any findings from Step 2.

## Step 4: Refine the Plan File

When the discussion's route wrote no plan file, mark this step completed. Otherwise record [references/plan-file.md](references/plan-file.md) and the plan paths in the checkpoint, then read that file and follow its steps with the plan path `$draft-plan` reported.

Then call `update_plan` to mark this step completed and continue with the next step of the active workflow.

## Rules

- Diff size, perceived task simplicity, and context window concerns are not reasons to skip a step the route calls for.
