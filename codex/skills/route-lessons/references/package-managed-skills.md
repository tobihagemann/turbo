# Package-Managed Skills

## Classify the Skill

Read `~/.agents/.skill-lock.json`. Its top-level `skills` object is keyed by skill name, and a skill listed there was installed from a source that replaces it wholesale on its next update. Match on the resolved path rather than the name alone, against the entry's `skillPath`, so a local fork that replaced the installed copy is not mistaken for it.

- **Package-managed** — the skill matches an entry.
- **Ownership-unresolved** — the skill matches no entry, or the file does not exist. Absence settles nothing: such a skill may still be one a package manager replaces.

## Route Its Lessons

**Package-managed:** route the lesson straight to **Auto memory**, recording the skill it applies to, with no question put to the user.

**Ownership-unresolved:** when the skill loads from a plugin cache, `<codex home>/plugins/cache/<marketplace>/`, where the codex home is `CODEX_HOME` when set and `~/.codex` otherwise, first look for a local checkout of the plugin's source that holds the skill. Take the `[marketplaces.<marketplace>]` table in `<codex home>/config.toml`: for `source_type = "local"`, its `source`, unless that lies under the codex home or a cache directory, which Codex writes itself; for `source_type = "git"`, a git checkout whose `origin` remote names that repository, among the `cwd` values in the first (`session_meta`) line of the files under `<codex home>/sessions/`.

Before routing a lesson to the skill, say plainly that an edit to it survives only while the user maintains the skill themselves. Then use `request_user_input` to ask which is the case, with the options phrased as that effect: edits to this skill stick, or the next update overwrites them. When a checkout was found, add a third option, marked recommended, whose description names the checkout's path and says the edit reaches the installed plugin only once the checkout's changes reach the marketplace source and the plugin is updated from it. When that gate cannot reach the user, treat the skill as package-managed and say so in the report.

- **Edit the local checkout** — route the lesson to the skill's copy in that checkout, by the remaining routing rules.
- **Edits stick** — route the lesson by the remaining routing rules.
- **The next update overwrites them** — route the lesson to **Auto memory**, recording the skill it applies to.
