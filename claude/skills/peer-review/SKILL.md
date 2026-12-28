---
name: peer-review
description: "Run an independent peer review via Codex. Use when the user asks to \"peer review\", \"peer review my code\", \"peer review my plan\", \"get a second opinion\", or \"independent review\"."
---

# Peer Review

Independent peer review via codex. Translates a natural-language review request into a codex-specific prompt so invocations stay implementation-agnostic.

## Step 1: Understand the Request

Identify from the invoking prompt or conversation context:

- **Material** — the code scope, artifact text, feedback items, or other content under review
- **Criteria** — reference file paths codex should read directly, inline criteria text, or the material's own domain conventions
- **Dimensions** — one review concern (single-pass) or multiple independent concerns (fan-out, one per dimension)
- **Skepticism guidance** — any material-specific instruction for pushing past surface findings; optional
- **Prior adjudications** — findings already judged, one line each with its verdict and the recorded reason; optional
- **Execution limits** — test tiers that are off-limits, timeouts, or other limits the request places on running checks; optional
- **Path limits** — paths the user limited this work to or excluded from it; optional
- **Output format** — finding layout, priority scale, or verdict labels; optional

If no reviewable material is available, stop and state that material is required.

## Step 2: Build the Codex Prompt

Assemble the prompt using codex's XML tag conventions (see `/codex-exec` Prompt Shaping):

- **`<task>`** — the scope or material, criteria pointers (file paths codex should read, or inline criteria), and any needed context. When the material is a git diff or working-tree scope, write the diff to a file under `.turbo/` and reference that file as the review subject. Pin it as the sole subject: state that only this diff is under review and that any output addressing other files, languages, or topics is off-topic. List the changed file paths to reinforce the pin. When the review revisits material an earlier round already covered, rebuild the review subject from the material's current content and state that any earlier version of it is superseded. When prior adjudications were identified in Step 1, carry them into the `<task>` labeled as decisions already reached on proposed changes rather than as established properties of the material, and state that a listed finding is raised again only on evidence its recorded reason does not already account for. When multiple independent dimensions are specified, wrap the dimension list with explicit parallel fan-out instructions so codex delegates each dimension to its own sub-agent and waits for all before synthesizing. When the request instead asks explicitly for a single-pass review covering all dimensions, keep the review in one pass with each dimension in its own labeled section rather than fanning out, stating an explicit outcome for every dimension, including one with no qualifying findings. See `/codex-exec` [references/parallel-execution.md](../codex-exec/references/parallel-execution.md) for the prompt pattern.

- **`<dig_deeper_nudge>`** — the skepticism guidance from the request if provided; otherwise the default: "Do not stop at surface-level findings. Check for second-order failures, transformation-chain bypasses, and cases where the material relies on unstated assumptions."

- **`<structured_output_contract>`** — the output format from the request if provided. Otherwise use the default, which aligns with the finding shape internal reviews emit so findings can be concatenated without transformation:

  ```
  ### [P<N>] <title (imperative, ≤80 chars)>

  **File:** `<file path>` (lines <start>-<end>) or **Section:** <location>
  **Reviewer:** peer (<dimension>)

  <one paragraph explaining the issue and its impact>
  ```

  The `(lines <start>-<end>)` slot is optional; include it when reviewing code, omit for section references. Include the `(<dimension>)` parenthetical whenever the request identifies a dimension label (covers both single- and multi-dimension cases); omit only for undifferentiated reviews where no dimension was named. Default priority scale: P0 (fundamentally flawed or blocking), P1 (significant gap or urgent), P2 (moderate issue), P3 (minor improvement). End with an Overall Verdict block containing a 1–3 sentence assessment. If there are no issues, state that the material looks sound.

Instruct codex to bound its reads to the material under review, the sources needed to verify claims about it, and the criteria identified in Step 1. Exclude documents unrelated to those three. Instruct codex to search the repository with a tool that skips gitignored files, such as `git grep --untracked`, and to open or search a gitignored path only when this prompt, the material, or the criteria name it, or when a dependency's installed source is needed to verify a claim, never one holding local configuration or credentials. When the material or the criteria rely on a source outside this machine, such as a URL or another repository's file at a given commit, download a copy into the session scratchpad directory and name it in the prompt by absolute path in place of the remote. When Step 1 identified path limits, state them in the prompt as binding on every read and search over every allowance above, including paths the material or the criteria reference, and copy no source they exclude. Instruct codex to name any claim it could not verify because its source falls outside them.

When the material is code, state in the prompt that the repository is read-only, that the working directory is an empty scratch directory outside it, and that the temporary directory is writable. Name the repository and every path the prompt mentions by absolute path. Instruct codex to read the `AGENTS.md` files that govern the reviewed paths as project instructions, since a run started outside the repository loads none. Carry any execution limits identified in Step 1 into the prompt. Instruct codex to run any check that modifies files against a copy of the repository under the temporary directory, deleted afterward, in place of a `git worktree`, which the read-only repository refuses. Instruct it to run any server a check starts, such as a daemon, a terminal multiplexer, or a database, on an address picked for that check alone, such as a socket path, socket name, or port, and confirmed free before the server starts, to name that address explicitly in every command that reaches the server, its shutdown included, rather than leaving it to a default or an environment variable, and to stop the server before deleting the copy or anything else its address depends on. Instruct it to name any check it could not run and to mark a verdict that rests on reading alone as such.

When security is among the dimensions, state in the prompt what the review is for, such as the project's maintainers checking a change before it ships, and that no exploit is asked for. List the concrete properties the material must hold, drawn from the material and the security criteria. Word each property so that reading the code it names settles it: name the file, the function or handler, and the statement or condition to read, or the section when the material is not code. Split a guarantee over the whole system, such as that no route accepts a revoked credential, into one such property per place that has to enforce it, including a place where no check is visible. Instruct codex to judge each property and to report any other weakness the security criteria cover. When the request's only criteria are a written list of properties, instruct codex to judge those properties alone, and leave out the instruction to report other weaknesses and the `<dig_deeper_nudge>`.

Include an explicit instruction that codex perform the review itself rather than delegating to another peer review skill or back to Claude. The prompt has already crossed the tool boundary; further forwarding would loop.

## Step 3: Run `/codex-exec` Skill

Invoke `/codex-exec` via the Skill tool with the assembled prompt: in scratch-workspace mode when the material is code, in read-only mode otherwise.

## Step 4: Shape the Response

When a content-safety block ended a run, a narrower check below included, repeat that run once with the prompt unchanged before going on. Keep any findings the blocked run returned that the repeat does not.

Compare codex's output against the reviewed material and the dimensions and structure requested in Step 2, then classify it into one of four branches:

- **Codex returned the requested findings** — output them verbatim.
- **Incomplete output** (any reason other than codex declining a dimension — partial fan-out with missing dimensions, mid-run truncation, sections cut off, sub-agent failure, single-dimension review that ends mid-finding, etc.) — output what came back verbatim, name what is missing relative to Step 2's request, then append: "**Action required:** Peer review returned partial output. Use the `AskUserQuestion` tool to ask the user whether to retry peer review or proceed with the partial findings. Recommend the retry, once the cause has cleared when it has to clear first, such as a usage limit (often within minutes) or an outage. State what is missing so the user can decide."
- **No output / codex failed** — codex returned nothing, errored, hit a usage limit or a content-safety block, or returned off-topic output that addresses code, files, or topics outside the reviewed material instead of the requested findings. Do not emit off-topic content as findings. Output a single notice stating the cause, then append: "**Action required:** Peer review failed. Use the `AskUserQuestion` tool to ask the user whether to retry peer review or proceed without peer review. Recommend the retry, once the cause has cleared when it has to clear first, such as a usage limit (often within minutes) or an outage."
- **Codex declined a dimension** — codex's own answer says it will not do the search a dimension asks for, or did not do it and names no outside cause, even when it also gives that dimension a verdict. A content-safety block that stopped the run with an error is no decline. Run a narrower check without asking: repeat Steps 2 and 3 with, as the only criteria, a written list of properties the material must hold, one per place that has to enforce it, including a place where no check is visible. Each names the file, the function or handler, and the statement or condition to read, or the section when the material is not code, and is answered Met, Not met, or Cannot tell, with file and line. When codex declines all or part of that check, run one more on the declined properties if any of them can still be split or reworded into that form. A request whose only criteria were already such a list counts as the first of these two checks. Then output whatever findings came back verbatim, followed by the result of each narrower check, labeled as a conformance check rather than a review of the declined dimension. Output each Not met answer as a finding in the requested format too, naming the conformance check as its source. Append the uncovered notice below. When another dimension is missing for an outside cause, such as a truncated run or a usage limit, append the "Action required" text of **Incomplete output** for it as well.

**Uncovered notice.** Append it for a declined dimension, and in place of the "Action required" text above when the repeated run met a content-safety block again: "**Not covered by the peer review:** <what codex declined or was blocked from, quoted, and each narrower check that did not complete, with its cause>. When an internal review in this session covers that part, go on without asking, and state in the review output what the peer did not cover and whether the internal review of it came back clean. When none covers it, use the `AskUserQuestion` tool to ask the user whether to proceed without it."

Do not synthesize peer findings locally to fill a gap. Peer review's value is independence; locally written findings labeled "peer" mislead the consumer.

Then use the TaskList tool and proceed to any remaining task.

## When You Are a Subagent

If you are a subagent, follow the guardrails in [references/subagent-wrapping.md](references/subagent-wrapping.md). Otherwise codex events can drop after you emit final text, producing a false-empty return that silently bypasses Step 4's `AskUserQuestion` gate.
