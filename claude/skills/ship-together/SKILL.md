---
name: ship-together
description: "Ship the current changes as one unit. Use when the user asks to \"ship together\", \"ship as one unit\", or \"keep the changes in one PR\"."
---

# Ship Together

Commit, push, and optionally create or update a PR for the current staged changes.

## Task Tracking

At the start, use `TaskCreate` to create a task for each phase:

1. Determine intent
2. Branch (if needed)
3. Check for unstaged changes
4. Run `/commit-rules` skill
5. Commit
6. Update PR (if requested)
7. Push (if requested)
8. Create PR (if requested)
9. Link changelog entries to the PR (if needed)

## Step 1: Determine Intent

Detect the repository state:

- Default branch: `gh repo view --json defaultBranchRef --jq '.defaultBranchRef.name'`
- Current branch name, and whether it tracks an upstream
- Whether an open PR exists for the current branch (`gh pr view --json state`); a closed or merged one counts as none

Sample the prevailing workflow from recent default-branch history (`git log --first-parent origin/<default-branch> -n 30 --pretty=%s`): judge whether changes mostly land through pull requests (merge-PR commits or `(#N)`-suffixed squash commits) or are committed directly to the default branch. When the sample holds both kinds and PR-landed commits do not dominate, the history is mixed. When the sample shows only direct commits, run `gh pr list --state merged --base <default-branch> --limit 10`: merged pull requests make the history mixed.

Ask the question below in every run. Arguments another skill passed, an earlier approval to push, and the wording of a close-out option the user picked do not answer it. Take a route as chosen without asking only when the user named it for this change in their own words, those words fit exactly one of the options below, and no groups were passed to ship together. Then output as text what that option's description would have said. When the user named a route and only the grouping is open, ask with that route recommended.

Output a one-line summary of the detected state as text. Then use `AskUserQuestion` to choose how to proceed, offering these options:

- **Commit, push, and create/update the PR** — say "create a PR" when no open PR exists for the current branch and "update the PR" when one does; on the default branch, Step 2 creates a feature branch first
- **Commit and push** — commit, then push to the current branch's remote
- **Commit only** — commit the staged changes, do not push

On a branch other than the default branch that has no upstream, in a direct-commit or mixed history, offer **Commit and push to `<default-branch>`** in place of **Commit and push**: commit, rebase onto `origin/<default-branch>`, and push to `<default-branch>`. Say in its description that the rebase runs outside the sandbox. When `git log --oneline origin/<default-branch>..HEAD` lists commits already on the branch, name them in its description as landing too. Outside a linked worktree (where `git rev-parse --git-dir` and `--git-common-dir` name the same directory), say in its description that the checkout then switches to `<default-branch>`, also outside the sandbox, and the branch is deleted. Name pushing the branch itself in the question as available under "Other", and take an answer asking for it as **Commit and push**.

When several groups were passed to ship together, name them in the question and say that answering "split up" ships them separately. On that answer, use `TaskUpdate` to mark this skill's tasks completed, then run the `/ship` skill with the groups as an approved split.

Recommend the option that fits this repo by listing it first and labeling it `(Recommended)`: when the current branch already has an open PR, recommend updating it; otherwise follow the prevailing workflow — recommend the PR path for a PR-based history, or commit and push for a direct-commit history. When the change touches what a CI job checks, that job runs on pull requests, and this machine cannot run its checks, such as a changed workflow file or tests of another operating system's behavior, name the job in the question and recommend the PR path whatever the history, since it runs the job before the change reaches `<default-branch>`. Otherwise, without an open PR on the current branch, in a mixed history, recommend committing and pushing when that push reaches `<default-branch>`, this session closed the change out, its checks covered the change's risks, and no independent review read the whole change. A review of only later edits or fixes is not one. Mark no option recommended when any of these does not hold. In a mixed history, also give in the one-line summary the sample's counts of PR-landed and direct commits, or, when the sample held only direct commits, the number of merged pull requests `gh pr list` found.

If the user declines (asks to abort, or gives a free-form "Other" answer that names no way to ship), leave the changes staged and do not commit.

## Step 2: Branch (if Needed)

If the chosen option creates a PR and the current branch is the default branch:

1. Suggest a branch name based on the changes and use `AskUserQuestion` to confirm or adjust
2. Create and switch to the new branch: `git checkout -b <branch-name>`

## Step 3: Check for Unstaged Changes

Run `git status` to check for unstaged changes. Stay within the selected scope. For a staged-only request, preserve the index as reviewed. Otherwise stage by path the files that belong to the current changeset; this catches files modified by auto-formatters that were not re-staged. When one also carries unrelated changes, write `git diff <file>` to a uniquely named temporary patch file outside the checkout, back the unrelated changes out of it (delete their `+` lines and turn their `-` lines into context lines), and stage it with `git apply --cached --recount <patch>`. Remove the temporary patch after applying it.

## Step 4: Run `/commit-rules` Skill

Run the `/commit-rules` skill to load commit message rules and technical constraints.

## Step 5: Commit

Commit the already-staged changes (do not stage additional files) with a message following the loaded rules. Keep the branch Step 2 left in place and commit on it, including when that is the default branch.

Before each commit attempt, check the entire staged diff against the selected scope, including individual hunks. If the index already holds unrelated staged changes, preserve them and resolve the mismatch with the user before committing.

If the commit fails due to a pre-commit hook (formatter, linter), fix the issues — or run the project's format/lint script to auto-fix — then stage only the fixes to the approved changes, by hunk when a path also has excluded edits. If the fixes cannot be separated, stop and ask how to proceed before retrying. Fix them in the code and leave the hook's checks as strict as they were: disabling or downgrading a rule, widening an exclude list, or bypassing the hook fixes nothing. When a hook's check is wrong for the code, stop and report it with the evidence. Pre-commit hooks may modify files in the working tree without updating the staging area.

## Step 6: Update PR (if Requested)

If the chosen option updates the PR, run the `/pr` skill.

## Step 7: Push (if Requested)

If the chosen option is **Commit and push to `<default-branch>`**, run `git fetch origin <default-branch>`, then `git rebase --autostash origin/<default-branch>`. Run every rebase command here, and the `git switch` below, with the Bash tool's `dangerouslyDisableSandbox: true` from its first attempt: a path the sandbox keeps read-only stops them partway. When the rebase stops on a conflict, leave it stopped and use `AskUserQuestion` to offer resolving the conflict and continuing with `git rebase --continue`, or aborting with `git rebase --abort` and keeping the commits on the branch unpushed. When it fails without stopping, report its output and keep the commits unpushed. When `git status --short` lists unmerged paths after the rebase, restoring the autostash conflicted: report those paths and the stash entry that holds the changes, and leave the commits unpushed. Otherwise push with `git push origin HEAD:<default-branch>`. When the push is rejected because the default branch moved, repeat the fetch, rebase, and push, at most twice, then report the rejection and keep the commits unpushed. Once the push lands outside a linked worktree, fast-forward the local default branch with `git fetch . HEAD:<default-branch>`, then run `git switch <default-branch>` and `git branch -d <branch>`. When one of them fails, run no further cleanup command, report the failure and the branch the checkout is on, and continue with the next step.

Otherwise, if the chosen option includes pushing, push to the current branch's remote:

```bash
git push
```

For a branch with no upstream, push with `git push -u origin <branch>`. When git reports that it could not write the upstream branch configuration, confirm the push landed with `git rev-parse --verify --quiet refs/remotes/origin/<branch>`, then run `git branch --set-upstream-to=origin/<branch>` via the Bash tool (`dangerouslyDisableSandbox: true`).

## Step 8: Create PR (if Requested)

If the chosen option creates a PR, run the `/pr` skill.

When `/pr` hands the body file over for editing instead of posting, report that path and that no PR was opened yet, and leave Step 9 pending until the PR is posted or cancelled.

## Step 9: Link Changelog Entries to the PR (if Needed)

When Step 8 opened a PR, including one posted after the user edited its body, and this branch added Unreleased changelog entries that carry no PR reference while the changelog's earlier entries carry one, run the `/changelog-rules` skill and add to each of those entries the references it calls for with the new PR. Stage only the PR-reference edits, by hunk if the changelog also has unrelated changes. Follow Step 5 for the full staged-diff check and every commit attempt, using the commit rules loaded in Step 4. Then push to the current branch's remote.

Then use the TaskList tool and proceed to any remaining task.

## Rules

- Run the `/commit-rules` skill before every commit; do not commit without loading it first.
- Never stage or commit files containing secrets (`.env`, credentials, API keys). Warn if detected.
- Don't reference `.turbo/` content (filenames, acceptance criteria, step numbers, headings) in branch names. `.turbo/` is gitignored, so these references would be opaque to anyone reading without local copies.
