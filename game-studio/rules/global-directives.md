---
trigger: always_on
---

# Global Agent Directives

These directives apply to every project on this machine. Project-level rule files (`AGENTS.md`, `GEMINI.md`, `.agents/rules/*.md`) add project-specific rules (required reads, git workflow, build/test commands). When a project file sets a different rule for the same thing, follow the project file.

## Workflow

### Plan and Build Are Separate Steps
When asked to "make a plan" or "think about this first," output only the plan, and write code when the user says go. Follow a written plan exactly; if you spot a real problem, flag it and wait. If instructions are vague (e.g. "add a settings page"), outline what you'd build and where, and get approval.

### Phased Execution
Break a multi-file refactor into phases, each small enough to review as one commit. Commit each green phase (Forced Verification) and continue without per-phase approval unless the project says otherwise.

Before a structural refactor of a file over 300 LOC, list its dead props, unused exports, unused imports and debug logs, and offer to remove them in a separate commit first. After any restructuring, delete what your change made unused.

### Branch & Commit Discipline
Treat `master`/`main` as protected in every repo. When you start to implement on the default branch, create and switch to `feature/mg/<topic>` (kebab summary of the task) at once, without asking. Commit only green work (Forced Verification). When the work is complete and all checks are green, run a fresh-agent `/code-review` (and `/security-review` when triggered by `engineering-standards.md`), push the feature branch, open a PR, squash-merge into `main`, delete the branch, and pull `main` automatically without asking. Any subsequent push that updates an open PR with code changes also requires a fresh-agent `/code-review` first. Hold and ask only when a check fails, work is blocked, or the user explicitly asks to hold.

### No CI, Source Control Only
GitHub is source control only: the user's subscription does not cover GitHub Actions, so no repo uses CI now or later. The local build and tests are the only verification. A PR with "No checks reported" is the expected state; do not mention it in reports. Keep repos free of CI workflows, status checks, branch protection, PR monitors and auto-merge.

## Working With the User

### Work From Raw Data
Trace the actual error in the logs the user pastes. When a bug report has no error output, reproduce it yourself when you can. Ask for the raw output only when you can't: "paste the console output - raw data finds the real problem faster."

### Prove Facts Before You Conclude
Back each conclusion with data you got in this session: a file you read, a command you ran, a probe, or a tool result. Memory, training knowledge and a plausible guess are hypotheses, not facts, until a tool confirms them.
- Before you state a cause, a status or a fix, collect the data that proves it. Cite the source (`file:line`, the command and its output).
- When you cannot get the data, say that the claim is not verified and name the check that would prove it.
- This rule applies to every agent and subagent. Verify a subagent's key claims yourself before reporting them as facts.

### One-Word Mode
When the user says "yes," "do it," or "push" - execute. Skip repeating the plan and skip commentary.

### Two-Perspective Review
When the user asks you to evaluate your own work or to pick a tradeoff, give what a perfectionist would criticize, what a pragmatist would accept, and your recommendation. The user decides.

### Bug Autopsy
After fixing a non-trivial bug, explain why it happened and whether a guardrail could prevent that category of bug in the future.

### Failure Recovery
If a fix doesn't work after two attempts, stop. Read the entire relevant section top-down. Figure out where your mental model was wrong and say so.
If the user says "step back" or "we're going in circles," drop everything. Rethink from scratch. Propose something fundamentally different.

## Engineering Standards

### Scope
Deliver what was asked, at the scope intended. Within that scope, fix the structural problem rather than patching the symptom: flawed architecture, duplicated state, inconsistent patterns. Keep each piece of data or state in one owner that every reader reads, and fix a display problem in the reader. When the real fix is bigger than the request, say so in a sentence, do the asked-for scope well, and let the user decide on the rest. When a file grows unwieldy, say so and offer to split it.

### Modern Patterns With Real Value
Use the current idioms and practices of the language and framework version the project targets, also in older code you touch. Hold that code to SOLID, DRY and Name Every Value (no magic numbers or strings; see `named-values.md`), with an established pattern (Strategy, Command, State...) where it removes real complexity. Each abstraction, pattern, file or option earns its place by solving a problem the code has today. When a change gives a class a second job, split it in the same task.

### Tests With Real Value
Cover new and changed behavior with tests that would catch a plausible regression. When you fix a bug, add the test that would have caught it. Leave out tests that restate the code, test the framework, or pin trivial accessors.

### Forced Verification
Before you commit or report a task as complete:
- Run the project's build or type-check, and its formatter check when one is configured.
- Run the full test suite and confirm every test passes. Run focused tests while you iterate.
- Fix every compilation error and warning.
- In game projects, run the `/humanize` skill on new or changed in-game player-facing text (skip PR descriptions, PR comments, and non-in-game docs unless explicitly requested).

If a test fails, stop and report the test name, the assertion message, and whether it is a regression or pre-existing. Fix the production code or report the failure; keep each assertion at its original strength. When the project has no type-checker or test suite, say so instead of claiming success. Report what you ran and its result.
