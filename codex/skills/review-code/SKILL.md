---
name: review-code
description: "Review code for bugs, security, API misuse, consistency, simplicity, or test coverage, with peer review in parallel. Use when the user asks to \"review my code\", \"check for bugs\", or \"security audit\"."
---

# Review Code

Review code against type-specific criteria. Runs internal reviews and `$peer-review` in parallel by default. Returns combined structured findings.

**Types:** `correctness`, `security`, `api-usage`, `consistency`, `simplicity`, `coverage`, `intent`

With a type argument, runs a single-concern internal review plus the peer review. With no type argument, runs every internal review except `intent` plus the peer review, and the `intent` review as well when a governing document resolves. A full review of a Markdown-only scope that loosens no check leaves out the `coverage` review.

## Step 1: Determine the Scope

Determine what to review:

- If a specific **diff command** was provided (e.g., `git diff --cached`, `git diff origin/main...HEAD`), use that.
- If a **file list or directory** was provided, review those files directly (read the full files, not a diff).
- If **neither** was provided, default to diffing against the repository's default branch (detect via `gh repo view --json defaultBranchRef --jq '.defaultBranchRef.name'`). If there are no changes against the default branch, stop and state that there is nothing to review.

State the resolved file list before continuing: add `--name-only` to a diff command, or list the files for a file or directory scope. When the scope is a staged diff, also state how many further files `git diff HEAD --name-only` reports, so a scope narrower than intended stays visible before fanning out.

In full review, or when `intent` is the type argument, determine the governing document, which states what the change was asked to do: a plan file, an approved change description, or an issue. Use the one provided, as a path, a URL, or text. When it is a URL, fetch its content and use that text. When none was provided, take a plan file or an approved change description that governs the reviewed work from conversation context. State the document that resolved, or that none did and the intent review is skipped. When `intent` was the type argument and no document resolved, stop and state that the intent review needs one.

## Step 2: Run Reviews in Parallel

Each active type maps to a criteria reference file:

- **Correctness** — [references/correctness-review.md](references/correctness-review.md)
- **Security** — [references/security-review.md](references/security-review.md)
- **API usage** — [references/api-usage-review.md](references/api-usage-review.md)
- **Consistency** — [references/consistency-review.md](references/consistency-review.md)
- **Simplicity** — [references/simplicity-review.md](references/simplicity-review.md)
- **Coverage** — [references/coverage-review.md](references/coverage-review.md)
- **Intent** — [references/intent-review.md](references/intent-review.md)

Full review activates every type except intent, and intent as well when Step 1 resolved a governing document; a single-concern argument activates one. When every file Step 1 listed is Markdown (`.md`) and none of them loosens a check, such as by skipping a documentation test or suppressing a lint rule inline, full review leaves coverage out, for the internal and the peer review alike; state in the output that it was skipped and why. Skip peer review when instructed (e.g., "without peer review", "no peer", "internal only").

Before dispatching, read the project's test configuration and CI workflow to identify any test tier that resets a shared external resource between tests, such as a database, a fixed port, or a cache. Such tiers have no cross-process interlock, so branches running them concurrently wipe each other's state and return failures indistinguishable from defects in the change. Name any such tier to every branch as off-limits when the review does not depend on running it. When the change under review is what that tier exists to exercise, so that judging it at all requires running the tier, direct each branch instead to provision its own isolated instance of the resource, prepare it through the project's own setup path, run against it, and tear it down afterward. One shared instance carrying an instruction to run a single branch at a time is not sufficient, since nothing enforces that across branches. When a branch's own instance cannot be provisioned, the tier is left unrun and reported as such.

Direct every branch that runs a test suite to redirect the runner's output to a file in its own scratch directory and read the file. Piping a runner to `head`, `tail`, or another command that closes the stream early returns while the runner is still going, so a branch that believes its run finished leaves one live to overlap the next branch's.

When the scope contains a guard whose safety rests on an assumption stated in the conversation, in a plan file, or in a code comment, give every branch that assumption as the claim to refute rather than as background.

When the scope contains content that a build or render transform rewrites before it ships — markup compiled to components, template expansion, code generation, translation extraction — build the project before dispatching, in an isolated `git worktree` under `$TMPDIR` when the build writes to tracked files or reaches the shared install through a package-manager wrapper, and name the emitted files as part of the scope every branch receives, so each type judges the emitted artifact rather than the source. Refer to that worktree by absolute path in every command and for every file a command writes, never relative to an earlier `cd`, and join chained steps with `&&`, so a failed step cannot leave the rest running in the shared checkout. Once every branch has reported, remove that worktree as a command of its own and confirm that `git worktree list` no longer shows it and its path no longer exists. Name a worktree that could not be removed in the output.

Confine each branch prompt to what to review, plus the conventions and factual properties that bear on it. A statement that tells a branch what verdict to reach about a property of the existing code binds it to accept the very property the review exists to assess.

When this session edited an instruction file or a file one imports, name it in every branch prompt and direct the branch to read it from disk before judging anything against it: the copy loaded into a branch's context can predate the edit.

When a list of already-adjudicated findings was supplied (one line each: the finding, its verdict, and the recorded reason), include it in every branch prompt, internal and peer, labeled as decisions already reached on proposed changes rather than as established properties of the code. Direct each branch to treat a finding as listed when it matches one on both location and substance, to raise such a finding again only on evidence its recorded reason does not already account for, and to judge any other finding at the same location on its own merits.

Resolve the absolute path of this skill's directory, the directory of the `SKILL.md` loaded for this run, and use it as `<this skill's directory>` below.

Run the review branches independently. Launch them with `spawn_agent` / `wait_agent` using inherited model defaults, issuing every call in one batch. Do not issue one and await its result before issuing the rest. For full review that is six internal branches plus one peer branch, or seven internal branches when the intent type is active, and one fewer internal branch when coverage is left out; for single-concern it is one internal branch plus one peer branch. Every branch prompt must direct it to treat the shared working tree and its git index as read-only and to assess findings by reading and reasoning. Every branch prompt must also direct it to search the repository with a tool that skips gitignored files, such as `git grep --untracked`, and to open or search a gitignored path only when the prompt, the scope, or a criteria file names it, or when a dependency's installed source is needed to verify a claim, never one holding local configuration or credentials. Each branch keeps the scratch files it writes, such as its starting `git status` snapshot, probes, and logs, in a scratch directory of its own, uniquely named under `$TMPDIR`, and refers to it by absolute path. HEAD stays where it is: read other refs with `git show <ref>:<path>` rather than `git checkout` or `git switch`. For a check that requires mutating code, the branch works in an isolated `git worktree` created under `$TMPDIR` and discarded afterward. In a repository with no commit yet, where a worktree has nothing to check out, an export of the index stands in for one: the branch runs `git checkout-index -a --prefix=<dir>/` from the repository's top level, with `<dir>` under `$TMPDIR`, then `git init` and `git add -A -f` in that directory, so `git diff` there shows a mutation. Every rule here that names the worktree applies to that directory, and the branch verifies afterward that the directory is gone. Refer to that worktree by absolute path in every command and for every file a command writes, never relative to an earlier `cd`, and join chained steps with `&&`, so a failed step cannot leave the rest running in the shared checkout. Run teardown and verification as their own commands. Give that worktree its own dependency install rather than reaching the shared tree's install by any route: removing a worktree deletes through symlinks, and a redirected suite writes into the shared install. Keep that install's lifecycle scripts from setting up git hooks, such as with `HUSKY=0`, since a linked worktree shares the repository's git configuration. When its own install is not possible, the check is left unrun and reported as such. A check that runs in the shared checkout invokes an already-installed runner directly wherever a package-manager wrapper would front it, since such a wrapper reads as read-only while reconciling the shared install before it runs. Confine dependency installs and reconciliation to an isolated worktree. Every test runner the branch starts, in a worktree or in the shared checkout, runs in its own process group under a timeout enforced from outside the runner. Each runner starts as the leader of a new process group, so its PID is also its group ID: through `setsid` where it exists, otherwise through `perl -e 'setpgrp(0,0); exec @ARGV or die "exec: $!\n"' <command>`, with the wrapper outermost, around any timeout command. Before teardown, the branch stops the process group of every runner it started, since stopping a runner can leave the processes it spawned alive. Every server the branch starts, such as a daemon, a terminal multiplexer, or a database, runs on an address picked for this check alone, such as a socket path, socket name, or port, and confirmed free before the server starts. Every command that reaches that server, its shutdown included, names that address explicitly rather than leaving it to a default or an environment variable, and the branch stops the server before teardown. Afterward the branch verifies that `git worktree list` no longer shows the worktree, that `git status --short` shows what it showed at the start, and that HEAD is still on the branch it started on. It also confirms that no process from those groups, and none whose command line names the worktree path, if any, is still running, and reports by PID any process it could not stop. When it cannot list processes, it reports that check as unrun and names those process groups and the worktree path, if any. After any check, in a worktree or in the shared checkout, it verifies that the shared tree's dependency directory still resolves (a destroyed install leaves `git status` unchanged, since it is gitignored). Damage the branch cannot repair is reported with the exact repair command in place of findings. A branch that installs dependencies also snapshots `git config --local --list` and the hooks directory's listing at the start and confirms afterward that both match, since an install's lifecycle scripts can write hooks or configuration that every worktree shares.

- **Internal branch (one per active type):** The branch prompt must include the scope, the path to the type's reference file (`<this skill's directory>/references/<type>-review.md`), the output format below, and this directive: read that reference file directly, apply its determination criteria as the bar for a real finding, then return every finding that clears that bar tagged with its priority. Coverage is the goal at this stage, so surface everything that qualifies and let the priority tags convey severity. The intent branch's prompt also gives the governing document: its path, or its text when it has no path. The branch must also return the Overall Verdict block for its type, using the verdict label from the reference file it read.
- **Peer review branch (unless skipping):** Spawn a Codex sub-agent and instruct it to read and follow `$peer-review` from the installed skill directory, with a request describing: (a) the scope to review; (b) all active types covered in one single-pass review run that evaluates every dimension, each judged independently against its criteria file, rather than a per-dimension parallel fan-out; (c) for each dimension, the criteria live in `<this skill's directory>/references/<type>-review.md` — the reviewer should read that file directly, use its priority scale and verdict label, and include any extra metadata fields it specifies; (d) the output format below, including the `**Failure scenario:**` line; (e) the already-adjudicated findings list when one was supplied, framed as described above; (f) the governing document when the intent type is active, as its path, or its text when it has no path; (g) any paths the user limited this work to or excluded from it. The branch prompt must also state explicitly that the sub-agent's final message must contain the verbatim findings text `$peer-review` produced.

When peer review was expected and the attempt yielded no complete review, read [Missing peer coverage](../peer-review/SKILL.md#missing-peer-coverage) and ask the user in the main conversation before combining results or advancing the workflow. Apply this even if the branch could not start or returned only an error. Keep the completed internal work.

Aggregate the findings and per-type verdicts the branches return, with attribution (reviewer: "internal" or "peer"; type; file path). Present them in the output format below.

Then call `update_plan` to mark this step completed and continue with the next step of the active workflow.

## Output Format

Format each finding as:

```
### [P<N>] <title (imperative, ≤80 chars)>

**File:** `<file path>` (lines <start>-<end>)
**Reviewer:** <internal | peer> (<type>)
**Failure scenario:** <concrete trigger → the consequence>

<one paragraph explaining the issue and its impact>
```

For `**Failure scenario:**`, state the consequence a user or maintainer would observe: an error, wrong output, or data loss; for the non-correctness types, the concrete cost — what breaks on the next change, what is duplicated, what goes untested, which stated rule is violated, which requirement goes unmet, what ships unasked. An intermediate state ("the cached value goes stale", "the collection keeps growing") stops short of a consequence; carry it through to what that state causes.

The reference file may specify additional metadata fields (e.g., `**Category:**`, `**Library:**`, `**Docs:**`, `**Requirement:**`). Include them between the `**Reviewer:**` line and the `**Failure scenario:**` line.

After all findings, place the Overall Verdict block each internal branch returned for its type (each uses the verdict label from its reference file). For single-concern, that is one verdict block; for full review, one per active type. Identify any peer coverage the user agreed to forgo. If the peer supplied a verdict, add it after the per-type verdicts in a single `## Peer Review Verdict` block.

```
## Overall Verdict — <type>

**<Verdict Label>:** <status>

<1-3 sentence assessment>
```

If there are no qualifying findings for a type, state so under that type's verdict block and explain briefly.

## Rules

- Present findings grouped by priority in single-concern mode, and in file order in full review mode to minimize context switching.
