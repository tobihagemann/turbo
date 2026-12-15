# Codex Skill Index

Full listing of skills in the Codex edition of Turbo, the human-gated agentic software factory, grouped by category. See each `SKILL.md` for its description and trigger phrases.

## Pipelines

| Skill | What It Does | Uses | Used By |
|---|---|---|---|
| [`$plan`](skills/plan/SKILL.md) | Universal planning entry: assesses the task, surveys when warranted, settles the shape, then implements it or writes a plan file | [`$survey-patterns`](skills/survey-patterns/SKILL.md), [`$discuss-change`](skills/discuss-change/SKILL.md), [`$refine-plan`](skills/refine-plan/SKILL.md), [`$self-improve`](skills/self-improve/SKILL.md), [`$stage-commit`](skills/stage-commit/SKILL.md), [`$stage-commit-push`](skills/stage-commit-push/SKILL.md), [`$implement-plan`](skills/implement-plan/SKILL.md) | [`$pick-next-issue`](skills/pick-next-issue/SKILL.md), [`$implement-backlog`](skills/implement-backlog/SKILL.md) |
| [`$finalize`](skills/finalize/SKILL.md) | Post-implementation QA: polish, changelog, self-improve, commit, PR, land the PR | [`$polish-code`](skills/polish-code/SKILL.md), [`$simplify-docs`](skills/simplify-docs/SKILL.md), [`$update-changelog`](skills/update-changelog/SKILL.md), [`$self-improve`](skills/self-improve/SKILL.md), [`$ship`](skills/ship/SKILL.md), [`$land-pr`](skills/land-pr/SKILL.md) | [`$implement`](skills/implement/SKILL.md), [`$implement-findings`](skills/implement-findings/SKILL.md) |
| [`$quick-finalize`](skills/quick-finalize/SKILL.md) | Quick close-out without the deep review loop: stage, simplify, checks, smoke test, changelog, self-improve, ship, land the PR | [`$stage`](skills/stage/SKILL.md), [`$simplify-all`](skills/simplify-all/SKILL.md), [`$run-checks`](skills/run-checks/SKILL.md), [`$smoke-test`](skills/smoke-test/SKILL.md), [`$investigate`](skills/investigate/SKILL.md), [`$update-changelog`](skills/update-changelog/SKILL.md), [`$self-improve`](skills/self-improve/SKILL.md), [`$ship`](skills/ship/SKILL.md), [`$land-pr`](skills/land-pr/SKILL.md) | [`$implement`](skills/implement/SKILL.md), [`$implement-findings`](skills/implement-findings/SKILL.md) |
| [`$review-pr`](skills/review-pr/SKILL.md) | PR review: run code review, evaluate findings, dispatch to implementation | [`$review-code`](skills/review-code/SKILL.md), [`$evaluate-findings`](skills/evaluate-findings/SKILL.md), [`$implement-findings`](skills/implement-findings/SKILL.md) | |
| [`$resolve-pr-feedback`](skills/resolve-pr-feedback/SKILL.md) | Evaluate, fix, answer, and reply to PR comments (including reviewer questions), and fix what failing checks report | [`$interpret-feedback`](skills/interpret-feedback/SKILL.md), [`$evaluate-findings`](skills/evaluate-findings/SKILL.md), [`$implement-findings`](skills/implement-findings/SKILL.md), [`$recall-session`](skills/recall-session/SKILL.md), [`$reply-to-pr-threads`](skills/reply-to-pr-threads/SKILL.md), [`$reply-to-pr-conversation`](skills/reply-to-pr-conversation/SKILL.md), [`$consult-claude`](skills/consult-claude/SKILL.md) | [`$land-pr`](skills/land-pr/SKILL.md) |
| [`$land-pr`](skills/land-pr/SKILL.md) | Follow a PR to merge: offer a human reviewer, wait for AI reviewers and checks, resolve feedback until green, offer the merge, delete the branch | [`$resolve-pr-feedback`](skills/resolve-pr-feedback/SKILL.md) | [`$finalize`](skills/finalize/SKILL.md), [`$quick-finalize`](skills/quick-finalize/SKILL.md) |

## Planning

| Skill | What It Does | Uses | Used By |
|---|---|---|---|
| [`$discuss-change`](skills/discuss-change/SKILL.md) | Alignment interview: escalate open decisions, confirm the shape, then implement it or write a plan file | [`$implement`](skills/implement/SKILL.md), [`$draft-plan`](skills/draft-plan/SKILL.md), [`$survey-patterns`](skills/survey-patterns/SKILL.md), [`$prototype`](skills/prototype/SKILL.md), [`$consult-claude`](skills/consult-claude/SKILL.md), [`$user-experience`](skills/user-experience/SKILL.md), [`$backlog`](skills/backlog/SKILL.md) | [`$plan`](skills/plan/SKILL.md), [`$draft-plan`](skills/draft-plan/SKILL.md) |
| [`$draft-plan`](skills/draft-plan/SKILL.md) | Produces a plan at `.turbo/plans/<slug>.md`: survey, discussion, then draft | [`$survey-patterns`](skills/survey-patterns/SKILL.md), [`$discuss-change`](skills/discuss-change/SKILL.md), [`$prototype`](skills/prototype/SKILL.md), [`$backlog`](skills/backlog/SKILL.md) | [`$discuss-change`](skills/discuss-change/SKILL.md) |
| [`$refine-plan`](skills/refine-plan/SKILL.md) | Iterative review loop over a plan until stable: review → evaluate → apply → re-run | [`$review-plan`](skills/review-plan/SKILL.md), [`$evaluate-findings`](skills/evaluate-findings/SKILL.md), [`$apply-findings`](skills/apply-findings/SKILL.md) | [`$plan`](skills/plan/SKILL.md) |
| [`$review-plan`](skills/review-plan/SKILL.md) | Review a plan: internal reviews and peer review in parallel | [`$peer-review`](skills/peer-review/SKILL.md) | [`$refine-plan`](skills/refine-plan/SKILL.md) |
| [`$implement-plan`](skills/implement-plan/SKILL.md) | Execute a plan file: pre-implementation prep, hand off to `$implement` | [`$implement`](skills/implement/SKILL.md) | [`$plan`](skills/plan/SKILL.md) |
| [`$pick-next-issue`](skills/pick-next-issue/SKILL.md) | Pick the most popular open GitHub issue and plan it | [`$plan`](skills/plan/SKILL.md) | |
| [`$survey-patterns`](skills/survey-patterns/SKILL.md) | Survey the codebase and any named external source for analogous features, reusable utilities, and convention anchors | | [`$plan`](skills/plan/SKILL.md), [`$discuss-change`](skills/discuss-change/SKILL.md), [`$draft-plan`](skills/draft-plan/SKILL.md) |
| [`$prototype`](skills/prototype/SKILL.md) | Build a self-contained prototype at `.turbo/prototypes/<slug>.html`, drive it, and hand it over to settle what prose cannot | `browser-use@openai-bundled` plugin | [`$draft-plan`](skills/draft-plan/SKILL.md), [`$discuss-change`](skills/discuss-change/SKILL.md) |

## Code

| Skill | What It Does | Uses | Used By |
|---|---|---|---|
| [`$create-threat-model`](skills/create-threat-model/SKILL.md) | Analyze a codebase and produce a threat model at `.turbo/threat-model.md` | | |
| [`$review-code`](skills/review-code/SKILL.md) | Review code for bugs, security, API usage, consistency, simplicity, test coverage, or fit to a governing plan or issue: internal review(s) and peer review in parallel | [`$peer-review`](skills/peer-review/SKILL.md) | [`$polish-code`](skills/polish-code/SKILL.md), [`$review-pr`](skills/review-pr/SKILL.md), [`$implement-findings`](skills/implement-findings/SKILL.md) |
| [`$assess-technical-debt`](skills/assess-technical-debt/SKILL.md) | Assess structural debt (complexity, deprecated APIs, duplication, architecture rot, low-value tests), ranked by impact and effort, markdown and HTML report | [`$evaluate-findings`](skills/evaluate-findings/SKILL.md), [`$consult-claude`](skills/consult-claude/SKILL.md), [`$backlog`](skills/backlog/SKILL.md) | |
| [`$polish-code`](skills/polish-code/SKILL.md) | Iterative quality loop: stage → format → lint → test → review → evaluate → apply → smoke test → re-run until stable | [`$stage`](skills/stage/SKILL.md), [`$run-checks`](skills/run-checks/SKILL.md), [`$review-code`](skills/review-code/SKILL.md), [`$evaluate-findings`](skills/evaluate-findings/SKILL.md), [`$apply-findings`](skills/apply-findings/SKILL.md), [`$smoke-test`](skills/smoke-test/SKILL.md), [`$test-run-rules`](skills/test-run-rules/SKILL.md), [`$consult-oracle`](skills/consult-oracle/SKILL.md) | [`$finalize`](skills/finalize/SKILL.md) |
| [`$run-checks`](skills/run-checks/SKILL.md) | Run the project's verification gate: CI config, check scripts, and configured tools, or a formatter-linter-test baseline | [`$investigate`](skills/investigate/SKILL.md) | [`$polish-code`](skills/polish-code/SKILL.md), [`$quick-finalize`](skills/quick-finalize/SKILL.md), [`$update-dependencies`](skills/update-dependencies/SKILL.md) |
| [`$simplify-code`](skills/simplify-code/SKILL.md) | Review code quality and fix issues | [`$consult-claude`](skills/consult-claude/SKILL.md), [`$backlog`](skills/backlog/SKILL.md) | [`$simplify-all`](skills/simplify-all/SKILL.md) |
| [`$simplify-docs`](skills/simplify-docs/SKILL.md) | Review code comments and markdown docs for unnecessary content and fix issues | | [`$simplify-all`](skills/simplify-all/SKILL.md), [`$finalize`](skills/finalize/SKILL.md) |
| [`$simplify-all`](skills/simplify-all/SKILL.md) | Run the code and docs simplification passes over one scope: every review sub-agent concurrently, then a single round of fixes | [`$simplify-code`](skills/simplify-code/SKILL.md), [`$simplify-docs`](skills/simplify-docs/SKILL.md) | [`$quick-finalize`](skills/quick-finalize/SKILL.md) |
| [`$implement`](skills/implement/SKILL.md) | Standard implementation flow: load code-style rules, make the change, smoke test and preview UI/UX changes, choose post-implementation QA | [`$code-style`](skills/code-style/SKILL.md), [`$smoke-test`](skills/smoke-test/SKILL.md), [`$preview`](skills/preview/SKILL.md), [`$finalize`](skills/finalize/SKILL.md), [`$quick-finalize`](skills/quick-finalize/SKILL.md), [`$investigate`](skills/investigate/SKILL.md), [`$test-run-rules`](skills/test-run-rules/SKILL.md) | [`$discuss-change`](skills/discuss-change/SKILL.md), [`$implement-plan`](skills/implement-plan/SKILL.md), [`$implement-backlog`](skills/implement-backlog/SKILL.md) |
| [`$investigate`](skills/investigate/SKILL.md) | Systematic root cause analysis for bugs and failures | [`$consult-claude`](skills/consult-claude/SKILL.md), [`$evaluate-findings`](skills/evaluate-findings/SKILL.md), [`$consult-oracle`](skills/consult-oracle/SKILL.md) | [`$run-checks`](skills/run-checks/SKILL.md), [`$quick-finalize`](skills/quick-finalize/SKILL.md), [`$smoke-test`](skills/smoke-test/SKILL.md), [`$exploratory-test`](skills/exploratory-test/SKILL.md), [`$implement`](skills/implement/SKILL.md), [`$implement-backlog`](skills/implement-backlog/SKILL.md) |

## Testing

| Skill | What It Does | Uses | Used By |
|---|---|---|---|
| [`$create-test-plan`](skills/create-test-plan/SKILL.md) | Generate a structured test plan at `.turbo/test-plans/<slug>.md` with four escalating levels | | [`$exploratory-test`](skills/exploratory-test/SKILL.md) |
| [`$smoke-test`](skills/smoke-test/SKILL.md) | Launch the app and verify changes manually | `browser-use@openai-bundled` plugin, [`$investigate`](skills/investigate/SKILL.md), [`$test-run-rules`](skills/test-run-rules/SKILL.md) | [`$polish-code`](skills/polish-code/SKILL.md), [`$quick-finalize`](skills/quick-finalize/SKILL.md), [`$implement`](skills/implement/SKILL.md) |
| [`$preview`](skills/preview/SKILL.md) | Stand up the live app and hand it to you to judge a UI/UX change firsthand | | [`$implement`](skills/implement/SKILL.md) |
| [`$exploratory-test`](skills/exploratory-test/SKILL.md) | Multi-level exploratory testing: basic, complex, adversarial, and cross-cutting scenarios, plus usability observations | [`$create-test-plan`](skills/create-test-plan/SKILL.md), `browser-use@openai-bundled` plugin, [`$investigate`](skills/investigate/SKILL.md), [`$user-experience`](skills/user-experience/SKILL.md), [`$test-run-rules`](skills/test-run-rules/SKILL.md) | |

## Dependencies

| Skill | What It Does | Uses | Used By |
|---|---|---|---|
| [`$review-dependencies`](skills/review-dependencies/SKILL.md) | Detect outdated or vulnerable dependencies and CI action pins | | [`$update-dependencies`](skills/update-dependencies/SKILL.md) |
| [`$update-dependencies`](skills/update-dependencies/SKILL.md) | Smart dependency upgrades with breaking change research | [`$review-dependencies`](skills/review-dependencies/SKILL.md), [`$consult-claude`](skills/consult-claude/SKILL.md), [`$run-checks`](skills/run-checks/SKILL.md), [`$backlog`](skills/backlog/SKILL.md) | |

## Findings

| Skill | What It Does | Uses | Used By |
|---|---|---|---|
| [`$interpret-feedback`](skills/interpret-feedback/SKILL.md) | Parallel internal + Claude interpretation of third-party feedback | [`$peer-review`](skills/peer-review/SKILL.md) | [`$resolve-pr-feedback`](skills/resolve-pr-feedback/SKILL.md) |
| [`$evaluate-findings`](skills/evaluate-findings/SKILL.md) | Triage review feedback with adversarial verification | | [`$refine-plan`](skills/refine-plan/SKILL.md), [`$assess-technical-debt`](skills/assess-technical-debt/SKILL.md), [`$polish-code`](skills/polish-code/SKILL.md), [`$investigate`](skills/investigate/SKILL.md), [`$review-pr`](skills/review-pr/SKILL.md), [`$resolve-pr-feedback`](skills/resolve-pr-feedback/SKILL.md), [`$implement-findings`](skills/implement-findings/SKILL.md), [`$write-skill`](skills/write-skill/SKILL.md) |
| [`$apply-findings`](skills/apply-findings/SKILL.md) | Apply findings from evaluations or reviews | [`$backlog`](skills/backlog/SKILL.md), [`$consult-claude`](skills/consult-claude/SKILL.md), [`$consult-oracle`](skills/consult-oracle/SKILL.md) | [`$refine-plan`](skills/refine-plan/SKILL.md), [`$polish-code`](skills/polish-code/SKILL.md), [`$implement-findings`](skills/implement-findings/SKILL.md), [`$write-skill`](skills/write-skill/SKILL.md) |
| [`$implement-findings`](skills/implement-findings/SKILL.md) | Apply evaluated findings, then close out with full QA, a correctness review of the fixes, or quick QA | [`$code-style`](skills/code-style/SKILL.md), [`$apply-findings`](skills/apply-findings/SKILL.md), [`$review-code`](skills/review-code/SKILL.md), [`$evaluate-findings`](skills/evaluate-findings/SKILL.md), [`$finalize`](skills/finalize/SKILL.md), [`$quick-finalize`](skills/quick-finalize/SKILL.md) | [`$review-pr`](skills/review-pr/SKILL.md), [`$resolve-pr-feedback`](skills/resolve-pr-feedback/SKILL.md) |

## Git and GitHub

| Skill | What It Does | Uses | Used By |
|---|---|---|---|
| [`$stage`](skills/stage/SKILL.md) | Stage implementation changes with precise file selection | | [`$polish-code`](skills/polish-code/SKILL.md), [`$quick-finalize`](skills/quick-finalize/SKILL.md), [`$stage-commit`](skills/stage-commit/SKILL.md), [`$ship`](skills/ship/SKILL.md) |
| [`$stage-commit`](skills/stage-commit/SKILL.md) | Stage files and commit in one step | [`$stage`](skills/stage/SKILL.md), [`$commit-staged`](skills/commit-staged/SKILL.md) | [`$stage-commit-push`](skills/stage-commit-push/SKILL.md), [`$plan`](skills/plan/SKILL.md) |
| [`$stage-commit-push`](skills/stage-commit-push/SKILL.md) | Stage, commit, and push in one step | [`$stage-commit`](skills/stage-commit/SKILL.md) | [`$plan`](skills/plan/SKILL.md) |
| [`$commit-staged`](skills/commit-staged/SKILL.md) | Commit already-staged files with good message | [`$commit-rules`](skills/commit-rules/SKILL.md) | [`$stage-commit`](skills/stage-commit/SKILL.md), [`$commit-staged-push`](skills/commit-staged-push/SKILL.md) |
| [`$commit-staged-push`](skills/commit-staged-push/SKILL.md) | Commit already-staged files and push | [`$commit-staged`](skills/commit-staged/SKILL.md) | |
| [`$ship`](skills/ship/SKILL.md) | Group and route changes for shipping | [`$consult-claude`](skills/consult-claude/SKILL.md), [`$stage`](skills/stage/SKILL.md), [`$ship-together`](skills/ship-together/SKILL.md), [`$split-and-ship`](skills/split-and-ship/SKILL.md) | [`$finalize`](skills/finalize/SKILL.md), [`$quick-finalize`](skills/quick-finalize/SKILL.md) |
| [`$ship-together`](skills/ship-together/SKILL.md) | Commit, push, and optionally create or update a PR | [`$commit-rules`](skills/commit-rules/SKILL.md), [`$pr`](skills/pr/SKILL.md), [`$changelog-rules`](skills/changelog-rules/SKILL.md) | [`$ship`](skills/ship/SKILL.md) |
| [`$split-and-ship`](skills/split-and-ship/SKILL.md) | Ship split plan as separate branches and PRs, or as sequential commits on one branch with an optional single PR | [`$commit-rules`](skills/commit-rules/SKILL.md), [`$pr`](skills/pr/SKILL.md) | [`$ship`](skills/ship/SKILL.md) |
| [`$pr`](skills/pr/SKILL.md) | Create the branch's pull request, or update its title and description when one exists | [`$github-voice`](skills/github-voice/SKILL.md) | [`$ship-together`](skills/ship-together/SKILL.md), [`$split-and-ship`](skills/split-and-ship/SKILL.md) |
| [`$create-issue`](skills/create-issue/SKILL.md) | Draft and file a GitHub issue, honoring repo templates and labels | [`$github-voice`](skills/github-voice/SKILL.md) | [`$contribute`](skills/contribute/SKILL.md) |
| [`$fetch-pr-comments`](skills/fetch-pr-comments/SKILL.md) | Read-only summary of unresolved PR comments | | |
| [`$reply-to-pr-threads`](skills/reply-to-pr-threads/SKILL.md) | Draft, confirm, and post PR thread replies; re-fetches resolution state to skip auto-resolved threads; resolves threads given a resolution reason | [`$github-voice`](skills/github-voice/SKILL.md) | [`$resolve-pr-feedback`](skills/resolve-pr-feedback/SKILL.md) |
| [`$reply-to-pr-conversation`](skills/reply-to-pr-conversation/SKILL.md) | Draft, confirm, and post a single conversational reply to PR issue comments, addressing tracked items as natural prose | [`$github-voice`](skills/github-voice/SKILL.md) | [`$resolve-pr-feedback`](skills/resolve-pr-feedback/SKILL.md) |

## External Tools

| Skill | What It Does | Uses | Used By |
|---|---|---|---|
| [`$peer-review`](skills/peer-review/SKILL.md) | Independent peer review via Claude (code, plans, feedback) | [`$claude-print`](skills/claude-print/SKILL.md) | [`$review-plan`](skills/review-plan/SKILL.md), [`$review-code`](skills/review-code/SKILL.md), [`$interpret-feedback`](skills/interpret-feedback/SKILL.md) |
| [`$consult-claude`](skills/consult-claude/SKILL.md) | Multi-turn consultation with Claude Code | [Claude Code](https://github.com/anthropics/claude-code) | [`$investigate`](skills/investigate/SKILL.md), [`$apply-findings`](skills/apply-findings/SKILL.md), [`$discuss-change`](skills/discuss-change/SKILL.md), [`$resolve-pr-feedback`](skills/resolve-pr-feedback/SKILL.md), [`$create-project-skills`](skills/create-project-skills/SKILL.md), [`$update-dependencies`](skills/update-dependencies/SKILL.md), [`$simplify-code`](skills/simplify-code/SKILL.md), [`$assess-technical-debt`](skills/assess-technical-debt/SKILL.md), [`$ship`](skills/ship/SKILL.md) |
| [`$consult-oracle`](skills/consult-oracle/SKILL.md) | Consult ChatGPT Pro when completely stuck (requires setup) | [ChatGPT Pro](https://chatgpt.com/) | [`$investigate`](skills/investigate/SKILL.md), [`$polish-code`](skills/polish-code/SKILL.md), [`$apply-findings`](skills/apply-findings/SKILL.md) |
| [`$claude-print`](skills/claude-print/SKILL.md) | Non-interactive Claude Code print-mode call from Codex | [Claude Code](https://github.com/anthropics/claude-code) | [`$peer-review`](skills/peer-review/SKILL.md) |

## Rules and Style

| Skill | What It Does | Uses | Used By |
|---|---|---|---|
| [`$code-style`](skills/code-style/SKILL.md) | Enforce existence, reuse, mirror, and symmetry principles | | [`$implement`](skills/implement/SKILL.md), [`$implement-findings`](skills/implement-findings/SKILL.md) |
| [`$user-experience`](skills/user-experience/SKILL.md) | UX lens: whether a change serves your users' goal and whether its flow holds together (Understanding, Bridging, Flowing) | | [`$exploratory-test`](skills/exploratory-test/SKILL.md), [`$discuss-change`](skills/discuss-change/SKILL.md) |
| [`$github-voice`](skills/github-voice/SKILL.md) | Shared writing style rules for GitHub-facing output (PR comments, descriptions, titles, issues, proposals) | | [`$pr`](skills/pr/SKILL.md), [`$create-issue`](skills/create-issue/SKILL.md), [`$reply-to-pr-threads`](skills/reply-to-pr-threads/SKILL.md), [`$reply-to-pr-conversation`](skills/reply-to-pr-conversation/SKILL.md) |
| [`$commit-rules`](skills/commit-rules/SKILL.md) | Shared commit message rules and technical constraints | | [`$commit-staged`](skills/commit-staged/SKILL.md), [`$ship-together`](skills/ship-together/SKILL.md), [`$split-and-ship`](skills/split-and-ship/SKILL.md) |
| [`$changelog-rules`](skills/changelog-rules/SKILL.md) | Shared changelog conventions and formatting rules | | [`$create-changelog`](skills/create-changelog/SKILL.md), [`$update-changelog`](skills/update-changelog/SKILL.md), [`$ship-together`](skills/ship-together/SKILL.md) |
| [`$test-run-rules`](skills/test-run-rules/SKILL.md) | Shared rules for test runs that drive the running app or run a test target: isolation, stubs, privileged state, approved writes, cleanup | | [`$smoke-test`](skills/smoke-test/SKILL.md), [`$exploratory-test`](skills/exploratory-test/SKILL.md), [`$polish-code`](skills/polish-code/SKILL.md), [`$implement`](skills/implement/SKILL.md) |

## Knowledge and Maintenance

| Skill | What It Does | Uses | Used By |
|---|---|---|---|
| [`$self-improve`](skills/self-improve/SKILL.md) | Extract learnings from the current session or past sessions and route them | [`$route-lessons`](skills/route-lessons/SKILL.md) | [`$plan`](skills/plan/SKILL.md), [`$finalize`](skills/finalize/SKILL.md), [`$quick-finalize`](skills/quick-finalize/SKILL.md) |
| [`$route-lessons`](skills/route-lessons/SKILL.md) | Route lessons to AGENTS.md, a destination the project names, memory, or skills after approval; hands Turbo skill lessons to a Turbo checkout or upstream | [`$contribute`](skills/contribute/SKILL.md), [`$write-skill`](skills/write-skill/SKILL.md), [`$backlog`](skills/backlog/SKILL.md) | [`$self-improve`](skills/self-improve/SKILL.md) |
| [`$backlog`](skills/backlog/SKILL.md) | Capture out-of-scope improvement ideas to `.turbo/backlog.md` | | [`$apply-findings`](skills/apply-findings/SKILL.md), [`$route-lessons`](skills/route-lessons/SKILL.md), [`$simplify-code`](skills/simplify-code/SKILL.md), [`$draft-plan`](skills/draft-plan/SKILL.md), [`$discuss-change`](skills/discuss-change/SKILL.md), [`$implement-backlog`](skills/implement-backlog/SKILL.md), [`$update-dependencies`](skills/update-dependencies/SKILL.md), [`$assess-technical-debt`](skills/assess-technical-debt/SKILL.md) |
| [`$triage-backlog`](skills/triage-backlog/SKILL.md) | Triage the backlog at `.turbo/backlog.md`: merge duplicates, then keep or drop each entry on its user story or the simplification it delivers | | |
| [`$implement-backlog`](skills/implement-backlog/SKILL.md) | Validate improvements and run one lane per session (direct, investigate, or plan) | [`$implement`](skills/implement/SKILL.md), [`$investigate`](skills/investigate/SKILL.md), [`$plan`](skills/plan/SKILL.md), [`$backlog`](skills/backlog/SKILL.md) | |
| [`$recall-session`](skills/recall-session/SKILL.md) | Recall what a past session did and why from Codex session history, for a commit, file location, uncommitted passage, or another project's session | | [`$resolve-pr-feedback`](skills/resolve-pr-feedback/SKILL.md) |
| [`$handoff`](skills/handoff/SKILL.md) | Write a handoff file at `.turbo/handoff/<YYYY-MM-DD>-<slug>.md` capturing task, status, open decisions, in-flight changes, and next step | | |
| [`$explain-this`](skills/explain-this/SKILL.md) | Explain whatever you point at in plain language: a pending question, code, an error, output, or an artifact | | |
| [`$teach-change`](skills/teach-change/SKILL.md) | Teach you to deeply understand a change through interactive tutoring: restate, drill why/what/how, and quiz until mastery | | |
| [`$write-skill`](skills/write-skill/SKILL.md) | Create or update a skill with proper structure | [`$evaluate-findings`](skills/evaluate-findings/SKILL.md), [`$apply-findings`](skills/apply-findings/SKILL.md) | [`$create-project-skills`](skills/create-project-skills/SKILL.md), [`$route-lessons`](skills/route-lessons/SKILL.md) |
| [`$create-project-skills`](skills/create-project-skills/SKILL.md) | Scan the codebase and generate project-specific skills that capture inferred conventions | [`$write-skill`](skills/write-skill/SKILL.md), [`$consult-claude`](skills/consult-claude/SKILL.md) | |
| [`$contribute`](skills/contribute/SKILL.md) | Propose a turbo skill improvement upstream as a GitHub issue | [`$create-issue`](skills/create-issue/SKILL.md) | [`$route-lessons`](skills/route-lessons/SKILL.md) |
| [`$create-changelog`](skills/create-changelog/SKILL.md) | Create a CHANGELOG.md with version history backfilled from GitHub releases or git tags | [`$changelog-rules`](skills/changelog-rules/SKILL.md) | |
| [`$update-changelog`](skills/update-changelog/SKILL.md) | Update the Unreleased section of CHANGELOG.md based on current changes (no-op if no changelog) | [`$changelog-rules`](skills/changelog-rules/SKILL.md) | [`$finalize`](skills/finalize/SKILL.md), [`$quick-finalize`](skills/quick-finalize/SKILL.md) |
