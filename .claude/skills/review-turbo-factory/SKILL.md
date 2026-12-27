---
name: review-turbo-factory
description: "Review the past week's Turbo sessions for paths too heavy or too light, then write a trend report and lesson handoffs. Use when asked to \"review the turbo factory\" or \"evaluate the week's sessions\"."
---

# Review Turbo Factory

Judge whether the paths Turbo skills took since the last review were proportionate to their outcomes, and turn what misfired, and each skill section or instruction file that grew past the trim threshold, into lesson handoffs. Write only under `.turbo/`; edit no other file and commit nothing.

## Task Tracking

At the start, use `TaskCreate` to create a task for each step:

1. Find the sessions
2. Review the sessions
3. Write the report
4. Write the lesson handoffs

## Step 1: Find the Sessions

Read the newest report in `.turbo/factory-reviews/` and take the window's start from the end timestamp its header records. When fewer than six days have passed since then, present "The last review ended <timestamp>; the next one runs once a week has passed." Mark Steps 2 through 4 completed, then use the TaskList tool and proceed to any remaining task. When no report exists, start seven days ago. The window ends now.

Collect the sessions with a record inside the window that loaded a shipped Turbo skill, then extract them. Pass the window as UTC timestamps, such as `2026-01-31T17:00:00Z`:

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/factory_data.py find --start <start> --end <end> --out <scratchpad>/sessions.json
python3 ${CLAUDE_SKILL_DIR}/scripts/factory_data.py extract --start <start> --end <end> --sessions <scratchpad>/sessions.json --out-dir <scratchpad>/extracts
```

`find` leaves out sessions that ran `/review-turbo-factory` or `/apply-turbo-handoffs`, this one included, sessions started in a scratch directory, and a transcript that a resumed copy holds in full. It prints how many it left out for each reason. `sessions.json` lists each session's `id`, `path`, `cwd`, `first` and `last` timestamps, and `skills`. `extract` writes `<id>.txt` per session and prints each file's size.

When no session remains, mark Step 2 completed, measure the trim candidates and write the report as Step 3 describes with "no Turbo sessions" in place of the rates, and run Step 4 on the trim candidates alone.

## Step 2: Review the Sessions

Split the sessions into batches of up to about 300 kB of extracts, small enough that one agent can read every extract in full, keeping a project's sessions together where a batch allows. Emit one Agent tool call per batch, all in one assistant message. Each Agent call uses `model: "opus"` and no `name`. Wait for every agent to report before continuing. Do not begin the next step on a partial set, and do not relaunch an agent that has not yet reported.

Each agent's prompt names its sessions' extracts and transcript paths, `${CLAUDE_SKILL_DIR}/scripts/factory_data.py`, the window's start and end timestamps, and a scratch directory of its own, uniquely named under the session scratchpad directory, and tells it to read `${CLAUDE_SKILL_DIR}/references/session-reviewer.md` and follow it. It also tells the agent to treat every working tree and git index it reaches as read-only, to read other refs with `git show <ref>:<path>` rather than `git checkout` or `git switch`, and to write only inside its scratch directory.

## Step 3: Write the Report

Sum the field lines the agents wrote and read the recorded answer to every gate:

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/factory_data.py fields --sessions <scratchpad>/sessions.json <each agent's scratch directory>/fields.txt
python3 ${CLAUDE_SKILL_DIR}/scripts/factory_data.py gates --start <start> --end <end> --sessions <scratchpad>/sessions.json --out <scratchpad>/gates.json
```

`fields` names each line it could not read and each session without one: settle those from the agent's report before using the sums. Take every rate from `fields`, which covers the stretches Turbo skills drove.

`gates` covers every answered question, those of the project's own skills included, so use it to find patterns rather than for the rates. It groups the questions by recommended option, with how often it was taken, how long the question waited, and the other answers, and says how many questions sit in groups too rare to list. `gates.json` holds each question with its `session`, `cwd`, `asked` timestamp, `minutes` waited, `options`, `recommended` option, `answer`, `note`, and `outcome`. A Turbo gate nearly always answered the same way, or one that held finished work while it waited, is a pattern that misfired.

Express each count as a rate or share of the sessions judged, so windows of different length compare: routes recommended and overrides, plan files written and how often their review changed a decision, surveys that changed a decision, QA depth recommended and picked, gate answers against the recommendation, stalls, escapes per session judged with each class's share of all escapes (unreviewed, of which fix round, covered, gap, unknown), and paths judged too heavy or too light. Read the previous report and set each rate beside its value there.

Measure which skill sections and instruction files grew:

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/factory_data.py growth --start <start>
```

It compares the last commit before the window with `HEAD` and prints each `## ` section of 1,000 words or more that grew by 200 or more, and each instruction file that grew by 200 or more, with both word counts and the commits behind the growth. Take each as a trim candidate, leaving out growth a commit moved in from another file whose words it removed there.

Write the report to `.turbo/factory-reviews/<YYYY-MM-DD>.md` with today's date, appending `-2`, `-3`, and so on when the path exists. State the path before writing. Its header records the window's start and end timestamps and its length. Then come the rates with their trend, each pattern that misfired with the sessions behind it, each escape gap shape with the sessions behind it, each trim candidate with both word counts, what worked as intended, and each batch whose agent failed or returned nothing, as unreviewed.

## Step 4: Write the Lesson Handoffs

Take each pattern that misfired in two or more sessions, or once where the user corrected it outright, and each trim candidate. An escape gap shape the agents reported in two or more sessions counts as such a pattern, targeting the `/review-code` criteria file it belongs in. Read the pending handoffs in `.turbo/handoff/` and leave out a pattern or trim candidate one of them already proposes. Search auto memory and the target's git history for a decision or an earlier decline that covers the pattern. For a trim candidate, a covering decision is one about that section's or file's length or an earlier trim of it; the commits that grew it are its evidence, not a decision. Treat it as open to revision: when the evidence contradicts it, propose the lesson anyway, naming the decision and the evidence that cuts against it; when the evidence agrees with it, leave the pattern out and name the decision in the report.

Write the lessons with the Write tool into one handoff at `.turbo/handoff/<YYYY-MM-DD>-turbo-lessons-factory-review.md`, appending `-2`, `-3`, and so on when the path exists. State the path before writing. Record per lesson:

- The Turbo file it targets: a skill under `claude/skills/<name>/`, an instruction or convention file, or the mod
- The change, where it belongs, and what the user gets from it; for a skill section trim candidate, running `/write-skill` on the section following the "Trim an Accreted Section" part of `/write-skill`'s `references/evaluation.md`, whose approved form is the cut that procedure settles on; for an instruction file trim candidate, moving what only one kind of task needs into a file of its own and cutting reasoning, stale, and derivable passages
- The evidence: transcript paths and the user's words with timestamps, with each incident described by what happened in the workflow, leaving out project-specific code, data, and names; for a trim candidate, its two word counts and the commits that grew it in the window
- Any decision or decline it revisits
- Its origin: the report's path

When no pattern or trim candidate qualifies, write no handoff and say so.

Present the report path and the handoff path, if any, with a one-line summary per lesson.

Then use the TaskList tool and proceed to any remaining task.
