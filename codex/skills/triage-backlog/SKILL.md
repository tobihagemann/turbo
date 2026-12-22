---
name: triage-backlog
description: "Triage .turbo/backlog.md: merge duplicates and decide with the user what to keep or drop. Use when the user asks to \"triage the backlog\", \"clean up the backlog\", or \"groom the backlog\"."
---

# Triage Backlog

Decide, entry by entry, which improvements in `.turbo/backlog.md` are worth keeping.

## Step 1: Read the Backlog and Merge Duplicates

Resolve the repo root with `git rev-parse --show-toplevel`, except inside a linked worktree — where `git rev-parse --git-dir` differs from `--git-common-dir` — in which case use the parent of the common dir.

When that root holds the legacy `.turbo/improvements.md`, carry it into `.turbo/backlog.md` before reading, with `apply_patch`. When `.turbo/backlog.md` does not exist, write the legacy content there with its `# Improvements` header changed to `# Backlog`. Otherwise, append each legacy entry that `.turbo/backlog.md` does not already hold word for word. Once `.turbo/backlog.md` holds every legacy entry, delete the legacy file. When the write or the deletion is refused, tell the user what is left to do.

Read `.turbo/backlog.md` under that root. When it does not exist or holds no entries, present "No backlog entries to triage." Then call `update_plan` to mark this step completed and continue with the next step of the active workflow.

Remove from every entry its **Validated** line and the command lines nested under it, and write the backlog back.

Merge entries that cover the same improvement into one entry that keeps every detail either held, write the merged entries back, and output which ones were merged. Update each **Paired with** line in counterpart entries that names a title the merge retired.

Number the remaining entries in file order.

## Step 2: Assess Each Entry

Work from each entry's own text. Read the code an entry names only when its text is too thin to say what the entry is for.

For each entry, settle two parts, without outputting them yet:

- **Story** — one sentence naming who benefits and what they get, in plain language a reader who has not seen the code can follow. When nothing changes for the person using the software, tell it from the maintainer's side: what the entry simplifies.
- **Recommendation** — keep or drop, with a one-line reason.

Recommend dropping an entry when its text or this session shows the work is already done. Recommend keeping any other entry whose text says the user asked for it, even when a drop criterion below fits it. Judge the rest on these criteria: recommend keeping one that serves a goal the person using the software actually has, fixes a problem that was observed, or simplifies existing code. Recommend dropping one that is theoretical or was never observed, is decoration, would be resolved by another entry's fix, or adds machinery no requirement demands. For an entry carrying a **Revisit** line, apply these criteria to the fuller version it describes as though its condition held; the condition being unmet is no ground to drop it. When the entry's text settles neither, or the entry fits both a keep and a drop criterion, recommend neither and name what is unclear.

## Step 3: Decide Keep or Drop

Keep each entry Step 2 recommends keeping, without asking. For the others, use `request_user_input`, one question per entry in number order, filling each call to its three-question limit:

- **Header** — `#<number>`
- **Question** — the entry's summary, then its story, then what is unclear when Step 2 recommended neither, ending with "Keep or drop?"
- **Options** — **Keep** and **Drop**. When Step 2 recommended dropping, list **Drop** first with "(Recommended)" appended and the reason in its description, and say in **Keep**'s description what choosing it gives up. When neither is recommended, list **Keep** first unlabeled and say in each description what choosing it gives up.

Delete an entry only after the user's answer drops it. After each call, delete the entries the user dropped from `.turbo/backlog.md`. When a dropped entry carries a **Paired with** line, remove that reference from each counterpart entry it names. When an answer asks a question or gives an instruction in place of a choice, act on it, then ask about that entry again when keep or drop is still open.

Repeat until every entry is decided.

## Step 4: Report

Delete `.turbo/backlog.md` when no entries remain. Output the entry count as read and the count remaining, followed by the summaries of the dropped and merged entries, then one bullet per entry kept without asking, with `#<number>`, its summary, and the reason for keeping it. Say that the user can name any of them to drop, and drop those as Step 3 does.

Then call `update_plan` to mark this step completed and continue with the next step of the active workflow.
