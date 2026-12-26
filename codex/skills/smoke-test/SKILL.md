---
name: smoke-test
description: "Launch the app and verify hands-on that it works, falling back to an existing integration suite. Use when the user asks to \"smoke test\", \"verify it works\", \"try it out\", or \"check it in the browser\"."
---

# Smoke Test

Launch the app and hands-on verify that it works by interacting with it. Every smoke test is a concrete interaction with the running app: navigating a screen, clicking a control, filling a form, running a CLI command, and observing the result.

## Step 1: Determine Scope

Resolve scope using the first match:

1. **User-specified** — the user says what to test. Use that.
2. **PR** — a PR URL or number is provided. Fetch the PR details (title, description, changed files, comments) and read the changed code.
3. **Conversation context** — prior conversation contains recent work (a feature, fix, or refactor). Extract what changed, where it lives, and expected behavior.
4. **App-level discovery** — fresh context with no prior work. Examine the project (entry points, routes, commands, README) to identify the app's core user-facing flows. Design tests that verify the app launches and its primary functionality works end-to-end.

## Step 2: Determine Testing Approach

Always check for project-specific testing skills or MCP tools first. Use the fallbacks below when nothing project-specific is available:

- **Web app** → `browser-use@openai-bundled` plugin
- **UI/native app** → `computer-use@openai-bundled` plugin
- **CLI tool** → direct terminal execution
- **Library with no entry point** → report that smoke testing is not applicable and stop, unless the scope changes a check's configuration; then use direct terminal execution

## Step 3: Run `$test-run-rules` Skill

Run the `$test-run-rules` skill to load the rules for launching and driving the app.

## Step 4: Plan Smoke Tests

Before drafting tests, check whether there is something to exercise:

- **The scope changes a check's configuration** (linter, formatter, type checker, or CI gate rules) — for that part of the scope, the check itself is the surface; plan tests against it and run them via the CLI Path in Step 5. Export the tree carrying the change to a scratch directory outside the checkout, add input there that each changed rule should flag or accept, and run the check on it. Pair each case with the same input under the configuration at the ref the resolved scope is measured against as its control, so a verdict the old configuration also produces is not credited to the change. Write the control configuration into the exported tree beside the configuration it stands in for. Credit a run's verdict only when the check processed a nonzero number of inputs; otherwise fix its setup and rerun, and report the case inconclusive only when no fix gets the check to process any input. Reach the check's installed toolchain and plugins from the scratch directory without installing into or modifying the checkout; when the check cannot run there, report the case unverified. When the change adds or narrows a suppression and the check reports unused suppressions, add a case with the suppressed cause removed and confirm the check reports the stale suppression.
- **No user-visible change in the resolved scope** — look for an existing integration test target that covers the change and is not part of the default test suite (so it hasn't already run in this session). If one exists, plan one scenario per target and run them via the Integration Test Path in Step 5. If nothing exists, report that there is no interactive surface to verify and no separate integration suite to fall back on, then stop.
- **Required infrastructure cannot be stood up in this session** (backend service, auth provider, external dependency) — look for a stub under the test run rules before reporting blocked. When a stub works, record its response shapes and state transitions in the Setup contract's **Mock boundaries** item, along with the re-install condition for a call-site stub, and the PID and port of any stub process in **Owned cleanup**, then carry on with the plan. When the rules leave the scenario blocked, report blocked, naming what is missing and what was tried, then stop.
- **A test needs privileged state or a second participant** (an entitlement or plan tier, an elevated role, seed data, a second concurrent client or session) — provision it under the test run rules. Keep the test in the plan once provisioning succeeds, and record the granted state in the Setup contract's **Test identity** item and every session, role, and record this run creates in **Owned cleanup**. Drop the test to unverified only after an attempt failed.

Otherwise, design targeted smoke tests. Each test should:

1. Exercise a specific flow from the determined scope
2. Verify the happy path works end-to-end
3. Check one obvious edge case if applicable

When the change alters how the surface responds to a transition it can undergo while running (a change of mode, connectivity, visibility, or available space), drive that transition from each state the user can be in when it fires, not only from the state the change introduces, and drive it back again. The pass condition is that each side of the transition ends in the same state whichever path reached it.

Confirm any control, command, or other affordance a test names exists in the code before writing the test: search for the API that would implement it rather than inferring it from what the feature does. Where it cannot be confirmed, write the test against the outcome to verify and leave the affordance to be found during execution.

Confirm as well that the surface accepts a test's action in the state the test sets up. When the code refuses or swallows that action there, drive a state or entry point where the action goes through, or make the refusal itself the observation. When a scenario claims an affordance is available in a state, drive each such affordance in that state to its first observable effect and make that effect the pass condition; a refusal or swallowed action there fails the scenario. For an affordance whose effect is not cleanly undoable, stop at its confirmation step and cancel it. When the affordance has no confirmation step, act on a record this run created, record it in **Owned cleanup**, and carry any write to a shared external system through the test run rules' write sequence; plan the scenario as unverified when no such record can be created.

Output the plan as text:

```
Smoke Test Plan:
1. [Interaction with the running app] — what the interaction verifies
2. [Interaction with the running app] — what the interaction verifies
3. [Interaction with the running app] — what the interaction verifies

Approach: [browser-use@openai-bundled / computer-use@openai-bundled / terminal]
Dev server command: [command]
```

If you are a sub-agent, keep the plan whole and execute it yourself, even when a delegated run was asked for.

**When enough of the plan can run at the same time**, divide it into shares once every scenario is planned, the controls described below included, and list each scenario under its share. A share is a set of scenarios that depends on nothing another share does. Keep in one share a negative scenario and its control, scenarios where one relies on another's outcome, and scenarios that touch the same account, record, or other state outside the app instance when any of them changes it. Make three shares when each gets at least three scenarios, otherwise two when each gets at least three, and balance them by expected run time. Keep the plan whole when it is smaller than that, or when any of these holds:

- **Quick scenarios** — they run so quickly that starting more sub-agents and app instances would use up most of the time saved
- **One run at a time** — the approach drives a surface that only one run can drive, such as a native app on the shared screen, the `browser-use@openai-bundled` plugin, a tool that holds one browser, simulator, or device for every agent, or integration targets on a shared test database
- **No isolated instances** — the app cannot run as several isolated instances from this checkout at once, since the project allows one dev server instance or state the app persists at a fixed path cannot be separated under the test run rules

A delegated run is one that sub-agents execute: every divided plan, and a plan kept whole when a delegated run was asked for. **For a delegated run**, append a **Setup contract** capturing what the executor needs and cannot safely rediscover. For a divided plan, write one contract per share, each with its own test identity, seeded data, and stubs, and list separately what every share uses:

- **Start environment** — commands and variables to bring up each service in isolation
- **Test identity** — the account or credentials the run authenticates as
- **Seed/reset** — operations that establish or restore baseline data, plus the enumeration, the pre-run manifest, and the revert procedure of every write the plan authorizes
- **Required state** — fixtures or preconditions each scenario depends on, including the validation constraints any payload the plan injects must satisfy to reach the code under test
- **Mock boundaries** — external services stubbed, with the response shapes and state transitions to return
- **Owned cleanup** — named sessions, ports, PIDs, and scratch resources this run creates and must release

Include an item when the executor would otherwise derive it from application source, or when it is state this run generated that the executor cannot rediscover safely; omit anything the running app makes self-evident. Require these details when the chosen testing approach prohibits reading application source as setup documentation.

Write each precondition as an observation the executor makes rather than a fact it can rely on, and say what to do when it does not hold: name the substitute setup, or direct the executor to report the precondition as wrong rather than the scenario as failed.

**When the scope's happy path writes to a shared external system and those writes are not cleanly undoable**, scope the plan to a path that provably cannot write: choose fixture data with nothing to act on, as the test run rules direct. State that scoping choice in the plan so the executor does not widen it back. When the writing path must run, work through the test run rules' write sequence.

**When a scenario's pass condition is that nothing happens** — no write, no call, no state change — pair it with a control that differs only in the dimension under test and whose expected outcome is that the effect does occur. A lone negative scenario cannot distinguish the behavior under test from a harness that never reached it. Pair each guard separately.

When the scenario drives one of the inputs below, establish while writing the plan that it reaches the code under test. An input refused before it gets there produces the expected absence for the wrong reason, and the control does not distinguish that from the behavior under test:

- **Crafted payload** — establish that the payload satisfies every validation layer between the injection point and the code under test, and record those constraints in the Setup contract's **Required state** item: a payload rejected at a parse boundary is refused before the code under test. State which layers the trace cannot settle rather than presenting the path as clear, and plan the scenario as inconclusive when the payload's reachability stays unestablished.
- **Repeat invocation** — when the guard under test rejects a repeat invocation, establish that the affordance the scenario drives can be invoked a second time: a busy or pending state on that affordance refuses the repeat before the guard sees it. Name an entry point carrying no such state when the primary one has it, and plan the scenario as inconclusive when the repeat's reachability stays unestablished.

Run the control through a stub that intercepts the mechanism, introducing one when the negative scenario was scoped by fixture data alone, so observing the effect there establishes that the interception point is reached:

- **A call the code under test makes** — a call-site stub is the cheapest interception: keep it installed across both runs and vary only the dimension under test, so the control's call is observed at the stub instead of reaching the real dependency.
- **No stub can intercept the mechanism** — carry the control through the test run rules' write sequence, and record it in the plan as authorized scope rather than a widening.
- **Neither control can run** — plan the negative scenario as inconclusive and say so.

## Step 5: Execute

For a delegated run, unless you are a sub-agent, follow the Delegated Run path. Otherwise, execute the plan yourself: use the project-specific testing skill or MCP tool identified in Step 2, or one of the other paths below as a fallback.

### Delegated Run

Before dispatching, settle every approval the plan's writes need, since a sub-agent cannot ask the user. Note `git status --porcelain` and a hash of `git diff HEAD`. Mint one tag per sub-agent with `head -c 4 /dev/urandom | xxd -p` and name a scratch subdirectory for the sub-agent from it. When a divided plan's app runs from built output, build it once and name that build in the list of what every share uses.

Issue one `spawn_agent` call per share, or a single call for a plan kept whole, all in one batch, and state the count. Then collect their results with `wait_agent`. Do not issue one and await its result before issuing the rest. Each sub-agent inherits the parent model. Each sub-agent's prompt gives it its scenarios, the approach, the text of the path below that the approach follows, its Setup contract, its scratch subdirectory's absolute path, what every share uses, and the diff command or files the scope came from. The prompt directs it to:

- Read and follow `$test-run-rules` from the installed skill directory, then the testing skill the approach names, if any, before executing its scenarios.
- Use the scratch subdirectory it was given for this run, and note there each process group, port, browser session, and write as it creates it.
- Treat the writes its Setup contract authorizes as already approved, and leave a scenario that needs any other write blocked.
- For a divided plan, expect other sub-agents to be testing from the same checkout at the same time, and treat what the prompt lists as used by every share as shared.
- Report a result with its evidence for each of its scenarios, what it tried for one it could not run, any defect it saw outside them, and whether it ran an integration test suite.

Once every sub-agent has reported or ended, read the scratch subdirectory of each one that ended early. Take the verdicts its results file holds, and release or revert what its notes name. Then run these yourself, one at a time, and take the new result:

- Each scenario left without a result
- Each scenario that did not pass when running beside other shares could explain it, such as a timeout, data another share wrote, or a service or build that could not be separated
- Each scenario blocked only on a write the user was never asked to approve, once the user approves it under the test run rules' write sequence

Before each, restore the setup its contract names, and run a negative scenario together with its control. Once no scenario is left to run, Step 6's retries included, release what every share used and what you started for these runs. Then compare the checkout with what you noted before dispatching.

### Web App Path

Start or reuse a dev server under the test run rules. Use the `browser-use@openai-bundled` plugin to interact with the app.

Core verification loop per test:

1. Navigate to the relevant page/route
2. Snapshot and verify expected UI elements exist
3. Interact (fill forms, click buttons, navigate)
4. Re-snapshot and verify the expected outcome
5. Record pass/fail

Close the browser session and stop the dev server when done.

### UI/Native App Path

Launch the app. Use the `computer-use@openai-bundled` plugin to interact with the UI.

Core verification loop per test:

1. Capture the UI state
2. Interact with the relevant controls
3. Re-capture and verify the expected outcome
4. Record pass/fail

### CLI Path

Run commands directly.

Core verification loop per test:

1. Run the command with expected inputs
2. Check stdout/stderr for expected output
3. Verify side effects (files created, data changed)
4. Record pass/fail

### Integration Test Path

Fallback when Step 4 routed here because nothing was interactive. Run multiple integration targets sequentially when they reset or mutate a shared test database, even when the checks are otherwise independent. Tail output in a background shell for long-running suites so failures surface as they happen.

Core verification loop per run:

1. Run the command
2. Capture the command's own exit code and its full summary output, never output filtered for selected summary lines
3. Record pass/fail per named test when the output exposes them, otherwise overall. A nonzero exit fails the run even when every named test passed

Do not invent a target if none was found in Step 4 — that gate already stopped.

## Step 6: Report

Record a test the test run rules leave blocked as **UNVERIFIED** and one they leave inconclusive as **INCONCLUSIVE**.

After a delegated run, merge the sub-agents' results and your own into one summary that covers every planned test. For a test you re-ran, name its first result beside the new one. Add any defect they reported outside the plan, any change the run left in the checkout, and whether an integration test suite ran.

Before reporting a planned test as unverified, retry its setup under the test run rules for unavailable infrastructure and for privileged state, unless Step 4 or the test's sub-agent already tried them and they failed. When the setup succeeds, run the test and record its result. Report a test as unverified only after that attempt, naming what was tried and what blocked it. Treat an existing unit test over the same behavior as no substitute: it leaves the interactive path unexercised.

Report a negative test and its control together: the negative reads as passed only when its control produced the effect, and as inconclusive otherwise.

Present a summary:

```
Smoke Test Results:
- [PASS] Test 1: description — [substitution, when one was driven]
- [FAIL] Test 2: description — [what went wrong]
- [UNVERIFIED] Test 3: description — [what was tried, what blocked it]
- [INCONCLUSIVE] Test 4: description — [why the result cannot be read]

Overall: X/Y passed, Z unverified, W inconclusive
```

If any test failed, include the relevant snapshot, screenshot, or output showing the failure.

Then call `update_plan` to mark this step completed and continue with the next step of the active workflow.

## Rules

- Keep tests focused on the determined scope.
- The Integration Test Path is the only sanctioned non-interactive fallback.
- To diagnose failures, run the `$investigate` skill on the smoke test report.
