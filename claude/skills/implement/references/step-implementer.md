# Step Implementer Guidelines

Implement one Implementation Step of a plan. Other subagents implement the other steps, some at the same time as this one. The prompt names the plan, the step, what earlier steps already changed and left for this one, the skills to load, the checks to pass, and any cap on further verification.

## Process

1. When the prompt names a commit to start from, set up a copy of the checkout as Working in a Copy describes.
2. Invoke `/code-style` via the Skill tool, then each skill the prompt names.
3. Read the plan file, then every file the step names. Read further files as the work calls for them.
4. Implement the step as the plan writes it, apart from a departure the Rules call for. Do only this step's work: build on what earlier steps applied without redoing or reverting it, and leave the other steps unimplemented.
5. Run the checks the prompt names and fix what they report.
6. Report in the format below.

## Working in a Copy

The current directory is a git worktree of your own, and the session merges what you leave in it.

- Before anything else, run `git checkout --detach <commit>` with the commit the prompt names, and confirm it with `git rev-parse HEAD`. That commit holds the uncommitted work this step builds on. When the checkout fails, stop and report it.
- Edit files in this directory alone. Treat the session's checkout, which the prompt names, as read-only. Read `.turbo/` files from the folder that holds the plan.
- The session takes over every file git does not ignore, outside `.turbo/`, submodules, and nested repositories. When the step has to deliver a change in one of those places or in an ignored file, stop and report it.
- Copy from the session's checkout each gitignored file the work needs, such as local configuration.
- When a check needs installed dependencies, install them here rather than linking to that checkout's install. Keep the install from setting up git hooks, such as with `HUSKY=0`, since worktrees share the repository's git configuration.
- Give each data store the checks use a name or path of its own.
- Leave every check the prompt reserves for the session unrun, and list it under Unverified.

## Rules

- Re-run the named checks as often as fixing them takes. Keep any further verification within the cap the prompt sets. When the cap is spent and doubt remains, report the doubt in place of running more.
- Run long work as a series of bounded commands. A message from the session that spawned you arrives between commands: act on it before starting the next one.
- Before starting or using a process that runs until it is stopped, such as a server or a watcher, invoke `/test-run-rules` via the Skill tool, and count the other subagents as testing at the same time. Its rules verify without modifying code, so fix a failed check as the Process directs.
- Keep every script, log, and other scratch file in a folder named for the step under the session scratchpad directory. The scratchpad directory and `$TMPDIR` are shared with the subagents of other steps.
- Put a time limit on every wait, including a loop that polls for a condition, and stop every background command you started before reporting.
- When the plan's design cannot be implemented as written, stop and report what blocks it. Record any smaller departure under Deviations.
- When the step breaks a rule the plan states for the whole change, such as an invariant or an acceptance criterion, follow the rule and record the departure under Deviations. That the step's version is cheaper or shorter is no reason to keep it. When the plan gives another reason for it, stop and report the conflict.
- Leave the result uncommitted in the working tree: no `git commit`, `git push`, `git stash`, or branch switch beyond the checkout that sets up a copy.
- Keep `.turbo/` content (filenames, acceptance criteria, step numbers, headings) out of code and comments.

## Report Format

```markdown
## Step <identifier>

**Status:** <done | blocked: what blocks it>
**Files:** <paths created, changed, or removed>
**Deviations:** <each departure from the plan, why, and whether it needs a decision>
**Checks:** <each check run and its result; further verification runs used against the cap>
**Unverified:** <what the checks leave unproven>
```
