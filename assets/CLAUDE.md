# Diagrams

The [workflow guide](../docs/workflows.md) diagrams are authored in draw.io (`how-plan-connects.drawio` and `how-finalize-connects.drawio`), each rendered to a sibling `.svg`. Not Mermaid.

## Layout Workflow

Do the whole layout yourself by editing the `.drawio` XML: place containers and pills, route arrows, and apply the design rules below. Hand no positioning to the user.

Judge the result by eye. After each change, render the diagram to an image in the scratchpad directory and read it, through the Bash tool (`dangerouslyDisableSandbox: true`):

```bash
/Applications/draw.io.app/Contents/MacOS/draw.io --export --format png --output <out.png> <input.drawio>
```

Look for overlapping boxes, arrows that cross a container or share a segment, clipped or misplaced labels, and uneven gaps. Fix what you find and render again until the image is clean, then export the SVG.

When the user did move something by hand, keep their arrangement and bring gaps, sizes, and positions in line with the rules.

## SVG Export

The draw.io CLI exports SVGs. Use these flags to match the user's preferences:

```bash
/Applications/draw.io.app/Contents/MacOS/draw.io --export --format svg --transparent --embed-svg-fonts false --output <output.svg> <input.drawio>
```

No `--embed-diagram` (no copy of diagram), no `--embed-svg-images` (no embedded images), `--embed-svg-fonts false` (no embedded fonts), `--transparent` (transparent background).

Never hand-edit a draw.io SVG. Even for trivial string replacements, update the `.drawio` source and re-export. The sandbox blocks the Mach port; run with `dangerouslyDisableSandbox: true`.

# Design Rules

All values are multiples of 10 to align with draw.io's 10px grid, unless a rule says otherwise.

## Overall Layout

Lay each diagram out landscape. GitHub renders a wide diagram at a readable size, while a tall one shrinks to fit the column. `how-finalize-connects.drawio` carries the proportions to aim for.

Put the pipeline the diagram is about at the center and arrange what it connects to around it: some containers to its left, some to its right, some below. `how-plan-connects.drawio` centers `/plan` this way.

## Shapes

- **Pills** (skill references, steps): **150x40**, arcSize=50
- All pills use the same dimensions regardless of text length, except the entry pill above the main container: **180x50**

## Container Padding

- **Width**: 30px padding on each side, 150 per pill column, 20 between columns: one column **210**, two **380**, three **550**
- **Height top padding**: first pill at y=**50**
- **Height bottom padding**: **20**

## Internal Spacing

- Vertical gap between pills: **20**, or **40** when the arrow between them carries a label
- Pill y positions with unlabeled arrows: **50, 110, 170, 230, 290, 350, 410**

## Inter-Container Spacing

- Horizontal gap between containers: **80**
- Vertical gap between containers: **60**
- Pill-to-container gap: **50** (from pill center y to connected container's nearest edge)

## IDs

- Before adding new cells or edges, find the highest existing numeric ID in the file and start from the next available number. Duplicate IDs cause draw.io to reject the file.

## Positions

- All container x,y on the **10-grid** (multiples of 10), or on a multiple of 5 where centering a container under another needs it
- Use simple hyphens, not em dashes, in labels

## Arrows

- Cross-container arrows use orthogonal auto-routing. Leave exit/entry anchors off; draw.io strips them whenever an endpoint is dragged, so a layout pass silently undoes them
- Route around any container standing between source and target rather than crossing it. Force the detour with waypoints through an inter-container corridor, since auto-routing alone will cut through
- Leave the waypoints draw.io writes when an edge is hand-routed, including pairs that repeat the same point. They are the tool's own routing state and it regenerates them on the next drag; removing them discards the route and re-runs auto-routing
- After a layout pass, re-check that no arrow crosses a container. Fix a crossing by adding waypoints, not by removing them
- No two arrows share a segment
- A cross-container arrow leaves its pill horizontally at the pill's center line. Run it straight into the target container's side when the container spans that line; otherwise turn in a corridor at the exact midpoint of the gap between containers and enter the target at its vertical center
- A branch (one step to several targets) leaves the source pill 30px either side of its center, runs horizontally at the midpoint of the gap, and enters each target pill at its top center. Place the branch targets' row 50px below the source
- No labels on 1:1 pill-to-container arrows, or on a pill's arrow to the tool it wraps
- Keep labels on non-obvious connections (test failures, stuck after 2 cycles, routing labels)
- Container labels use skill name only (e.g., "/finalize"), no sublabels

## Expansion Rules

When deciding whether a sub-skill gets its own expansion swimlane or stays as a pill inside the parent:

- **Single-call wrappers stay as pills.** A skill whose only job is a single `/codex-exec` invocation should be shown as a pill inside the parent container, with a solid arrow to a sibling `/codex-exec` pill. Give it no separate expansion container, which would add no information.
- **Multi-step skills get their own container.** Skills with a meaningful internal flow (e.g., `/refine-plan` with review → evaluate → apply → re-run) earn their own swimlane.

When encoding routing decisions (one step branches to multiple paths):

- **Use dashed labeled arrows, not label pills.** From the branching step, draw a dashed arrow to each target pill, with the branch label as the edge value (e.g., `direct`, `plan`, `ship`, `split`). Leave out intermediate label pills, which add a box without a corresponding step.
- Match the style from existing examples: `/ship`'s branches to `/ship-together` and `/split-and-ship` and `/discuss-change`'s Confirm shape → /implement / /draft-plan pattern both use this convention.

When an arrow crosses a container boundary to invoke another skill:

- **Originate from a named invocation pill, not an unrelated prior step.** If container A calls `/foo` at the end of its flow, add a `/foo` pill as the final step inside A and draw the cross-container arrow from that pill, not from the step that happened to come before the invocation. Example: `/discuss-change` ends in `/implement` and `/draft-plan` pills, not `Confirm shape`; the arrow to each skill's container originates from its pill so the semantics match the invocation.

## Colors (Tailwind)

- Plan (green): fill #dcfce7, stroke #22c55e, font #14532d, container fill #f0fdf4
- Review (blue): fill #dbeafe, stroke #3b82f6, font #1e3a5f, container fill #eff6ff
- Debug (orange): fill #ffedd5, stroke #f97316, font #7c2d12, container fill #fff7ed
- Knowledge (purple): fill #f3e8ff, stroke #a855f7, font #581c87, container fill #faf5ff
- Implement (teal): fill #ccfbf1, stroke #14b8a6, font #134e4a, container fill #f0fdfa
- Git (yellow): fill #fef9c3, stroke #eab308, font #713f12, container fill #fefce8
- Finalize: fill #f8fafc, stroke #3b82f6, font #1e3a5f

# Terminal Captures

Before capturing or re-rendering a `mod-*.svg` or another terminal shot, read `assets/terminal-captures.md`.
