---
name: apply-findings
description: "Apply accepted review findings as code changes, escalating ambiguous ones to the user. Use when the user asks to \"apply findings\", \"apply fixes\", or \"apply the review results\"."
---

# Apply Findings

Apply evaluated findings from the conversation context. Findings must have been through `$evaluate-findings` first.

## Step 1: Identify Findings

Collect all findings from the conversation context. Findings should have Verdict columns (Apply, Skip, Escalate) from `$evaluate-findings`.

If findings are unevaluated (raw output without verdicts), stop and say to run `$evaluate-findings` first.

## Step 2: Apply in File Order

Group Apply findings by file path and apply in file order to minimize context switching. For each finding:

1. Read the full function or logical block at the referenced location
2. Verify the finding still applies to the current code
3. Before applying a fix that stops a failure, whether the finding suggested it or you derived it, confirm the fix makes the failure the finding describes unreachable from every code path that can produce it, rather than only defeating the finding's reproduction: search for paths other than the one the finding names that reach the same root cause, including other operations that consume the same state or input and surface that cause as a different failure, and include each in the fix or name what keeps it from reaching that cause; construct an input that clears the point the fix guards, trace whether it still reaches that failure further along, and write any regression test the fix adds from that input. When this session already reproduced the failure by running it, rerun that reproduction against the fix through each entry point that reaches the failing code; tracing does not substitute for it. When the fix encodes, escapes, quotes, or otherwise sanitizes untrusted input, construct such inputs from every character class the target interpreter treats specially and name what in the fix blocks each one; a class with no blocker means the fix is incomplete, including when it reproduces the finding's suggested wording. When the finding carries a suggested fix, also treat the fix as a separate claim from the finding and verify it independently — trace it against the failure modes the finding names, then against the behavior the code had before the fix on inputs the finding never mentioned, since a remedy can address the named mode while regressing an axis alongside it. Where the finding arrives with opposing remedies recorded, verify the measured one first, and where none was measured, measure before applying rather than choosing on the proposer's authority. When a fix removes a guard, check, rule, fallback, or retry as unreachable or redundant, including one you chose to remove while applying a fix, and the evidence is a comparison of runs with and without it, those runs must include the inputs it exists for, built on purpose where the condition it protects is hardest to meet, unless the evaluation already ran them. Runs that never reach those inputs leave the removal unsettled, and an unsettled removal does not hold up. If a suggested fix does not hold up, treat the finding as Escalate (surface it in Step 3) and record why the remedy fails, rather than applying an unsound fix on the finding's authority. If a fix you derived does not hold up, revise it, and when no revision holds up, treat the finding as Escalate (surface it in Step 3) and record why.
4. When the fix would reverse a decision the user made earlier — in discussion or recorded in the artifact — treat the finding as Escalate (surface it in Step 3) and name the original decision. Judge by the outcome rather than the wording of the option the user chose: a reversal leaves the user with something materially different from what they chose. When the finding refutes only the factual premise the user's choice rested on and the fix leaves the chosen outcome intact, that is a premise correction: confirm the refutation against whichever of the code, the governing artifact, or authoritative documentation the premise turns on, and when none settles it, treat the finding as Escalate. Otherwise continue with the remaining checks, and state both the corrected premise and the chosen outcome it leaves standing in Step 4.
5. Check what the fix you are about to make changes about the inputs the code accepts. When the change in accepted inputs is exactly the defect the finding names, continue with the remaining checks. When it turns away or newly admits anything beyond that defect — a value or path a legitimate caller could send — that is a behavior change: treat the finding as Escalate (surface it in Step 3) and name the input class that changes.
6. Check whether the fix you are about to make adds machinery the evaluated finding does not name: a lease, lock, queue, versioning scheme, state machine, or new persistent entity. A fix that specifies such machinery in a plan adds it, the same as one that writes it into code. When the fix adds any, treat the finding as Escalate (surface it in Step 3) and name the machinery.
7. Make the fix
8. If the finding renames an identifier, changes a recurring shape — a type signature, call pattern, or wrapper that appears in many places — or corrects a stated claim about what something does or guarantees, search every caller, reference, and restatement the change reaches, not only the changed files, by concept rather than by the literal just replaced: a stem that survives inflection and compounding, the shape common to every variant, or the claim itself in whatever words a comment, document, or instruction file restates it. A clean search proves nothing when its pattern was derived from a single instance, and the cited location is often only one of several references. When the finding names several sites, also tick them off against the finding text. Complete the sweep, bringing every site it finds in line with the fix, before marking the fix complete.
9. When the fix adds or edits a comment stating a contract — what is handled, what is excluded, what callers may rely on — verify the code enforces that contract before marking the fix complete. Check a summary of a function's outcomes, such as what it returns or throws, against every path that ends the function, not only the one the fix touched. When the code does not enforce a contract the finding asks for, add the enforcement rather than narrowing the comment. When a summary misstates a path the finding did not ask to change, correct the summary.

If a finding references code that has changed since it was generated (e.g., by a prior fix in this same run), re-assess whether it still applies. Skip if the code has diverged.

When a finding reports a failing check, fix what the check reports and leave the check as strict as it was: disabling, skipping, or retrying a test, disabling or downgrading a rule, lowering a threshold, or widening an ignore or exclude list fixes nothing. When the check itself is wrong for the code, treat the finding as Escalate (surface it in Step 3) with the evidence. When the check gates only on new or changed code, leave every line the fix does not need as it is, and name any wider rewrite you left out, such as matching the rest of the file, in the finding's Outcome cell.

When an escalated finding's outcome would change what the other fixes should look like, settle it in Step 3 before applying them.

## Step 3: Handle Escalated Findings

For findings with Escalate verdict, use `request_user_input` to let the user decide. Output the finding's technical detail as text first, including the fact that forces the choice, then state the question as the decision the user owns. When the choice changes what the software does for the person using it, open that detail with the behavior that person gets under each option and the goal it serves, before any mechanism terms. A choice framed as internal mechanism, such as concurrency, locking, retry, or failing versus proceeding, counts whenever its options differ in what that person observes: whether an operation succeeds, or what data it returns or shows. When the finding is a disagreement between two artifacts, first establish which artifact changed last and which one the code or content that consumes them follows today. Include that in the detail and weigh it in the recommendation, then ask which behavior is wanted; reconciling the artifacts follows from that answer.

Recommend the genuinely best option: place it first and append `(Recommended)` to its label, judging "best" on technical merit alone (the soundest engineering outcome), independent of how closely the option conforms to the task's original scope. Reserve the **Note for later** recommendation for a fix that is not ready to make: it needs design work of its own, or rests on a cause or fact this session cannot establish. Name what it waits on in that option's description. Treat a finding being pre-existing or outside the changeset as a scope cost to state beside the recommended option, with no bearing on which option that is. Before stating that cost because the base branch has the defect too, look for an input on which the base branch does not reach it and the changed code does, running it when it can be run. When one exists, the change made the defect reachable: say that in the detail in place of the scope cost. When the choice hinges on product intent or domain knowledge you lack and merit cannot settle it, say so instead of forcing a pick. Where an established convention answers a visual or interaction choice, that settles it: recommend the option that follows the convention and name it. Take the project's own treatment of like elements ahead of the platform's, and the platform's ahead of general practice. Give each option a plain-language description that carries the trade-off: its concrete effect and what it costs. Before asking, confirm every claim a description makes about what its remedy does, including its effect on legitimate callers and what it leaves untouched, the way Step 2 items 3 and 5 check a fix. Correct a claim that check contradicts. When the check needs material this session has not read, read it. Mark as unverified in that description only a claim this session cannot establish, and leave `(Recommended)` off the option whose remedy it describes. When a tool available in this session can carry out the remedy directly, make that action the **Apply** option rather than tooling that would carry it out later, and name in its description the system it acts on and whether the action can be undone. When the recommended option also widens the changeset's scope, name both its merit and that scope cost so the user can weigh them. When an earlier escalation already widened the changeset, state the running total alongside this option's increment. When the choice is costly to reverse — it establishes a pattern others will follow, defines an interface, or commits to a data shape — offer the consultation option in place of whichever alternative fits the finding least, labeled "Get a second opinion", keeping the question at three options, and resolve a freeform answer naming the alternative left out the same way as a selected one. Offer it as well whenever no option earns `(Recommended)` with conviction, and whenever the finding names a defect in a fix this session made earlier.

- **Apply** — make the change, then run Step 2's post-fix checks (items 8 and 9) against it
- **Skip** — leave as-is
- **Note for later** — run the `$backlog` skill to capture it
- **Get a second opinion** — run the `$consult-claude` skill for a second opinion on the choice, or the `$consult-oracle` skill when standard approaches have already failed. Then apply, skip, or note the finding with that answer in hand

After an escalation resolves, hold every other decision the user made earlier, in discussion or recorded in the artifact, against that resolution: re-read what the decision was recorded or described as depending on. Where the resolution takes away a part of the design it depended on, name that part and use `request_user_input` to re-ask the decision, under this step's rules for framing a question and its options. Bring the artifact in line with the answer, then run Step 2's post-fix checks (items 8 and 9) against that edit.

## Step 4: Format Output

Report the outcome as a table, one row per finding, keeping every cell to a single line:

| File | Finding | Outcome |
|------|---------|---------|

Where Outcome is one of:

- **Applied** — the fix was made
- **Escalated** — name the resolution the user chose: applied, skipped, or noted for later
- **Skipped** — name the reason

Keep the report to the table. Add prose only where an escalation's resolution changed what the other fixes look like, where it led to re-asking an earlier decision, or where a fix corrected the factual premise a user's choice rested on. For a re-asked decision, name the decision, the part of the design the resolution took away, and the answer.

Then call `update_plan` to mark this step completed and continue with the next step of the active workflow.

## Rules

- Only edit files, except for a direct action the user chose as **Apply** in Step 3 and the runs Step 2 item 3 and Step 3 call for. Make those runs before the edit or question they verify, in a temp directory outside the repo or in an isolated `git worktree` created there with its own dependency install and discarded afterward. Do not stage, build, or test the shared working tree.
