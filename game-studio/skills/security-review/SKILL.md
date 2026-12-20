---
name: security-review
description: >-
  Run an independent fresh-agent security and vulnerability audit on recent
  changes or a repository, and enforce the every-10th-PR security review
  cadence. Use for /security-review, when 10 PRs have landed since the last
  security review, or when reviewing auth, input handling, networking, file I/O,
  or release builds for exploits and vulnerabilities.
---

# Security Review

Audit code changes with a **new, independent subagent** to find concrete vulnerabilities, exploit paths, unsafe trust boundaries, and leaked secrets.

## Cadence (Every 10th PR)

Check whether a scheduled security review is due before creating a PR using [scripts/security-cadence.sh](./scripts/security-cadence.sh):

- Linux / macOS / Git Bash:
  ```bash
  bash <synced-plugins>/game-studio/skills/security-review/scripts/security-cadence.sh --check   # default: ~/.gemini/config/synced-plugins
  ```
- Windows PowerShell (PowerShell does not expand `~` for external executables):
  ```powershell
  & 'C:\Program Files\Git\bin\bash.exe' '<synced-plugins>\game-studio\skills\security-review\scripts\security-cadence.sh' --check   # default: $env:USERPROFILE\.gemini\config\synced-plugins
  ```

- **Cross-platform:** Portable across Linux bash, macOS stock bash 3.2, and Git Bash on Windows (`C:\Program Files\Git\bin\bash.exe`).
- **Stdout vs exit code:** `--check` prints `OK: ...` or `DUE: ...` and exits `0` for both (so agents never mistake `DUE` for a script crash); pass `--fail-if-due` if you want exit code `10` on `DUE`. Always inspect stdout.
- **How commits count:** Counts first-parent commits on the default branch since the newest marker in `<git-common-dir>/agy-review/security/` (shared across git worktrees). With squash/merge PRs, each PR is 1 commit; rebase merges or direct pushes count each commit individually.
- **When to run `--record`:** Run `--record` **only** after completing a scheduled cadence audit (`<baseline>..<default-branch>`) or full-repo audit — **never** after a single-PR on-demand audit (`<base>...HEAD`), or earlier commits on the default branch will be silently skipped:
  - Linux / macOS / Git Bash:
    ```bash
    bash <synced-plugins>/game-studio/skills/security-review/scripts/security-cadence.sh --record
    ```
  - Windows PowerShell:
    ```powershell
    & 'C:\Program Files\Git\bin\bash.exe' '<synced-plugins>\game-studio\skills\security-review\scripts\security-cadence.sh' --record
    ```

## Steps

1. **Determine the audit mode and stage inputs in the parent agent.**
   Write patches with `git diff --output=...` (always UTF-8 across Linux, macOS, and Windows PowerShell; use `/tmp` on Linux/macOS or `$env:TEMP` in PowerShell when no session scratch dir is set):
   - **Scheduled cadence run (`DUE:`):** Write `git diff --output=<scratch>/security-cadence.patch <baseline>..<default-branch>` (when `DUE:` reports no prior `<baseline>` marker, diff the recent commits on `<default-branch>` or build a full-repo inventory) and list changed absolute file paths.
   - **On-demand PR or open-PR update run (high-risk change):** Write `git diff --output=<scratch>/security-pr.patch <base>...HEAD` (plus `git diff --output=<scratch>/security-incremental.patch origin/<branch>..HEAD` on open-PR updates, and `git diff --output=<scratch>/security-uncommitted.patch HEAD` if uncommitted changes exist) and list changed/untracked absolute file paths.
   - **Full-repo audit (explicitly requested):** Build a concrete inventory of entry points, trust boundaries, dependency manifests, and dangerous sinks and write it to `<scratch>/security-inventory.md`.

2. **Spawn a fresh `code-reviewer` subagent (`Model: "inherit"`).**
   - Invoke `code-reviewer` with `Model: "inherit"` (never downgrade security audits to `flash`, and never self-review in the authoring context).
   - Pass the staged patch/inventory file paths, changed file paths, repo-level rule files (`AGENTS.md`, `GEMINI.md`, `.agents/rules/*.md`, `doc/review-rules.md`, `docs/review-rules.md`), and the checklist and confirmation bar below.

3. **Security Audit Checklist**
   - **Injection & Code Execution:** SQL/NoSQL injection, OS command/shell injection (unsanitized args, `shell=True`, template/eval/dynamic script execution), XSS/HTML injection, template injection, unsafe deserialization (`pickle`, `BinaryFormatter`, untrusted `yaml.load`, unsafe reflection/type activation), prototype pollution and mass assignment.
   - **Path Traversal & File I/O:** untrusted file names or relative paths (`../`), Zip Slip during archive extraction, symlink escapes, TOCTOU file/auth races, unsafe temp files, non-atomic writes that corrupt saves/configs, missing path canonicalization/containment checks.
   - **Authentication, Authorization, Crypto & Session Safety:** missing auth/authz checks, broken object-level access control (IDOR), privilege escalation, insecure token/cookie flags (`HttpOnly`, `Secure`, `SameSite`), weak crypto/hashing or predictable RNG (`Math.random`, `System.Random`) for tokens/sessions/nonces, hardcoded bypasses or default credentials.
   - **Secrets & Sensitive Data Exposure:** API keys, tokens, private keys, credentials in code/config/git history/client bundles, sensitive data logged to console/crash reports/error responses, `.gitignore` gaps.
   - **Network, Web & API Boundaries:** SSRF, open redirects, overly permissive CORS (`*` with credentials), missing CSRF protection, unvalidated `postMessage` origins, missing rate/size limits (DoS / memory exhaustion / ReDoS), unverified TLS/certificates.
   - **Dependencies & Supply Chain:** suspicious install scripts, unpinned/untrusted remote scripts (`curl | sh`), known-vulnerable or unsafe packages introduced in lockfiles/manifests.
   - **Game & Desktop Client Boundaries:** untrusted save files, mods, workshop items, or network packets causing crashes/RCE/memory corruption; client-trusted multiplayer, economy, or leaderboard state; debug menus, cheat commands, dev keys, or local-only hooks leaking into release/demo builds; Steam/IPC/sandbox boundary escapes; full-game data/keys exposed in demo builds.

4. **Confirmation Bar, Triage, and Fixes**
   - Report a finding **only** when all three hold:
     1. An untrusted source or actor crosses a trust boundary to reach a concrete dangerous sink or broken security invariant (cited with exact `file:line`).
     2. The vulnerable path is reachable in release or deployed builds (not dead code or `#if DEBUG`-only local tools).
     3. The issue fits the project's actual threat model. Skip documented repo exclusions (in `doc/review-rules.md`, `docs/review-rules.md`, or `AGENTS.md`).
   - Classify severity:
     - **Critical / High:** Block merge; fix immediately with a regression test proving the exploit/invalid input is rejected.
     - **Medium:** Fix in this PR or open a tracked follow-up fix PR before release.
     - **Low / Hardening:** Log and address opportunistically.
   - After fixing confirmed findings, re-run the build and full test suite. For scheduled cadence or full-repo runs only, record the checkpoint with `security-cadence.sh --record`.

## Output Format

Report:
- Audit mode (`scheduled cadence`, `on-demand PR`, or `full-repo`), exact diff range or inventory path, and reviewer subagent ID.
- Findings grouped by severity (`Critical`, `High`, `Medium`, `Low`), each with `file:line`, trust boundary / attack vector, impact, and status (fixed or tracked).
- Cadence record output (scheduled/full-repo runs only; explicitly state `not recorded (on-demand PR audit)` for single-PR runs).
