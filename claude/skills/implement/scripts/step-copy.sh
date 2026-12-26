#!/usr/bin/env bash
# Moves uncommitted work between a checkout and its worktrees, so plan steps can be built side by
# side and merged back without committing, stashing, or touching the index.
# After changing it, run `bash tests/step-copy-harness.sh`. Needs git 2.40 or later for merge.
#
# Usage, from anywhere inside a checkout:
#   step-copy.sh snapshot [DIR]
#       Prints a commit holding the working tree of the checkout at DIR (default: the current one):
#       tracked files as they are on disk and every untracked file git does not ignore, outside
#       .turbo/ and .claude/worktrees/. A submodule or nested repository is recorded only as the
#       commit it is at, without its files. No ref points at the commit, and nothing in the checkout
#       changes. Exits 2 on any failure, such as a file git cannot record.
#   step-copy.sh merge BASE RESULT [--markers]
#       Merges what changed between the snapshots BASE and RESULT into the current checkout's
#       working tree. RESULT must descend from BASE, as a snapshot of a worktree that checked BASE
#       out does. Prints:
#         CHANGED <path>          each path it wrote or deleted, quoted as git quotes it
#         CONFLICT <path>         each path both sides changed in ways git cannot combine
#         NOTE <text>             git's account of each conflict
#       Exits 0 once everything is merged, 1 with conflicts, and 2 on any other failure, a changed
#       submodule or nested repository included. Neither 1 nor 2 writes anything, unless 2 reports
#       a merge that failed partway, such as in a read-only folder.
#       With --markers, it writes the merge despite conflicts and still exits 1. A conflicting text
#       file gets conflict markers. A conflicting binary file or symlink keeps this checkout's
#       version, and a file that one side deleted stays as the other side edited it.

set -u
: "${TMPDIR:=/tmp}"
die() { echo "step-copy: $*" >&2; exit 2; }
usage() { die "usage: step-copy.sh snapshot [DIR] | merge BASE RESULT [--markers]"; }

snapshot() ( # $1 a directory inside the checkout; a subshell keeps the cd, trap, and GIT_INDEX_FILE local
  top=$(git -C "$1" rev-parse --show-toplevel) && cd "$top" || die "no checkout at $1"
  idx=$(mktemp "$TMPDIR/step-copy.XXXXXX") && err=$(mktemp "$TMPDIR/step-copy.XXXXXX") || die "cannot create a temporary file"
  trap 'rm -f "$idx" "$idx.lock" "$err"' EXIT
  real=$(git rev-parse --absolute-git-dir)/index
  # -p keeps the index's timestamp, which git compares with a file's to notice an edit made in the
  # same second as the last index write.
  if [ -f "$real" ]; then cp -p "$real" "$idx" || die "cannot copy the index"; else rm -f "$idx"; fi
  export GIT_INDEX_FILE=$idx
  git -c advice.addEmbeddedRepo=false -c core.safecrlf=false add -A 2> "$err" || die "cannot record the working tree of $top: $(cat "$err")"
  # Dropped afterwards rather than excluded above: git add fails on an excluded path that is also ignored.
  git rm -rfq --cached --ignore-unmatch -- .turbo .claude/worktrees || die "cannot leave .turbo/ and the worktrees out"
  tree=$(git write-tree) || die "cannot write the tree of $top"
  parent=$(git rev-parse --verify -q HEAD)
  GIT_AUTHOR_NAME=step-copy GIT_AUTHOR_EMAIL=step-copy@localhost \
    GIT_COMMITTER_NAME=step-copy GIT_COMMITTER_EMAIL=step-copy@localhost \
    git commit-tree "$tree" ${parent:+-p "$parent"} -m "working tree snapshot" || die "cannot write the snapshot"
)

merge() {
  local base=$1 result=$2 markers=$3 current output status merged nested patch
  git rev-parse --verify -q "$base^{commit}" >/dev/null || die "unknown snapshot $base"
  git rev-parse --verify -q "$result^{commit}" >/dev/null || die "unknown snapshot $result"
  # A worktree that never checked BASE out lacks the work BASE holds, which would merge as deleted.
  git merge-base --is-ancestor "$base" "$result" || die "$result does not start from $base, so it holds no result of this step"
  cd "$(git rev-parse --show-toplevel)" || die "not inside a checkout"
  current=$(snapshot .) || exit 2
  # Output: the merged tree's id, the conflicting paths, a blank line, and git's messages.
  output=$(git merge-tree --write-tree --name-only --merge-base="$base" "$current" "$result")
  status=$?
  [ "$status" -le 1 ] || die "git merge-tree failed; it needs git 2.40 or later"
  merged=$(printf '%s\n' "$output" | sed -n 1p)
  nested=$(git diff-tree -r "$base" "$result" | sed -nE 's/^:(160000 [0-7]+|[0-7]+ 160000) [^	]*	//p')
  [ -z "$nested" ] || die "a snapshot does not hold the files of a submodule or nested repository, so carry these over by hand:" $nested
  if [ "$status" -eq 1 ]; then
    printf '%s\n' "$output" | sed -n '2,/^$/p' | sed '/^$/d; s/^/CONFLICT /'
    printf '%s\n' "$output" | sed '1,/^$/d' | sed '/^$/d; /^Auto-merging /d; s/^/NOTE /'
    [ -n "$markers" ] || exit 1
  fi
  patch=$(mktemp "$TMPDIR/step-copy.XXXXXX") || die "cannot create a temporary file"
  trap 'rm -f "$patch"' EXIT
  git diff-tree -r -p --binary "$current" "$merged" > "$patch" || die "cannot compare the merge"
  if [ -s "$patch" ]; then
    git apply --check --whitespace=nowarn "$patch" || die "the merge does not apply; nothing was written"
    git apply --whitespace=nowarn "$patch" || die "the merge failed partway; $current holds the checkout as it was before"
    git diff-tree -r --name-only "$current" "$merged" | sed 's/^/CHANGED /'
  fi
  exit "$status"
}

case ${1:-} in
  snapshot)
    [ $# -le 2 ] || usage
    snapshot "${2:-.}";;
  merge)
    [ $# -eq 3 ] || { [ $# -eq 4 ] && [ "$4" = --markers ]; } || usage
    merge "$2" "$3" "${4:-}";;
  *) usage;;
esac
