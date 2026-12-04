---
name: draft-plan
description: "Produce an implementation plan at .turbo/plans/[slug].md. Use when the user asks to \"draft a plan\", \"write an implementation plan\", \"plan this change\", or needs a first-draft plan file."
---

# Draft Plan

Produce an implementation plan at `.turbo/plans/<slug>.md`. Capture the task, survey patterns, escalate decisions, discuss, and draft.

## Task Tracking

Use `TaskCreate` to create a task for each step:

1. Capture the task and pick a slug
2. Run `/survey-patterns` skill
3. Consult task-specific skills and docs
4. Escalate product decisions
5. Deep-dive discussion
6. Draft and write the plan file
7. Present summary
8. Act on the user's reply

## Step 1: Capture the Task and Pick a Slug

Absorb the user's request without interrupting. Restate the goal in one or two sentences and confirm.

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

If a path to a background document is passed as input (a design doc, an issue, a written proposal), treat it as the source of truth for product decisions and discussion areas. Read it, then:

- In Step 4, skip escalation for any product decision the document resolves. Only escalate questions it did not answer.
- In Step 5, skip deep-dive areas the document covers. Only discuss areas it did not address.
- Confirm the deployment's bounds with the user even when the document states them, rather than carrying them over as settled.

A question is resolved only when the document makes a definitive statement that answers it. Mentions without a chosen direction, open questions, and deferred decisions do not count as resolved; escalate those normally. Neither does a constraint on the solution that the document carries from someone other than the user: it stays open for Step 4, however definitively the document states it.

Step 2 (pattern survey) and Step 3 (consult skills and docs) still run in full. The document describes what; `/draft-plan` still surveys how.

## Step 2: Run `/survey-patterns` Skill

Run the `/survey-patterns` skill with the confirmed task description. Keep the returned findings in conversation context for use in Steps 5 and 6.

## Step 3: Consult Task-Specific Skills and Docs

Ground library and framework choices in current reality before escalating decisions.

1. **Scan for matching skills.** Compare the task description against available skill trigger descriptions. For each unambiguous match, run the skill via the Skill tool. This loads decision-level guidance (idiomatic patterns, known pitfalls, version constraints) before product decisions are made. If unsure, do not load.
2. **Look up library docs.** For libraries or frameworks the task clearly depends on, query documentation MCP tools (or WebSearch as a fallback) when the decision hinges on current library state such as whether a feature exists, which versions support it, or whether an API has been deprecated.
3. **Read both sides of an interface the task implements or adapts.** Read the interface's shipped declaration at the installed version in full, including the obligations its documentation places on implementers; it outranks hosted docs for version-exact facts. Read the production code on the other side as well: the implementation real callers pass in, or the caller that drives the new work.

Keep findings at the decision level: what a library can do, which approach is idiomatic, which version to target. Do not embed specific API signatures or code snippets into the plan. Those belong at execution time, where the same skills are re-loaded.

## Step 4: Escalate Product Decisions

Identify product or design decisions the user's request did not resolve. Escalate these via `AskUserQuestion` before drafting steps.

**Escalate when:**

- A plan step requires choosing between user-facing behaviors the request did not specify (opt-in vs opt-out, strict vs lenient, sync vs async)
- The plan assumes product requirements that were not stated
- Design trade-offs affect UX or product direction rather than technical implementation
- Multiple valid approaches exist and the choice is a matter of product preference, not technical merit
- The plan would introduce a pattern not yet established in this codebase, or follow one sourced from outside it
- The plan adds consistency or durability machinery (a lease, lock, queue, versioning scheme, or new persistent entity) that no stated requirement or deployment bound demands; carrying that machinery is itself a product decision
- A constraint on the solution that someone other than the user set and the user has not confirmed, such as a request relayed from another session or a consuming project's stated needs, rules out an option that is sounder on technical merit; offer that option and name the constraint it relaxes

**Do not escalate** technical decisions the agent can make autonomously: which data structure, which existing pattern to follow, internal implementation approach. The boundary is product intent.

**Confirm external constraints before escalating.** When an option depends on a third-party API, service, or platform behaving a particular way, drop it unless that behavior is confirmed by current documentation.

**Look up a precedent before escalating.** When the request or a background document names a precedent the design is meant to follow, such as an existing product, a protocol, or a standard, look up how it behaves on the points the design touches. When none is named but the decision turns on a point that established implementations of the same kind as the software being changed already handle, look up how they handle it. Frame options against what the lookup found: when it, or research already in hand, found implementations taking materially different approaches to the point, cover each approach in the options, or state in the question why any is left out. Name an approach left out only to fit the option limit in the question as open to a typed answer. Mark as unverified only a claim about the precedent or those implementations that the lookup could not settle.

**Observe existing surfaces before escalating.** When an option concerns how an existing surface looks, observe it as it currently renders, by running the app from the current code, or from a screenshot requested from the user, and drop any option its rendered state rules out.

**Check a convention's exceptions before escalating.** When a project convention, such as a rule in an instruction file, would rule an option out, look for where the project already departs from it, such as a documented contract or an existing instance of what the rule rules out. Offer the option that exception allows, and name the exception and whether the project documents it or only shows it in existing code.

**Read the code an option's benefit lands in before escalating.** When an option is justified by what it lets code outside the change do, such as the caller of an interface or the consumer of an output, or by what it does for data already stored, read that code, or every path that has written that data, and follow the benefit through what you read. Confirm the code or data needs what the option provides and does not already get it another way. Drop a benefit the reading does not bear out. When an option is justified by the work it saves future changes, such as merging duplicated code so a fix lands once, read that code's version history and drop the benefit when no past change would have needed it.

**Apply the UX lens before escalating.** When a decision concerns what the software does for the person using it, including a default, a control, or a setting in a public interface, run the `/user-experience` skill on it first, and state each option as the behavior that person gets and the goal it serves. For software that other code consumes, that person is the developer integrating it and the user behind them. A choice framed as internal mechanism, such as concurrency, locking, retry, or failing versus proceeding, falls under this rule whenever its options differ in what that person observes: whether an operation succeeds, or what data it returns or shows. Leave the mechanism behind each behavior to the plan.

Output what is at stake as text first, even when the reading it came from is fresh in this conversation. When the decision turns on a failure or misuse scenario, that means the invariant the change would protect, what makes that scenario reachable given the existing guards, whether that scenario has been observed or is derived from reading, and the failure modes the new guard itself adds. Establish that reachability by tracing every path that can produce the state the scenario needs, including the code's inputs, its public interface, and data already stored, rather than inferring it from the proposed guard's purpose. When no path can produce that state and the scenario has never been observed, drop it as grounds for any option. When the scenario has never been observed, offer leaving the guard out as one of the options. Then use `AskUserQuestion` to present the decision as a concise trade-off with options. When several decisions are open, ask them in rounds: put every decision whose framing depends on nothing still open into one call, up to its four-question limit, and hold one whose framing depends on an open answer for a later round. Keep each option's description to the decision being asked and its trade-off. When an option would also commit to a design choice the question does not ask about, ask that choice on its own or leave it to the plan. Mark the strongest option "(Recommended)" and place it first. Treat the work of departing from the codebase's existing structure as a cost to state beside the option that incurs it, with no bearing on which option is strongest. Draft plan steps that depend on these decisions only after the user responds.

Offer a **Get a second opinion** option whenever the decision is costly to reverse (it establishes a pattern others will follow, defines an interface, commits to a data shape, or imports a pattern the codebase has not used), and whenever no option earns "(Recommended)" with conviction. It runs the `/consult-codex` skill for what each option commits to, what reversing it costs, and what the prevailing convention is. Hold the concrete options to three so the question stays within the four-option limit. Then resolve the decision with that answer in hand, re-asking when the choice stays the user's.

## Step 5: Deep-Dive Discussion

Interview the user relentlessly about every aspect of the implementation shape until you reach shared understanding. Use `AskUserQuestion` in rounds: put every question whose answer depends on nothing still open into one call, up to its four-question limit, and hold a question that depends on an open answer for a later round. Use the pattern survey findings to frame choices. Cover whichever of these matter for the task. Do not present a rigid checklist.

Settle the first two rows before the rest: treat every question from the other rows as depending on the answers to those two, so implementation choices land against concrete outcomes and bounds instead of being taken in the abstract. When the user jumps to implementation shape early, engage briefly then circle back.

| Area | What to explore |
|---|---|
| **Outcomes** | What must be true when this is done? The observable behaviors that decide whether it worked, and the acceptance criteria that pin each one. |
| **Bounds** | How many users and operators, now and realistically? Concurrent writers? Which rigor tier is proportionate — personal tool, small team, or business-critical — and what failure tolerance does that imply? |
| **Constraints** | Which non-functional requirements apply: performance, security, accessibility, i18n, compliance? Which tech-stack, hosting, or integration choices does the work commit to? |
| **Prototype unknowns** | What does the surface look like, and does the interaction pattern make sense in the hand? Separate these from ordinary design questions by whether an answer in prose would still leave the user guessing. |
| **Reuse vs new** | Which survey findings should the new work build on? Which should it deliberately not follow, and why? |
| **File placement** | Where do new files live? Which existing files are modified? |
| **Data flow** | How does data move through the change? Any new boundaries or contracts? |
| **Edge cases** | Partial failure, empty states, backward compatibility, concurrency |
| **Tests** | Which existing test patterns apply? Where do new tests live? |
| **Scope cut** | Anything to explicitly defer? Keep in scope any items the change would otherwise leave as the last holdouts of the behavior it replaces, or as workarounds for a problem it removes, however small their payoff. When part of the work must wait on an external gate the implementation cannot pass itself and that does not depend on the rest of the work, does the rest land before the gate, leaving the gated work to a second plan, or does the whole plan wait on the gate? Recommend the second plan only when the earlier work is worth having before the gate holds. |

### Discussion Guidelines

- If a question can be answered by exploring the codebase, explore the codebase instead.
- When a question turns on a point that a named precedent, or established implementations of the same kind as the software being changed, already handle, look up how they handle it before framing options. When they take materially different approaches to the point, cover each approach in the options, or state in the question why any is left out. Name an approach left out only to fit the option limit in the question as open to a typed answer. Mark as unverified only a claim about them that the lookup could not settle.
- When a question concerns how an existing surface looks, observe it as it currently renders, by running the app from the current code, or from a screenshot requested from the user, before framing options. Drop any option its rendered state rules out.
- When a project convention, such as a rule in an instruction file, would rule an option out, look before framing options for where the project already departs from it, such as a documented contract or an existing instance of what the rule rules out. Offer the option that exception allows, and name the exception and whether the project documents it or only shows it in existing code.
- When a question concerns how to guard against a state, find where that state is constructed before framing options. When a single place constructs it, offer making the state impossible to construct there alongside the shapes that detect it downstream or change its consumers.
- When an option is justified by what it lets code outside the change do, such as the caller of an interface or the consumer of an output, or by what it does for data already stored, read that code, or every path that has written that data, and follow the benefit through what you read before framing options. Confirm the code or data needs what the option provides and does not already get it another way. Drop a benefit the reading does not bear out. When an option is justified by the work it saves future changes, such as merging duplicated code so a fix lands once, read that code's version history and drop the benefit when no past change would have needed it.
- When the shape takes on work the task did not name, search the repo's backlog, `.turbo/backlog.md` at the repo root or at the main checkout's root inside a linked worktree, along with a legacy `.turbo/improvements.md` beside it, for entries that rework the same code before offering that work, and name each overlap in the question that offers it.
- When a question defines a boundary, contract, or data shape, add a **Get a second opinion** option and hold the concrete options to three so the question stays within the four-option limit. It runs the `/consult-codex` skill for the soundest answer on technical merit alone, independent of the task's original scope; on a question of product intent, run it for what each answer commits to and what reversing it costs. Then resolve the question with that answer in hand, re-asking when the choice stays the user's.
- When a question turns on how a surface looks or how an interaction behaves, and an answer in prose would leave the user guessing, add a **Prototype it first** option and hold the concrete options to three so the question stays within the four-option limit. It runs the `/prototype` skill on that unknown, then asks the question again with the prototype in hand. A confirmation of outcomes is such a question when the outcomes describe what a control or gesture does in use.
- When a question asks the user to approve a list they must read first, such as the Outcomes or a set of acceptance criteria, output the list as text in place of `AskUserQuestion`, and hold any other question of its round until the user replies. Close with how to reply: confirm it, or describe what to change. When the list describes how a surface looks or what a control or gesture does in use, also offer prototyping it first. Then end the turn, and continue the discussion from the user's reply.
- When a question concerns what the software does for the person using it, including a default, a control, or a setting in a public interface, run the `/user-experience` skill on it before framing options, and state each option as the behavior that person gets and the goal it serves. For software that other code consumes, that person is the developer integrating it and the user behind them. A question framed as internal mechanism, such as concurrency, locking, retry, or failing versus proceeding, falls under this bullet whenever its answers differ in what that person observes: whether an operation succeeds, or what data it returns or shows.
- Pair each question with a recommendation and the reasoning behind it, so the discussion stays collaborative.
- Keep each option's description to the decision being asked and its trade-off. When an option would also commit to a design choice the question does not ask about, ask that choice on its own or leave it to the plan.
- When the user says "you decide," make the call and explain why.
- Probe short answers before moving on.
- When the Scope cut settles that later work goes into a different repository and a live session works in that repository, whether one the ListAgents tool shows there or one the task names, hand that work to that session as soon as the answer comes in. When the ListAgents tool shows several sessions there, use `AskUserQuestion` to ask which one. Send it one message with the SendMessage tool naming the gate, the interface the later work depends on, what this plan provides, and this plan's path, and ask it to invoke `/plan` via the Skill tool to draft its own plan. Send it again when a later answer changes what this plan provides.
- Before closing the discussion, hold each decision resolved in Step 4 or earlier in this step against the shape as it now stands: re-read what its chosen option was described as doing. Where a description no longer holds, name the claim that fails and re-ask that decision.
- When the shape is clear or the user signals readiness, confirm before drafting. First ask on its own, with its trade-off in each option, any design choice the summarized shape commits to that no earlier question asked, or drop it from the summary and leave it to the plan. Once each such choice is asked or dropped, output the summarized shape as text in place of `AskUserQuestion`, asking only whether to draft, and close with how to reply: confirm drafting, or describe what to change. Then end the turn. On a confirmation, continue to Step 6; on a change, continue the discussion from the user's reply.

## Step 6: Draft and Write the Plan File

Synthesize the task description, pattern survey findings, consulted skill and doc context, resolved product decisions, and deep-dive discussion outcomes into a complete plan document.

When a decision in Step 4 or Step 5 deferred work to the backlog, run the `/backlog` skill for it before writing the plan. State the deferral in the plan's Context as out of scope and, when the skill wrote a backlog entry, as already noted.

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
   - <Concrete action with `file_path` references and named functions or symbols>
   - <Another action>
2. **<Step 2 title>**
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

- **Context**: State the deployment's bounds explicitly. Downstream review judges whether the plan's machinery is proportionate against these bounds, so a plan that omits them leaves that judgment ungrounded.
- **Acceptance Criteria**: State observable outcomes, not implementation steps. Use the behavioral form or the user-story form per criterion; both can appear in one plan. Every criterion with observable behavior must be exercised by the Verification section. Promise no more than the change guarantees: hold each criterion against the exceptions, exclusions, and side effects the plan accepts elsewhere, and narrow it until none of them contradicts it. Omit this section only when the change has no observable behavior, which the Verification section already records.
- **Implementation Steps**: Use concrete `file_path` references and named functions or symbols. Confirm each symbol a step names resolves to a real declaration — same spelling and casing, in a file you opened, carrying the signature, fields, option keys, or event name the step relies on — searching the codebase, or the dependency's shipped interface when the symbol belongs to one. Verify that shape rather than recording it. When the change introduces the symbol instead, mark it new and name where it is defined and what uses it. When a step deletes, renames, or changes the signature of a symbol, list every file that references it, including references on code paths the change otherwise leaves alone or that never execute in practice. When a step turns on behavior that has not been observed, either how a platform, tool, or dependency behaves at runtime or what a plan-specified algorithm produces on its inputs, observe it with a cheap experiment that leaves the working tree unchanged before writing the step, confirm that each setting the experiment varies took effect, and state what it showed. Build what the experiment holds fixed, such as a schema or a configuration, from the source the running system builds it from, including every change applied on top of it. When the experiment needs infrastructure this machine lacks, such as a file share or a database server, stand up a throwaway local instance of it, such as a container bound to loopback, and remove it, with any volume it created, once the experiment ends. For a plan-specified algorithm, write it as a throwaway script and assert the step's postconditions over randomized and degenerate inputs, keeping in the sample the inputs on which a postcondition is hard or impossible to meet. When the algorithm keeps state from one call to the next, such as a cache or a record each call updates, drive randomized sequences of the operations that read and write that state, interleaved as its callers interleave them, and after every operation check each postcondition that must hold at that point. A passing sample of single calls, whatever its size, does not test that state. Measure each postcondition on the outcome the algorithm produces, never by reading back a value it set in order to meet that postcondition, and count how often the condition of each conditional postcondition arose in the sample. When the algorithm guards, filters, or bounds another component, the algorithm's outcome also covers that component's behavior on the inputs the algorithm admits: run that component on the admitted inputs, including those closest to each limit the algorithm enforces, and measure that behavior. A postcondition that could not fail on the sample was not tested: measure it on the outcome, or add inputs that reach its condition. Pair a postcondition that holds only once a state is reached, such as "once nothing is pending", with one asserting that the state is reached whenever it should be. Check each postcondition at the moment it must hold, such as when the operation it describes completes. When the algorithm replaces existing behavior, run the same assertions against that behavior's own code path, through every stage an input passes, rather than a library or reference implementation that does the same job. For each input class, compare the two on the final result, which stage decides it, and how a failure at that stage is handled. Restate a postcondition the current code already violates as no worse than today unless the step sets out to fix it. State the sample size, how often the condition of each conditional postcondition arose, the failures, and the cases left unresolved. When only a person's real input, such as keyboard focus or a gesture, or infrastructure no local instance can stand in for can show the behavior, use `AskUserQuestion` to ask the user for a short check of their own, and state what it showed. When the check needs the user to act outside this session, such as in another terminal, output its numbered steps, with the exact commands and what to reply once done, as text in place of `AskUserQuestion`, use `TaskUpdate` to record the pending check in Step 6's task description, and end the turn; read the result from the user's reply or from a log the check writes. Mark a behavior that could not be observed as unobserved. When the change introduces per-entity state with an asynchronous lifecycle, state which path creates it, which single path commits its terminal outcome, and which path removes it once that outcome is committed. Confirm every state short of that outcome has a path that reaches it, then check every step that touches that state against those owners. When a step reorders operations that run in sequence today, runs them concurrently, or moves one across the boundary between the change and its caller, read the code that uses their results or effects and state the ordering that code relies on and how the step keeps it. Reference existing functions and utilities from the Pattern Survey instead of reinventing them. Each step describes a discrete unit of work that can be tracked independently during execution.
- **Verification**: Describe how to know the change actually works. Prefer specific test commands, named test files, or named smoke checks over vague phrases like "run the tests." If the change has no observable behavior, say so explicitly. When citing an existing check, such as a test, a lint rule, or a script, as proof that a behavior is already pinned, first confirm that it checks the real value or behavior at issue rather than a fixture or the pass-through of a fabricated argument, and that its own inputs or match patterns reach each item it is cited for. For a check other than a test that a Verification item runs, such as a linter, a script, or a search, confirm that it reports differently when the property it is cited for is absent: output it produces either way, such as silence, proves nothing. Shape each test still to be written so it fails when the behavior it guards is absent: where the change introduces or corrects that behavior, drive an input that the code without the change handles wrongly, and assert on an observable the change alters. When it asserts an observable that some other mechanism in the system also produces, name that mechanism and shape both the fixture and the assertion so only the behavior under test can produce the observable. When a test still to be written asserts an outcome, place it in a suite that runs the real code producing that outcome: a suite that replaces that producer with a test double observes only the call into the double and what the double was scripted to return. When the change implements or adapts an interface, include a check that exercises it against the production counterpart, alongside any stand-in.
- **Context Files**: Curate the minimum set needed to become productive. Do not dump every file touched — only the ones that anchor understanding.
- **Scope**: Plan content describes what to build. Do not embed task tracking, skill loading, `/finalize` invocation, test commands, or commit instructions in the plan content — those are execution-wrapper concerns. Keep commit, push, and PR instructions out of every section, Verification included. A Verification item may observe the result of a push without instructing one. One plan file covers one implementation run. When later work must wait on an external gate the implementation cannot pass itself, such as a verified deploy of the earlier work, and the user did not choose to let the whole plan wait on the gate, write that later work as a separate plan file with the same structure, rather than marking a stopping point inside one plan. Derive its slug from the later work with Step 1's rules and state its path before writing it. When the later work changes a different repository than this one, write its plan file to `.turbo/plans/` in that repository with the Write tool: check Step 1's free-path rule against that directory, write the plan's paths relative to that repository's root, and use the file's absolute path wherever this rule names the later plan's path. When Step 5 handed that later work to a live session in its repository, write no plan file there and skip this rule's sentences about the later plan: name that session and the work it plans in this plan's Context section as out of scope instead. Write the later plan against the repository as the earlier plan leaves it: leave out what the earlier plan already removes, account for every caller and every role or access holder it introduces, and wherever the later plan relies on what the earlier plan adds or removes, name the earlier plan's path and the step's title. State the gate in the later plan's Context section as every condition the later work depends on, such as data the earlier work must serve once it is live, unlanded work the later plan's changes affect, and the gate holding in each environment a routine release carries the later plan's change to. When a condition is measured, such as a quiet period, measure it where the later work's own targets are consumed. Name the later plan's path in the earlier plan's Context section. When the user chose to let the whole plan wait on the gate, write no later plan, and state the gate in this plan's own Context section as every condition its work depends on, under the same rules. Plan size never justifies a second file.

## Step 7: Present Summary

Present a brief summary of the drafted plan: the essence of what it builds and the key decisions behind it, short enough to read at a glance so the user does not have to read the full plan file. When the plan delivers value to a user, developer, or operator, also present a short list of stories capturing what that person gains, in the form "As a <persona>, I want <capability> so that <outcome>". Skip the stories only when no beneficiary or outcome can be named, such as a purely mechanical refactor. Fit both to the plan rather than a fixed template. When Step 6 also wrote a gated plan, summarize each file, and name which one to implement first and the gate the later one waits on. When the plan itself waits on a gate, name that gate. When Step 5 handed later work to another session, name that session and the gate its work waits on.

Then list what the plans leave out that Step 6 has not already noted, leaving aside work a gated plan carries: each deferred item, including a request the user raised that the plan does not cover. For each, state the user story it serves, or what it simplifies when it is a technical item, and recommend noting it for later or dropping it. Recommend noting only an item that serves a goal the person using the software actually has or that simplifies existing code.

Close with how to reply: approve the plan as final, or describe what to change. When the summary lists left-out items, add that an approval notes the ones recommended for noting and drops the rest, and can flip any of them. When an unknown that only a built artifact settles is still open, also offer prototyping it first, and recommend that over approving, since a surface or interaction pattern that is still unproven cannot be judged from the plan text.

Then end the turn.

## Step 8: Act on the User's Reply

- **Revise** — apply the edits the user describes to the affected plan file. Then re-present Step 7's summary, close with its reply guidance, and end the turn again.
- **Prototype first** — run the `/prototype` skill, then apply what it settled to the plan file. Then re-present Step 7's summary, close with its reply guidance, and end the turn again.
- **Approve** — the plan is final, along with any left-out item the approval flips. Run the `/backlog` skill once for each left-out item settled as noted.

Then use the TaskList tool and proceed to any remaining task.

## Rules

- Never skip the pattern survey.
- Never skip decision escalation for questions left unanswered. When entering from a Background Document as Input, questions the document already resolves are considered answered and may be skipped.
- The plan file, any gated plan the Scope rule calls for, any hand-off message Step 5 sends, any backlog entry for work a decision deferred or Step 8 settled as noted, and any prototype the discussion or the user's reply to the summary called for, are the only outputs. Do not write code, scaffolding, or other project files.
- Do not run `/review-plan` or any review skills here.
