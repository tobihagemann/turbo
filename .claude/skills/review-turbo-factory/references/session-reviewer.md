# Session Reviewer

Judge, for each transcript you were given, whether the path the Turbo skills took was proportionate to the outcome. Write only inside your scratch directory.

## Extract

For each transcript, run the extraction script in Mining Process step 3 of `claude/skills/self-improve/references/transcript-miner.md` in this repository, extended to also print every assistant `tool_use` part named `Skill` (with its `skill` and `args`) or `AskUserQuestion` (with each question, its options, and which one is marked "(Recommended)"), each with its timestamp, and every assistant `text` part from the first `/resolve-pr-feedback` or `/land-pr` load onward. Write the output into your scratch directory and read only that, never the raw transcript. Judge only records timestamped inside the window, and note when a session began before it.

## Judge

Write one line, "no path to judge", for a session whose Turbo skills only committed, staged, or looked something up. Judge only the stretches Turbo skills drove, leaving the project's own skills aside. Take the outcome from what the transcript shows: shipped, landed, abandoned, reverted, or still open.

Judge each path **too heavy** (work the outcome did not need), **proportionate**, or **too light** (care the outcome needed and did not get). Separate what you observed from what you infer.

## Record per Session

- Project, task in a phrase, and the time it spanned
- Each Turbo skill that ran, in order
- Each gate: what was recommended, what the user chose, and their words when they typed instead of picking
- Every point where the user stepped in: a correction, a redirect, a question like "is this needed", a request to stop or to go faster or slower, or something they had to finish that a skill left undefined
- Each escape, a finding from an outside reviewer on a pull request that the session accepted and fixed: the bot's name or "a person", its gist in generic terms, and its class
- The outcome, and the judgment with its evidence

Class each escape by what `/review-code` saw. **Unreviewed**: no `/review-code` run covered the code it targets, or none ran with the type whose criteria name this kind of problem; count it under **fix round** as well when that code came from an earlier round of fixes to outside-review findings. **Covered**: a run with that type covered the code; name the `claude/skills/review-code/references/<type>-review.md` file and the clause's opening words. **Gap**: a run covered the code and no criteria file names this kind of problem; state its shape in one generic sentence. When the pull request was opened in an earlier session, grep the project's other transcripts for its number or branch, extract a match as above, and read that extract. Mark the escape **unknown** when that does not settle its class.

Quote only the user's own words and gate text, with timestamps and the transcript path; never quote tool output, file contents, or code.

End each session's block with one field line:

```
route: <recommended>→<taken or none> | plan file: <none or written, review changed N decisions> | survey: <none, changed a decision, or no effect> | QA: <recommended>→<picked or none> | gates against recommendation: N | stalls: N | escapes: unreviewed N (fix round N), covered N, gap N, unknown N | judgment: <too heavy, proportionate, too light, or no path>
```

## Report

One block per session, then a short list of patterns you saw in more than one session.
