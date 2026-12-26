# Writing Docs

Rules for `README.md` and the guides in this folder.

## Structure

- Order a list of skills from broad to narrow: what composes the most comes first, single-concern skills last. Give each level its own table or section. A list that follows the factory's stages or a sequence of steps keeps that order.
- A section built around a theme holds only what serves that theme. When a bullet opens with a skill's full description, keep the clause that serves the theme and cut the rest. The skill indexes describe the skills.

## Accuracy

- Credit an action to the skill that performs it, or to the skill whose numbered step runs it. Trace the delegation before writing "`/x` does Y", and keep the pipeline as context where it helps: "The `/polish-code` loop inside `/finalize` runs your test suite". A summary that lists a pipeline's stages may credit the pipeline.
- Describe a file one session writes for another, such as a plan or a handoff, by what it contains and by the fact that a fresh session can pick it up. Leave out claims that it works in any harness.

## Wording

- Call the top-level skills that compose many others, such as `/finalize` and `/review-pr`, "pipelines", and mid-level skills that compose a few "workflows". Avoid "orchestrator" for them.
- Capitalize headings in Title Case.
- Use few em dashes. Prefer a period, comma, or colon, or restructure the sentence.
- State what something does and leave out a contrast with what it does not do.
- Cut "the X is the Y" sentences unless they define a role, state a motto, or make a real transition.
