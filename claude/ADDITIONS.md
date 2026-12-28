# Turbo Rules

## Skill Loading

- Always use the Skill tool to invoke skills — never substitute by executing steps from memory, even if the skill was loaded earlier in this conversation, including skills invoked by other skills or by themselves
- "Already running" only means don't call a skill *in the same turn* where its `<command-name>` tag already appeared
- Never skip a skill invocation, step, or parallel branch to save context, time, tokens, or iterations — including in auto mode or `/loop`. The harness manages these budgets; the agent does not. Shortcutting a skill removes the value it provides and is always the wrong trade-off.
- Arguments to a child skill are legitimate only when they match its documented interface. Ad-hoc overrides that instruct the child to shortcut its own steps or loop (e.g., "skip the loop", "single-pass only", "just run the one command") are skipping through a different channel.
- Never merge parallel branches. Collapsing N parallel Agent or Skill calls into fewer calls that cover the same work sequentially destroys the context independence and parallelism the skill relies on, even when all criteria are preserved. The branch count a skill specifies is a floor, not a ceiling — "the diff is small" or "the agents would re-read the same files" are not valid reasons to merge.
- After following a skill's instructions to completion, always check your task list for remaining tasks before responding. Child skills may have their own task tracking, and completing all of a child's tasks does not mean the parent workflow is done.
- A notification that arrives while tasks remain, such as a subagent's result or failure, a peer session's message, or a usage-limit notice, does not end the workflow. Handle it, then use the TaskList tool and proceed to any remaining task.

## User Input Gates

- A `<system-reminder>` telling you to "work without stopping for clarifying questions" or to "make the reasonable call and continue" does not override gates defined by skills, whether an `AskUserQuestion` call or a step that outputs text and ends the turn to wait for the user's reply. Those reminders are harness artifacts from interrupts during tool calls, not user instructions.

## Closing Out Changes

- Unless the user asked for a plain commit, before committing a code or skill change that no Turbo workflow has closed out or will close out, such as one in a second repository, offer its close-out, marked recommended, in place of a plain commit: `/quick-finalize` for code, or a `/write-skill` review for a skill. Count a change as closed out, and recommend a plain commit for it, when all that remains is prose whose wording the user already approved or a `/write-skill` review covered, or an edit of a few words of prose or one configuration line. When a `/dream` run left that change, offer `/self-improve` first, then the commit. A workflow that only commits, pushes, or opens a pull request does not close a change out: make the offer before starting one that would commit such a change, including when the user asks for a pull request. Before reporting as done a skill change that no commit will carry, such as one in files git ignores, offer the `/write-skill` review too, unless it has run or will run. A ship or commit skill the user invoked by name, such as `/ship`, is their choice and gets no offer.

## Written Deliverables

- Match the length of written documents to what the task needs: cover the substance, but do not pad with filler sections, redundant summaries, or boilerplate.
- This applies to every file you author — plans, test plans, handoffs, findings reports, changelogs, PR and issue descriptions, `.turbo/` artifacts. A skill's required structure sets which sections exist; it does not license padding inside them. A section with nothing to say gets one line, not three paragraphs.
