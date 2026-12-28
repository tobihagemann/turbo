---
name: draft-plan
description: "Produce an implementation plan at .turbo/plans/[slug].md. Use when the user asks to \"draft a plan\", \"write an implementation plan\", \"plan this change\", or needs a first-draft plan file."
---

# Draft Plan

Produce an implementation plan at `.turbo/plans/<slug>.md`. Capture the task, survey patterns, settle the shape, and draft.

## Task Tracking

Use `TaskCreate` to create a task for each step:

1. Capture the task and pick a slug
2. Run `/survey-patterns` skill
3. Run `/discuss-change` skill
4. Draft and write the plan file
5. Present summary
6. Act on the user's reply

## Step 1: Capture the Task and Pick a Slug

Absorb the user's request without interrupting. Restate the goal in one or two sentences and confirm. When this conversation already holds a shape the user approved for the task, take the task from it without asking again.

Generate a slug for the plan file from the task title:

- Lowercase
- Replace non-alphanumeric characters with hyphens
- Collapse consecutive hyphens
- Trim leading and trailing hyphens
- Truncate to 40 characters at a word boundary

Example: "Add a caching layer to the image pipeline" → `add-a-caching-layer-to-the-image-pipeline`.

If `.turbo/plans/<slug>.md` already exists, append `-2`, `-3`, etc. until the path is free. Do not overwrite.

The user may pass an explicit slug or output path in their request (e.g., "draft plan as `auth-rewrite`"). If so, honor it. If `.turbo/plans/<slug>.md` exists in that case, use `AskUserQuestion` to ask whether to overwrite, append a numeric suffix, or pick a different slug.

A path to a file that already exists is background input rather than an output destination. Treat it as the output path only when the request says so explicitly.

State the chosen slug and the resulting plan path before continuing.

### Background Document as Input

If a path to a background document is passed as input (a design doc, an issue, a written proposal), read it and carry it into Step 3 as part of the task. The document describes what; the survey in Step 2 finds how.

## Step 2: Run `/survey-patterns` Skill

When this conversation already ran the `/survey-patterns` skill on the whole task, rather than on a single decision, carry its findings forward and mark this step completed. Otherwise run the `/survey-patterns` skill with the confirmed task description. Keep the findings in conversation context for use in Steps 3 and 4.

## Step 3: Run `/discuss-change` Skill

When this conversation already holds a shape the user approved for this task, that shape settles the deployment's bounds, and Step 2's findings raise no decision it leaves open, mark this step completed. Otherwise run the `/discuss-change` skill for the shape only, with the task, any background document, and Step 2's findings. When a shape was already approved, limit the discussion to what it leaves open: the bounds, and the decisions Step 2's findings raise.

## Step 4: Draft and Write the Plan File

Synthesize the task description, pattern survey findings, and the approved shape with the decisions and discussion behind it into a complete plan document. Keep library and framework guidance at the decision level: what a library can do, which approach is idiomatic, which version to target. Leave specific API signatures and code snippets to execution time, where the same skills are loaded again.

State each item the discussion deferred in the plan's Context as out of scope and, when a backlog entry was written for it, as already noted.

Create `.turbo/plans/` if it does not exist. Write the plan to `.turbo/plans/<slug>.md` using the slug picked in Step 1 (or the override path from Step 1) using this structure:

````markdown
---
status: draft
---

# Plan: <Task Title>

## Context

<Why this change is being made — the problem or need it addresses, what prompted it, the intended outcome. One or two paragraphs.>

<The deployment's bounds: user and operator count, concurrency, the rigor tier, and the failure tolerance it implies. One or two sentences.>

## Acceptance Criteria

What must be true when this is done:

- When <trigger or condition>, the system shall <expected behavior>.
- As a <persona>, I want <capability> so that <outcome>.
  - Acceptance: <criterion>

## Pattern Survey

<Insert the structured findings from `/survey-patterns`: Analogous Features, Reusable Utilities, Convention Anchors, Proposed Alignment. Use the same format the survey returned.>

## Implementation Steps

1. **<Step 1 title>**
   - **Builds on:** nothing
   - <Concrete action with `file_path` references and named functions or symbols>
   - <Another action>
2. **<Step 2 title>**
   - **Builds on:** step 1 (<what this step needs from it>)
   - ...
3. ...

## Verification

How to verify the change works end-to-end after implementation:

- <Specific test command, manual smoke check, or MCP tool invocation>
- <Expected observable result for each verification step>
- <Edge cases to spot-check>

## Context Files

Files to read in full before starting implementation:

- `<path/to/file1>` — <why it matters>
- `<path/to/file2>` — <why it matters>
- ...
````

### Content Rules for the Plan

- **Context**: State the deployment's bounds explicitly. Downstream review judges whether the plan's machinery is proportionate against these bounds, so a plan that omits them leaves that judgment ungrounded. Record, as the user's decision, each outcome they approved that an Implementation Step rests on, above all one whose cost shows only in the steps: reviewers judge the plan's scope against this section and the Acceptance Criteria, and cannot see the conversation.
- **Acceptance Criteria**: State observable outcomes, not implementation steps. Use the behavioral form or the user-story form per criterion; both can appear in one plan. Every criterion with observable behavior must be exercised by the Verification section. Promise no more than the change guarantees: hold each criterion against the exceptions, exclusions, and side effects the plan accepts elsewhere, and narrow it until none of them contradicts it. Omit this section only when the change has no observable behavior, which the Verification section already records.
- **Implementation Steps**: Use concrete `file_path` references and named functions or symbols. Confirm each symbol a step names resolves to a real declaration — same spelling and casing, in a file you opened, carrying the signature, fields, option keys, or event name the step relies on — searching the codebase, or the dependency's shipped interface when the symbol belongs to one. Verify that shape rather than recording it. When the change introduces the symbol instead, mark it new and name where it is defined and what uses it. When a step deletes, renames, or changes the signature of a symbol, list every file that references it, including references on code paths the change otherwise leaves alone or that never execute in practice. When a step turns on behavior that has not been observed, either how a platform, tool, dependency, or counterpart the change must work with, such as another client or server of a protocol, behaves at runtime or what a plan-specified algorithm produces on its inputs, observe it with a cheap experiment that leaves the working tree unchanged before writing the step, confirm that each setting the experiment varies took effect, and state what it showed. When an acceptance criterion names such a counterpart, also read its source, where available, for each exchange the criterion depends on before writing the step. Build what the experiment holds fixed, such as a schema or a configuration, from the source the running system builds it from, including every change applied on top of it. Take the tool versions of the environment it stands in for from a record of a recent run in that environment, such as its log. When the experiment needs infrastructure this machine lacks, such as a file share or a database server, stand up a throwaway local instance of it, such as a container bound to loopback, and remove it, with any volume it created, once the experiment ends. For a plan-specified algorithm, write it as a throwaway script and assert the step's postconditions over randomized and degenerate inputs, keeping in the sample the inputs on which a postcondition is hard or impossible to meet. When the algorithm keeps state from one call to the next, such as a cache or a record each call updates, drive randomized sequences of the operations that read and write that state, interleaved as its callers interleave them, and after every operation check each postcondition that must hold at that point. A passing sample of single calls, whatever its size, does not test that state. When one actor's completion can trigger another's work, also run schedules in which every actor's work takes the same fixed time and their starts differ by a constant offset. Cap each run's length, and count a run that reaches the cap without settling as a failure to settle. Measure each postcondition on the outcome the algorithm produces, never by reading back a value it set in order to meet that postcondition, and count how often the condition of each conditional postcondition arose in the sample. When the algorithm guards, filters, or bounds another component, the algorithm's outcome also covers that component's behavior on the inputs the algorithm admits: run that component on the admitted inputs, including those closest to each limit the algorithm enforces, and measure that behavior. A postcondition that could not fail on the sample was not tested: measure it on the outcome, or add inputs that reach its condition. When the algorithm combines several rules, find such gaps by removing one rule at a time and rerunning the sample: a failure count for what that rule protects must rise. When none does, start runs from the situation the rule exists for, such as a race between two actors, or add or correct the count that should register the rule's absence. Give a rule that still makes no difference a test of its own in the plan. Trace at least one run behind each small nonzero failure count of the complete algorithm before reporting or dismissing it. Pair a postcondition that holds only once a state is reached, such as "once nothing is pending", with one asserting that the state is reached whenever it should be. Check each postcondition at the moment it must hold, such as when the operation it describes completes. When the algorithm replaces existing behavior, run the same assertions against that behavior's own code path, through every stage an input passes, by calling that code or a verbatim copy of it, rather than a paraphrase, a library, or a reference implementation that does the same job. When a copy stands in, reproduce each failure it shows through the real code path before the plan states it as fact. For each input class, compare the two on the final result, which stage decides it, and how a failure at that stage is handled. Restate a postcondition the current code already violates as no worse than today unless the step sets out to fix it. State the sample size, how often the condition of each conditional postcondition arose, the failures, and the cases left unresolved. When only a person's real input, such as keyboard focus or a gesture, or infrastructure no local instance can stand in for can show the behavior, use `AskUserQuestion` to ask the user for a short check of their own, and state what it showed. When the check needs the user to act outside this session, such as in another terminal, output its numbered steps, with the exact commands and what to reply once done, as text in place of `AskUserQuestion`, use `TaskUpdate` to record the pending check in Step 4's task description, and end the turn; read the result from the user's reply or from a log the check writes. Mark a behavior that could not be observed as unobserved. When the change introduces per-entity state with an asynchronous lifecycle, state which path creates it, which single path commits its terminal outcome, and which path removes it once that outcome is committed. Confirm every state short of that outcome has a path that reaches it, then check every step that touches that state against those owners. When that state changes what other paths may do with the entity, such as hiding it or deferring work on it, also list every existing path that reads, caches, publishes, or schedules work on the entity, including asynchronous deliveries and work that resumes after a wait, and state the one check all of them go through, at the moment each acts, to respect that state. When more than one path can act on the same entity with effects that can conflict, such as a user action and automatic work like retries, reconnects, syncs, or an earlier action's still-pending effect, settle precedence before designing handling for any individual race: list every such path, state which outcome prevails when they race, and have each path decide from the entity's state as it stands when it acts rather than from a snapshot taken earlier. When a step reorders operations that run in sequence today, runs them concurrently, or moves one across the boundary between the change and its caller, read the code that uses their results or effects and state the ordering that code relies on and how the step keeps it. Reference existing functions and utilities from the Pattern Survey instead of reinventing them. Each step describes a discrete unit of work that can be tracked independently during execution. Its **Builds on** line names each earlier step whose output it needs before it can be written or checked, such as a symbol, a format, a fixture, or behavior it tests or documents, and states what it needs from each. When it needs none, the line says "nothing". Name direct needs only. A step that can be written and checked against an interface alone builds on the step that defines it, not on the steps that implement it. Reworking the same passage as an earlier step is also a need. Editing the same file is not one by itself, and neither is adding an entry to the same list. State the needs and leave which steps run together to execution.
- **Verification**: Describe how to know the change actually works. Prefer specific test commands, named test files, or named smoke checks over vague phrases like "run the tests." If the change has no observable behavior, say so explicitly. When citing an existing check, such as a test, a lint rule, or a script, as proof that a behavior is already pinned, first confirm that it checks the real value or behavior at issue rather than a fixture or the pass-through of a fabricated argument, and that its own inputs or match patterns reach each item it is cited for. For a check other than a test that a Verification item runs, such as a linter, a script, or a search, confirm that it reports differently when the property it is cited for is absent: output it produces either way, such as silence, proves nothing. Shape each test still to be written so it fails when the behavior it guards is absent: where the change introduces or corrects that behavior, drive an input that the code without the change handles wrongly, and assert on an observable the change alters. When it asserts an observable that some other mechanism in the system also produces, name that mechanism and shape both the fixture and the assertion so only the behavior under test can produce the observable. When a test still to be written asserts an outcome, place it in a suite that runs the real code producing that outcome: a suite that replaces that producer with a test double observes only the call into the double and what the double was scripted to return. When the change implements or adapts an interface, include a check that exercises it against the production counterpart, alongside any stand-in.
- **Context Files**: Curate the minimum set needed to become productive. Do not dump every file touched — only the ones that anchor understanding.
- **Scope**: Plan content describes what to build. Do not embed task tracking, skill loading, `/finalize` invocation, test commands, or commit instructions in the plan content — those are execution-wrapper concerns. Keep how the work lands out of every section, Verification included: no commit, push, or PR instructions, and no question or open note about how PRs or commits are grouped or the order they land in. A Verification item may observe the result of a push without instructing one. One plan file covers one implementation run. Leave out work that must wait on an external gate the implementation cannot pass itself: the discussion deferred it. When the discussion handed that work to a live session in its repository, name that session and the work it plans in this plan's Context section as out of scope. Plan size never justifies a second file.

## Step 5: Present Summary

Present a brief summary of the drafted plan: the essence of what it builds and the key decisions behind it, short enough to read at a glance so the user does not have to read the full plan file. When the plan delivers value to a user, developer, or operator, also present a short list of stories capturing what that person gains, in the form "As a <persona>, I want <capability> so that <outcome>". Skip the stories only when no beneficiary or outcome can be named, such as a purely mechanical refactor. Fit both to the plan rather than a fixed template. When the discussion handed later work to another session, name that session and the gate its work waits on.

Then list what the plan leaves out that Step 4 has not already noted: each deferred item, including a request the user raised that the plan does not cover. For each, state the user story it serves, or what it simplifies when it is a technical item, and recommend noting it for later or dropping it. Recommend noting only an item that serves a goal the person using the software actually has or that simplifies existing code.

Close with how to reply: approve the plan as final, or describe what to change. When the summary lists left-out items, add that an approval notes the ones recommended for noting and drops the rest, and can flip any of them. When an unknown that only a built artifact settles is still open, also offer prototyping it first, and recommend that over approving, since a surface or interaction pattern that is still unproven cannot be judged from the plan text.

Then end the turn.

## Step 6: Act on the User's Reply

- **Revise** — apply the edits the user describes to the affected plan file. Then re-present Step 5's summary, close with its reply guidance, and end the turn again.
- **Prototype first** — run the `/prototype` skill, then apply what it settled to the plan file. Then re-present Step 5's summary, close with its reply guidance, and end the turn again.
- **Approve** — the plan is final, along with any left-out item the approval flips. When any left-out item is settled as noted, run the `/backlog` skill once with every item settled that way.

Then use the TaskList tool and proceed to any remaining task.

## Rules

- Never write a plan without a pattern survey of its task in this conversation.
- The plan file, any hand-off message the discussion sends, any backlog entry for work the discussion deferred or Step 6 settled as noted, and any prototype the discussion or the user's reply to the summary called for, are the only outputs. Do not write code, scaffolding, or other project files.
- When a later edit adds, removes, or reorders Implementation Steps, or changes what one delivers or needs, bring every **Builds on** line up to date with it, step numbers included.
- Do not run `/review-plan` or any review skills here.
