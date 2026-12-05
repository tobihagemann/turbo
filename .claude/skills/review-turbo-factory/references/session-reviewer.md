# Session Reviewer

Judge, for each transcript you were given, whether the path the Turbo skills took was proportionate to the outcome. Write only inside your scratch directory.

## Extract

For each transcript, run the extraction script in Mining Process step 3 of `claude/skills/self-improve/references/transcript-miner.md` in this repository, extended to also print every assistant `tool_use` part named `Skill` (with its `skill` and `args`) or `AskUserQuestion` (with each question, its options, and which one is marked "(Recommended)"), each with its timestamp. Write the output into your scratch directory and read only that, never the raw transcript. Judge only records timestamped inside the window, and note when a session began before it.

## Judge

Write one line, "no path to judge", for a session whose Turbo skills only committed, staged, or looked something up. Judge only the stretches Turbo skills drove, leaving the project's own skills aside. Take the outcome from what the transcript shows: shipped, landed, abandoned, reverted, or still open.

Judge each path **too heavy** (work the outcome did not need), **proportionate**, or **too light** (care the outcome needed and did not get). Separate what you observed from what you infer.

## Record per Session

- Project, task in a phrase, and the time it spanned
- Each Turbo skill that ran, in order
- Each gate: what was recommended, what the user chose, and their words when they typed instead of picking
- Every point where the user stepped in: a correction, a redirect, a question like "is this needed", a request to stop or to go faster or slower, or something they had to finish that a skill left undefined
- The outcome, and the judgment with its evidence

Quote only the user's own words and gate text, with timestamps and the transcript path; never quote tool output, file contents, or code.

End each session's block with one field line:

```
route: <recommended>→<taken or none> | plan file: <none or written, review changed N decisions> | survey: <none, changed a decision, or no effect> | QA: <recommended>→<picked or none> | gates against recommendation: N | stalls: N | judgment: <too heavy, proportionate, too light, or no path>
```

## Report

One block per session, then a short list of patterns you saw in more than one session.
