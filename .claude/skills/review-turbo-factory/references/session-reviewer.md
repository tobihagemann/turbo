# Session Reviewer

Judge, for each transcript you were given, whether the path the Turbo skills took was proportionate to the outcome. Write only inside your scratch directory.

## Extract

Read each extract you were given in full, never the raw transcript. An extract holds the user's turns with the assistant text each one answers, every skill call and load, every gate with its answer, the compaction summaries, and all assistant text from the first `/resolve-pr-feedback` or `/land-pr` on. Judge only what lies inside the window, which `===` lines mark, and note when a session began before it.

To read a transcript you were given no extract for, run the `factory_data.py` script your prompt names, then read the file it writes:

```bash
python3 <script> extract --start <window start> --end <window end> --out-dir <your scratch directory> <transcript path>
```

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

Class each escape by what `/review-code` saw. **Unreviewed**: no `/review-code` run covered the code it targets, or none ran with the type whose criteria name this kind of problem; count it under **fix round** as well when that code came from an earlier round of fixes to outside-review findings. **Covered**: a run with that type covered the code; name the `claude/skills/review-code/references/<type>-review.md` file and the clause's opening words. **Gap**: a run covered the code and no criteria file names this kind of problem; state its shape in one generic sentence. When the pull request was opened in an earlier session, grep the project's other transcripts for its number or branch, extract a match, and read that extract. Mark the escape **unknown** when that does not settle its class.

Quote only the user's own words and gate text, with timestamps and the transcript path; never quote tool output, file contents, or code.

## Field Lines

Write one line per session, sessions with no path included, to `fields.txt` in your scratch directory. A script sums them and rejects a line with any other value, so use only the values given and keep every field. In a session with several tasks, take `route`, `plan file`, `survey`, and `QA` from the largest task Turbo skills drove, and count `gates against`, `stalls`, and `escapes` over the whole session:

```
<first 8 characters of the session id> | route: <value>→<value> | plan file: <value> | survey: <value> | QA: <value>→<value> | gates against: other choice N, second opinion N | stalls: N | escapes: unreviewed N, fix round N, covered N, gap N, unknown N | judgment: <value>
```

- **route** — what `/plan` or `/discuss-change` recommended, then what was taken, each `plan file`, `direct`, or `none`. Work an existing plan governs is `none→none`.
- **plan file** — `none`; `written, review changed N decisions` for a plan written in this session; `written earlier` for one an earlier session wrote; or `written earlier, review changed N decisions` when this session ran its review. Count a decision only when plan review changed something the user had settled or approved, or put a new choice to the user. An applied finding that did neither does not count.
- **survey** — `none`, `changed a decision`, or `no effect`
- **QA** — what the close-out gate recommended, then what was picked, each `full`, `review fixes`, `quick`, `plain commit`, or `none`. Stopping without a close-out is `none`. Write `plan-governed→full` when a plan sent the work to `/finalize` without a gate, and `typed→<value>` when the user typed the close-out skill.
- **gates against** — `other choice` counts each `AskUserQuestion` answer to a Turbo skill's gate that picked an option other than the recommended one or typed something that replaces it. `second opinion` counts each "Get a second opinion" there. Leave out gates without a recommendation, typed text that takes the recommended option with an addition, and questions asked in prose.
- **stalls** — points where a session stopped at or inside a skill with a next step pending and no question open, whether or not the user got it going again. A wait at a gate, a usage limit, a harness error, and a slow command are no stalls.
- **escapes** — `fix round` counts those among `unreviewed`
- **judgment** — `too heavy`, `proportionate`, `too light`, or `no path`

## Report

Return one block per session, then a short list of patterns you saw in more than one session.
