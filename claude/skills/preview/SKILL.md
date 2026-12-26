---
name: preview
description: "Stand up the live app for the user to try a change firsthand, then act on their verdict. Use when the user asks to \"preview the change\", \"let me try it\", or \"spin up the app so I can test it\"."
---

# Preview

Bring up the running app and let the user drive it themselves to judge the change, then act on their verdict.

## Step 1: Determine Scope

Resolve what to preview using the first match:

1. **User-specified** — the user says what to look at. Use that.
2. **PR** — a PR URL or number is provided. Fetch its details and read the changed code.
3. **Conversation context** — prior conversation contains recent work. Extract what changed, where it lives, and the expected behavior.
4. **App-level discovery** — fresh context with no prior work. Examine entry points, routes, and the README to identify the app's core user-facing flows.

If the resolved scope has no user-visible surface to try (a CLI-only change, a library with no entry point, backend work with no UI to look at in this or another system), present this message: "Nothing to preview — <one-line reason>." Then use the TaskList tool and proceed to any remaining task.

## Step 2: Determine Launch Approach

Check for a project-specific skill or MCP tool that launches the app, and use it if present. Otherwise use the fallback for the surface type:

- **Web app** → start the dev server; the access point is the local URL and port
- **Desktop/native app** → build and launch the app so its window is open

## Step 3: Bring Up the Stack

Start backend services and frontend together — a frontend-only change still needs the backend running to be exercised. When a service runs at an address other than its default, find the settings elsewhere in the stack that name that default, such as allowed origins and sign-in callback URLs, and bring each in line through runtime overrides, leaving the working tree unchanged: add the new address beside the default in a list, and replace the default only where no process outside this skill reads the setting. Build first if the project requires a build step.

Start long-running processes with the Bash tool (`run_in_background: true`, `timeout: 7200000`) and wait until each reports ready. Leave a trailing `&` off a `run_in_background` call: backgrounding twice reports success within seconds while the servers are either dead with the wrapper or orphaned still holding the port. Confirm each process bound to its port before sending it traffic, since a readiness probe passes just as well against an orphan from an earlier attempt. Capture each process's PID and stop it by that PID and its process group, rather than by port or command-line pattern, which also match a concurrent agent's server. Start each as the leader of a new process group, so its PID is also its group ID: through `setsid` where it exists, otherwise through `perl -e 'setpgrp(0,0); exec @ARGV or die "exec: $!\n"' <command>`. Wrap no timeout or alarm of your own around a process the user's try-out depends on, since they may come back hours later. Tail their logs with the Monitor tool so backend errors and warnings surface while the user is trying the app.

When a scenario needs a second participant or staged state, such as another user, a record in a given state, or a role, provision it before the hand-over through a path the project exposes for development, such as a scripted second client, an admin command, a development-only endpoint, or a seed write. When that path writes to a system shared beyond this session, such as a team development database or a hosted sign-in tenant, use `AskUserQuestion` to name what it writes and get approval before writing. After any restart this skill makes, confirm each staged participant or state still exists and provision again what the restart lost.

When a stub or fixture stands in for a system the change reads from, have it return values shaped like what that system returns in real use wherever the stub allows, through runtime configuration or the running process and leaving the working tree unchanged, so each field the change shows renders as it will for real users.

If a required service cannot be stood up in this session (missing auth provider, external dependency, seed data), or a process fails to start or never reports ready, use `AskUserQuestion` to surface the blocker and let the user choose how to proceed.

## Step 4: Point the User at the Running App

Output as text:

- The access point — the local URL and port for a web app, or confirmation that the window is open for a native app
- When the surface sits behind a sign-in, each account to use with its password and the role that account holds, plus every key or code generated while bringing up the stack that the app requests during or after sign-in, such as on a new browser
- What changed, and when the change migrates or reinterprets data users already have, what happens to that data and to the users it belongs to
- Each participant or state Step 3 staged, and where to find it
- Each value the change shows that a stub, fixture, or staged state renders differently from real data, such as a placeholder or an empty field, and what real data shows there instead
- Each scenario worth trying, as many as the change needs: numbered steps naming the exact controls and inputs, the result to expect after each step, and the judgment the user is being asked to make. When a step has the user cancel, skip, or stop short of an action, say what completing it would do from this stack and to whom, and which item it would act on. Write each scenario so one person can perform it at one device, one action after another. Start it from the state the user finds at the access point, and give everything else a later step relies on, whether something that must exist, be selected, or hold focus, a step of its own that produces it. Give the user a step that provisions a second participant or staged state only when no development path could, naming the paths tried. When a scenario depends on a state the user would not reach in ordinary use, open it with what that state is in the user's own terms and why it is worth looking at. When the change migrates or reinterprets data users already have, include a scenario that starts from such data in the shape the code before the change wrote it
- Each case left out of the scenarios because one person cannot perform it that way
- Each decision this hand-over leaves to the user beyond a scenario's judgment, such as a departure from the plan or prototype: the inconsistency or tradeoff that made it worth raising, the alternative, and, when it concerns something on screen, a capture of that surface as the app now serves it, followed by one of the alternative when something already renders it, such as the prototype, each captioned with which of the two it shows
- When a verification pass preceded this hand-over, what it could not cover: paths needing real credentials, external services, or state unavailable in this session. Also each visible defect it saw that still shows on the surfaces the user will look at, and whether the change introduced it
- How to reply once they have tried it: say it looks good, adding whether to keep the app running or shut it down, or describe what needs changing, including each decision left to them where they want the alternative

When a verification pass that preceded this hand-over captured the change on screen as the app now serves it, send those captures with the SendUserFile tool alongside that text, cropped to the changed area where that helps. Check each capture on its own: retake one taken before a later fix to what it shows, or leave it out. Caption a capture of a state the user would not reach in ordinary use with what that state is, in the user's own terms.

When the user asks for screenshots in place of the running app, at any point before giving a verdict, capture the result each scenario asks the user to judge as the app renders it. Send the captures with the SendUserFile tool, each captioned with its scenario and the judgment asked, in place of the access point, the sign-in details, the staged participants, and the scenario steps. The turn still ends waiting for the verdict.

Send all of a hand-over's captures in one SendUserFile call, in scenario order with the captures of decisions left to the user after them, with a caption that numbers each capture by its position in the call and carries, for each, the scenario or decision it shows, where it shows one, and what the bullet or paragraph above that called for it asks its caption to say.

When the SendUserFile tool is unavailable, list each capture this step would send by absolute path with any caption it carries.

Then end the turn, leaving every process this skill started running.

## Step 5: Act on the User's Reply

- **Needs changes** — make the change the user describes. When it corrects a defect or an inconsistency, search the sibling surfaces for the same cause before editing, and fix those with it, including ones older than the work being previewed. Leave a sibling that needs a different kind of work, such as a feature of its own, to the user as a decision. Then rebuild or refresh the running app and confirm it carries the change and each sibling fix as the user will receive them: start from the access point the user was last given, or the one the captures were taken from, reach each the way the user will, and find it in what the app serves along that path, including the resources a page references, or in the relaunched build's window. Stop and start again, as Step 3 does, each process this skill started that still runs the old code, and confirm again. When the reply or session context surfaces further open issues, fix and re-verify each, except a sibling left to the user and a defect that predates the work being previewed, that the user did not ask to fix, and that does not share the cause just corrected. Record each change the user asked for that departs from a plan file governing the work in that plan, in the user's terms, as their decision. Once no other known issue remains, output what changed, what any sibling search found, including when it found nothing, the access point and the sign-in details, as Step 4 gives them, whether or not they changed, each staged participant or state that provisioning again changed, each decision still left to the user, presented as Step 4 presents one, and the scenarios worth retrying. After a screenshot hand-over, output fresh captures of the changed surfaces, sent as Step 4 sends captures, in place of the access point, the sign-in details, the staged participants, and the scenarios. Either way, close with Step 4's reply guidance and end the turn again.
- **Looks good** — when the user asks to shut the app down, stop every process this skill started, and revert every override this skill made in a service that keeps running. Otherwise leave everything running.

Then use the TaskList tool and proceed to any remaining task.
