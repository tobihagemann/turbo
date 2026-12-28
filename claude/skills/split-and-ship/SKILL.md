---
name: split-and-ship
description: "Ship an approved split plan as one branch and PR per change group, or as sequential commits. Use when the user asks to \"split and ship\" or \"create separate PRs\"."
---

# Split and Ship

Ship an approved split plan so each change group becomes its own reviewable unit, either as a separate branch and PR or as a sequential commit on one branch.

## Task Tracking

At the start, use `TaskCreate` to create a task for each phase:

1. Verify the groups and choose a shipping path
2. Ship as separate branches and PRs (if chosen)
3. Ship as commits on one branch (if chosen)

## Step 1: Verify the Groups and Choose a Shipping Path

Use the approved, ordered groups and their dependencies from the conversation. Before any handoff in this step, use `TaskUpdate` to close all three tasks for this split invocation as handed off, preserving any parent tasks. The router owns the remaining shipping work.

If the user invoked this skill directly without approved groups, hand off to the `/ship` skill with their split request and return its outcome. It owns grouping and calls this skill with the approved plan.

Compare the full staged diff with the approved groups, hunk by hunk for shared files. If unrelated changes are staged, leave the index intact and resolve the mismatch with the user. If approved hunks still need staging, hand off to the `/ship` skill with the approved plan and return its outcome. Choose the shipping path only once the index matches.

Detect the repository state:

- Default branch: `gh repo view --json defaultBranchRef --jq '.defaultBranchRef.name'`
- Current branch name, and whether it tracks an upstream
- Whether an open PR exists for the current branch (`gh pr view --json state`); a closed or merged one counts as none

Sample the prevailing workflow from recent default-branch history (`git log --first-parent origin/<default-branch> -n 30 --pretty=%s`): judge whether changes mostly land through pull requests (merge-PR commits or `(#N)`-suffixed squash commits) or are committed directly to the default branch. When the sample holds both kinds and PR-landed commits do not dominate, the history is mixed. When the sample shows only direct commits, run `gh pr list --state merged --base <default-branch> --limit 10`: merged pull requests make the history mixed.

Ask the question below in every run. Arguments another skill passed, an earlier approval to push, and the wording of a close-out option the user picked do not answer it. Take a path as chosen without asking only when the user named it for this change in their own words, those words fit exactly one of the options below, and the user chose the split themselves. Then output as text what that option's description would have said. When the user named a path and only the split is open, ask with that path recommended.

Output a one-line summary of the detected state as text. Then use `AskUserQuestion` to choose how to ship the groups. Name the groups in the question and say that answering "ship together" ships them as one unit; on that answer, hand off to the `/ship-together` skill with the whole scope. Offer these options:

- **Separate branches and PRs** — one branch and PR per group (Step 2)
- **Commit groups into one PR** — one commit per group on one branch, then push and open a single PR; say "update the PR" when the current branch has an open PR, and on the default branch create a feature branch first (Step 3)
- **Commit each group and push** — one commit per group on the current branch, then push (Step 3)
- **Commit each group only** — one commit per group on the current branch, no push (Step 3)

On a branch other than the default branch that has no upstream, in a direct-commit or mixed history, offer **Commit each group and push to `<default-branch>`** in place of **Commit each group and push**: one commit per group on the current branch, rebased onto `origin/<default-branch>` and pushed to `<default-branch>` (Step 3). Say in its description that the rebase runs outside the sandbox. When `git log --oneline origin/<default-branch>..HEAD` lists commits already on the branch, name them in its description as landing too. Outside a linked worktree (where `git rev-parse --git-dir` and `--git-common-dir` name the same directory), say in its description that the checkout then switches to `<default-branch>`, also outside the sandbox, and the branch is deleted. Name pushing the branch itself in the question as available under "Other", and take an answer asking for it as **Commit each group and push**.

Recommend the option that fits this repo by listing it first and labeling it `(Recommended)`: a PR-based history recommends separate branches and PRs, or one PR when each group builds on the one before and they ship as one feature; a direct-commit history recommends committing each group and pushing. When the change touches what a CI job checks, that job runs on pull requests, and this machine cannot run its checks, such as a changed workflow file or tests of another operating system's behavior, name the job in the question and recommend an option that opens or updates a PR whatever the history, since it runs the job before the change reaches `<default-branch>`. Otherwise, in a mixed history, recommend committing each group and pushing when that push reaches `<default-branch>`, this session closed the change out, its checks covered the change's risks, and no independent review read the whole change. A review of only later edits or fixes is not one. Mark no option recommended when any of these does not hold. In a mixed history, also give in the one-line summary the sample's counts of PR-landed and direct commits, or, when the sample held only direct commits, the number of merged pull requests `gh pr list` found.

If the user declines (asks to abort, or gives a free-form "Other" answer that names no way to ship), leave the changes staged and do not commit.

## Step 2: Ship as Separate Branches and PRs

Take this step only when the user chose separate branches and PRs. Run each git command in it that writes the working tree with the Bash tool's `dangerouslyDisableSandbox: true` from its first attempt: the stash, the checkouts and resets, and the commits, whose hooks may rewrite files.

### Prepare the working tree

Stash all changes, untracked files included, without unstaging first: `git stash push --include-untracked -m 'split-and-ship <tag>'`. The tag is the output of `head -c 4 /dev/urandom | xxd -p`. Every worktree of the repository shares the stash list, so `<stash>` below is the commit of the entry whose message carries the tag in `git stash list --format='%gd %H %s'`, never a position such as `stash@{0}`.

Verify the tagged entry exists and `git status --short` lists nothing the stash should have taken before proceeding. Entries for a submodule, a nested repository, or files a stashed ignore rule had hidden may remain. When either check fails, stop and report where the changes now are.

### Ship each group

Use `TaskCreate` to create a task for each group. Process groups in order.

A group is held when it builds on a group whose PR was handed over for editing and is neither posted nor cancelled yet, or when it builds on a held group. Leave a held group unshipped and continue with the next group.

For each group:

1. **Determine branch**: If the current branch already has an open PR and this group's changes align with the PR's purpose, stay on the current branch. Otherwise, use `AskUserQuestion` to confirm the proposed branch name and create it from the appropriate base:
   - Group that builds on an earlier group: branch from that group's branch (stacked)
   - Group with no dependencies: branch from the default branch (independent)
2. **Restore and stage** this group's files from the stash's staged snapshot (`git checkout '<stash>^2' -- <files>` restores and stages in one operation). For files with hunks belonging to different groups, restore the file, use Edit to remove the unwanted hunks, then re-stage it (`git add <file>`): for an independent group, remove every other group's hunks; for a stacked group, remove only later groups' hunks (earlier groups' hunks are already in its base). Before committing a stacked group, check its staged diff against HEAD and restore from HEAD any earlier group's content it would revert. After committing, reset the working tree (`git checkout -- .`) to clean up before the next group.
3. **Commit**: run the `/commit-rules` skill to load commit message rules, then commit the staged changes following them
4. **Push and create or update PR**:
   - Staying on existing branch with an open PR: run the `/pr` skill, then `git push`
   - New branch: `git push -u origin <branch>`, then run the `/pr` skill targeting the appropriate base (default branch for independent groups, previous group's branch for stacked groups). When git reports that it could not write the upstream branch configuration, confirm the push landed with `git rev-parse --verify --quiet refs/remotes/origin/<branch>`, then run `git branch --set-upstream-to=origin/<branch>` via the Bash tool (`dangerouslyDisableSandbox: true`) before running the `/pr` skill

When held groups remain once every other group has shipped, output which groups are held, which handed-over PR each waits on, and that the stash entry tagged `<tag>` holds their changes. Keep the stash and end the turn.

Once a handed-over PR is posted, take the groups it held through the same four steps in order, branching each from the current tip of the branch it builds on. When that PR is cancelled instead, use `AskUserQuestion` to ask whether to ship the groups it held stacked on its branch, which has no PR, or to leave them unshipped.

### Clean up and summarize

1. Drop the stash entry whose commit is `<stash>`, looking up its current `stash@{n}` with `git stash list --format='%gd %H %s'`. When no entry carries that commit, drop nothing and report it
2. Check out the last created branch
3. Output a summary table: group name, branch, PR URL, and base branch. For a group whose PR was not posted, print the handed-over body file path in place of the URL.

Then use the TaskList tool and proceed to any remaining task.

## Step 3: Ship as Commits on One Branch

Take this step only when the user chose to commit each group. When the chosen option creates a PR and the current branch is the default branch, suggest a branch name based on the groups, use `AskUserQuestion` to confirm or adjust it, and create and switch to it with `git checkout -b <branch-name>`. Otherwise this path stays on the current branch.

### Choose the commit mode

Read the repository's commit hooks (the directory `git config core.hooksPath` names, else `hooks/` under `git rev-parse --git-common-dir`) and the configuration they run. Use **index mode** when no commit hook runs, or when each group's commit hooks would see the same inputs as in a checkout holding only that group: they check only the staged files, or nothing still uncommitted outside the group being committed (later groups, unstaged edits, untracked files) falls within what they check. Treat a hook whose inputs you cannot determine as checking everything. Otherwise use **isolated mode**. State the mode and the reason in one line.

Run the `/commit-rules` skill to load commit message rules. Use `TaskCreate` to create a task for each group. Process groups in order.

### Index mode

Build every commit in the index and leave the working tree untouched. Record the staged state with `git write-tree`; `<tree>` below is the tree ID it prints. Write `<tree>` into each group task's description, then unstage everything with `git reset -q`.

For each group:

1. **Stage** this group's files from the snapshot with `git restore --staged --source=<tree> -- <files>`. For a file with hunks belonging to later groups, write `git show '<tree>:<file>'` to a file in the session scratchpad directory, use Edit to remove the later groups' hunks there, and stage that copy with `git update-index --add --cacheinfo <mode>,<blob>,<file>`, where `<blob>` is the output of `git hash-object -w --no-filters <copy>` and `<mode>` comes from `git ls-tree <tree> -- <file>`.
2. **Commit** the staged changes with a message following the loaded rules. Before each attempt, record the expected tree with `git write-tree`, and note which of this group's files belong to no later group and have a working copy matching the snapshot (`git diff --quiet <tree> -- <file>`); a hook's change to one of those files is a hook fix. When a hook fails after changing files, re-stage its hook fixes (`git add <file>`) and retry, and stop and report any other file it changed. Once the commit lands, every file `git diff --no-renames --name-only <expected> HEAD` lists must be a hook fix; record them, or stop and report the others.

Then confirm that every file `git diff --no-renames --name-only <tree> HEAD` lists is a recorded hook fix. Restage any other file with `git restore --staged --source=<tree> -- <files>`, report it, and stop before pushing.

### Isolated mode

Run each git command in this mode that writes the working tree with the Bash tool's `dangerouslyDisableSandbox: true` from its first attempt: the stash, the checkouts, the commits (their hooks may rewrite files), and the rebase and restoration under Push and summarize.

Stash all changes, untracked files included, without unstaging first: `git stash push --include-untracked -m 'split-and-ship <tag>'`. The tag is the output of `head -c 4 /dev/urandom | xxd -p`. Every worktree of the repository shares the stash list, so `<stash>` below is the commit of the entry whose message carries the tag in `git stash list --format='%gd %H %s'`, never a position such as `stash@{0}`.

Verify the tagged entry exists and `git status --short` lists nothing the stash should have taken before proceeding. Entries for a submodule, a nested repository, or files a stashed ignore rule had hidden may remain. When either check fails, stop and report where the changes now are.

For each group:

1. **Restore and stage** this group's files from the stash's staged snapshot (`git checkout '<stash>^2' -- <files>` restores and stages in one operation). For files with hunks belonging to different groups, restore the file, use Edit to remove the hunks that belong to later groups, then re-stage it (`git add <file>`).
2. **Commit** the staged changes with a message following the loaded rules. If a commit hook modifies files, re-stage them before retrying.
3. Reset the working tree (`git checkout -- .`) to clean up before the next group.

### Push and summarize

1. If the chosen option is **Commit each group and push to `<default-branch>`**, run `git fetch origin <default-branch>`. When `git merge-base --is-ancestor origin/<default-branch> HEAD` fails, rebase onto it: `git rebase --autostash origin/<default-branch>` in index mode, `git rebase origin/<default-branch>` in isolated mode. Run every rebase command here, and the `git switch` below, with the Bash tool's `dangerouslyDisableSandbox: true` from its first attempt: a path the sandbox keeps read-only stops them partway. When the rebase stops on a conflict, leave it stopped and use `AskUserQuestion` to offer resolving the conflict and continuing with `git rebase --continue`, or aborting with `git rebase --abort` and keeping the commits on the branch unpushed. When it fails without stopping, report its output and keep the commits unpushed. When it reports that applying the autostash resulted in conflicts, report the conflicted files and the autostash entry in `git stash list` that still holds those changes. Otherwise push with `git push origin HEAD:<default-branch>`. When the push is rejected because the default branch moved, repeat the fetch, rebase, and push, at most twice, then report the rejection and keep the commits unpushed. Once the push lands outside a linked worktree, fast-forward the local default branch with `git fetch . HEAD:<default-branch>`, then run `git switch <default-branch>` and `git branch -d <branch>`. When one of them fails, leave the branch and the checkout as they are, report the failure and the branch the checkout is on, and continue with the next item.
2. If the chosen option is **Commit each group and push**, push to the current branch's remote: `git push`, or `git push -u origin <branch>` for a branch with no upstream.
3. In isolated mode, drop the stash entry whose commit is `<stash>`, looking up its current `stash@{n}` with `git stash list --format='%gd %H %s'`. When no entry carries that commit, drop nothing and report it
4. If the chosen option is **Commit groups into one PR**, push the current branch: `git push`, or `git push -u origin <branch>` for a branch with no upstream. When git reports that it could not write the upstream branch configuration, confirm the push landed with `git rev-parse --verify --quiet refs/remotes/origin/<branch>`, then run `git branch --set-upstream-to=origin/<branch>` via the Bash tool (`dangerouslyDisableSandbox: true`). Then run the `/pr` skill.
5. Output a summary table: group name and commit subject. When a PR was created or updated, follow it with the PR URL, or with the handed-over body file path when the PR was not posted.

Then use the TaskList tool and proceed to any remaining task.

## Rules

- Run the `/commit-rules` skill before every commit; do not commit without loading it first.
- Never lose uncommitted work. Step 2 and Step 3's isolated mode stash all changes before shipping. Before dropping the stash, restore and report every stashed change that no group shipped, rather than discarding it: re-apply the unstaged changes with `git diff '<stash>^2' '<stash>' | git apply --3way --allow-empty`, restore untracked files with `git checkout '<stash>^3' -- <files>`, then unstage everything with `git reset -q`. Report any hunk that does not apply. If any step fails (commit hook, push, PR creation), stop and report the failure, which groups have been shipped, and where the rest are: with a stash, the entry tagged `<tag>` still contains all changes; in index mode, before any rebase, `git restore --staged --source=<tree> -- :/` restages every change no commit has taken yet. A group whose PR was handed over for editing rather than posted is not a failure; record it in the summary and continue with the groups it does not hold.
- For stacked groups, the PR description should note the dependency chain.
- Don't reference `.turbo/` content (filenames, acceptance criteria, step numbers, headings) in branch names. `.turbo/` is gitignored, so these references would be opaque to anyone reading without local copies.
