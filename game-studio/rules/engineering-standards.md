---
trigger: always_on
---

# Global Engineering Standards

These standards apply to every development project on Linux, macOS, and Windows. They pair with `global-directives.md`, `named-values.md` (no magic numbers or strings), and `code-comments.md` (human code comments). When a project rule file (`AGENTS.md`, `GEMINI.md`, `.agents/rules/*.md`, or a project doc) sets a stricter or explicit override, follow the project file.

## Architecture and Design

- **Separate core logic from boundaries:** Keep pure domain, simulation, and business logic independent of UI, rendering, engine APIs, filesystem, and network I/O so core behavior can be unit-tested without booting the app or engine.
- **Inject external dependencies:** Pass clocks, RNG, storage/save paths, and network/platform services through interfaces or parameters at the boundary instead of calling static globals inside core code.
- **Single owner per fact:** Keep one authoritative owner for every piece of state, schema, formula, or validation rule. Fix display issues in the reader rather than duplicating state.
- **Modern idioms & composition over inheritance:** Use current idioms of the target language/framework (SOLID, DRY, named values). Prefer small, focused collaborators and established patterns (Strategy, Command, State) only where they solve a real problem today. Split a class or module in the same task when a change gives it a second job.
- **Data-driven configuration:** Drive balance, layout tokens, feature flags, and platform differences from structured data or config files rather than scattered conditionals.

## Unit and UI Test Coverage

- **Unit tests with real value:** Cover domain logic, state machines, calculations, parsing/serialization, boundary values, error/fallback paths, and every bug fix with a regression test that fails before the fix and passes after it. Leave out tests that restate the code, test the framework, or pin trivial accessors. Keep unit tests deterministic and isolated (injected clocks, RNG, and temp storage paths; never touch real user data or leak static state).
- **UI and interaction tests:** For every new or changed screen, view, or interactive component, write stack-appropriate automated checks covering primary actions, keyboard/mouse (and gamepad where supported) navigation, focus transitions and return of focus after closing modals or overlays, validation/error/empty states, and layout/text-fit bounds with zero overflow:
  - **Web apps:** Playwright, Cypress, or Testing Library component/E2E tests.
  - **Desktop / game apps:** Headless UI state-machine, focus-order, input-routing, controller-reachability, and measured-text bounds checks (plus screenshot verification per `aaa-screen-quality-bar.md` for games).
- **Durable assertions:** Assert observable behavior and state, not private implementation details. Never weaken an assertion to make a failing test pass.
- **Report genuine limits honestly:** When a check requires physical hardware or an unharnessed legacy surface, state what was not tested and why.

## Localization

Build every project with an end-user UI so it can be localized cleanly from day one (exempt internal developer scripts and one-off CLI tools with no end-user UI):

- Store all user-facing copy (labels, buttons, tooltips, tutorials, dialogs, notifications, validation and error messages) in the project's localization or strings resource, never hardcoded in source files.
- Use stable, descriptive keys and named placeholders (`.format()` / ICU / resource templates) instead of concatenating sentence fragments so translators can reorder clauses and handle plural rules.
- Format user-facing numbers, dates, and currencies with the active display locale while keeping internal identifiers, keys, save formats, logs, and serialized numbers culture-invariant (invariant culture and ordinal string comparisons).
- Keep locale files in sync when adding, renaming, or removing keys, verify placeholders across supported languages, and allow 30-40% text-expansion headroom.

## Exception and Error Handling

- **Validate at the boundary:** Check untrusted data where it enters the system (files, saves, configs, APIs, network payloads, user input). Inside core loops, rely on validated invariants.
- **Never swallow failures:** An empty `catch` block is a bug. Every handler must recover with an explicit fallback, surface a clear localized message to the user, or rethrow/propagate, and log the error with actionable context.
- **Catch specific types:** Catch only the exception types you know how to handle. Reserve broad catch-all handlers for a single top-level boundary (application entry point, request middleware, or crash reporter).
- **No exceptions for normal control flow:** Return typed results, optionals, or status values for expected misses (missing optional file, not-found lookup, invalid user input). Reserve exceptions for unexpected faults.
- **Keep hot paths clean and log-once:** Do not throw exceptions or allocate for normal checks inside per-frame loops. Deduplicate recurring failures so each fault logs once rather than every frame.
- **Degrade safely and protect user data:** Close and flush file streams deterministically before moving or replacing files (required on Windows). Write saves and critical files atomically (temp file, then replace) and keep a backup. Corrupt saves, bad configs, or missing optional assets must degrade gracefully without crashing or silently overwriting the user's file. Format log numbers with invariant culture and redact sensitive user paths in both logs and thrown exception messages.

## No AI Tells in UI

Build every UI from intentional, authored design tokens rather than generic AI-generated UI patterns (a project's `AGENTS.md` or `DESIGN.md` may explicitly define custom visual effects when authored for that brand):

- **Banned default gradients and glows:** Avoid generic purple/indigo-to-pink gradients, gradient text, or decorative glows without an explicit visual-direction spec or functional UI state (focus, selection, rarity, damage).
- **Banned generic surfaces:** Avoid default glassmorphism, glowing neon borders, rainbow accent borders, or pill-shaped controls unless the project's design spec explicitly calls for them.
- **Typography, contrast, and accessibility:** Use deliberate project typography, one consistent type scale, tabular figures for live counters, and readable contrast (`>= 4.5:1` for body text; `>= 3:1` for large text and UI controls). Never convey meaning by color alone, and honor OS or app reduced-motion settings.
- **No AI UI clutter:** Avoid decorative emoji in UI labels/buttons, `"New ✨"` badges, glossy blobs, or unnecessary pulsing elements.

## Fresh-Agent Code Review Before Creating or Updating a PR

Before creating a PR (`gh pr create`) or pushing commits to update an existing open PR, run `/code-review` using a **new** `code-reviewer` subagent via `invoke_subagent` with `Model: "inherit"` (never downgrade adversarial reviews to `flash`, and never self-review in the authoring context):

- **Stage inputs for reliability:** Generate the diff file(s), `git status --short`, changed/untracked file paths, and repo rule paths before invoking `code-reviewer` (see `/code-review`).
- **Review scope:** Cover the full branch diff (`<base>...HEAD`), uncommitted/untracked files if present, and for open-PR updates the incremental diff (`origin/<branch>..HEAD`). Check correctness, regressions, architecture, named values (`named-values.md`), code comments (`code-comments.md`), exception handling, localization, unit/UI test coverage, UI AI tells, secrets (`no-secrets-in-git.md`), and applicable repo/game rules.
- **Resolve findings before push/PR:** Verify each reported finding against the code, fix confirmed **Important** issues, and re-run the build and full test suite. If a confirmed finding is intentionally deferred, record the reason for the user.
- **Re-review on updates:** Non-trivial review fixes and every subsequent push that updates an open PR with code changes require a fresh-agent review of the updated diff before pushing.

## Security-by-Default and Every-10th-PR Security Review

Write code defensively so untrusted input, bad actors, and malformed data cannot exploit the application:

- **Prevent injection and unsafe execution:** Use parameterized queries, structured argument arrays (never shell string interpolation), context-aware output encoding, strong CSPRNGs for tokens/nonces, domain-separated subkeys (HKDF) when signing distinct artifact classes, shell-metacharacter guards before build-script exec calls, and safe serializers/parsers (never deserialize untrusted data with unsafe formats or dynamic type activation).
- **Contain file, memory, and network boundaries:** Canonicalize and verify paths stay inside their intended directory (prevent `../`, symlink/`ReparsePoint` escapes including dangling symlinks and parent directories, and Zip Slip) before reading or writing install-directory assets, saves, logs, or loading local native libraries; use single-open bounded readers. Enforce size/rate bounds on external inputs, validate auth/authorization on every protected action, treat client-supplied data as untrusted, and keep debug/cheat hooks out of release builds.
- **Protect secrets and sensitive data:** Follow `no-secrets-in-git.md` and never emit tokens, credentials, or private paths into logs, crash reports, or client bundles.
- **Scheduled `/security-review` every 10th PR:** Before `gh pr create`, run the cadence check from your installed `synced-plugins` directory (default `~/.gemini/config/synced-plugins`):
  - Linux / macOS / Git Bash: `bash <synced-plugins>/game-studio/skills/security-review/scripts/security-cadence.sh --check`
  - Windows PowerShell: `& 'C:\Program Files\Git\bin\bash.exe' '<synced-plugins>\game-studio\skills\security-review\scripts\security-cadence.sh' --check`
  Inspect stdout for `DUE:` vs `OK:` (`--check` exits `0` for both unless `--fail-if-due` is passed). When `DUE:`, run `/security-review` over `<baseline>..<default-branch>` with a fresh subagent (`Model: "inherit"`), fix or file fix PRs for confirmed findings, and then record the checkpoint with `--record`.
- **High-risk immediate trigger (PR create and open-PR updates):** Whenever a PR or an update push to an open PR modifies authentication, authorization/permissions, cryptography, parsing of untrusted files/network payloads, or shell/SQL execution, run an on-demand `/security-review` over `<base>...HEAD` with a fresh subagent before pushing. Do **not** run `security-cadence.sh --record` after a single-PR on-demand audit, so earlier commits on the default branch are not skipped.
