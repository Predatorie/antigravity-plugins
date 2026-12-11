#!/usr/bin/env bash
# Deterministic regression test suite for security-cadence.sh.
# Portable across Linux bash, macOS stock bash 3.2, and Git Bash on Windows.
# Uses isolated temp git repos so real repositories are never touched.
set -euo pipefail

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)"
SCRIPT="$SCRIPT_DIR/security-cadence.sh"
BASH_BIN="${BASH:-bash}"

"$BASH_BIN" -n "$SCRIPT"

TMP="$(mktemp -d)"
cleanup() {
  rm -rf "$TMP"
}
trap cleanup EXIT

fail() {
  echo "FAIL: $*" >&2
  exit 1
}

init_repo() {
  local dir="$1"
  local branch="$2"
  mkdir -p "$dir"
  git -C "$dir" init -b "$branch" >/dev/null 2>&1
  git -C "$dir" config core.hooksPath /dev/null
  git -C "$dir" config user.email "test@example.com"
  git -C "$dir" config user.name "Test"
}

commit_file() {
  local dir="$1"
  local name="$2"
  local msg="$3"
  printf '%s\n' "$msg" > "$dir/$name"
  git -C "$dir" add "$name"
  git -C "$dir" commit -m "$msg" >/dev/null
}

# 1. Fail-closed outside a git repo
set +e; out="$(cd "$TMP" && "$BASH_BIN" "$SCRIPT" --check 2>&1)"; rc=$?; set -e
[ "$rc" -eq 2 ] || fail "1: expected rc 2 outside git repo, got $rc ($out)"

init_repo "$TMP/repo" main

# 2. Invalid --every values (non-numeric, 0, leading-zero 00) fail closed
for bad in abc 0 00; do
  set +e; out="$(cd "$TMP/repo" && "$BASH_BIN" "$SCRIPT" --check --every "$bad" 2>&1)"; rc=$?; set -e
  [ "$rc" -eq 2 ] || fail "2 ($bad): expected rc 2, got $rc ($out)"
done

# 3. Duplicate positional --check args rejected
set +e; out="$(cd "$TMP/repo" && "$BASH_BIN" "$SCRIPT" --check 10 20 2>&1)"; rc=$?; set -e
[ "$rc" -eq 2 ] || fail "3: expected rc 2 for duplicate --check args, got $rc ($out)"

# 4. Combining --base with positional ref in --record rejected
set +e; out="$(cd "$TMP/repo" && "$BASH_BIN" "$SCRIPT" --record --base main HEAD 2>&1)"; rc=$?; set -e
[ "$rc" -eq 2 ] || fail "4: expected rc 2 for --base + positional ref, got $rc ($out)"

# 5. Empty --base "" and empty positional ref "" fail closed
set +e; out="$(cd "$TMP/repo" && "$BASH_BIN" "$SCRIPT" --check --base "" 2>&1)"; rc=$?; set -e
[ "$rc" -eq 2 ] || fail "5a: expected rc 2 for --check --base '', got $rc ($out)"
set +e; out="$(cd "$TMP/repo" && "$BASH_BIN" "$SCRIPT" --record --base "" 2>&1)"; rc=$?; set -e
[ "$rc" -eq 2 ] || fail "5b: expected rc 2 for --record --base '', got $rc ($out)"
set +e; out="$(cd "$TMP/repo" && "$BASH_BIN" "$SCRIPT" --record "" 2>&1)"; rc=$?; set -e
[ "$rc" -eq 2 ] || fail "5c: expected rc 2 for --record '', got $rc ($out)"

# 6. Empty repo with 0 commits -> OK, zero .git mutation
out="$(cd "$TMP/repo" && "$BASH_BIN" "$SCRIPT" --check)"
echo "$out" | grep -q "^OK: repository has no commits yet" || fail "6a: $out"
[ ! -d "$TMP/repo/.git/agy-review" ] || fail "6b: --check mutated .git on empty repo"

# 7. 3 commits without marker -> OK (3/10), still zero .git mutation
commit_file "$TMP/repo" f1.txt c1
commit_file "$TMP/repo" f2.txt c2
commit_file "$TMP/repo" f3.txt c3
out="$(cd "$TMP/repo" && "$BASH_BIN" "$SCRIPT" --check)"
echo "$out" | grep -q "^OK: no security review marker yet (3/10" || fail "7a: $out"
[ ! -d "$TMP/repo/.git/agy-review" ] || fail "7b: --check mutated .git"

# 8. Invalid --base prints exactly one error line and exits 2
set +e; out="$(cd "$TMP/repo" && "$BASH_BIN" "$SCRIPT" --check --base nonexistent 2>&1)"; rc=$?; set -e
lines="$(printf '%s\n' "$out" | wc -l | tr -d ' ')"
[ "$rc" -eq 2 ] && [ "$lines" -eq 1 ] || fail "8: expected rc 2 and 1 error line, got rc=$rc lines=$lines ($out)"

# 9. --every 3 -> DUE, exit 0 by default and exit 10 with --fail-if-due
out="$(cd "$TMP/repo" && "$BASH_BIN" "$SCRIPT" --check --every 3)"
echo "$out" | grep -q "^DUE: no security review marker found (3/3" || fail "9a: $out"
set +e; out="$(cd "$TMP/repo" && "$BASH_BIN" "$SCRIPT" --check --every 3 --fail-if-due)"; rc=$?; set -e
[ "$rc" -eq 10 ] || fail "9b: expected rc 10, got $rc ($out)"

# 10. --record resolves annotated tags, writes ONLY agy-review marker (no claude-review)
git -C "$TMP/repo" tag -a v1 -m "tag v1"
out="$(cd "$TMP/repo" && "$BASH_BIN" "$SCRIPT" --record v1)"
head_sha="$(git -C "$TMP/repo" rev-parse HEAD)"
[ -f "$TMP/repo/.git/agy-review/security/$head_sha" ] || fail "10a: missing agy-review marker"
[ ! -e "$TMP/repo/.git/claude-review" ] || fail "10b: unexpected claude-review directory"

# 11. CDPATH matching .git does not corrupt abs_dir() / marker resolution
out="$(cd "$TMP/repo" && CDPATH="$TMP/repo" "$BASH_BIN" "$SCRIPT" --check --every 3)"
echo "$out" | grep -q "^OK: 0/3 PRs on main" || fail "11: CDPATH broke check ($out)"

# 12. Stray non-SHA files in marker directory are ignored cleanly
touch "$TMP/repo/.git/agy-review/security/README.txt"
out="$(cd "$TMP/repo" && "$BASH_BIN" "$SCRIPT" --check --every 3)"
echo "$out" | grep -q "^OK: 0/3 PRs on main" || fail "12: $out"

# 13. Git worktree shares markers with main clone via --git-common-dir
git -C "$TMP/repo" worktree add -b feat "$TMP/wt" >/dev/null 2>&1
out="$(cd "$TMP/wt" && "$BASH_BIN" "$SCRIPT" --check --every 3)"
echo "$out" | grep -q "^OK: 0/3 PRs on main" || fail "13a: $out"
commit_file "$TMP/repo" f4.txt c4
commit_file "$TMP/repo" f5.txt c5
commit_file "$TMP/repo" f6.txt c6
out="$(cd "$TMP/wt" && "$BASH_BIN" "$SCRIPT" --check --every 3)"
echo "$out" | grep -q "^DUE: 3/3 PRs" || fail "13b: $out"
out="$(cd "$TMP/wt" && "$BASH_BIN" "$SCRIPT" --record)"
out="$(cd "$TMP/repo" && "$BASH_BIN" "$SCRIPT" --check --every 3)"
echo "$out" | grep -q "^OK: 0/3 PRs on main" || fail "13c: $out"

# 14. Non-standard default branch fails closed unless --base is supplied
init_repo "$TMP/repo2" trunk
commit_file "$TMP/repo2" x.txt init
set +e; out="$(cd "$TMP/repo2" && "$BASH_BIN" "$SCRIPT" --check 2>&1)"; rc=$?; set -e
[ "$rc" -eq 2 ] || fail "14a: expected rc 2 on unknown default branch, got $rc ($out)"
out="$(cd "$TMP/repo2" && "$BASH_BIN" "$SCRIPT" --check --base trunk)"
echo "$out" | grep -q "^OK: no security review marker yet (1/10" || fail "14b: $out"

echo "ALL 14 SECURITY-CADENCE TESTS PASSED"
