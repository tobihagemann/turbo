# Prompt Examples

[← Back to Turbo](../README.md) · [Workflow guide](workflows.md) · [Requirements](requirements.md) · [Claude Code mod](claude-code-mod.md) · [Customization](customization.md)

These are prompts you can type directly into Claude Code or Codex (`/turbo:skill-name` in Claude Code, `$turbo:skill-name` in Codex). Skill names work as natural words in your sentences. The first six groups follow a change through the factory's stages, and the rest cover work alongside it.

```
# Shape: planning a change (single entry — /turbo:plan discusses first, then routes)
/turbo:plan add a retry button to the upload dialog  ← discuss → implement here
/turbo:plan build a notification system with backend, API, and UI  ← survey → discuss → plan file → refine → offers to clear and run /turbo:implement-plan
/turbo:survey-patterns  ← pattern-ground an approach without drafting a plan
/turbo:prototype  ← settle how a surface looks or an interaction feels before committing to it

# Build: implementing a plan
/turbo:implement-plan  ← execute the latest plan in .turbo/plans/ in a fresh session

# Try: testing manually
/turbo:preview  ← stand up the app so you can try a UI change yourself
/turbo:smoke-test
/turbo:exploratory-test

# Polish: reviewing and closing out
/turbo:review-code
/turbo:finalize
/turbo:quick-finalize  ← close out without the deep review loop

# Learn: capturing lessons and ideas
/turbo:self-improve
the error messages in this module are inconsistent, /turbo:backlog

# Ship: committing, opening the PR, and seeing it through to merge
/turbo:ship  ← suggest a split when changes can land independently
/turbo:ship-together  ← ship the changes as one reviewable unit
/turbo:land-pr  ← wait for AI reviews and checks, resolve feedback, then merge

# Investigating bugs
tests are failing in the auth module, can you please /turbo:investigate?
/turbo:investigate the app crashes when i click "save" after editing a profile

# Reviewing a PR and resolving PR feedback
/turbo:review-pr for PR #42
/turbo:resolve-pr-feedback

# Updating dependencies
/turbo:update-dependencies

# Finding where build, test, and CI time goes
CI keeps getting slower, /turbo:assess-development-speed

# Finding what makes the app slow
/turbo:assess-performance  ← pick the hot paths to measure from a list
/turbo:assess-performance of search with 100x the data

# Working through the backlog
/turbo:triage-backlog  ← decide which entries to drop
/turbo:implement-backlog  ← dedicated session

# Picking the next issue to work on
/turbo:pick-next-issue

# Filing an issue
/turbo:create-issue for the flaky upload test

# Tidying memory and .turbo/ (Claude Code)
/turbo:dream  ← consolidate memory notes, move what belongs in the repo, trim instruction files, then pick what to delete from .turbo/

# Checking in on the session (Claude Code)
/turbo:resolve-open-items  ← walk the open items listed above the prompt
/turbo:context-level  ← how much of the context window is left

# Saving session state before compacting
/turbo:handoff

# Creating a new skill
/turbo:write-skill for a skill that <description>
```
