---
name: update-dependencies
description: "Upgrade project dependencies, researching breaking changes in major updates. Use when the user asks to \"update dependencies\", \"upgrade packages\", \"update deps\", or \"update GitHub Actions\"."
---

# Update Dependencies

Upgrade project dependencies, researching breaking changes for major version updates.

Optional filter: `$ARGUMENTS` (e.g., `react`, `Alamofire`, `serde tokio`)

## Task Tracking

At the start, use `update_plan` to track each phase, restating any remaining steps of a parent workflow alongside them:

1. Run `$review-dependencies` skill
2. User strategy selection
3. Research breaking changes
4. User confirmation
5. Execute upgrades
6. Apply migrations and sync out-of-manifest records
7. Run `$run-checks` skill
8. Exercise upgraded schema against the real store
9. Report results
10. Recommend next steps

## Phase 1: Review Dependencies

Run the `$review-dependencies` skill to detect package managers and discover available updates. If no updates are available, stop.

## Phase 2: User Strategy Selection

Before summarizing, set aside packages whose version tracks a pinned runtime or platform rather than the newest release, such as runtime type definitions and platform SDKs. Find the pin the project declares (version manager file, `engines` field, container base image, CI setup step) and hold any version beyond it until the pin moves.

A package whose newer releases raise their own declared runtime or platform minimum above the project's is not set aside on that basis.

Present a summary showing:
- Count and list of major updates (with current → target versions)
- Count of minor updates
- Count of patch updates
- Packages set aside, each with the pin that governs it
- Packages whose newer releases need a higher runtime or platform minimum, each with the minimum they need

Before the strategy question, use `request_user_input` to ask for each package that needs a higher minimum whether to raise the project's minimum, naming the versions or devices that lose support and the dependents that must raise theirs in lockstep, or to cap the package at the last release the current minimum admits. A project that declares no minimum counts as below every package's declared minimum: there, the raise option declares the package's minimum as the project's pin, in a version manager file, the `engines` field, or a CI setup step, and the cap option holds the package at the last release before it raised its minimum. Add a **Get a second opinion** option, which runs the `$consult-claude` skill for what each option commits to and what reversing it costs. Then ask again with that answer in hand. Apply a raise only when the package is upgraded.

When no package or CI action has a major update, skip both strategy questions and proceed under All at once.

Use `request_user_input` for upgrade strategy (Codex `request_user_input` allows up to 3 options per question, so the strategies are split across two questions):

**Question 1 — Header**: "Approach"
**Options**:
- **Cautious** — Upgrade minor/patch first, then major one-by-one with research
- **All at once** — Research all major changes, then upgrade everything together
- **Major handling** — Defer the major decision (Skip-major or Interactive)

When a major upgrade would force a migration that is costly to reverse, present a **Get a second opinion** option in place of **All at once**, keeping Question 1 at three options and leaving **Major handling** in place so Question 2 stays reachable. It runs the `$consult-claude` skill for which strategy the breaking changes warrant. Then ask again with that answer in hand. A freeform answer asking to upgrade everything together selects the All-at-once strategy.

If the user picks **Major handling**, ask a follow-up:

**Question 2 — Header**: "Majors"
**Options**:
- **Skip major** — Only upgrade minor and patch versions
- **Interactive** — Ask for each major update individually
- **Cancel** — Cancel and return to the previous step

## Phase 3: Research Breaking Changes

For **each package or CI action with a major version update**:

### Step 1: Calculate Version Gap

Identify all major versions between current and target. For example:
- `react: 17.0.2 → 19.0.0` → research v18 AND v19 breaking changes
- `Alamofire: 4.9.1 → 6.0.0` → research v5 AND v6 breaking changes

### Step 2: Research Each Major Version

Search for migration documentation:

```
Web search: "[package-name] v[X] migration guide"
Web search: "[package-name] v[X] breaking changes"
```

Common sources: GitHub releases page, official docs, changelog files.

### Step 3: Extract Key Breaking Changes

Identify: API changes (renamed/removed functions), configuration changes, peer/transitive dependency requirements, behavioral changes, deprecated features now removed.

### Step 4: Search Codebase for Affected Code

Use `rg` to find usage of deprecated or changed APIs. Document which files are affected and what changes are needed.

Then check the package's installed consumers: read their declared peer or compatibility ranges and flag any range that excludes the target version. Toolchain consumers such as linters, type checkers, and build tooling can block a major even when the project's own code and configuration are clean. Carry each one into Phase 4 as a blocker.

A CI action that installs or runs the package counts as such a consumer. When a newer release of it supports the target, pair that bump with the package instead of carrying a blocker: Phase 4 presents the two together, and they are upgraded or skipped together.

## Phase 4: User Confirmation

For each major update, present:
- Package name and version transition
- Breaking changes found (summarized)
- Files potentially affected (count and list)
- Consumers whose declared ranges block the upgrade, and CI action bumps paired with it, when Phase 3 found any

Use `request_user_input` to confirm (Codex `request_user_input` allows up to 3 options per question, so the four actions are split across two questions):

**Question 1 — Header**: "Decision"
**Options**:
- **Proceed** — Continue with upgrades and migrations
- **Show details** — Display detailed breaking changes for review
- **Other action** — Defer the choice (Skip-package or Abort)

If the user picks **Other action**, ask a follow-up:

**Question 2 — Header**: "Other action"
**Options**:
- **Skip package** — Exclude a specific package from upgrade
- **Abort** — Cancel the upgrade process
- **Cancel** — Cancel and return to the previous step

If "Show details" selected, display full migration research, then ask again.

## Phase 5: Execute Upgrades

Bump each outdated CI action ref in the file that declares it, under the chosen strategy. For a ref pinned to a commit SHA, resolve the target release tag to the commit it points to (for an annotated tag, follow the tag to its commit) and update the trailing version comment to match. For a tag ref, keep the ref's precision when the action publishes a tag at that precision for the target, otherwise use the full release tag.

After every install or update command in this phase, run the checks below before any tests and before Phase 6.

1. **Confirm the installed tree moved** — spot-check the resolved version of one or two upgraded packages in the installed dependency tree against the manifest, or against the lockfile after an update command. An install can record the new versions while leaving the installed packages on their old ones, which makes every later check report on the pre-upgrade tree. When the two disagree, force a clean resolve: use the package manager's lockfile-respecting install where it has one, otherwise clear the installed tree and install again. Re-check afterward.
2. **Diff the package-manager configuration** — inspect the package-manager config files for entries the tool wrote on its own. A tool enforcing a safety guard, such as a minimum age before a release is installable or a provenance requirement, may record a per-package exclusion rather than refusing. Treat such an entry as the guard being bypassed: revert it and lower the manifest constraint to the newest version the guard admits. When the lowered range still admits the rejected version, an existing lockfile keeps it: restore the lockfile from git (delete it when git does not track it), re-run the resolving install and any update step this phase already ran, and diff the configuration again.
3. **Hold to unenforced release-age guards** — when the repo's dependency automation declares a minimum release age the package manager does not enforce, such as a Dependabot `cooldown` or a Renovate `minimumReleaseAge`, compare each version the command moved, direct and indirect alike, against it. Resolve any package on a release younger than the guard admits back to the newest release it admits through the package manager's targeted resolve command. Leave a release that fixes a known vulnerability in the version it replaced where it is.

### Minor and Patch Updates

Under every strategy, run the package manager's semver-respecting update command, where it has one, so direct and indirect dependencies advance within their declared ranges. When a filter was given, limit the command to the filtered packages. Before first running it, copy the lockfile to a scratch directory outside the checkout, and write each Phase 2 cap, and each Phase 2 hold whose declared range admits a release beyond its pin, into that package's manifest constraint. Before each run, also take each package the command updates whose major update is not upgraded by then, and bound its constraint below the next major above its current version wherever the declared range admits that major. After each run, restore those bounded constraints to their original ranges, run the lockfile-respecting install so any lockfile records them without moving a pin, and confirm the pins held. The command leaves a package manager's own version pin alone, so write a minor or patch target for that pin directly into the file that declares it. Under Cautious, run it and settle the crossings below before any major upgrade, then run tests; if the test command exits nonzero, stop before proceeding with major upgrades. Under every other strategy, run it after the major upgrades' install, or alone when no major is being upgraded.

Where the package manager keeps a lockfile but has no such command, and no filter was given, run this in its place, with the same preparation and ordering: delete the lockfile and the resolver's untracked state inside the repository, such as fetched checkouts in an ignored build directory, then resolve again. When the resolver caches resolutions outside the repository, resolve against an empty cache directory so it cannot write the old pins back, then resolve once more against the default cache so later builds check out the new pins. Confirm that every pin moved for which Phase 1 reported a minor or patch update the written constraints admit, caps and holds included. When a pin the manifest constrains crossed into a major that was not upgraded, bound that constraint as above and run this again.

After either path, compare the lockfile with that copy and list each indirect package that crossed into a new major, or into a new minor while below 1.0. Research each one that reaches the project's runtime or rendered output as Phase 3 does. When the crossing changes the project's behavior, its output, or the platforms it supports, use `request_user_input` to ask whether to take the new version or hold the package below it, naming what changes for the project's users either way. On hold, write the package manager's override, or a direct manifest constraint where it has none, with a comment giving the reason where the file format allows one, and re-run the install. Report every other crossing with the results.

### Major Version Upgrades

Update the manifest file (version constraint) and run the install/resolve command. For package managers with a dedicated upgrade command, use it. For others (Swift PM, Maven, Gradle), edit the manifest directly. When an upgraded package's declared range excludes a version this run holds, ask about that hold again.

### Existing Overrides

Run this once every update above is done, when the project forces versions of indirect packages, such as through npm or pnpm `overrides` or Yarn `resolutions`. **Skip** it when a filter was given.

1. Look up why each entry exists, from a comment beside it and the commit that added it. Keep each entry this run added and each whose reason is something other than an advisory.
2. Copy the files the resolver reads to a scratch directory outside the checkout, remove the other entries there, and resolve. When the resolve fails, put back the entries its error involves, or all of them when it names none, and resolve again. When it still fails with every entry back, report the existing overrides as unchecked and continue with step 5's deletion.
3. Run the vulnerability audit in the copy and in the checkout. For each advisory, or affected version under one, that only the copy reports, put back the removed entry for that package or, when it has none, for a package on its dependency path. When no removed entry accounts for it, put them all back. Resolve and audit the copy again until it reports nothing the checkout does not, or every entry is back.
4. Use `request_user_input` to offer removing the entries still left out, naming for each the version it forces and the version the copy resolves. For an entry with no recorded reason, say so, and that removing it lets the package move anywhere its parents' ranges allow. Name each entry, kept ones included, that forces a version outside the range a parent package declares. When no entry is left out, report those with the results instead.
5. On approval, remove the approved entries from the project, re-run the install, and audit again. When an advisory came back, restore each entry whose removal brought it back and re-run the install. Delete the scratch directory either way.

## Phase 6: Apply Migrations and Sync Out-of-Manifest Records

### Step 1: Run Codemods (if Available)

Some ecosystems provide automated migration tools:

| Ecosystem | Migration tools |
|---|---|
| React | `npx react-codemod [transform]` |
| Next.js | `npx @next/codemod [transform]` |
| Jest | `npx jest-codemods` |
| Angular | `npx ng update` |
| Rust | `cargo fix` for edition migrations |
| Python | `pyupgrade`, `python-modernize` |

### Step 2: Manual Code Changes

For changes requiring manual intervention:
1. Read the affected file
2. Apply the necessary transformation with `apply_patch`
3. Show the user what changed

### Step 3: Raise Manifest Floors

When migrated code adopts an API that first shipped after the lower bound the manifest declares for that package, raise the constraint to the earliest release that provides every API the migrated code uses, confirmed against the package's tagged source or changelog, then re-run the install so any lockfile records the raised constraint, and run Phase 5's checks. Passing checks do not clear a stale floor, since they build against the resolved release rather than the floor.

### Step 4: Update Configuration Files

If configuration format changed, read current config, transform to new format, write updated config.

### Step 5: Sync Version-Pinned CI/Container References

Some packages pin their version outside the manifest, beyond the package manager's reach, so a green local run hides the drift. For every upgraded package (major, minor, or patch), search CI and container configs for the old version string with `rg "<old-version>" .github Dockerfile* docker-compose* .devcontainer` and bump it in lockstep:

- CI container images whose tag must track the package — e.g. a Playwright image tag kept in lockstep with the installed `@playwright/test` version.
- Base images and tool versions in `Dockerfile`, `.devcontainer/`, and `docker-compose.yml`.
- Pinned tool versions in CI setup steps (`actions/setup-node` `node-version`, `setup-python`, toolchain files).

### Step 6: Refresh Bundled License Inventories

When the repository commits a third-party license inventory or bundled license and notice texts, such as a licenses folder, an acknowledgements file, or an in-app credits list, refresh it for every package whose resolved version changed. Find it with `rg -il --hidden "licen[cs]e|NOTICE|acknowledg|third.party"`, and follow any refresh procedure the project records beside it, such as a README in that folder. When a script or tool generates the inventory, re-run it instead of editing by hand, then compare its output with the committed copy.

- Update the recorded versions and revisions from the resolved lockfile.
- Re-copy the unmodified upstream license and notice texts from the resolved revisions and compare them with the bundled copies. Include code a package vendors from another project, whose revision can move on a patch release.

When a package's license, or the license of code it vendors, changed, use `request_user_input` before accepting the new text: adopt the new license, updating every project license text, attribution, and license exception written for the old one, or cap the package at the last release under the old license. Add a **Get a second opinion** option, which runs the `$consult-claude` skill for what each option commits to and what reversing it costs. Then ask again with that answer in hand. On adopt, raise the package's manifest floor to the first release under the new license, as Step 3 does. On cap, write the cap into the manifest constraint, re-run the install, run Phase 5's checks, revert the Phase 6 changes made for the newer release, and refresh the inventory for the capped release.

## Phase 7: Verification

### Step 1: Run `$run-checks` Skill

Run the `$run-checks` skill to execute the project's verification gate.

### Step 2: Exercise Upgraded Schema Against the Real Store

When an upgraded package owns persisted schema, run the test tiers that exercise the real backing store rather than the default command alone. A tier that substitutes test doubles for the store passes on a schema the upgraded package no longer accepts. Diff the schema the package now generates against the one the project has migrated to; when they differ, return to Phase 6 for the migration the difference calls for, then run the `$run-checks` skill again and re-run the tiers.

### Step 3: Report Results

Summarize: packages upgraded (count), CI action refs bumped (count, unverified until the next CI run), breaking changes addressed (count), files modified (count), test results, remaining manual tasks.

### Step 4: Recommend Next Steps

If any migrations could not be automated:
- List specific changes the user needs to review
- Highlight deprecated patterns that need attention
- Note any runtime behavior changes to watch for

Include every open item in the printed report. Whether or not any migration remains, ask about each open item that has a follow-up fix or an advisory to settle and was not already settled earlier in the run, even one that breaks nothing today. Before asking about an item whose fix moves the project to another package, such as the successor a deprecated package names, research the move from the current package to that one as Phase 3 does, searching for a guide between the two in place of a version gap and checking for installed consumers that require the current package. Name in the question any such consumer, what the move changes for the project's users, any term the new package's vendor attaches, such as an attribution or a paid license, and how much of the project's code relies on behavior the new package drops. Ask through `request_user_input`, one question per item, filling each call to its three-question limit: a follow-up fix to make now or note for later, or an advisory that no release within the declared range fixes, to accept or to override to the earliest release that fixes it. Act on each answer. When any item is noted for later, run the `$backlog` skill once with every item noted that way. When an answer changes code, the manifest, or the lockfile, run Phase 5's checks after any install, then run the `$run-checks` skill again and update the report.

## Error Handling

### Discovery Tool Not Available

If the discovery tool is not installed, `$review-dependencies` will note it. Fall back to manual version checking via web search.

### Network Errors During Research

If web search/fetch fails: retry with alternative search terms, provide manual research links, proceed with caution warning that migration research may be incomplete.

### Test Failures After Upgrade

Phase 7's gate diagnoses a failing test and applies a fix. When it stops without a root cause:

- Identify which package likely caused the failure
- Suggest rollback: restore manifest and lockfile from git, then reinstall

### Migration Research Incomplete

If official migration docs are not found: check the package's repository for issues and discussions, note as "migration research incomplete — proceed with caution."
