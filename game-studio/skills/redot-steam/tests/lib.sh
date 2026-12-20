# shellcheck shell=bash
# Shared by tests/*.test.sh: source it, call check once per assertion, end with finish.

# Git exports GIT_DIR, GIT_INDEX_FILE and friends to hooks, as absolute paths inside a
# worktree. Left set, the git commands a test aims at its throwaway repos act on the repo
# being committed instead; one run re-initialised the checkout as bare.
# shellcheck disable=SC2046
unset $(git rev-parse --local-env-vars)

# The machine's global git config sets core.hooksPath to global/git-hooks, which would
# refuse the commits the tests make on main in their throwaway repos. A test that wants
# the guard sets it on its own repo; one that writes global config names its own file.
export GIT_CONFIG_GLOBAL=/dev/null

fails=0

check() { # name, want, got
  if [ "$2" = "$3" ]; then
    printf '  ok    %s\n' "$1"
  else
    printf '  FAIL  %s (want %s, got %s)\n' "$1" "$2" "$3"
    fails=$((fails + 1))
  fi
}

# yes or no for a command's exit status, so a check can compare it to a word.
yes_no() { if "$@" >/dev/null 2>&1; then echo yes; else echo no; fi; }

# A Windows checkout can hold a text file with CRLF line ends, so a test reads it
# through this.
lf() { cat "$@" | tr -d '\r'; }

# A folder for a narrow PATH that holds only the named tools: tool_dir <dir> <tool>...
# Each tool is a script that runs the real one. A symlink is not enough: on Windows an MSYS
# program run through a link in another folder cannot find its DLLs.
tool_dir() {
  local dir=$1 t
  shift
  local p
  for t in "$@"; do
    p="$(command -v "$t")" || { echo "tool_dir: missing $t" >&2; return 1; }
    printf '#!/bin/sh\nexec "%s" "$@"\n' "$p" >"$dir/$t"
    chmod +x "$dir/$t"
  done
}

# The first of python3 and python that runs Python 3. command -v alone is not enough: on
# Windows, python3 can be the Microsoft Store alias, which exits 49 without running anything.
find_python3() {
  local c
  for c in python3 python; do
    if "$c" -c 'import sys; sys.exit(sys.version_info[0] != 3)' >/dev/null 2>&1; then
      echo "$c"
      return
    fi
  done
}

finish() { # label
  if [ "$fails" -gt 0 ]; then
    echo "$fails $1 check(s) failed"
    exit 1
  fi
  echo "all $1 checks passed"
}
