#!/usr/bin/env bash
# Tracks the every-N-PRs security review cadence per git repository.
# Portable across Linux bash, macOS stock bash 3.2, and Git Bash on Windows.
# Stores untracked local markers under <git-common-dir>/agy-review/security/
# so all git worktrees of a repository share one continuous baseline.
#
# Usage:
#   bash security-cadence.sh --check [--every N] [--base REF] [--fail-if-due]
#   bash security-cadence.sh --record [--base REF] [REF]
#   bash security-cadence.sh --init-baseline [--base REF] [REF]
#
# Exit codes:
#   0  - OK (or DUE when --fail-if-due is not passed; always inspect stdout)
#   10 - DUE (only when --fail-if-due is passed to --check)
#   2  - Usage or environment error (not a git repo, unknown default branch, bad args)
set -euo pipefail

SECURITY_EVERY="${AGY_SECURITY_EVERY:-10}"
BASE_OVERRIDE="${SECURITY_CADENCE_BASE:-}"

strip_cr() {
  tr -d '\r'
}

abs_dir() {
  (CDPATH= cd -- "$1" && pwd -P)
}

require_git_repo() {
  if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    echo "ERROR: not inside a git repository" >&2
    exit 2
  fi
}

validate_positive_int() {
  case "$1" in
    ''|*[!0-9]*|0*)
      echo "ERROR: cadence count must be a positive integer (got '$1')" >&2
      exit 2
      ;;
  esac
}

is_hex_sha() {
  local s="$1"
  local len="${#s}"
  if [ "$len" -lt 7 ] || [ "$len" -gt 40 ]; then
    return 1
  fi
  case "$s" in
    *[!0-9a-fA-F]*) return 1 ;;
  esac
  return 0
}

default_ref() {
  local ref origin_head
  if [ -n "$BASE_OVERRIDE" ]; then
    if git rev-parse -q --verify "${BASE_OVERRIDE}^{commit}" >/dev/null 2>&1; then
      echo "$BASE_OVERRIDE"
      return 0
    fi
    echo "ERROR: --base ref '$BASE_OVERRIDE' does not resolve to a commit" >&2
    return 1
  fi

  origin_head="$(git symbolic-ref -q --short refs/remotes/origin/HEAD 2>/dev/null | strip_cr || true)"
  for ref in "$origin_head" origin/main origin/master main master; do
    if [ -n "$ref" ] && git rev-parse -q --verify "${ref}^{commit}" >/dev/null 2>&1; then
      echo "$ref"
      return 0
    fi
  done
  echo "ERROR: could not detect default branch; pass --base <ref> or set origin/HEAD" >&2
  return 1
}

write_marker() {
  local common_dir="$1"
  local sha="$2"
  mkdir -p "$common_dir/agy-review/security"
  touch "$common_dir/agy-review/security/$sha"
}

usage() {
  echo "Usage:" >&2
  echo "  bash security-cadence.sh --check [--every N] [--base REF] [--fail-if-due]" >&2
  echo "  bash security-cadence.sh --record [--base REF] [REF]" >&2
  echo "  bash security-cadence.sh --init-baseline [--base REF] [REF]" >&2
  exit 2
}

cmd="${1:-}"
[ -n "$cmd" ] || usage
shift

case "$cmd" in
  --record|--init-baseline)
    ref=""
    base_flag_set=0
    while [ "$#" -gt 0 ]; do
      case "$1" in
        --base)
          [ "$#" -ge 2 ] && [ -n "$2" ] || usage
          BASE_OVERRIDE="$2"
          base_flag_set=1
          shift 2
          ;;
        -*)
          usage
          ;;
        *)
          [ -n "$1" ] && [ -z "$ref" ] || usage
          ref="$1"
          shift
          ;;
      esac
    done

    if [ "$base_flag_set" -eq 1 ] && [ -n "$ref" ]; then
      echo "ERROR: pass either --base <ref> or a positional ref, not both" >&2
      exit 2
    fi

    require_git_repo
    if [ -z "$ref" ]; then
      if ! ref="$(default_ref)"; then
        exit 2
      fi
    fi

    if ! sha="$(git rev-parse --verify "${ref}^{commit}" 2>/dev/null | strip_cr)"; then
      echo "ERROR: '$ref' does not resolve to a commit" >&2
      exit 2
    fi

    common_dir="$(abs_dir "$(git rev-parse --git-common-dir | strip_cr)")"
    write_marker "$common_dir" "$sha"
    if [ "$cmd" = "--init-baseline" ]; then
      echo "INITIALIZED security review baseline at ${sha:0:7} ($ref)"
    else
      echo "RECORDED security review at ${sha:0:7} ($ref)"
    fi
    ;;

  --check)
    every="$SECURITY_EVERY"
    every_set=0
    fail_if_due=0
    while [ "$#" -gt 0 ]; do
      case "$1" in
        --every)
          [ "$#" -ge 2 ] || usage
          [ "$every_set" -eq 0 ] || usage
          every="$2"
          every_set=1
          shift 2
          ;;
        --base)
          [ "$#" -ge 2 ] && [ -n "$2" ] || usage
          BASE_OVERRIDE="$2"
          shift 2
          ;;
        --fail-if-due)
          fail_if_due=1
          shift
          ;;
        -*)
          usage
          ;;
        *)
          [ "$every_set" -eq 0 ] || usage
          every="$1"
          every_set=1
          shift
          ;;
      esac
    done

    validate_positive_int "$every"
    require_git_repo

    if ! git rev-parse -q --verify HEAD >/dev/null 2>&1; then
      echo "OK: repository has no commits yet (0/$every PRs)"
      exit 0
    fi

    if ! tip_ref="$(default_ref)"; then
      exit 2
    fi

    tip_sha="$(git rev-parse --verify "${tip_ref}^{commit}" | strip_cr)"
    common_dir="$(abs_dir "$(git rev-parse --git-common-dir | strip_cr)")"
    local_dir="$(abs_dir "$(git rev-parse --git-dir | strip_cr)")"

    best=-1
    base=""
    any_marker=0

    scan_dirs() {
      local d m msha s n
      for d in "$@"; do
        [ -d "$d" ] || continue
        for m in "$d"/*; do
          [ -f "$m" ] || continue
          msha="${m##*/}"
          is_hex_sha "$msha" || continue
          any_marker=1
          s="$(git merge-base -- "$msha" "$tip_sha" 2>/dev/null | strip_cr || true)"
          [ -n "$s" ] || continue
          n="$(git rev-list --first-parent --count "$s..$tip_sha" | strip_cr)"
          if [ "$best" -lt 0 ] || [ "$n" -lt "$best" ]; then
            best="$n"
            base="$s"
          fi
        done
      done
    }

    if [ "$local_dir" = "$common_dir" ]; then
      scan_dirs "$common_dir/agy-review/security"
    else
      scan_dirs "$common_dir/agy-review/security" "$local_dir/agy-review/security"
    fi

    if [ -z "$base" ]; then
      if [ "$any_marker" -eq 1 ]; then
        echo "DUE: no recorded security review is an ancestor of $tip_ref. Run /security-review on recent history of $tip_ref, then run --record."
        [ "$fail_if_due" -eq 1 ] && exit 10
        exit 0
      fi

      total="$(git rev-list --first-parent --count "$tip_sha" | strip_cr)"
      if [ "$total" -ge "$every" ]; then
        echo "DUE: no security review marker found ($total/$every commits on $tip_ref). Run /security-review on recent history of $tip_ref, then run --record (or --init-baseline if already audited)."
        [ "$fail_if_due" -eq 1 ] && exit 10
        exit 0
      fi

      echo "OK: no security review marker yet ($total/$every commits on $tip_ref since repo start)"
      exit 0
    fi

    if [ "$best" -ge "$every" ]; then
      echo "DUE: $best/$every PRs (first-parent commits) landed on $tip_ref since ${base:0:7}. Run /security-review on: git diff ${base:0:7}..$tip_ref"
      [ "$fail_if_due" -eq 1 ] && exit 10
      exit 0
    fi

    echo "OK: $best/$every PRs on $tip_ref since last security review (${base:0:7})"
    ;;

  *)
    usage
    ;;
esac
