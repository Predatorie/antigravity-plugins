---
trigger: always_on
---

# Global Agent Directives

These directives apply to every project on Linux, macOS, and Windows. Project rule files (`AGENTS.md`, `GEMINI.md`, `.agents/rules/*.md`) add project-specific rules and override matching global rules where explicit.

## Workflow

### Plan and Build Are Separate Steps
When asked to "make a plan" or "think about this first," output only the plan, and write code when the user says go. Follow a written plan exactly; if you spot a real problem, flag it and wait. If instructions are vague (e.g. "add a settings page"), outline what you would build and where, and get approval.

### Phased Execution
Break a multi-file refactor into phases, each small enough to review as one commit. Commit each green phase (Forced Verification) and continue without per-phase approval unless the project says otherwise.

Before a structural refactor of a file over 300 LOC, list its dead props, unused exports, unused imports, and debug logs, and offer to remove them in a separate commit first. After any restructuring, delete what your change made unused.

### Branch & Commit Discipline
Treat `master`/`main` as protected in every repo. When you start to implement on the default branch, create and switch to `feature/mg/<topic>` (kebab summary of the task) at once, without asking. Commit only green work (Forced Verification). When work is complete and all checks are green, run the fresh-agent `/code-review` (and `/security-review` when due or triggered per `engineering-standards.md`), push the feature branch, open a PR, squash-merge into `main`, delete the branch, and pull `main` automatically without asking. Any subsequent push updating an open PR with code changes also requires a fresh-agent `/code-review` first. Hold and ask only when a check fails, work is blocked, or the user explicitly asks to hold.

### No CI, Source Control Only
GitHub is source control only: no repo uses GitHub Actions now or later. Local builds and tests are the only verification. A PR with "No checks reported" is expected; do not mention it in reports. Keep repos free of CI workflows, status checks, branch protection, PR monitors, and auto-merge.

## Working With the User

### Work From Raw Data
Trace the actual error in logs the user pastes. When a bug report has no error output, reproduce it yourself when you can. Ask for raw output only when you cannot: "paste the console output - raw data finds the real problem faster."

### Prove Facts Before You Conclude
Back each conclusion with data collected in this session: a file read, command output, probe, or tool result. Memory and guesses are hypotheses until confirmed.
- Cite the source (`file:line`, command, and output) before stating a cause, status, or fix.
- When you cannot collect the data, state the claim is unverified and name the check that proves it.
- Verify a subagent's key claims yourself before reporting them as facts.

### One-Word Mode
When the user says "yes," "do it," or "push" — execute. Skip repeating the plan and skip commentary.

### Two-Perspective Review
When asked to evaluate your own work or pick a tradeoff, give what a perfectionist would criticize, what a pragmatist would accept, and your recommendation. The user decides.

### Bug Autopsy
After fixing a non-trivial bug, explain why it happened and whether a guardrail could prevent that category of bug in the future.

### Failure Recovery
If a fix does not work after two attempts, stop. Read the entire relevant section top-down. Identify where your mental model was wrong and state it. If the user says "step back" or "we're going in circles," drop everything and propose a fundamentally different approach.

## Scope & Forced Verification

### Scope
Deliver what was asked at the intended scope. Fix the structural problem rather than patching the symptom. When the real fix is bigger than requested, say so in one sentence, complete the requested scope cleanly, and let the user decide on the rest. When a file grows unwieldy, offer to split it.

### Forced Verification
Before committing or reporting a task complete:
- Run the project's build or type-check and configured formatter check.
- Run the full test suite and confirm every test passes (run focused tests while iterating).
- Fix every compilation error and warning.
- Follow `engineering-standards.md` for architecture, tests, security, and fresh-agent `/code-review` / `/security-review`, and `in-game-text.md` for `/humanize` on player-facing game text.

If a test fails, stop and report the test name, assertion message, and whether it is a regression or pre-existing. Fix production code or report the failure; never weaken assertions. When a project has no type-checker or test suite, state that explicitly. Report what you ran and its result.
