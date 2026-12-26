# Tool Usage in Skills

How to phrase tool invocations so the executing agent uses the right mechanism with the right parameters.

## Contents

- Dispatching Agent Tool Calls
  - Never Name a Spawned Agent
  - Phrase Multi-Agent Parallel Dispatch Imperatively
  - Hoist Conditional Opt-Out Checks Above Dispatch Logic
  - Skill Tool Calls Don't Parallelize with Agent Calls
  - Keep Parallel Review/Analysis Subagents Read-Only on the Shared Tree
  - Keep Contended Test Tiers From Colliding in the Fan-Out
- Dispatching Bash Tool Calls
- Naming Deferred Tools
- Using AskUserQuestion
  - Output Content as Text Before AskUserQuestion
  - End the Turn When the User Needs Time
  - Ask in the Reader's Vocabulary
  - Recommend Only From What the Agent Can Observe
  - Prefer AskUserQuestion Gates over Anti-Skip Prose Rules
  - AskUserQuestion Doesn't Work in Sub-Agents
- Referencing MCP Tools

## Dispatching Agent Tool Calls

Subagents run in the background and report as they finish. Constrain the message and the wait: emit the calls together, then wait for every agent to report. Keep the parenthetical to parameter values (`model`, and `no name` per Never Name a Spawned Agent below).

A spawn returns immediately, so Agent calls emitted later in the same turn still overlap. One message keeps the fan-out whole.

- ✗ **Avoid**: "Launch all four agents concurrently in a single message."
- ✗ **Avoid**: "Spawn a subagent to review the output."
- ✗ **Avoid**: "Run them in the foreground so all results return in this turn." The Agent schema carries no `run_in_background` in an interactive session, so foreground cannot be requested.
- ✓ **Good**: "Emit all four Agent tool calls in one assistant message. Each Agent call uses `model: "opus"` and no `name`. Wait for every agent to report before continuing. Do not begin the next step on a partial set, and do not relaunch an agent that has not yet reported."

### Never Name a Spawned Agent

Direct every dispatch instruction to omit the `name` parameter. Named and unnamed agents alike return a spawn receipt and report out of band; what naming changes is the payload. An unnamed agent's completion carries its full report. A named agent becomes an addressable teammate, and its completion arrives as an `idle_notification` wrapped in a `<teammate-message>` carrying a truncated summary and status in place of the report.

The rule reaches one level down. A dispatched agent that splits its work across agents of its own and names them puts those agents on the main conversation's teammate channel, so their idle notifications reach the main conversation alongside the dispatched agent's own report. Where a dispatched agent's scope grows with the change or codebase it examines, so that it may split the work, have its prompt direct it to omit `name` on every Agent tool call it makes.

Because the rule prevents the teammate channel from being used at all, dispatch instructions need no paired recovery text for it. Should a named agent ever idle, read what its summary carries and continue; answering with `SendMessage` only makes a finished agent re-idle without emitting text and invites a nudge loop. Keep that knowledge here rather than repeating it in every skill that spawns.

Do not add file-based delivery fallbacks (having each agent `Write` its report to an agreed path) to work around this. Writing to disk masks the misread channel rather than fixing it, and the spawning agent still burns turns waiting on a report that already arrived.

- ✗ **Avoid**: `Agent(name: "internal-reviewer", ...)` then nudging it when it idles.
- ✓ **Good** (fan-out): "Each Agent call uses `model: "opus"` and no `name`."
- ✓ **Good** (single agent): "Spawn a single subagent (`model: "opus"`, no `name`). Wait for it to report before continuing; do not relaunch it if it has not yet reported."
- ✓ **Good** (agent that may fan out further): "Every agent's prompt must direct it to omit `name` on any Agent tool call it makes itself."

### Phrase Multi-Agent Parallel Dispatch Imperatively

To fan out N Agents, emit one assistant message containing N Agent tool calls.

Write the dispatch step as one imperative sentence followed by uniform bulleted Agent roles:

> Emit all <N> Agent tool calls below in one assistant message. Each Agent call uses `model: "opus"` and no `name`. Wait for every agent to report before continuing. Do not begin the next step on a partial set, and do not relaunch an agent that has not yet reported.

Constrain the message rather than naming the outcome. "So they run concurrently" states a goal the agent can believe it is meeting while dispatching one call per turn; "emit all <N> Agent tool calls below in one assistant message" names the count and the container, which is checkable against what the message actually contains.

State the total call count as a number, even when a single bullet expands to multiple calls (e.g., "one Agent per active type, expect <N> total"). The number anchors the fan-out so the full set goes out in one batch.

When the items being parallelized are themselves skills, each parallel item is an Agent tool call whose prompt invokes the target skill via the Skill tool. The Agent fan-out parallelizes; the Skill load is the work each Agent does.

### Hoist Conditional Opt-Out Checks Above Dispatch Logic

When a step has a conditional opt-out (e.g., "skip peer review" reduces N+1 to N Agents), put the check at the top of the step before describing the dispatch. If the opt-out subsection appears after the per-Agent subsections, a reader plans the full dispatch and only learns about the opt-out after — easy to ignore at execution time.

- ✗ **Avoid**: Describe Agent A, Agent B, Agent C — then add a final "Skipping C" subsection.
- ✓ **Good**: Open the step with "Determine whether to skip C: if the run was asked to skip, set the dispatch to A+B; otherwise A+B+C." Then describe each Agent.

### Skill Tool Calls Don't Parallelize with Agent Calls

The Skill tool loads instructions and returns immediately — the actual work (Bash calls, agent spawns, etc.) happens in subsequent turns. To truly parallelize a skill's work with other agents, wrap it in an Agent that loads and executes the skill internally.

- ✗ **Avoid**: Launching Agent + Agent + Skill in one message expecting all three to do work concurrently.
- ✓ **Good**: Launching three Agents in one message, each running its respective skill.

### Keep Parallel Review/Analysis Subagents Read-Only on the Shared Tree

When a skill fans out parallel subagents that read the same working tree (reviewers, analyzers, mappers), direct each subagent's prompt to treat the shared working tree and its git index as read-only. Concurrent agents editing files or running git state-changing commands (`add`, `commit`, `checkout`, `restore`, `stash`, `reset`) on the tree they all share race each other and the orchestrator, and a botched restore can corrupt uncommitted work or poison the index.

Name the HEAD constraint in the shipped prompt rather than relying on "read-only" to imply it. A subagent that runs `git checkout` or `git switch` to inspect another ref leaves the working tree and index clean, so a verification checking only `git status` and a diff hash passes while the orchestrator sits on the wrong branch. Direct subagents to read other refs with `git show <ref>:<path>`, and have the orchestrator capture the branch before spawning and re-check it afterward.

Give a sanctioned outlet rather than banning empirical work: a subagent that needs to verify a finding (such as a mutation experiment to confirm a test is non-vacuous) creates an isolated `git worktree` under the hygiene rules below, experiments there, and discards it. Default to reading and reasoning; reach for a worktree only when empirical proof materially raises confidence.

Spell out that hygiene in the same instruction, because a subagent cannot repair what it breaks: the reinstall needs permissions it does not have. Removing a worktree deletes through symlinks, so a subagent that reaches the shared tree's dependency directory from inside its worktree destroys the shared install when it cleans up. Note also that `git status` never lists gitignored paths, so a destroyed install leaves its output unchanged; a verification step that checks only git state will miss the damage entirely. Cover the shared checkout as well as the worktree: a package-manager wrapper reads as read-only while reconciling the shared install before it runs, so direct any check left running in the shared checkout to invoke an already-installed runner directly, and make the dependency-directory verification unconditional rather than a clause of the worktree teardown. Cover the shared git configuration too: a linked worktree shares it and the hooks directory with every other checkout, so an install's lifecycle scripts can rewrite both while `git status` stays unchanged. Direct the subagent to keep its install from setting up git hooks, and to compare both with a snapshot from before the install. Cover a failed command too: a subagent whose `cd` into its worktree fails runs everything chained after it in the shared checkout, so direct it to refer to the worktree by absolute path, in every command and for every file a command writes, and to join chained steps with `&&`. The chaining alone does not hold: a multi-line script runs on past a failed chain, and its relative writes then land in the shared checkout. Have it run teardown and verification as their own commands, since the failing test a mutation check hopes for would otherwise skip them. Cover the files a subagent writes for itself too: siblings given the same instructions pick the same file names in a shared temp directory and overwrite each other's snapshots, so direct each to keep them in a scratch directory of its own, uniquely named under the session scratchpad directory, and to refer to it by absolute path. Cover a runner that outlives its run as well, in a worktree or in the shared checkout: stopping a test runner can leave the processes it spawned alive, and a hung runner keeps going after the subagent reports, where the orchestrator's permissions may forbid killing it. Have the subagent run each runner in its own process group under a timeout enforced from outside the runner, stop those groups before teardown, confirm afterward that no process from them, and none whose command line names the worktree path, is still running, report by PID any process it could not stop, and report that check as unrun when it cannot list processes. Give it the way to start one too: a command backgrounded from a non-interactive shell joins that shell's group, so its PID names no group, and some platforms have no `setsid`. Direct it to start each runner as the leader of a new process group, through `setsid` where it exists, otherwise through `perl -e 'setpgrp(0,0); exec @ARGV or die "exec: $!\n"' <command>`. That wrapper fails loudly when the command cannot start. Have it go outermost, around any timeout command, so the timeout's own process and everything under it stay in the group. Cover a server the check starts too, such as a daemon, a terminal multiplexer, or a database: commands reach it by an address rather than by process group. A command that leaves that address to a default or an environment variable can reach the user's own instance: an unset variable leaves the default, and some tools fall back to the default when the variable names a path that no longer exists, so a shutdown meant for the check's server stops the user's. A picked port the user's instance already holds sends every later command there, the shutdown included. Direct the subagent to start each server on an address it picks for that check alone, such as a socket path, socket name, or port, and confirms free first, to name that address explicitly in every command that reaches the server, its shutdown included, and to stop the server before teardown deletes anything its address depends on.

Pair that with a damage-reporting rule. A subagent that breaks shared state it cannot repair reports the damage and the exact repair command in place of findings, so the orchestrator repairs before dispatching more work. Without it, siblings keep running against the broken state and return failures that look like defects in the code under review.

Put the constraint in the per-subagent dispatch instruction, the text that reaches the subagent, not only in the orchestrator's Rules section. An orchestrator-level "does not modify" line governs the orchestrator, not the subagents it launches.

- ✗ **Avoid**: A Rules line "Analysis-only: does not modify source code" with no read-only constraint in the subagent prompts.
- ✗ **Avoid**: "…any empirical check runs in an isolated `git worktree` it discards afterward." This sanctions the worktree without its hygiene, and reads as license to make the worktree runnable by any means.
- ✓ **Good**: "Every agent's prompt directs it to treat the shared working tree and its git index as read-only — any empirical check runs in an isolated `git worktree` created under `$TMPDIR` and discarded afterward. Each agent keeps the scratch files it writes, such as its starting `git status` snapshot, probes, and logs, in a scratch directory of its own, uniquely named under the session scratchpad directory, and refers to it by absolute path. HEAD stays where it is: read other refs with `git show <ref>:<path>` rather than `git checkout` or `git switch`. Refer to that worktree by absolute path in every command and for every file a command writes, never relative to an earlier `cd`, and join chained steps with `&&`, so a failed step cannot leave the rest running in the shared checkout. Run teardown and verification as their own commands. Give that worktree its own dependency install rather than reaching the shared tree's install by any route: removing a worktree deletes through symlinks, and a redirected suite writes into the shared install. Keep that install's lifecycle scripts from setting up git hooks, such as with `HUSKY=0`, since a linked worktree shares the repository's git configuration. When its own install is not possible, the check is left unrun and reported as such. Every test runner the agent starts, in a worktree or in the shared checkout, runs in its own process group under a timeout enforced from outside the runner. Each runner starts as the leader of a new process group, so its PID is also its group ID: through `setsid` where it exists, otherwise through `perl -e 'setpgrp(0,0); exec @ARGV or die "exec: $!\n"' <command>`, with the wrapper outermost, around any timeout command. Before teardown, the agent stops the process group of every runner it started, since stopping a runner can leave the processes it spawned alive. Every server the agent starts, such as a daemon, a terminal multiplexer, or a database, runs on an address picked for this check alone, such as a socket path, socket name, or port, and confirmed free before the server starts. Every command that reaches that server, its shutdown included, names that address explicitly rather than leaving it to a default or an environment variable, and the agent stops the server before teardown. Afterward the agent verifies that `git worktree list` no longer shows the worktree, that `git status --short` shows what it showed at the start, that HEAD is still on the branch it started on, and that the shared tree's dependency directory still resolves (a destroyed install leaves `git status` unchanged, since it is gitignored). It also confirms that no process from those groups, and none whose command line names the worktree path, if any, is still running, and reports by PID any process it could not stop. When it cannot list processes, it reports that check as unrun and names those process groups and the worktree path, if any. Damage the agent cannot repair is reported with the exact repair command in place of findings. An agent that installs dependencies also snapshots `git config --local --list` and the hooks directory's listing at the start and confirms afterward that both match, since an install's lifecycle scripts can write hooks or configuration that every worktree shares."

When the subagents search the repository broadly, direct each to search with a tool that skips gitignored files, such as `git grep --untracked` or the Grep tool, and to open or search a gitignored path only when its prompt or a file its prompt directs it to read names it, or when a dependency's installed source is needed to verify a claim, never one holding local configuration or credentials. A recursive search that ignores `.gitignore` reaches generated or local files holding live credentials and copies them into the transcript.

### Keep Contended Test Tiers From Colliding in the Fan-Out

Parallel subagents that each run the project's test suite collide whenever a tier depends on a resource outside the tree (a shared database, a fixed port, a cache). Tiers that reset that resource between tests have no cross-process interlock, so concurrent runs wipe each other's state and produce failures that read exactly like defects in the code under review. Contention is a property of the fan-out rather than of any one subagent: a subagent running the tier cannot see that its siblings are running it too, so a per-subagent rule cannot prevent the collision.

Resolve it in the orchestrator step, above the dispatch: have it read the project's test configuration and CI workflow, identify any tier that resets a shared external resource, and name that tier to every subagent as off-limits. Name the artifacts to consult, since an orchestrator that has only a file list cannot recognize a contended tier.

Off-limits works only while the subagents can do their job without the tier. When the scope under examination is what that tier exists to exercise, so that judging it at all requires running the tier, have the orchestrator direct each subagent to provision its own isolated instance of the resource, prepare it through the project's own setup path, run against it, and tear it down afterward. One shared instance carrying an instruction to run a single subagent at a time is not sufficient, for the same reason a per-subagent rule cannot prevent the collision: nothing enforces the ordering across subagents. Give that branch the same terminator as the read-only rules above: when a subagent's own instance cannot be provisioned, the tier is left unrun and reported as such. This branch runs the project's setup path in the shared checkout, so it is where a package-manager wrapper reconciles the shared install unnoticed; carry the shared-checkout hygiene above into it rather than leaving it to the worktree rules.

Leave the tier unrun rather than having the orchestrator run it after the fan-out. A skill invoked as a child (a review skill running inside a polish loop, for example) would run it once per invocation, recreating the contention one level down, and an analysis-only skill has no step or output slot for the result.

Where subagents run such a tier, have the orchestrator direct each to redirect the runner's output to a file in its own scratch directory and read the file. Piping a runner to `head`, `tail`, or another command that closes the stream early returns while the runner is still going, so a subagent that believes its run finished leaves one live to overlap the next. That directory keeps the file apart from its siblings' output and out of the shared tree, which the read-only rules above require the subagent to leave unchanged.

- ✗ **Avoid**: "Each agent runs the test suite to confirm its findings."
- ✗ **Avoid**: "Name it to every agent as off-limits, and run it once after the fan-out returns." The trailing run fires again in every nested invocation.
- ✗ **Avoid**: "Agents may run the shared tier, one at a time." Nothing carries that ordering across subagents.
- ✓ **Good** (tier not needed): "Before dispatching, read the project's test configuration and CI workflow to identify any test tier that resets a shared external resource between tests, such as a database, a fixed port, or a cache. Such tiers have no cross-process interlock, so agents running them concurrently wipe each other's state and return failures indistinguishable from defects in the change. Name any such tier to every agent as off-limits when the review does not depend on running it."
- ✓ **Good** (fan-out judges that tier): "When the change under review is what that tier exists to exercise, so that judging it at all requires running the tier, direct each agent instead to provision its own isolated instance of the resource, prepare it through the project's own setup path, run against it, and tear it down afterward. One shared instance carrying an instruction to run a single agent at a time is not sufficient, since nothing enforces that across agents. When an agent's own instance cannot be provisioned, the tier is left unrun and reported as such."
- ✓ **Good** (agents run the tier): "Direct every agent that runs a test suite to redirect the runner's output to a file in its own scratch directory and read the file."

## Dispatching Bash Tool Calls

When a skill's Bash invocation needs non-default parameters (`timeout`, `dangerouslyDisableSandbox`), specify them in a parenthetical the same way as for Agent calls. Vague phrasing like "use a generous timeout" leaves Claude to guess which timeout (Bash tool parameter vs. shell `timeout` command) and what value.

- ✗ **Avoid**: "Use a generous timeout."
- ✗ **Avoid**: "Wrap the command in a shell `timeout` of 1 hour: `timeout 3600 X`."
- ✓ **Good**: "Run X via the Bash tool (`timeout: 600000`, do not set `run_in_background`)."

The parenthetical names parameters and values directly, parallel to (`model: "opus"`) for Agent calls. The Bash tool stays foreground when `run_in_background` is omitted, so "do not set `run_in_background`" is the correct foreground phrasing for Bash calls (unlike the Agent tool, whose subagents always run in the background — see Dispatching Agent Tool Calls above). The harness caps a foreground call's `timeout` at 600000 ms, so write no larger value. A command that overruns that window, or that runs past about 3 minutes in a subagent, is normally force-backgrounded: the result carries a task ID, and the command runs to completion recoverable from its output file. A skill whose command can overrun either limit should say how to recover it. Rarely the command is hard-killed instead, giving an error exit reading `Command timed out after <duration>` with no task ID and no output file; that signature is a timeout, so never route it into a retry-on-crash rule that would re-run the work from scratch. Reach for a shell wrapper like GNU `timeout` only when the Bash tool's parameter cannot achieve the goal.

A skill that starts a long-running process should say to leave a trailing `&` off a `run_in_background` call. Backgrounding twice reports success within seconds while the process is either dead with its wrapper or orphaned still holding its port, so both a green exit code and a readiness probe can lie about it. In a session that runs unattended, such as a `-p` run or a cloud session, the harness stops a `run_in_background` command after 30 minutes, or 10 in a `-p` run given its prompt as text, unless the call carries a longer `timeout`, up to 2 hours. A local interactive session has no such limit, but a skill cannot tell which kind it runs in, so give any process that may outlive the shorter default the maximum: (`run_in_background: true`, `timeout: 7200000`).

When a skill is invoked with arguments, the harness replaces `$ARGUMENTS` and the 0-based positional placeholders `$0`…`$N` throughout the loaded `SKILL.md` body, fenced shell snippets included, while the file on disk stays unchanged. Keep positional parameters out of `SKILL.md` shell snippets, including awk field references like `$1`: use named variables, loop over explicit values, or move the logic into a file under `scripts/`, which the harness does not substitute.

A snippet in a skill runs in the user's shell, often zsh. Brace a variable that a colon follows, as in `"${ref}:lib/<file>"`, since zsh reads the `:l` in `$ref:lib/<file>` as a modifier that lowercases the value and drops the `:l`, quoted or not. Other letters, such as `a`, `c`, `h`, `r`, `s`, and `t`, mangle the value too or fail with `bad substitution`.

## Naming Deferred Tools

The harness lists deferred tools by name and tells the agent how to load one. Write the instruction as a plain directive that names the tool, and leave out `ToolSearch` load steps.

- ✗ **Avoid**: "Load the Monitor tool with `ToolSearch`, then use it to tail the app logs."
- ✓ **Good**: "Use the Monitor tool to tail the app logs."

## Using AskUserQuestion

When a skill needs user input, reference the tool by name (`AskUserQuestion`) instead of vague phrasing like "ask the user" or "wait for user confirmation." Naming the tool directly ensures the executing Claude instance uses the right mechanism.

- ✗ **Avoid**: "Ask the user which option they prefer."
- ✓ **Good**: "Use `AskUserQuestion` to determine which option the user prefers."

A question's header is a chip of at most 12 characters. Give it a short identifier, such as the row number of a table printed before the question, and put names and paths in the question text.

Keep each option label within the tool's limit of one to five words, and carry the rest in its description. The agent shortens a longer label when it asks, so a line elsewhere in the skill that names the option, such as which one to mark recommended or what to do on it, no longer matches what the user picked.

### Output Content as Text Before AskUserQuestion

When a skill presents structured content (tables, plans, reports) before asking for approval, output the content as text first. `AskUserQuestion` has limited UI space and should only carry the approval prompt, not the content being reviewed.

- ✗ **Avoid**: "Present the test plan to the user with `AskUserQuestion` before executing."
- ✗ **Avoid**: "Show the drafted context to the user via `AskUserQuestion` for approval."
- ✓ **Good**: "Output the test plan as text. Then use `AskUserQuestion` to ask for approval."

### End the Turn When the User Needs Time

When a step hands the user something to try or read at their own pace and waits for a verdict, such as a running app, a prototype, or the summary of a drafted implementation plan, end the turn in place of `AskUserQuestion`. State how to reply, close with "Then end the turn.", and follow with a step that acts on the user's reply. Inside a discussion or a revision loop, continue from the reply in the same step. Approval of a draft the skill is about to write or post, such as a test plan, an issue, or a reply, keeps the `AskUserQuestion` gate described above.

- ✗ **Avoid**: "Give the user the prototype's path. Then use `AskUserQuestion` to ask whether it settled the questions."
- ✓ **Good**: "Give the user the prototype's path. Close with how to reply once they have tried it: say it settled the questions, or describe what to change. Then end the turn."

### Ask in the Reader's Vocabulary

A gate question has to be answerable by someone who has not read the skill. Terms the skill defines for its own use — role names, artifact shorthand, phase labels, criteria names — arrive at the gate as jargon, and options whose wording has to be decoded first cannot be weighed against each other.

State the concrete problem in plain language as text before the gate, naming what goes wrong if nothing changes. Then write each option's label and description as an observable effect: what is different afterward, and what that costs.

- ✗ **Avoid**: Options named for the internal criterion or artifact they act on.
- ✓ **Good**: Options named for what is different afterward when the user picks them.

When the user answers with a question instead of picking an option, answer it, then re-ask. Treat the question as evidence about the gate: one asking what a term or an option means says the wording was unreadable, so restate the problem plainly before re-asking. One asking something substantive the options left open says the restatement needs that information too.

### Recommend Only From What the Agent Can Observe

Base a gate's recommendation on a signal the agent can see in the session: files, command output, task state, a tool's reading, or a notice the harness or a hook injects. Runtime resource levels, such as how much of the agent's context window remains, are invisible to it except through a tool that reads them or such a notice. A proxy standing in for such a level reads as reasoned but recommends the wrong option whenever the proxy and the real state diverge. When nothing observable settles the choice, mark no option recommended. When an option only makes sense under unobservable state, gate that option on a tool's reading or an injected notice rather than offering it everywhere.

- ✗ **Avoid**: Recommending an option because an observable fact merely tends to co-occur with the state that would justify it.
- ✓ **Good**: "Call <tool>. When its reading is at or past <threshold>, offer <option>, marked recommended. Otherwise leave it out."

### Prefer AskUserQuestion Gates over Anti-Skip Prose Rules

Workflow skills often need to prevent the agent from skipping steps ("don't rationalize away the re-run") or stopping early at iteration caps. Verbose "Do NOT" blocks and anti-rationalization prose are unreliable: the agent reads the rule and still finds ways to rationalize around it. Convert soft rules into hard gates using `AskUserQuestion`.

- **Skip gate**: When the agent might want to skip a re-run that should happen (e.g., changes were made but the agent judges re-running unnecessary), require it to use `AskUserQuestion` to request skip permission. This converts "don't skip silently" into "can't skip silently."
- **Exhaustion gate**: When a loop reaches its iteration cap but hasn't stabilized, use `AskUserQuestion` to ask whether to continue for another iteration or escalate to a different approach. This replaces the hard stop with a human-in-the-loop decision.
- **Blocker gate**: When a step is blocked by a missing dependency, unclear requirement, or environmental issue that needs user input to resolve, use `AskUserQuestion` to surface the blocker and let the user choose how to proceed. Phrasing like "halt and report" or "stop" leaves no recovery path; an `AskUserQuestion` gate keeps the workflow live.

```markdown
**If changes were made**, run `/this-skill` again using the Skill tool.

**If changes were made but you believe re-running is unnecessary**, use `AskUserQuestion` to ask for skip permission. Do not skip silently.

**If this is iteration 3 and changes were still made**, the hard cap is reached. Use `AskUserQuestion` to tell the user that 3 iterations were not enough to stabilize, summarize what is still changing, and offer two options: continue for another iteration, or escalate to a different approach for the remaining issues.
```

Keep a capped loop's iteration number, verdicts, and any state a later iteration depends on in a ledger under `.turbo/loops/`, at a path minted once when the loop starts and passed to every re-run. As soon as an invocation creates or reopens the ledger, have it write the path into the task of its own re-run step, so it finds the ledger again after a compaction. Delete the ledger when the loop converges or the user stops it at an iteration gate. Keep it when the loop halts on a failure, stops so the user can repair something by hand, or escalates. Compaction then erases neither the cap nor the settled verdicts.

Removing verbose "Do NOT" blocks and "Rules" sections that restate the anti-skip rule often wins alongside adding the gates: the prose was unreliable anyway, and the gates replace it with enforceable behavior.

### AskUserQuestion Doesn't Work in Sub-Agents

`AskUserQuestion` only reaches the user when the skill runs in the main conversation. When a skill runs inside an `Agent` tool call, the question cannot be surfaced — the sub-agent either errors or drops the call silently. Skills that commonly run as sub-agents (invoked by workflow skills that fan out via the Agent tool) need deterministic fallbacks instead of interactive questions.

- **Missing input** — stop and state what could not be resolved. The parent agent reads the sub-agent's output and can relay or act on it.
- **Disambiguation** — pick a deterministic default (e.g., most recently modified file) rather than asking which option to use.
- **Main-context-only fallbacks** — a sub-agent can in principle self-detect via system-prompt phrasing and branch on whether to call `AskUserQuestion`, but the cost of that branching is usually worse than just removing the question entirely.

## Referencing MCP Tools

When referencing a *specific known* MCP (Model Context Protocol) tool, always use fully qualified tool names to avoid "tool not found" errors.

**Format**: `mcp__<server>__<tool>`

Where `<server>` is the MCP server name and `<tool>` is the tool within that server. Without the server prefix, Claude may fail to locate the tool, especially when multiple MCP servers are available.

When a skill needs a *category* of tool rather than a specific one (e.g., documentation lookup), reference the category generically. Different projects have different MCP servers installed.

- ✗ **Avoid**: "Use the context7 MCP to look up library docs."
- ✓ **Good**: "Use documentation MCP tools or WebSearch to look up library docs."
