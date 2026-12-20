---
name: code-review
description: >-
  Run an independent fresh-agent code review on a branch diff or PR before
  creating or updating a PR. Use for /code-review, before gh pr create, before
  pushing commits to an open PR, or when the user asks to review changes.
---

# Code Review

Review branch changes with a **new, independent subagent** so the authoring context never reviews its own work.

## Steps

1. **Prepare the review bundle in the parent agent.**
   - Identify the base branch (`origin/HEAD`, `origin/main`, `origin/master`, `main`, or `master`).
   - Run `git status --short` and `git diff --stat <base>...HEAD`.
   - Write the diff(s) to the session scratch directory (or OS temp folder: `/tmp` on Linux/macOS, `$env:TEMP` in Windows PowerShell, or `"$TEMP"` in Git Bash) using `git diff --output=...` (always UTF-8; avoids PowerShell 5.1 UTF-16 `>` redirection):
     - Full PR diff: `git diff --output=<scratch>/review-full.patch <base>...HEAD`
     - Uncommitted changes (if `git status --short` is non-empty): `git diff --output=<scratch>/review-uncommitted.patch HEAD` and list any untracked files explicitly.
     - Open-PR update (when `origin/<current-branch>` exists and `HEAD` is ahead of it): `git diff --output=<scratch>/review-incremental.patch origin/<current-branch>..HEAD` so the reviewer inspects new commits closely inside the full PR context.
   - Choose review depth:
     - `low`: diff changes docs, rules, or prompts only (no code, scripts, build files, or runtime configs).
     - `medium` (default): any code, script, build, or runtime config change.
   - Collect concrete paths for:
     - Every changed or untracked file in the diff.
     - Any repo-level rule files present (`AGENTS.md`, `GEMINI.md`, `.agents/rules/*.md`, `CODING_STANDARDS.md`, `doc/review-rules.md`, `docs/review-rules.md`).
     - When reviewing a game repo (.NET, MonoGame, Redot, Defold, HTML5, or GameMaker), include the relevant game-repo checks from [references/review-rules.md](./references/review-rules.md) in the prompt (or stage a readable copy into `<scratch>/review-rules.md` if `synced-plugins/` is read-protected in the subagent).

2. **Spawn a fresh `code-reviewer` subagent (`Model: "inherit"`).**
   - Call `invoke_subagent` with `TypeName: "code-reviewer"` and `Model: "inherit"` (never downgrade adversarial reviews to `flash`, and never reuse an authoring agent or self-review alone).
   - Pass in the prompt:
     - Repo root path, base branch, head SHA, review mode (`new PR` or `open-PR update`), and review depth (`low` or `medium`).
     - Concrete paths to all staged diff files (`review-full.patch`, plus `review-uncommitted.patch` / `review-incremental.patch` when present), `git status --short` output, changed/untracked file paths, repo rule files, and staged game-repo review checklist if applicable.
     - Do not ask `code-reviewer` to re-read `always_on` global rules (already injected into `<user_rules>`).

3. **Triage, fix, and re-verify.**
   - Verify every reported finding directly against the source code.
   - Fix all confirmed **Important** findings (and clear, low-risk **Nit** fixes in scope).
   - If a confirmed finding is intentionally deferred, record the exact reason for the user.
   - Re-run the project build, formatter/type-check, and full test suite after fixes.
   - If fixes made non-trivial code changes, stage the updated diff and run a fresh `code-reviewer` pass before creating or updating the PR.

4. **Check security triggers before `gh pr create` or open-PR push.**
   - **High-risk immediate trigger (PR create and open-PR updates):** If this PR or update modifies authentication, authorization/permissions, cryptography, parsing of untrusted files/network payloads, or shell/SQL execution, run `/security-review` in on-demand mode (`<base>...HEAD`; do **not** run `--record`).
   - **Scheduled 10-PR cadence (before `gh pr create`):**
     - Linux / macOS / Git Bash:
       ```bash
       bash <synced-plugins>/game-studio/skills/security-review/scripts/security-cadence.sh --check   # default: ~/.gemini/config/synced-plugins
       ```
     - Windows PowerShell (PowerShell does not expand `~` for external executables):
       ```powershell
       & 'C:\Program Files\Git\bin\bash.exe' '<synced-plugins>\game-studio\skills\security-review\scripts\security-cadence.sh' --check   # default: $env:USERPROFILE\.gemini\config\synced-plugins
       ```
     Always inspect stdout for `DUE:` vs `OK:` (`--check` exits `0` for both unless `--fail-if-due` is passed). When `DUE:`, run `/security-review` over `<baseline>..<default-branch>` and record it with `--record`.

## Output Format

Report:
- Diff reviewed (`<base>...<head-sha>`, incremental range if an open-PR update, depth, reviewer subagent ID).
- **Important findings** (with `file:line`, status: fixed or deferred with reason).
- **Nits** (brief list, fixed or skipped).
- Security cadence / high-risk check outcome.
- Verification result (build and full test suite command and outcome).
