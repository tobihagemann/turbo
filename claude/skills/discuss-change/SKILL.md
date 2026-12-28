---
name: discuss-change
description: "Agree on a change's shape in an interview, then implement it or write a plan file. Use when the user asks to \"discuss this change\", \"ask me questions first\", or \"agree on the approach before coding\"."
---

# Discuss Change

Escalate open decisions and agree on the implementation shape, then implement it here or write a plan file. When the request asks for the shape only, the approved shape is the result.

## Task Tracking

Use `TaskCreate` to create a task for each step:

1. Capture the task
2. Escalate product decisions
3. Deep-dive discussion
4. Confirm the shape
5. Act on the user's reply
6. Carry out the route

## Step 1: Capture the Task

Absorb the request without interrupting. Take the task from the user's request, or from conversation context when the task was already established. Restate the goal in one or two sentences and confirm, unless this conversation already confirmed it.

When this conversation already holds a shape the user approved for the task, treat its decisions as resolved and discuss only what it leaves open.

When the task comes with a background document, such as a design doc, an issue, or a written proposal, treat it as the source of truth for product decisions and discussion areas. Skip escalating a decision the document resolves and discussing an area it covers. A question is resolved only when the document makes a definitive statement that answers it: mentions without a chosen direction, open questions, and deferred decisions stay open, and so does a constraint on the solution that the document carries from someone other than the user, however definitively it states it. Confirm the deployment's bounds with the user even when the document states them.

## Step 2: Escalate Product Decisions

Ground the decisions first. Compare the task against the available skills' trigger descriptions and run each skill that unambiguously matches via the Skill tool, for its idiomatic patterns, known pitfalls, and version constraints. When the task implements or adapts an interface, read the interface's shipped declaration at the installed version in full, including the obligations its documentation places on implementers, since it outranks hosted docs for version-exact facts, and read the production code on the other side: the implementation real callers pass in, or the caller that drives the new work.

Then identify product or design decisions the request did not resolve. Escalate these via `AskUserQuestion` before any code is written. Read the code the change would touch before judging whether a bullet matches. **Skip** the escalation when no bullet below matches the change.

**Escalate when:**

- The change requires choosing between user-facing behaviors the request did not specify (opt-in vs opt-out, strict vs lenient, sync vs async)
- The change assumes product requirements that were not stated
- Design trade-offs affect UX or product direction rather than technical implementation
- Multiple valid approaches exist and the choice is a matter of product preference, not technical merit
- The change would introduce a pattern not yet established in this codebase, or follow one sourced from outside it
- The change adds consistency or durability machinery (a lease, lock, queue, versioning scheme, or new persistent entity) that no stated requirement or deployment bound demands; carrying that machinery is itself a product decision
- A constraint on the solution that someone other than the user set and the user has not confirmed, such as a request relayed from another session or a consuming project's stated needs, rules out an option that is sounder on technical merit; offer that option and name the constraint it relaxes

**Do not escalate** technical decisions the agent can make autonomously: which data structure, which existing pattern to follow, internal implementation approach. The boundary is product intent.

**Confirm external constraints before escalating.** When an option depends on a third-party API, service, or platform behaving a particular way, query documentation MCP tools (or WebSearch as a fallback) and drop the option unless current documentation confirms that behavior. When a decision hinges on current library or framework state, such as whether a feature exists, which versions support it, or whether an API has been deprecated, look it up the same way.

**Look up a precedent before escalating.** When the request, or a document it points to, names a precedent the change is meant to follow, such as an existing product, a protocol, or a standard, look up how it behaves on the points the change touches. When none is named but the decision turns on a point that established implementations of the same kind as the software being changed already handle, look up how they handle it. Frame options against what the lookup found: when it, or research already in hand, found implementations taking materially different approaches to the point, cover each approach in the options, or state in the question why any is left out. Name an approach left out only to fit the option limit in the question as open to a typed answer. Mark as unverified only a claim about the precedent or those implementations that the lookup could not settle.

**Observe existing surfaces before escalating.** When an option concerns how an existing surface looks, observe it as it currently renders, by running the app from the current code, or from a screenshot requested from the user, and drop any option its rendered state rules out.

**Check a convention's exceptions before escalating.** When a project convention, such as a rule in an instruction file, would rule an option out, look for where the project already departs from it, such as a documented contract or an existing instance of what the rule rules out. Offer the option that exception allows, and name the exception and whether the project documents it or only shows it in existing code.

**Read the code an option's benefit lands in before escalating.** When an option is justified by what it lets code outside the change do, such as the caller of an interface or the consumer of an output, or by what it does for data already stored, read that code, or every path that has written that data, and follow the benefit through what you read. Confirm the code or data needs what the option provides and does not already get it another way. Drop a benefit the reading does not bear out. When an option claims that code outside the change, such as a consumer in another repository, needs no change, search that code for each value, type, or contract the change alters, read every match, and drop or correct the claim the reading does not bear out. When an option is justified by the work it saves future changes, such as merging duplicated code so a fix lands once, read that code's version history and drop the benefit when no past change would have needed it.

**Apply the UX lens before escalating.** When a decision concerns what the software does for the person using it, including a default, a control, or a setting in a public interface, run the `/user-experience` skill on it first, and state each option as the behavior that person gets and the goal it serves. For software that other code consumes, that person is the developer integrating it and the user behind them. A choice framed as internal mechanism, such as concurrency, locking, retry, or failing versus proceeding, falls under this rule whenever its options differ in what that person observes: whether an operation succeeds, or what data it returns or shows. Leave the mechanism behind each behavior to Step 3.

Output what is at stake as text first, even when the reading it came from is fresh in this conversation. When the decision turns on a failure or misuse scenario, that means the invariant the change would protect, what makes that scenario reachable given the existing guards, whether that scenario has been observed or is derived from reading, and the failure modes the new guard itself adds. Establish that reachability by tracing every path that can produce the state the scenario needs, including the code's inputs, its public interface, and data already stored, rather than inferring it from the proposed guard's purpose. When no path can produce that state and the scenario has never been observed, drop it as grounds for any option. When the scenario has never been observed, offer leaving the guard out as one of the options. Then use `AskUserQuestion` to present the decision as a concise trade-off with options. When several decisions are open, ask them in rounds: put every decision whose framing depends on nothing still open into one call, up to its four-question limit, and hold one whose framing depends on an open answer for a later round. Keep each option's description to the decision being asked and its trade-off. When an option would also commit to a design choice the question does not ask about, ask that choice on its own when its options differ in what the person using the software gets, and otherwise make it on technical merit and state it in the shape Step 4 confirms. Mark the strongest option "(Recommended)" and place it first. Treat the work of departing from the codebase's existing structure as a cost to state beside the option that incurs it, with no bearing on which option is strongest.

Offer a **Get a second opinion** option whenever the decision is costly to reverse (it establishes a pattern others will follow, defines an interface, commits to a data shape, or imports a pattern the codebase has not used), and whenever no option earns "(Recommended)" with conviction. It runs the `/consult-codex` skill for what each option commits to, what reversing it costs, and what the prevailing convention is. Hold the concrete options to three so the question stays within the four-option limit. Then ask again with that answer in hand.

## Step 3: Deep-Dive Discussion

Interview the user about the implementation shape until you reach shared understanding. Use `AskUserQuestion` in rounds: put every question whose answer depends on nothing still open into one call, up to its four-question limit, and hold a question that depends on an open answer for a later round. Frame choices with any pattern survey findings in hand. Cover whichever of these matter for the task. Do not present a rigid checklist. **Skip** when the request and the resolved decisions already name the outcomes, the files to touch, the existing code to build on, and the tests to write. When the request asks for the shape only, settle the Bounds row even then.

When the Outcomes or Bounds rows matter for the task, or the request asks for the shape only, settle them before the rest: treat every question from the other rows as depending on their answers, so implementation choices land against concrete outcomes and bounds instead of being taken in the abstract. When the user jumps to implementation shape early, engage briefly then circle back.

| Area | What to explore |
|---|---|
| **Outcomes** | What must be true when this is done? The observable behaviors that decide whether it worked, and the acceptance criteria that pin each one. |
| **Bounds** | How many users and operators, now and realistically? Concurrent writers? Which rigor tier is proportionate — personal tool, small team, or business-critical — and what failure tolerance does that imply? |
| **Constraints** | Which non-functional requirements apply: performance, security, accessibility, i18n, compliance? Which tech-stack, hosting, or integration choices does the work commit to? |
| **Prototype unknowns** | What does the surface look like, and does the interaction pattern make sense in the hand? Separate these from ordinary design questions by whether an answer in prose would still leave the user guessing. |
| **Reuse vs new** | Which existing code should the change build on? Which patterns should it deliberately not follow, and why? |
| **File placement** | Where do new files live? Which existing files are modified? |
| **Data flow** | How does data move through the change? Any new boundaries or contracts? |
| **Edge cases** | Partial failure, empty states, backward compatibility, concurrency |
| **Tests** | Which existing test patterns apply? Where do new tests live? |
| **Scope cut** | Anything to explicitly defer? Keep in scope any items the change would otherwise leave as the last holdouts of the behavior it replaces, or as workarounds for a problem it removes, however small their payoff. When part of the work must wait on an external gate the implementation cannot pass itself, such as a verified deploy of the earlier work, does the rest land now, with the gated work deferred until the gate holds, or is nothing worth building before then? Recommend landing the rest only when the earlier work is worth having before the gate holds. |

### Discussion Guidelines

- If a question can be answered by exploring the codebase, explore the codebase instead.
- When a question turns on a point that a named precedent, or established implementations of the same kind as the software being changed, already handle, look up how they handle it before framing options. When they take materially different approaches to the point, cover each approach in the options, or state in the question why any is left out. Name an approach left out only to fit the option limit in the question as open to a typed answer. Mark as unverified only a claim about them that the lookup could not settle.
- When a question concerns how an existing surface looks, observe it as it currently renders, by running the app from the current code, or from a screenshot requested from the user, before framing options. Drop any option its rendered state rules out.
- When a project convention, such as a rule in an instruction file, would rule an option out, look before framing options for where the project already departs from it, such as a documented contract or an existing instance of what the rule rules out. Offer the option that exception allows, and name the exception and whether the project documents it or only shows it in existing code.
- When a question concerns how to guard against a state, find where that state is constructed before framing options. When a single place constructs it, offer making the state impossible to construct there alongside the shapes that detect it downstream or change its consumers.
- When an option is justified by what it lets code outside the change do, such as the caller of an interface or the consumer of an output, or by what it does for data already stored, read that code, or every path that has written that data, and follow the benefit through what you read before framing options. Confirm the code or data needs what the option provides and does not already get it another way. Drop a benefit the reading does not bear out. When an option claims that code outside the change, such as a consumer in another repository, needs no change, search that code for each value, type, or contract the change alters, read every match, and drop or correct the claim the reading does not bear out. When an option is justified by the work it saves future changes, such as merging duplicated code so a fix lands once, read that code's version history and drop the benefit when no past change would have needed it.
- When the shape takes on work the task did not name, search the repo's backlog, `.turbo/backlog.md` at the repo root or at the main checkout's root inside a linked worktree, along with a legacy `.turbo/improvements.md` beside it, for entries that rework the same code before offering that work, and name each overlap in the question that offers it.
- When a question defines a boundary, contract, or data shape, add a **Get a second opinion** option and hold the concrete options to three so the question stays within the four-option limit. It runs the `/consult-codex` skill for the soundest answer on technical merit alone, independent of the task's original scope; on a question of product intent, run it for what each answer commits to and what reversing it costs. Then ask again with that answer in hand.
- When a question turns on how a surface looks or how an interaction behaves, and an answer in prose would leave the user guessing, add a **Prototype it first** option and hold the concrete options to three so the question stays within the four-option limit. It runs the `/prototype` skill on that unknown, then asks the question again with the prototype in hand. A confirmation of outcomes is such a question when the outcomes describe what a control or gesture does in use.
- When a question qualifies for both a **Get a second opinion** and a **Prototype it first** option, offer the second opinion alone. The question asked again with that answer in hand can offer prototyping.
- When a question asks the user to approve a list they must read first, such as the Outcomes or a set of acceptance criteria, output the list as text in place of `AskUserQuestion`, and hold any other question of its round until the user replies. Close with how to reply: confirm it, or describe what to change. When the list describes how a surface looks or what a control or gesture does in use, also offer prototyping it first. Then end the turn, and continue the discussion from the user's reply.
- When a question concerns what the software does for the person using it, including a default, a control, or a setting in a public interface, run the `/user-experience` skill on it before framing options, and state each option as the behavior that person gets and the goal it serves. For software that other code consumes, that person is the developer integrating it and the user behind them. A question framed as internal mechanism, such as concurrency, locking, retry, or failing versus proceeding, falls under this bullet whenever its answers differ in what that person observes: whether an operation succeeds, or what data it returns or shows.
- Pair each question with a recommendation and the reasoning behind it, so the discussion stays collaborative.
- Keep each option's description to the decision being asked and its trade-off. When an option would also commit to a design choice the question does not ask about, ask that choice on its own when its options differ in what the person using the software gets, and otherwise make it on technical merit and state it in the shape Step 4 confirms.
- When the user says "you decide," make the call and explain why.
- Probe short answers before moving on.
- When an answer reverses a choice the user made earlier in the discussion without saying so, and the question did not ask for that choice again, name both in one line and ask which holds before recording it. Do the same when it answers in the words of a concrete option that only another question offered.
- Ask nothing about how the work lands, such as one PR or several, commit grouping, or landing order, and record no open question or deferred note about it. Settle sequencing forced by an external gate under the Scope cut row.
- When the Scope cut settles that later work goes into a different repository and a live session works in that repository, whether one the ListAgents tool shows there or one the task names, hand that work to that session as soon as the answer comes in. When the ListAgents tool shows several sessions there, use `AskUserQuestion` to ask which one. Send it one message with the SendMessage tool naming the gate, the interface the later work depends on, what this change provides, and its plan path when one is already chosen, and ask it to invoke `/plan` via the Skill tool to plan its own work. Send it again when a later answer changes what this change provides.
- Before closing the discussion, hold each decision resolved in Step 2 or earlier in this step against the shape as it now stands: re-read what its chosen option was described as doing. Where a description no longer holds, name the claim that fails and re-ask that decision.
- Stop once the shape is clear or the user signals readiness.

## Step 4: Confirm the Shape

Output the agreed shape as text, short enough to read at a glance: what the change does, where it lands, the decisions resolved in Steps 2 and 3, how to tell it worked, and anything deliberately deferred. Label any consistency or durability machinery the shape adds (a lease, lock, queue, versioning scheme, or new persistent entity) as machinery. For each, name the stated requirement or user decision that demands it, or say that none does, and state what dropping it would give up. For each deferred item, including an addition the user declined earlier and work left for after an external gate, state the user story it serves, or what it simplifies when it is a technical item, and recommend noting it for later or dropping it. Recommend noting only an item that serves a goal the person using the software actually has or that simplifies existing code, and note gated work with its gate. This text is what Step 6 carries out, so keep it concrete enough to act on. When a settled prototype covers the change, open it and compare it with the shape surface by surface: list each visible part that the shape leaves out and the application lacks as a deferred item, and name each part the shape changes with the reason. Before outputting the shape, confirm each claim the shape makes about how existing code behaves, such as what a mechanism covers, which inputs reach it, or which dependents exist, by reading the code that decides it rather than its comment or name. Drop a claim the reading does not bear out, or re-ask the decision that rests on it. Then confirm each outcome that turns on how a platform, tool, dependency, or counterpart the change must work with, such as another client or server of a protocol, behaves at runtime, unless this conversation already observed that behavior or the project already relies on it in the same way: observe it where it has to work, with a cheap experiment that leaves the working tree unchanged. Drop an outcome the experiment does not bear out, or re-ask the decision that rests on it. When no such experiment can settle it, mark the outcome as unobserved where the shape promises it, and state what is lost if it fails. Ask on its own first, with its trade-off, each design choice the shape commits to that no earlier question asked and whose options differ in what the person using the software gets.

When the change delivers value to a user, developer, or operator, also present a short list of stories capturing what that person gains, in the form "As a <persona>, I want <capability> so that <outcome>". Skip the stories only when no beneficiary or outcome can be named, such as a purely mechanical refactor.

Unless the request asked for the shape only, recommend a route for the approved shape, and name what decided it:

- **Implement here** — the default.
- **Write a plan file** — when the shape is complex enough that an independent review of its decisions before any code exists earns its cost, such as many interlocking decisions, effects that reach across existing behavior, or an interface or data shape that is costly to reverse.

When the Scope cut settled that nothing is worth building before an external gate holds, recommend stopping in place of a route: name the gate, say whether it can be solved now or only needs time, and recommend noting the shape for later with its gate.

Close with how to reply: approve the shape and take the recommended route, approve it and take the other route, or describe what to change. When the route recommendation does not hold with conviction, also offer getting a second opinion on the route. When the request asked for the shape only, close with approving the shape as settled, or describing what to change. When the shape defers items, add that an approval notes the ones recommended for noting and drops the rest, and can flip any of them. When an unknown that only a built artifact settles is still open, also offer prototyping it first, and recommend that over approving, since a surface or interaction pattern that is still unproven cannot be judged from the shape description.

Then end the turn.

## Step 5: Act on the User's Reply

- **Revise** — apply the correction the user describes. Then confirm each claim the revised shape newly makes about existing code or runtime behavior as Step 4 does, re-present it, close with Step 4's reply guidance, and end the turn again.
- **Prototype first** — run the `/prototype` skill, then fold what it settled into the shape. Then compare the revised shape with the prototype and confirm each claim it newly makes about existing code or runtime behavior, both as Step 4 does, re-present it, close with Step 4's reply guidance, and end the turn again.
- **Second opinion** — run the `/consult-codex` skill for the soundest route given the shape's decisions and risks. Then re-present Step 4's route recommendation with that answer in hand, close with Step 4's reply guidance, and end the turn again.
- **Approve** — the shape is settled, along with the route the reply took and any deferred item the approval flips. When any deferred item is settled as noted, run the `/backlog` skill once with every item settled that way. Once every such item is noted, continue to Step 6.

## Step 6: Carry Out the Route

When the request asked for the shape only, or the user approved stopping, mark this step completed. Otherwise follow the route the user approved:

- **Implement here** — run the `/implement` skill. The approved shape is the change it applies.
- **Write a plan file** — run the `/draft-plan` skill. The approved shape settles its discussion. When the task list then holds no step that refines the plan file, present: "Plan drafted at `<plan path>`. Run `/turbo:refine-plan` on it, then `/turbo:implement-plan`."

Then use the TaskList tool and proceed to any remaining task.

## Rules

- Confine Steps 1 through 5 to reading, discussion, confirmation, the surveys, lookups, and probes that settle a decision or confirm what the shape claims, any prototype those steps called for, and the backlog entries Step 5 notes.
- When an open decision turns out to need a pattern survey, research beyond a quick lookup, or a runtime probe before it can be made, settle it where it arises: run the `/survey-patterns` skill for how the codebase handles comparable work, research the point, or run a cheap experiment that leaves the working tree unchanged, then frame the decision against what it showed. A decision a throwaway prototype settles by sight or feel, such as how a surface looks, how an interaction feels, or which variant the user prefers, is no such decision: offer prototyping it first.
