---
name: user-experience
description: "Apply a UX lens to a user-facing change: whether it serves the user's real goal and whether the path holds together. Use when scoping, planning, or assessing a change to what users see or do."
---

# User Experience

Apply this lens to any user-facing change, both before committing to an approach and when judging a built experience. Keep the work anchored to what the user is trying to accomplish.

Lead with the user's goal rather than a list of surface fixes. A pile of small corrections ("relabel this", "move that") is a sign the underlying flow was never examined. Start from intent and work down to detail.

**Scope:** this lens covers whether a change serves the user and whether the path through it is coherent. Visual and aesthetic craft — typography, color, spacing, motion polish — is a separate concern and stays out of scope here.

## Understanding

Establish what the user actually needs before shaping a solution.

- Name the user and the job they came to do.
- Separate the stated request from the goal behind it, and solve the goal.
- Ground claims about user needs in evidence (observed behavior, recurring reports, real usage). Flag a need that is assumed rather than known.

## Bridging

Translate the need into the right solution rather than the first one that comes to mind.

- Check that the solution addresses the goal, not just the visible symptom.
- Weigh whether the change adds a step, a screen, or a concept the user must learn, and whether that cost is justified. When an added step or refusal is there for safety, name the harm it prevents and check whether a neighboring action already allows that same harm just as easily. Leave it out when one does.
- Check whether an indicator or notice the change adds repeats what an existing surface already tells the user, and prefer relying on that surface.
- Prefer the path that removes work for the user over one that adds configuration or choices.
- When the change sets a default, prefer the most likely case over an empty or cautious value, and make it correctable in one step. Keep the empty or cautious value only where a wrong guess would do harm before anyone corrects it.
- When the change replaces something people already use, such as a screen, a flow, or the library behind one, keep a behavior because it serves the user's goal, not because it exists today, and weigh what people would have to relearn. While the change is still being shaped, first operate today's software the way they do, when it can be run, and note where it works against that goal.
- Watch for solving a builder's convenience at the user's expense.

## Flowing

Trace the path the user takes from end to end.

- Follow the full journey: how the user arrives, the change itself, and what happens after. For each action the change adds, name where the user lands afterwards and how long until its effect shows. Flag a wait longer than the user would expect, and while the change is still being shaped, raise it as a decision of its own.
- Walk the unhappy paths in the running software when it can be run: empty states, seeded defaults, errors, interruptions, first-time versus returning use. Flag any of these judged from source alone.
- Confirm the user always knows what just happened and what to do next. Check that a warning or other notice the change adds that needs the user to act names the action that resolves it, such as a button or a command. When nothing in the software can resolve it, check that it names who can.
- Surface friction: redundant steps, dead ends, and points where the user must hold state in their head.
