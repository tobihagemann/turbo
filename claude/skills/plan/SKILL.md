---
name: plan
description: "Universal planning entry: assess the task, settle its shape, then implement it or write a plan file. Use when the user asks to \"plan this task\", \"plan and implement\", or \"run /turbo:plan\"."
---

# Plan

Assess the task, survey the codebase when the task warrants it, settle the shape in discussion, then implement it here or carry a plan file through review.

## Task Tracking

Use `TaskCreate` to create a task for each step:

1. Assess the task
2. Run `/survey-patterns` skill
3. Run `/discuss-change` skill
4. Refine the plan file

## Step 1: Assess the Task

Take the task from the user's request, or from conversation context when the task was already established. Judge it from what the conversation and a quick read of the code already show:

- **Scope**: single feature / single subsystem vs multi-feature / multi-subsystem
- **Stakes**: one-off change vs long-lived project with architectural implications
- **Unknowns**: open decisions the user or a code read can settle in conversation vs decisions that turn on how the codebase already handles comparable work

A survey is warranted when a decision turns on how the codebase already handles comparable work, or the work spans subsystems or sets a pattern other code will follow. A decision a throwaway prototype settles by sight or feel, such as how a surface looks or how an interaction feels, warrants none: the discussion offers prototyping it first.

Output the assessment as text: whether a survey is warranted, and a line or two on why. When none is warranted, mark Step 2 completed.

## Step 2: Run `/survey-patterns` Skill

Run the `/survey-patterns` skill with the task description. Keep the findings in conversation context for the discussion.

## Step 3: Run `/discuss-change` Skill

Run the `/discuss-change` skill with the task and any findings from Step 2.

## Step 4: Refine the Plan File

When the discussion's route wrote no plan file, mark this step completed. Otherwise read [references/plan-file.md](references/plan-file.md) and follow its steps with the plan path `/draft-plan` reported.

Then use the TaskList tool and proceed to any remaining task.

## Rules

- Diff size, perceived task simplicity, and context window concerns are not reasons to skip a step the route calls for.
