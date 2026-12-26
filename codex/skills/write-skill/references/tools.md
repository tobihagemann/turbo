# Tool Usage in Skills

How to phrase tool invocations so the executing agent uses the right mechanism with the right parameters.

## Contents

- Dispatching Sub-Agent Calls
  - Phrase Multi-Agent Parallel Dispatch Imperatively
  - Hoist Conditional Opt-Out Checks Above Dispatch Logic
  - Skill Mentions Don't Fan Out on Their Own
  - Keep Parallel Review/Analysis Sub-Agents Read-Only on the Shared Tree
  - Keep Contended Test Tiers From Colliding in the Fan-Out
- Writing Shell Snippets
- Using request_user_input
  - Output Content as Text Before request_user_input
  - End the Turn When the User Needs Time
  - Ask in the Reader's Vocabulary
  - Recommend Only From What the Agent Can Observe
  - Gate Genuine Blockers; Leave the Agent's Own Judgment to the Agent
  - request_user_input Is Gated to Interactive Modes and the Main Conversation
- Referencing MCP Tools

## Dispatching Sub-Agent Calls

When a skill spawns sub-agents, use `spawn_agent` to launch each branch and `wait_agent` to join. Sub-agents inherit the parent model unless the user has explicitly requested otherwise — do not hardcode model names. Vague phrasing like "launch concurrently" or "in parallel" causes flaky behavior because the agent has to guess which tool to use.

`spawn_agent` issues each sub-agent in its own call; the calls in a batch run concurrently up to `agents.max_threads` (default 6). Sub-agents cannot themselves call `spawn_agent` under the default `agents.max_depth` of 1, so a sub-agent must complete its work without further fan-out.

- ✗ **Avoid**: "Launch all four agents concurrently."
- ✗ **Avoid**: "Spawn a sub-agent to review the output."
- ✓ **Good**: "Issue all four `spawn_agent` calls (one per role described below) in one batch, then collect their results with `wait_agent`. Do not issue one and await its result before issuing the rest."

### Phrase Multi-Agent Parallel Dispatch Imperatively

To fan out N sub-agents in parallel, issue N `spawn_agent` calls in one batch and then join them with `wait_agent`.

Write the dispatch step as one imperative sentence followed by uniform bulleted sub-agent roles:

> Issue all <N> `spawn_agent` calls below in one batch, then collect their results with `wait_agent`. Do not issue one and await its result before issuing the rest. Each sub-agent inherits the parent model.

Constrain the batch rather than naming the outcome. "So they run concurrently" states a goal the agent can believe it is meeting while issuing one call at a time; "do not issue one and await its result" names the behavior that would violate it, which is checkable against what the batch actually contains.

State the total call count as a number, even when a single bullet expands to multiple calls (e.g., "one sub-agent per active type, expect <N> total"). The number anchors the fan-out so the full set goes out in one batch.

When the items being parallelized are themselves skills, each parallel item is a `spawn_agent` call whose prompt instructs the sub-agent to read and follow the target `$skill-name`. The `spawn_agent` fan-out parallelizes; the skill load is the work each sub-agent does.

### Hoist Conditional Opt-Out Checks Above Dispatch Logic

When a step has a conditional opt-out (e.g., "skip peer review" reduces N+1 to N sub-agents), put the check at the top of the step before describing the dispatch. If the opt-out subsection appears after the per-role subsections, a reader plans the full dispatch and only learns about the opt-out after — easy to ignore at execution time.

- ✗ **Avoid**: Describe sub-agent A, sub-agent B, sub-agent C — then add a final "Skipping C" subsection.
- ✓ **Good**: Open the step with "Determine whether to skip C: if the run was asked to skip, set the dispatch to A+B; otherwise A+B+C." Then describe each sub-agent.

### Skill Mentions Don't Fan Out on Their Own

Mentioning `$skill-name` injects the skill's SKILL.md as a contextual fragment for the current turn; it does not spawn a sub-agent. The actual work happens afterward, in the same conversation. To run several skills' work in parallel, wrap each branch in a `spawn_agent` call whose prompt tells the sub-agent to read and follow the target skill.

- ✗ **Avoid**: Mentioning `$skill-A` and `$skill-B` in the same step expecting the mentions themselves to spawn sub-agents.
- ✓ **Good**: Issuing two `spawn_agent` calls, each instructing its sub-agent to read and follow its respective skill.

### Keep Parallel Review/Analysis Sub-Agents Read-Only on the Shared Tree

When a skill fans out parallel sub-agents that read the same working tree (reviewers, analyzers, mappers), direct each sub-agent's prompt to treat the shared working tree and its git index as read-only. Concurrent sub-agents editing files or running git state-changing commands (`add`, `commit`, `checkout`, `restore`, `stash`, `reset`) on the tree they all share race each other and the orchestrator, and a botched restore can corrupt uncommitted work or poison the index.

Name the HEAD constraint in the shipped prompt rather than relying on "read-only" to imply it. A sub-agent that runs `git checkout` or `git switch` to inspect another ref leaves the working tree and index clean, so a verification checking only `git status` and a diff hash passes while the orchestrator sits on the wrong branch. Direct sub-agents to read other refs with `git show <ref>:<path>`, and have the orchestrator capture the branch before spawning and re-check it afterward.

Give a sanctioned outlet rather than banning empirical work: a sub-agent that needs to verify a finding (such as a mutation experiment to confirm a test is non-vacuous) creates an isolated `git worktree` under the hygiene rules below, experiments there, and discards it. Default to reading and reasoning; reach for a worktree only when empirical proof materially raises confidence.

Spell out that hygiene in the same instruction, because a sub-agent cannot repair what it breaks: the reinstall needs permissions it does not have. Removing a worktree deletes through symlinks, so a sub-agent that reaches the shared tree's dependency directory from inside its worktree destroys the shared install when it cleans up. Note also that `git status` never lists gitignored paths, so a destroyed install leaves its output unchanged; a verification step that checks only git state will miss the damage entirely. Cover the shared checkout as well as the worktree: a package-manager wrapper reads as read-only while reconciling the shared install before it runs, so direct any check left running in the shared checkout to invoke an already-installed runner directly, and make the dependency-directory verification unconditional rather than a clause of the worktree teardown. Cover the shared git configuration too: a linked worktree shares it and the hooks directory with every other checkout, so an install's lifecycle scripts can rewrite both while `git status` stays unchanged. Direct the sub-agent to keep its install from setting up git hooks, and to compare both with a snapshot from before the install. Cover a failed command too: a sub-agent whose `cd` into its worktree fails runs everything chained after it in the shared checkout, so direct it to refer to the worktree by absolute path, in every command and for every file a command writes, and to join chained steps with `&&`. The chaining alone does not hold: a multi-line script runs on past a failed chain, and its relative writes then land in the shared checkout. Have it run teardown and verification as their own commands, since the failing test a mutation check hopes for would otherwise skip them. Cover the files a sub-agent writes for itself too: siblings given the same instructions pick the same file names in a shared temp directory and overwrite each other's snapshots, so direct each to keep them in a scratch directory of its own, uniquely named under `$TMPDIR`, and to refer to it by absolute path. Cover a runner that outlives its run as well, in a worktree or in the shared checkout: stopping a test runner can leave the processes it spawned alive, and a hung runner keeps going after the sub-agent reports, where the orchestrator's permissions may forbid killing it. Have the sub-agent run each runner in its own process group under a timeout enforced from outside the runner, stop those groups before teardown, confirm afterward that no process from them, and none whose command line names the worktree path, is still running, report by PID any process it could not stop, and report that check as unrun when it cannot list processes. Give it the way to start one too: a command backgrounded from a non-interactive shell joins that shell's group, so its PID names no group, and some platforms have no `setsid`. Direct it to start each runner as the leader of a new process group, through `setsid` where it exists, otherwise through `perl -e 'setpgrp(0,0); exec @ARGV or die "exec: $!\n"' <command>`. That wrapper fails loudly when the command cannot start. Have it go outermost, around any timeout command, so the timeout's own process and everything under it stay in the group. Cover a server the check starts too, such as a daemon, a terminal multiplexer, or a database: commands reach it by an address rather than by process group. A command that leaves that address to a default or an environment variable can reach the user's own instance: an unset variable leaves the default, and some tools fall back to the default when the variable names a path that no longer exists, so a shutdown meant for the check's server stops the user's. A picked port the user's instance already holds sends every later command there, the shutdown included. Direct the sub-agent to start each server on an address it picks for that check alone, such as a socket path, socket name, or port, and confirms free first, to name that address explicitly in every command that reaches the server, its shutdown included, and to stop the server before teardown deletes anything its address depends on.

Pair that with a damage-reporting rule. A sub-agent that breaks shared state it cannot repair reports the damage and the exact repair command in place of findings, so the orchestrator repairs before dispatching more work. Without it, siblings keep running against the broken state and return failures that look like defects in the code under review.

Put the constraint in the per-sub-agent dispatch instruction, the text that reaches the sub-agent, not only in the orchestrator's Rules section. An orchestrator-level "does not modify" line governs the orchestrator, not the sub-agents it launches.

- ✗ **Avoid**: A Rules line "Analysis-only: does not modify source code" with no read-only constraint in the sub-agent prompts.
- ✗ **Avoid**: "…any empirical check runs in an isolated `git worktree` it discards afterward." This sanctions the worktree without its hygiene, and reads as license to make the worktree runnable by any means.
- ✓ **Good**: "Each sub-agent's prompt directs it to treat the shared working tree and its git index as read-only — any empirical check runs in an isolated `git worktree` created under `$TMPDIR` and discarded afterward. Each sub-agent keeps the scratch files it writes, such as its starting `git status` snapshot, probes, and logs, in a scratch directory of its own, uniquely named under `$TMPDIR`, and refers to it by absolute path. HEAD stays where it is: read other refs with `git show <ref>:<path>` rather than `git checkout` or `git switch`. Refer to that worktree by absolute path in every command and for every file a command writes, never relative to an earlier `cd`, and join chained steps with `&&`, so a failed step cannot leave the rest running in the shared checkout. Run teardown and verification as their own commands. Give that worktree its own dependency install rather than reaching the shared tree's install by any route: removing a worktree deletes through symlinks, and a redirected suite writes into the shared install. Keep that install's lifecycle scripts from setting up git hooks, such as with `HUSKY=0`, since a linked worktree shares the repository's git configuration. When its own install is not possible, the check is left unrun and reported as such. Every test runner the sub-agent starts, in a worktree or in the shared checkout, runs in its own process group under a timeout enforced from outside the runner. Each runner starts as the leader of a new process group, so its PID is also its group ID: through `setsid` where it exists, otherwise through `perl -e 'setpgrp(0,0); exec @ARGV or die "exec: $!\n"' <command>`, with the wrapper outermost, around any timeout command. Before teardown, the sub-agent stops the process group of every runner it started, since stopping a runner can leave the processes it spawned alive. Every server the sub-agent starts, such as a daemon, a terminal multiplexer, or a database, runs on an address picked for this check alone, such as a socket path, socket name, or port, and confirmed free before the server starts. Every command that reaches that server, its shutdown included, names that address explicitly rather than leaving it to a default or an environment variable, and the sub-agent stops the server before teardown. Afterward the sub-agent verifies that `git worktree list` no longer shows the worktree, that `git status --short` shows what it showed at the start, that HEAD is still on the branch it started on, and that the shared tree's dependency directory still resolves (a destroyed install leaves `git status` unchanged, since it is gitignored). It also confirms that no process from those groups, and none whose command line names the worktree path, if any, is still running, and reports by PID any process it could not stop. When it cannot list processes, it reports that check as unrun and names those process groups and the worktree path, if any. Damage the sub-agent cannot repair is reported with the exact repair command in place of findings. A sub-agent that installs dependencies also snapshots `git config --local --list` and the hooks directory's listing at the start and confirms afterward that both match, since an install's lifecycle scripts can write hooks or configuration that every worktree shares."

When the sub-agents search the repository broadly, direct each to search with a tool that skips gitignored files, such as `git grep --untracked`, and to open or search a gitignored path only when its prompt or a file its prompt directs it to read names it, or when a dependency's installed source is needed to verify a claim, never one holding local configuration or credentials. A recursive search that ignores `.gitignore` reaches generated or local files holding live credentials and copies them into the transcript.

### Keep Contended Test Tiers From Colliding in the Fan-Out

Parallel sub-agents that each run the project's test suite collide whenever a tier depends on a resource outside the tree (a shared database, a fixed port, a cache). Tiers that reset that resource between tests have no cross-process interlock, so concurrent runs wipe each other's state and produce failures that read exactly like defects in the code under review. Contention is a property of the fan-out rather than of any one sub-agent: a sub-agent running the tier cannot see that its siblings are running it too, so a per-sub-agent rule cannot prevent the collision.

Resolve it in the orchestrator step, above the dispatch: have it read the project's test configuration and CI workflow, identify any tier that resets a shared external resource, and name that tier to every sub-agent as off-limits. Name the artifacts to consult, since an orchestrator that has only a file list cannot recognize a contended tier.

Off-limits works only while the sub-agents can do their job without the tier. When the scope under examination is what that tier exists to exercise, so that judging it at all requires running the tier, have the orchestrator direct each sub-agent to provision its own isolated instance of the resource, prepare it through the project's own setup path, run against it, and tear it down afterward. One shared instance carrying an instruction to run a single sub-agent at a time is not sufficient, for the same reason a per-sub-agent rule cannot prevent the collision: nothing enforces the ordering across sub-agents. Give that branch the same terminator as the read-only rules above: when a sub-agent's own instance cannot be provisioned, the tier is left unrun and reported as such. This branch runs the project's setup path in the shared checkout, so it is where a package-manager wrapper reconciles the shared install unnoticed; carry the shared-checkout hygiene above into it rather than leaving it to the worktree rules.

Leave the tier unrun rather than having the orchestrator run it after the branches join. A skill invoked as a child (a review skill running inside a polish loop, for example) would run it once per invocation, recreating the contention one level down, and an analysis-only skill has no step or output slot for the result.

Where sub-agents run such a tier, have the orchestrator direct each to redirect the runner's output to a file in its own scratch directory and read the file. Piping a runner to `head`, `tail`, or another command that closes the stream early returns while the runner is still going, so a sub-agent that believes its run finished leaves one live to overlap the next. That directory keeps the file apart from its siblings' output and out of the shared tree, which the read-only rules above require the sub-agent to leave unchanged.

- ✗ **Avoid**: "Each sub-agent runs the test suite to confirm its findings."
- ✗ **Avoid**: "Name it to every sub-agent as off-limits, and run it once after the fan-out returns." The trailing run fires again in every nested invocation.
- ✗ **Avoid**: "Sub-agents may run the shared tier, one at a time." Nothing carries that ordering across sub-agents.
- ✓ **Good** (tier not needed): "Before dispatching, read the project's test configuration and CI workflow to identify any test tier that resets a shared external resource between tests, such as a database, a fixed port, or a cache. Such tiers have no cross-process interlock, so branches running them concurrently wipe each other's state and return failures indistinguishable from defects in the change. Name any such tier to every branch as off-limits when the review does not depend on running it."
- ✓ **Good** (fan-out judges that tier): "When the change under review is what that tier exists to exercise, so that judging it at all requires running the tier, direct each branch instead to provision its own isolated instance of the resource, prepare it through the project's own setup path, run against it, and tear it down afterward. One shared instance carrying an instruction to run a single branch at a time is not sufficient, since nothing enforces that across branches. When a branch's own instance cannot be provisioned, the tier is left unrun and reported as such."
- ✓ **Good** (branches run the tier): "Direct every branch that runs a test suite to redirect the runner's output to a file in its own scratch directory and read the file."

## Writing Shell Snippets

A snippet in a skill runs in the user's shell, often zsh. Brace a variable that a colon follows, as in `"${ref}:lib/<file>"`, since zsh reads the `:l` in `$ref:lib/<file>` as a modifier that lowercases the value and drops the `:l`, quoted or not. Other letters, such as `a`, `c`, `h`, `r`, `s`, and `t`, mangle the value too or fail with `bad substitution`.

## Using request_user_input

When a skill needs structured user input, reference the tool by name (`request_user_input`) instead of vague phrasing like "ask the user" or "wait for user confirmation." For required choices, the User Input Gates in the edition’s `ADDITIONS.md` select the blocking, asynchronous, or chat form available in that mode. Keep explicit text handoffs for out-of-session work and for what the user needs time to try or read.

- ✗ **Avoid**: "Ask the user which option they prefer."
- ✓ **Good**: "Use `request_user_input` to determine which option the user prefers."

A question's header is a chip of at most 12 characters. Give it a short identifier, such as the row number of a table printed before the question, and put names and paths in the question text.

Keep each option label within the tool's limit of one to five words, and carry the rest in its description. The agent shortens a longer label when it asks, so a line elsewhere in the skill that names the option, such as which one to mark recommended or what to do on it, no longer matches what the user picked.

### Output Content as Text Before request_user_input

When a skill presents structured content (tables, plans, reports) before asking for approval, output the content as text first. `request_user_input` has limited UI space and should only carry the approval prompt, not the content being reviewed.

- ✗ **Avoid**: "Present the test plan to the user with `request_user_input` before executing."
- ✗ **Avoid**: "Show the drafted context to the user via `request_user_input` for approval."
- ✓ **Good**: "Output the test plan as text. Then use `request_user_input` to ask for approval."

### End the Turn When the User Needs Time

When a step hands the user something to try or read at their own pace and waits for a verdict, such as a running app, a prototype, or the summary of a drafted implementation plan, end the turn in place of `request_user_input`. State how to reply, close with "Then end the turn.", and follow with a step that acts on the user's reply. Inside a discussion or a revision loop, continue from the reply in the same step. Approval of a draft the skill is about to write or post, such as a test plan, an issue, or a reply, keeps the `request_user_input` gate described above.

- ✗ **Avoid**: "Give the user the prototype's path. Then use `request_user_input` to ask whether it settled the questions."
- ✓ **Good**: "Give the user the prototype's path. Close with how to reply once they have tried it: say it settled the questions, or describe what to change. Then end the turn."

### Ask in the Reader's Vocabulary

A gate question has to be answerable by someone who has not read the skill. Terms the skill defines for its own use — role names, artifact shorthand, phase labels, criteria names — arrive at the gate as jargon, and options whose wording has to be decoded first cannot be weighed against each other.

State the concrete problem in plain language as text before the gate, naming what goes wrong if nothing changes. Then write each option's label and description as an observable effect: what is different afterward, and what that costs.

- ✗ **Avoid**: Options named for the internal criterion or artifact they act on.
- ✓ **Good**: Options named for what is different afterward when the user picks them.

When the user answers with a question instead of picking an option, answer it, then re-ask. Treat the question as evidence about the gate: one asking what a term or an option means says the wording was unreadable, so restate the problem plainly before re-asking. One asking something substantive the options left open says the restatement needs that information too.

### Recommend Only From What the Agent Can Observe

Base a gate's recommendation on a signal the agent can see in the session: files, command output, or a notice the harness injects. Runtime resource levels, such as how much of the agent's context window remains, are invisible to it except through such a notice. A proxy standing in for such a level reads as reasoned but recommends the wrong option whenever the proxy and the real state diverge. When nothing observable settles the choice, mark no option recommended. When an option only makes sense under unobservable state, gate that option on an injected signal rather than offering it everywhere.

- ✗ **Avoid**: Recommending an option because an observable fact merely tends to co-occur with the state that would justify it.
- ✓ **Good**: "When a notice that <condition> has arrived since <reset point>, offer <option>, marked recommended. Otherwise leave it out."

### Gate Genuine Blockers; Leave the Agent's Own Judgment to the Agent

Reserve `request_user_input` for decisions that genuinely need the user. When the agent can make the call itself, let it act and state its reasoning rather than gating.

- **Blocker gate**: When a step is blocked by a missing dependency, unclear requirement, or environmental issue that needs user input to resolve, use `request_user_input` to surface the blocker and let the user choose how to proceed. Phrasing like "halt and report" or "stop" leaves no recovery path; a `request_user_input` gate keeps the workflow live.
- **Skip decision**: When the agent judges a re-run unnecessary (changes were made but re-running would surface nothing new), let it stop on its own judgment. Require it to output what changed and its reasoning for stopping so the decision stays auditable, but do not gate on the user.

```markdown
**If changes were made**, run the `$this-skill` skill again.

**If changes were made but you judge a re-run unnecessary**, output a summary of what changed and your reasoning for stopping, then stop instead of re-running.
```

Self-looping skills terminate on their own convergence signal (a run that makes no changes, or a round of only cosmetic edits). Rely on that rather than an iteration cap. Judge the signal by the trend across rounds: once rounds stop surfacing defects and keep surfacing improvements of kinds earlier rounds already applied, the loop has converged even when the edits were structural. Give the loop a durable anchor: record iteration number and applied/rejected verdicts in a ledger under `.turbo/loops/`, at a path minted once when the loop starts and passed to every re-run. Register the ledger path in the chat’s workflow checkpoint so the compaction hook can lead the next model request back to the recorded verdicts. Delete the ledger when the loop converges. Keep it when the loop halts on an unresolved failure or stops so the user can repair something by hand.

### request_user_input Is Gated to Interactive Modes and the Main Conversation

`request_user_input` only reaches the user from interactive sessions. Two limits apply:

- **Mode gating** — the tool is available in Plan mode by default. Default mode requires the `default_mode_request_user_input` feature flag (currently off). Non-interactive sessions (e.g., `codex exec`) drop the tool entirely.
- **Sub-agent gating** — when a skill runs inside a `spawn_agent` sub-agent, `request_user_input` cannot reach the user. The parent agent owns the conversation; the sub-agent's questions either error or get dropped silently.

Skills that commonly run as sub-agents (invoked by workflow skills that fan out via `spawn_agent`) or that may run under `codex exec` need deterministic fallbacks instead of interactive questions.

- **Missing input** — stop and state what could not be resolved. The parent agent reads the sub-agent's output and can relay or act on it.
- **Disambiguation** — pick a deterministic default (e.g., most recently modified file) rather than asking which option to use.
- **Main-context-only fallbacks** — a skill could in principle branch on whether `request_user_input` is currently available, but the cost of that branching is usually worse than just removing the question entirely.

## Referencing MCP Tools

Codex exposes MCP (Model Context Protocol) tools through `tool_search`. Callable names use the namespaced form `mcp__<server>__<tool>` (double underscores). When a skill must reference a *specific known* MCP tool, write the fully qualified callable name so the agent doesn't need to disambiguate.

**Format**: `mcp__<server>__<tool>`

Without the namespace prefix, the agent may fail to locate the tool, especially when multiple MCP servers are available.

When a skill needs a *category* of tool rather than a specific one (e.g., documentation lookup), reference the category generically. Different projects have different MCP servers installed.

- ✗ **Avoid**: "Use the context7 MCP to look up library docs."
- ✓ **Good**: "Use a documentation MCP tool or web search to look up library docs."
