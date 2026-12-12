---
name: claude-print
description: "Run a non-interactive Claude Code print-mode call, including as a peer reviewer. Use when the user asks to \"claude print\" or \"run claude\"."
---

# Claude Print

Run one Claude Code print-mode turn. Use a fresh, read-only review unless a consultation or another scope was requested.

## Step 1: Choose Permission Scope and Model

Choose the flags for `<options>` below. For read-only reviews and read-only consultations, use these flags.

```bash
--permission-mode dontAsk --allowedTools="Read,Grep,Glob,Bash(git diff:*),Bash(git log:*),Bash(git show:*),Bash(git status:*),Bash(git rev-parse:*),Bash(git ls-files:*)"
```

For a writable consultation or an explicit request for write-capable work, use `--permission-mode dontAsk --allowedTools="Read,Grep,Glob,Write,Edit,Bash"`. Include any additional tools the task needs by name. An explicit read-only constraint takes precedence. These flags preapprove tools alongside existing permissions. They do not enforce a filesystem boundary.

For consultations, add `--output-format json` on every turn, including read-only consultations. Start a fresh session for each new consultation. On every follow-up add `--resume <uuid>` with that consultation's Claude session ID. Keep the working directory, account, model and permission scope consistent. Avoid `--continue`, which can select a parallel session.

Omit `--model`, leaving the run on Claude Code's configured model. When the user named a model for this run, add `--model <model>` to every `claude -p` command in this skill and pass the name verbatim — the flag takes an alias or a full model name.

## Step 2: Shape the Prompt

Keep the prompt compact and explicit:

- State the role and any limits on the work.
- Include the exact scope: diff command, files, or plan/spec path. Pass text you did not author through the context file.
- Include the required output contract.
- Tell Claude to verify codebase claims by reading files before reporting findings.
- For read-only work, explicitly forbid changes. For consultations with write access, let Claude run the software, write helpers, test hypotheses and inspect the results. Keep scratch work under a unique path in `.turbo/` and leave project changes only when requested. Ask Claude to identify checks it could not run.
- Tell Claude to answer the request itself rather than delegating to a peer review or consultation skill that crosses back to Codex. The prompt has already crossed the tool boundary; a further crossing that fails mid-flight leaves this run holding a question instead of an answer.

For a prompt passed as an argument, substitute the flags from Step 1 directly into the command.

```bash
claude -p <options> "<prompt>" < /dev/null
```

For large context, print the absolute path of the context file first:

```bash
mkdir -p "$PWD/.turbo/claude" && echo "$PWD/.turbo/claude/<tag>-ctx.txt"
```

Write the context file to the printed path with `apply_patch` so nothing is interpreted on the way in, then substitute that same printed value for `<printed-path>` below. An earlier `cd` in a compound command leaves the session in a different directory, so a relative path resolves against that directory instead:

```bash
cat "<printed-path>" | claude -p <options> "<prompt>"
```

A `cat` that fails does not stop the run: Claude executes on the bare prompt, burns the full wait, and returns nothing. Read the stderr for the `cat` error rather than waiting on the output.

Route text you did not author through this channel whatever its size — a diff, file contents, a code comment, a plan or spec, third-party feedback, command output. Keep backticks, `$`, and straight double quotes out of the quoted argument even in text you wrote: the first two stay live inside it, and a double quote ends it. When the prompt itself must carry any of them, as when it quotes a title or a passage, write the whole prompt and its context to one file with `apply_patch` and pipe it with no prompt argument, so stdin is the entire prompt:

```bash
cat "<printed-path>" | claude -p <options>
```

## Step 3: Run Synchronously

Run Claude as a foreground command and wait for the result. Treat a returned `session_id` from the Codex shell harness as the still-running foreground command; keep polling that session until Claude exits, reaches a clear error, or has had roughly an hour for normal review work.

Do not background Claude print-mode calls, give up during quiet periods, or classify the run as empty while the shell session is still active. The parent workflow needs the complete output before evaluation.

## Step 4: Retry Credential Failures From a Fresh Context

When Claude reports an authentication, keychain, or session failure (for example, a `Not logged in` message) from a restricted execution context, do not conclude the user is logged out yet.

When the active harness permits the requested scope on the host and the failure preceded any work, retry the same command once from a fresh host-capable context. Use a fresh context rather than reusing one whose environment may stay restricted after its context changed. Retry only within the harness's existing permissions; do not bypass permission policy to reach the host.

If host execution is unavailable, or the fresh retry still fails, report the failure unchanged and let the active workflow decide the next step.

## Step 5: Interpret Results

For consultations, report a failed command, `is_error: true`, a missing session ID or a resume that returns a different ID. Keep the consultation unresolved in those cases. Never silently start over.

On a successful consultation turn, read the JSON object's `result` and record its `session_id` and the consultation turn number in the workflow checkpoint. Count each completed request once regardless of `num_turns`. The shell's polling ID is unrelated.

Treat Claude’s output as advisory. Cross-check actionable findings against the codebase before applying fixes.

Then call `update_plan` to mark this step completed and continue with the next step of the active workflow.

## Rules

- Do not enable `--dangerously-skip-permissions` for peer review.
- Use `.turbo/claude/` for temporary prompt/context files.
- Redirect stdin with `< /dev/null` for non-piped invocations.
