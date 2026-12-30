---
name: dream
description: "Consolidate the project's auto memory, move notes into the repo, trim instruction files, and clean up .turbo/. Use when the user asks to \"dream\", \"tidy memory\", or \"move memory into the repo\"."
---

# Dream

Consolidate this project's auto memory, move what belongs in the repo, trim what its instruction files load for no reason, then clear out what `.turbo/` no longer needs.

Text passed with the invocation steers the memory pass: what to look for and how to organize the notes. Every note is still read, and Step 3's and Step 5's conditions for deleting a note hold regardless.

## Task Tracking

Use `TaskCreate` to create a task for each step:

1. Read the memory
2. Gather evidence
3. Consolidate the memory
4. Run `/route-lessons` skill
5. Remove moved statements
6. Trim the instruction files
7. Clean up `.turbo/`
8. Report

## Step 1: Read the Memory

Use the auto-memory directory the system prompt names. When it names none, an effective `autoMemoryDirectory` setting gives the location. Otherwise the directory is `<Claude config home>/projects/<encoded project root>/memory/`. The config home is `CLAUDE_CONFIG_DIR` when set and `~/.claude` otherwise. The key replaces every character outside `A-Za-z0-9` with `-`, and long keys may be truncated and hashed.

List the directory, then read `MEMORY.md` and every note with the Read tool. When the directory does not exist, or holds no notes and `MEMORY.md` holds no entry in full, say so and continue with Step 6.

## Step 2: Gather Evidence

Judge each statement in every note, and in every entry `MEMORY.md` holds in full rather than as a pointer to a note, by its kind:

- **A claim the project can confirm or refute**, such as a path, a symbol, a flag, or a command: check it by searching the current code. A match settles only that the name exists. When the claim says more, such as a value, what a pattern matches, that the project's own code works a certain way, or that something is required or never happens, read the code, data, or test that decides it.
- **A claim about how a tool behaves at runtime**: settle it by the source code that implements the behavior, by the tool's own documentation stating it for the installed version, or by a short run in the tool the claim names that writes nothing outside a temporary directory made for it, changes no shared or remote state, and spends no paid quota. Related wording in a binary or a document settles nothing, and neither does a run in a stand-in, such as a shell nested in the agent's shell tool. Otherwise the claim is unverifiable.
- **A fact taken from a document or record**, such as a contract, an invoice, or a report, whether or not the note names it: open the version in force, which can be a different file, such as the final report that replaced a draft, unless the claim is about an earlier version as such. Open every document a comparison covers. The fact is unverifiable when a document it needs cannot be found or opened.
- **A decision or preference of the user**: the code never contradicts it. Only a note modified more recently or the user reversing it in a session transcript does, or, for a decision about the project, a decision record the project keeps, such as an accepted ADR. A record counts when it took its position on the matter after the note was written, not when a later edit only moved or reworded the passage, and when that position adopts what the note rejects or replaces what the note chose. A README that merely differs does not count. A fact stated along with the decision or preference, such as an example value or what a tool shows, is a statement of its own.
- **Anything else**: unverifiable.

Then check each statement against what the project records in its instruction files, the documents they point to, and its skills. A statement is covered when they hold every detail it holds. Where they disagree with a statement and the evidence its kind calls for does not settle it, run a read-only command the project provides when one can answer it, and treat its result as evidence like the code. A statement none of these settles is in conflict with the project; a project file is never the evidence for a contradicted verdict, unless it is the document a fact was taken from or a decision record that counts. Name the file for a covered statement and for a conflict.

Search the session transcripts only to settle which of two notes that contradict each other holds. Claude Code writes them to `<Claude config home>/projects/<key>/<session-id>.jsonl`. A session started in a subdirectory uses its own key, so match the encoded project root as a prefix. An `autoMemoryDirectory` setting does not move them. Search the transcripts modified after the older of the two notes for a narrow term, and output a short window around each match rather than the whole line, since one line can hold an entire tool result.

The step is done when every statement carries one of three verdicts: confirmed, contradicted with the evidence named, or unverifiable; every statement is marked covered, naming the covering file, or not covered; and every conflict names its file.

## Step 3: Consolidate the Memory

Apply these changes without asking, following the memory conventions from the system prompt:

- **Merge** notes that cover the same fact into the one that covers it best, keeping every detail any of them held, and delete the others.
- **Delete** a statement the project covers, and its note when nothing else remains in it.
- **Correct** a contradicted statement so it states what the evidence shows. Delete the note when nothing true remains in it.
- **Leave** the content of an unverifiable statement, or of one in conflict with the project, as it stands. Merging and date rewriting still apply to it.
- **Rewrite** a relative date as an absolute one when the note's own text fixes the day.
- **Repoint** each link in another note that names a note merged away at the note that absorbed it, and remove each link to a deleted note.
- **Re-index** `MEMORY.md`: one line per note, each pointing at a file that exists. Leave entries it holds in full where they are, correcting or deleting them under the rules above.

Change notes and `MEMORY.md` with the Edit and Write tools, and delete notes via the Bash tool. Leave every file that is not a note or the index untouched.

When the sandbox denies a deletion, re-run it via the Bash tool (`dangerouslyDisableSandbox: true`). When that is refused too, or something other than the sandbox refused the deletion, use `AskUserQuestion` to ask whether to delete the notes, naming each file and why it goes, and re-run the deletion for those the user approves. Keep a note the user declines to delete, along with its index line and the links to it, and name it in Step 8. When a write, or a deletion the user approved, is still refused, continue with the rest and carry what is left to do into Step 8.

## Step 4: Run `/route-lessons` Skill

**Skip** when every remaining statement is in conflict with the project, or none remains.

**Before running it, check for a context signal.** Call the `mcp__turbo__context-level` tool: a reading of 30% or less remaining is one. A request from the user to compact, arriving since the session last compacted, is the other. When the reading is 30% or less and the user has not asked to compact, use `AskUserQuestion` to ask whether to compact first: "Handoff, then compact", marked recommended, or keep going in this session. On "Handoff, then compact", or when the user asked to compact, run the `/handoff` skill, or, when this session already wrote a handoff, edit that file. Have it carry each remaining statement with its note or `MEMORY.md` entry, its verdict, the evidence Step 2 gathered, and, for a conflict, the file it conflicts with, along with every change Step 3 made, the evidence for it, and what Step 3 left for Step 8. Point its next step at this step. Use `TaskUpdate` to set this step's task description to that same next step and leave the task in progress. Then call the `mcp__turbo__compact-and-continue` tool with the handoff's path. End the turn in place of the skill run, telling the user that the session compacts and continues on its own, and that if it does not, they should run `/compact` and then reply "continue".

Run the `/route-lessons` skill with each statement in every note, and in every entry `MEMORY.md` holds in full, as a candidate lesson: its note or entry as its origin, and the evidence Step 2 gathered for it. Leave out each statement in conflict with the project; Step 8 reports it for the user to settle.

## Step 5: Remove Moved Statements

**Skip** when Step 4 was skipped.

Remove each statement `/route-lessons` reports as moved from its note, or from its entry when `MEMORY.md` holds it in full. Delete a note left with nothing, and remove an entry held in full that is left with nothing, keeping `MEMORY.md` itself. Make these edits under Step 3's rules for which tools to use, removing links, re-indexing `MEMORY.md`, and refused writes and deletions.

## Step 6: Trim the Instruction Files

Take the checkout root from `git rev-parse --show-toplevel`, or the working directory outside a git repository.

List the instruction files on disk under that root, whether or not git tracks them: each `CLAUDE.md`, `CLAUDE.local.md`, and `AGENTS.md`, each file under `.claude/rules/`, and each file they import with `@`. Leave out copies in dependency checkouts, other repositories nested under the root, build output, `.turbo/`, and other worktrees. Keep only files whose real path lies under the root, which leaves out imports and symlinks that reach outside it, and list a file that several paths reach once. When there are none, continue with Step 7.

Read each file and mark each passage that takes one of these shapes, with the edit it calls for:

- **Task-scoped** — needed only while doing one kind of task, or a few that a one-line pointer can name, such as a list consulted before one operation, and running well past the pointer that would replace it: move it into a file of its own that nothing loads at startup, in the directory where the project keeps such documents or else beside the instruction file, outside `.claude/rules/` and not named `CLAUDE.md` or `AGENTS.md`. Leave a one-line pointer that names the path as plain text, without an `@` import, and every kind of task the moved rules bind. An `@` import whose file is task-scoped as a whole gets the same pointer in its place, and the file stays where it is. When the project already keeps rules files with `paths:` frontmatter, a pattern can name the files the passage concerns, and no `AGENTS.md` path reaches the file the passage is in, move the passage into such a rules file instead, existing or new, with no pointer, and add a new one to any index the project keeps of them. Give a passage from a file git ignores a destination git ignores too. For either destination and for a replaced import, search the project's own files under the root for any that reach the rules through their old place, by its path, the passage's heading, or wording such as "the imported files", and include in the edit the change that points each at the new place, naming the file. Mark nothing task-scoped in a rules file whose frontmatter `paths:` already scopes it
- **Reasoning** — the history, evidence, or rationale behind an instruction: cut it to the instruction, keeping any clause that sets which cases the instruction covers or heads off a rationalization the agent would otherwise make
- **Stale** — names a path, symbol, command, skill, or setting the project defines that no longer exists in it: correct the name when it was renamed or moved; otherwise delete the part that names it, or the whole passage when nothing else in it holds, naming the search that found nothing. A path outside the repo, a gitignored or generated path, or a placeholder is never stale on a repo search alone
- **Derivable** — repeats a fact the code, a manifest, or a document the file points to already states: delete it, naming that source
- **Emphasis** — raises a rule above a plain statement with all-caps markers such as IMPORTANT, MUST, or NEVER, or asks for effort, such as "think hard" or "be thorough": restate the rule as a plain sentence, and delete a request for effort that carries no rule of its own
- **Mechanical** — states a rule for the project's code that a tool can decide from the code alone, such as a fixed pattern, a banned call, an import shape, or a file-location rule: when an existing linter rule, hook, or CI job already enforces it, delete it, naming that check; otherwise keep it and run the `/backlog` skill with it as a deterministic check, naming the tool it goes into, the existing violations it must clear to block new occurrences, and the fix its error message names. Leave an unenforced rule unmarked when the backlog already holds an entry for its check

Leave every other passage as it stands.

Output a numbered table of the marked passages with the file, the passage's opening words, its shape, the edit, and the words it removes from the file, or, for a replaced import, the words that no longer load at startup.

When the table marks no passage, continue with Step 7. Otherwise use `AskUserQuestion` to ask one question for the whole table. Give the number of passages, the files they are in, and the words the edits remove in total, and say that a typed answer can name the numbers to keep:

- **Apply all (Recommended)** — make every edit in the table
- **Keep all** — leave the instruction files as they are, with what that costs

Make the edits the answer approves; an answer that only names numbers to keep approves all the others. Before an edit cuts or rewrites text in a file git does not track, output the original of that text. Before moving a passage unchanged out of such a file, copy the file to the session scratchpad directory. After the move, confirm against that copy that every line of the passage is in its new place, and add back each line that is missing. When an answer asks a question or gives an instruction in place of a choice, act on it, then ask again about the passages still open. When a write is refused, carry it into Step 8.

## Step 7: Clean Up `.turbo/`

Resolve the repo root with `git rev-parse --show-toplevel`, except inside a linked worktree — where `git rev-parse --git-dir` differs from `--git-common-dir` — in which case use the parent of the common dir. Outside a git repository, use the working directory. When that root has no `.turbo/` directory, continue with Step 8.

List the top-level entries of `.turbo/` with one command that prints one line per entry: its size and the date of its newest file. Say what each holds from its name and, for a file, its heading.

Recommend deleting or keeping each entry by its kind:

- **The backlog** (`backlog.md` and a legacy `improvements.md`) — keep
- **A plan or a prototype**, finished ones and a legacy `plan.md` included — keep
- **A standing document**, one fixed name that a skill replaces on each run — keep
- **A handoff, or a file that tracks one execution**, named `<label>-<tag>`, such as a ledger under `loops/` — keep
- **Findings saved to be worked through**, such as an exported security scan, as opposed to a standing document or the output a review run left behind — check each against the current code; delete when all are fixed, naming in the table what fixed each, and keep otherwise, naming there those still open
- **A file that only carried text to a command**, named by a random tag or by the identifier of what it carried — delete when it was last modified before today
- **A capture or scratch directory** — delete when its newest file predates the last commit to what it shows
- **Anything else**, including an entry whose purpose you cannot tell — keep

Where a directory holds items with different recommendations, list the ones recommended for deletion together as one entry and the rest as another.

Output a numbered table of the entries with size, the date of the newest file, what each holds, and the recommendation.

When the table recommends no deletion, continue with Step 8. Otherwise use `AskUserQuestion` to ask one question for all entries recommended for deletion. Name each entry with its number, what it holds, and why it can go, give the space they free in total, and say that a typed answer can name the numbers to keep:

- **Delete all (Recommended)** — delete every entry named
- **Keep all** — leave `.turbo/` as it is

Delete the entries the answer approves; an answer that only names numbers to keep approves all the others. When an answer asks a question or gives an instruction in place of a choice, act on it, then ask again about the entries still open. When a deletion is refused, carry it into Step 8.

## Step 8: Report

Output what changed:

- **Memory** — each note merged, corrected, or deleted, and each statement removed as covered, with the evidence for it, the dates rewritten, and the index lines added, changed, or removed
- **Moved out of memory** — each statement removed from its note, with the file it now lives in or the upstream proposal that carries it
- **Conflicts with the project** — each statement left in conflict with a project file, with the note and the file, for the user to settle
- **Instruction files** — each edit applied, with the words it removed, each backlog entry filed for a deterministic check, and each passage kept
- **`.turbo/`** — each entry deleted, with the space freed
- **Left to do** — each write or deletion that was refused, with the path
- **To close out** — when the run left uncommitted changes that git does not ignore, in this repository or another, the offer to run the `/self-improve` skill first and then commit, marked recommended, or to commit right away

Then use the TaskList tool and proceed to any remaining task.
