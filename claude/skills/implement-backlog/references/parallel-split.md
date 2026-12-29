# Implement Backlog: Parallel Split

Hand each parallel set the user confirmed in SKILL.md Step 3 to an extra session. The main fixes the user chose an extra session for in another repository form one set per repository, an **outside set**. Its lane is the one its entries' **Type** names, or plan when they differ. A set's checkout is the repo root SKILL.md Step 1 resolved, or, for an outside set, the other repository's main checkout.

## Task Tracking

Use `TaskCreate` to create a task for each phase:

1. Get the extra sessions
2. Brief each extra session

## Phase 1: Get the Extra Sessions

### Inside tmux

When `$TMUX` is set, open the extra sessions yourself in panes beside this one. Run each tmux command via the Bash tool (`dangerouslyDisableSandbox: true`), with `<root>` the set's checkout. Open the first session beside this pane:

```bash
tmux split-window -h -d -t "$TMUX_PANE" -c "<root>" -P -F '#{pane_id}' claude
```

Open each further one below the pane opened before it, with `-v` in place of `-h` and that pane's id in place of `"$TMUX_PANE"`. When tmux refuses a split for lack of space, open that session in a window of its own with `tmux new-window -d -c "<root>" -P -F '#{pane_id}' claude`. When `$CLAUDE_CONFIG_DIR` is set, add `-e "CLAUDE_CONFIG_DIR=$CLAUDE_CONFIG_DIR"` to each of these commands. Note each pane id they print, with the set it is for.

Then use the ListAgents tool. The extra sessions are the ones whose tmux location ends in a noted pane id. While a noted pane id appears in no session's location, read what that pane displays with `tmux capture-pane -p -t <pane id>`, then list again, up to five listings in all.

When a tmux command fails or is refused, or a noted pane id still appears in no session's location after the fifth listing, report what each such pane displays and follow Outside tmux for the sessions still missing. Otherwise, continue with Phase 2.

### Outside tmux

Output how many extra sessions the split still needs in each checkout, and ask the user to open that many Claude Code sessions there. Then use `AskUserQuestion` to confirm, with two options: the sessions are open, or run without the missing sessions.

A set left without a session stays in its repository's backlog.

When the user chose to run without the missing sessions and no extra session was found, mark Phase 2 completed, then use the TaskList tool and proceed to any remaining task.

Otherwise, use the ListAgents tool. The extra sessions are the local sessions in a set's checkout that the SKILL.md Step 3 listing did not show. When fewer appeared in this repository than the split needs, hand out the parallel sets in the order Step 3 named them. When more appeared in a checkout, use `AskUserQuestion` to ask which ones to brief.

## Phase 2: Brief Each Extra Session

A session renames itself within seconds of starting. When the latest listing shows an extra session that started less than ten seconds ago, run `sleep 10` and use the ListAgents tool again. Match each extra session by the bracketed ref beside its name, and use the name the latest listing shows.

Send each extra session one message with the SendMessage tool, using this template:

```
[Opening for the set's lane]

Main checkout: [absolute path of the set's checkout]. Once in a worktree, copy from the main checkout each file the worktree lacks that the work needs, such as gitignored local configuration or untracked project instructions, and leave each copied file out of every commit.

The entries were validated against the code in the session that sent this.

Lane: [direct, investigate, or plan]

Working set:
- [summary] — [Where] — [what the validation established is still to do]

Sets other sessions are working at the same time:
- [session name, with the bracketed ref ListAgents shows beside it]: [each entry's summary, and the files it touches]

A session's name can change. ListAgents shows its current name beside the same ref.

Sets may share files. When your work turns out to change the same code as another session's set, message that session before editing it.
```

Fill the opening by lane:

- **Direct or investigate** — "Enter a git worktree of your own with the EnterWorktree tool. Then invoke `/implement-backlog` via the Skill tool with the working set and lane below."
- **Plan** — "Stay in this checkout and change no file outside `.turbo/`. Invoke `/implement-backlog` via the Skill tool with the working set and lane below. When `/plan` routes the work to a direct change, enter a git worktree of your own with the EnterWorktree tool before editing. When `/plan` writes a plan, implement it in a git worktree of your own."

In the brief of each set in this repository, list every other set in it, the confirmed working set under this session's own name included. In an outside set's brief, leave out the other sets, the sentence on how names change, and the one on shared files, and name each entry by its title in that repository's backlog.

Continue with the confirmed working set, when there is one, without waiting for the briefed sessions, and message a briefed session before changing the same code as its set. Leave each briefed session's gates to the user.

Then use the TaskList tool and proceed to any remaining task.
