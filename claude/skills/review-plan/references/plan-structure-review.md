# Plan Structure Review Reference

## Review Instructions

Read project context (CLAUDE.md and files mentioned in the plan) to understand the codebase. Review whether the plan holds together and can be executed.

## What to Review

- **Structural completeness** — Context states the deployment's bounds, and the plan carries acceptance criteria (or Verification records that the change has no observable behavior). Every acceptance criterion with observable behavior is exercised by the Verification section
- **Completeness** — Missing steps, undefined behavior, unaddressed acceptance criteria or edge cases
- **Feasibility** — Technically unsound approaches, ignored constraints, missing dependencies
- **Ordering** — Step dependency issues, missing prerequisites, circular dependencies. A step needs an earlier step when it needs that step's output before it can be written or checked, or when both rework the same passage. Editing the same file is no need by itself, and neither is adding an entry to the same list. When steps carry **Builds on** lines, check that each step has one, and that the line names the steps its step directly needs, what it needs from each, and no step that comes later
- **Buildability** — Steps specific enough to execute without getting stuck. No logical gaps between steps
- **Concreteness** — Every step references a concrete anchor (file/line, function, symbol, or file to create), and named symbols/types are verifiable in the codebase. Flag vague directives or placeholder language
- **Codebase accuracy** — Concrete claims the plan makes about current code (named functions, file paths, type shapes, module boundaries, existing API surfaces) must match what is in the repo. Spot-check by opening the cited files. Flag wrong citations, misdescribed seams, and nonexistent-but-assumed APIs — these mislead implementation the most
- **Consistency** — Internal contradictions between sections (e.g., Implementation Steps disagree with Verification, two steps describe the same call differently)
- **Verification** — The plan has a verification section that describes how to confirm the change works. Flag if missing, or if it is vague ("run tests" without naming which tests or what to look for)
- **Execution-wrapper content** — Flag Implementation Steps or Verification that instruct committing, pushing, or opening a PR, and any section that raises a question or open note about how PRs or commits are grouped or the order they land in, when the workflow that produced the plan forbids that content in plan files. An item that only observes the result of a push passes
- **Test efficacy** — When the plan proposes, keeps, or reshapes a test as a regression net, check that the test can fail when the behavior it guards breaks. Flag an assertion that reads a surface the code under test does not write, a case where a mechanism other than the one under test produces the same observable, or an outcome asserted in a suite that replaces the code producing it with a test double
- **Specified algorithms** — When the plan specifies an algorithm or rule with stated postconditions, trace it by hand on concrete inputs it can receive, including degenerate ones (empty, equal values, a value just beside a boundary). Flag any input where a postcondition fails or the rule is ambiguous
- **Pattern Alignment** — Proposed approach follows existing codebase patterns where applicable. Deviations from established patterns are justified
- **Side effects** — Other consumers, callers, or co-firing components affected by changes to shared surfaces (helpers, lifecycle hooks, globals)
- **Failure Modes** — How the design handles partial failure, race conditions, stale state, rollback, data loss, and degraded dependencies. Limit this to scenarios reachable in the deployment the plan's Context describes: when it bounds the system (a single operator, no concurrent writers, a handful of invited users), a scenario that bound rules out is not a gap

## Determination Criteria

Flag an issue only when ALL of these hold:

1. It would cause an implementer to build the wrong thing or get stuck
2. The issue is discrete and actionable (not a vague concern or general suggestion)
3. The author would likely fix the issue if made aware of it
4. The issue is clearly not an intentional design choice, OR it challenges a design choice with evidence of concrete failure modes or a simpler alternative

One exception: a **Builds on** line that is missing, gives no reason, or names a step its step does not need is a P3 issue even when criterion 1 does not hold.

## Priority Levels

- **P0** — Plan is fundamentally flawed. Wrong approach or missing core acceptance criterion
- **P1** — Significant gap that will likely cause implementation problems
- **P2** — Moderate issue that should be addressed before implementation
- **P3** — Minor improvement

## What to Ignore

- Wording, stylistic, or cosmetic preferences that don't affect buildability
- Alternative approaches without evidence of concrete advantages over the chosen one
- Suggestions that add complexity without clear implementation value
- Missing execution-wrapper content (skill invocations, task tracking, or finalize/commit steps) when the workflow that produced the plan forbids that content in plan files, the execution wrapper already discovers the required capability from the plan's substantive work, and the plan carries concrete acceptance criteria for that outcome. Still flag when the wrapper cannot discover the capability, or when the plan lacks substantive behavior or verification for the intended outcome.
