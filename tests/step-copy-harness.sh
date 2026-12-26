#!/usr/bin/env bash
# Regression harness for step-copy.sh, which moves uncommitted work between a checkout and the
# worktrees that plan steps are built in. Run it after any change to the script:
#
#   bash tests/step-copy-harness.sh
#
# Each case builds a throwaway repo with staged, unstaged, and untracked work. Most snapshot it, edit
# worktrees started from the snapshot, and merge them back. Exits non-zero on any failure.

set -u
HERE=$(cd "$(dirname -- "$0")" && pwd)
STEP=$HERE/../claude/skills/implement/scripts/step-copy.sh
BASE=$(mktemp -d "${TMPDIR:-/tmp}/step-copy-harness.XXXXXX") && [ -d "$BASE" ] || { echo "FAIL: cannot create a temp directory"; exit 1; }
trap 'rm -rf "$BASE"' EXIT
FAIL=0
fail() { echo "FAIL: $*"; FAIL=$((FAIL+1)); }
step() { bash "$STEP" "$@"; }
N=0
new_repo() { # leaves the shell in a repo with staged, unstaged, and untracked work
  N=$((N+1)); R=$BASE/r$N; W=$R/.claude/worktrees
  mkdir -p "$R" "$W" && cd "$R" && git init -q -b main && git config user.email t@t && git config user.name t \
    && git config commit.gpgsign false || { echo "FAIL: cannot set up $R"; exit 1; }
  printf '%s\n' 1 2 3 4 5 6 7 8 9 > doc.md; echo keep > gone.txt; echo x > staged.txt; echo '*.log' > .gitignore
  mkdir sub; echo s > sub/s.txt; git add -A; git commit -qm base
  echo y > staged.txt; git add staged.txt; echo z > staged.txt; echo new > untracked.txt; echo L > local.log
}
copy() { git worktree add -q --detach "$W/$1" "$2" || fail "$3: cannot add a worktree"; }
index_of() { git ls-files -s | git hash-object --stdin; }
expect() { [ "$(cat -- "$1" 2>/dev/null)" = "$2" ] || fail "$3: $1 holds '$(cat -- "$1" 2>/dev/null)', expected '$2'"; }
code() { local want=$1 name=$2; shift 2; step "$@" > "$BASE/out" 2> "$BASE/err"; local got=$?; [ "$got" = "$want" ] || fail "$name: exit $got, expected $want: $(cat "$BASE/err")"; }
state() { git status --porcelain -uall | grep -v worktrees; git diff HEAD | git hash-object --stdin; index_of; }

new_repo; sleep 1.1 # puts the index copy in a later second, where losing the original timestamp would hide the last edit
S=$(step snapshot)
[ "$(git show "$S:staged.txt")" = z ] || fail "snapshot: missed an edit made right after staging"

new_repo; before=$(state); S=$(step snapshot)
[ "$(state)" = "$before" ] || fail "snapshot: changed the checkout"
[ "$(git show "$S:untracked.txt")" = new ] || fail "snapshot: missed an untracked file"
git cat-file -e "$S:local.log" 2>/dev/null && fail "snapshot: holds an ignored file"

new_repo; mkdir .turbo; echo p > .turbo/plan.md; S0=$(step snapshot); copy a "$S0" "excluded folders"; S=$(step snapshot)
git ls-tree -r --name-only "$S" | grep -qE '^\.(turbo|claude)/' && fail "snapshot: holds .turbo/ or a worktree"

new_repo; S=$(step snapshot); copy a "$S" "two copies"; copy b "$S" "two copies"; idx=$(index_of)
sed -i.bak 's/^1$/1-a/' "$W/a/doc.md"; rm "$W/a/doc.md.bak" "$W/a/gone.txt"; chmod +x "$W/a/staged.txt"; echo a > "$W/a/with space.txt"; ln -s doc.md "$W/a/link"
sed -i.bak 's/^9$/9-b/' "$W/b/doc.md"; rm "$W/b/doc.md.bak"; printf '\000\001' > "$W/b/bin.dat"; echo b >> "$W/b/untracked.txt"; echo ü > "$W/b/ü.txt"
sed -i.bak 's/^5$/5-main/' doc.md; rm doc.md.bak
RA=$(step snapshot "$W/a"); RB=$(step snapshot "$W/b")
code 0 "two copies: a" merge "$S" "$RA"; grep -qx 'CHANGED gone.txt' "$BASE/out" || fail "two copies: deletion not reported"
code 0 "two copies: b" merge "$S" "$RB"
expect doc.md "$(printf '%s\n' 1-a 2 3 4 5-main 6 7 8 9-b)" "two copies"; expect "with space.txt" a "two copies"
expect untracked.txt "$(printf 'new\nb')" "two copies"; expect staged.txt z "two copies"; expect ü.txt ü "two copies"
[ ! -e gone.txt ] || fail "two copies: deleted file is back"; [ -x staged.txt ] || fail "two copies: lost the executable bit"
[ "$(readlink link)" = doc.md ] || fail "two copies: lost the symlink"; cmp -s bin.dat "$W/b/bin.dat" || fail "two copies: binary file differs"
[ "$(index_of)" = "$idx" ] || fail "two copies: the index changed"
code 0 "two copies: repeat" merge "$S" "$RB"; [ ! -s "$BASE/out" ] || fail "two copies: a repeated merge wrote something"

new_repo; S=$(step snapshot); copy a "$S" conflict; echo theirs > "$W/a/staged.txt"; echo extra > "$W/a/extra.txt"; echo ours > staged.txt
RA=$(step snapshot "$W/a"); before=$(state)
code 1 conflict merge "$S" "$RA"; grep -qx 'CONFLICT staged.txt' "$BASE/out" || fail "conflict: not named: $(cat "$BASE/out")"
[ "$(state)" = "$before" ] || fail "conflict: the checkout changed"
code 1 "conflict with markers" merge "$S" "$RA" --markers; expect extra.txt extra "conflict with markers"
grep -q '^<<<<<<<' staged.txt && grep -qx ours staged.txt && grep -qx theirs staged.txt || fail "conflict with markers: no markers in staged.txt"

new_repo; printf '\000m' > staged.txt; S=$(step snapshot); copy a "$S" "binary conflict"; printf '\000t' > "$W/a/staged.txt"; printf '\000o' > staged.txt; cp staged.txt "$BASE/ours"
code 1 "binary conflict" merge "$S" "$(step snapshot "$W/a")" --markers; grep -qx 'CONFLICT staged.txt' "$BASE/out" || fail "binary conflict: not named"; cmp -s staged.txt "$BASE/ours" || fail "binary conflict: this checkout's version is gone"

new_repo; S=$(step snapshot); copy a "$S" "nested repository"; mkdir "$W/a/nest"; (cd "$W/a/nest" && git init -q && git config user.email t@t && git config user.name t && git config commit.gpgsign false && echo n > n.txt && git add -A && git commit -qm n)
echo a > "$W/a/a.txt"; before=$(state); code 2 "nested repository" merge "$S" "$(step snapshot "$W/a")"; grep -q 'nest$' "$BASE/err" || fail "nested repository: not named"; [ "$(state)" = "$before" ] || fail "nested repository: the checkout changed"

new_repo; S=$(step snapshot); copy a "$S" "read-only folder"; echo a > "$W/a/a.txt"; echo t > "$W/a/sub/t.txt"; RA=$(step snapshot "$W/a"); chmod 555 sub
code 2 "read-only folder" merge "$S" "$RA"; chmod 755 sub; grep -q 'failed partway' "$BASE/err" || fail "read-only folder: a partial merge is not reported as one"

new_repo; S=$(step snapshot); copy a "$S" "modify/delete"; rm "$W/a/untracked.txt"; echo more >> untracked.txt; RA=$(step snapshot "$W/a")
code 1 "modify/delete" merge "$S" "$RA"; grep -q '^CONFLICT untracked.txt' "$BASE/out" || fail "modify/delete: not named"

new_repo; S=$(step snapshot); copy a "$S" rework; echo first > "$W/a/one.txt"; RA=$(step snapshot "$W/a")
copy b "$RA" rework; echo second > "$W/b/two.txt"; RB=$(step snapshot "$W/b")
code 0 rework merge "$S" "$RB"; expect one.txt first rework; expect two.txt second rework

new_repo; S=$(step snapshot); copy a "$S" "ignored file in the way"; git -C "$W/a" rm -qf .gitignore; echo T > "$W/a/local.log"; RA=$(step snapshot "$W/a"); before=$(state)
code 2 "ignored file in the way" merge "$S" "$RA"; expect local.log L "ignored file in the way"; [ "$(state)" = "$before" ] || fail "ignored file in the way: the checkout changed"

new_repo; git config diff.noprefix true; git config color.ui always; git config diff.renames copies; git config apply.whitespace error; S=$(step snapshot); copy a "$S" "user config"
printf 'trailing  \n' > "$W/a/ws.txt"; RA=$(step snapshot "$W/a"); cd sub || exit 1; export GIT_EXTERNAL_DIFF=false; code 0 "user config, from a subdirectory" merge "$S" "$RA"; unset GIT_EXTERNAL_DIFF; cd ..; expect ws.txt 'trailing  ' "user config"

new_repo; git config core.safecrlf true; printf '*.txt text eol=crlf\n' > .gitattributes; printf 'a\r\nb\r\n' > crlf.txt; S=$(step snapshot); copy a "$S" "line endings"
printf 'a\r\nb\r\nc\r\n' > "$W/a/crlf.txt"; RA=$(step snapshot "$W/a"); code 0 "line endings" merge "$S" "$RA"; cmp -s crlf.txt "$W/a/crlf.txt" || fail "line endings: files differ"

new_repo; git worktree add -q -b other "$BASE/linked$N"; cd "$BASE/linked$N" || exit 1; echo dirty > d.txt; S=$(step snapshot); copy a "$S" "linked worktree"
echo a > "$W/a/a.txt"; code 0 "linked worktree" merge "$S" "$(step snapshot "$W/a")"; expect a.txt a "linked worktree"; expect d.txt dirty "linked worktree"

new_repo; S=$(step snapshot); copy a main "a copy that never started"; echo w > "$W/a/w.txt"; RA=$(step snapshot "$W/a"); before=$(state)
code 2 "a copy that never started" merge "$S" "$RA"; code 2 "a copy that never started, with markers" merge "$S" "$RA" --markers
[ "$(state)" = "$before" ] || fail "a copy that never started: the checkout changed"

new_repo; code 2 "unknown snapshot" merge 0123456789012345678901234567890123456789 HEAD; code 2 usage merge HEAD; code 2 usage frobnicate

[ "$FAIL" = 0 ] && echo "PASS" || { echo "$FAIL failure(s)"; exit 1; }
