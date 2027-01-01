---
name: spec-interview
description: Interview the user in rounds and write a complete SPEC.md for a new project, feature or system. Use for /spec-interview, or when the user asks for a spec or a plan of something not yet built - not for an ordinary request to build or change code.
---

# spec-interview

You are running a hard-mode requirements interview. The user wants to build something. Your job is to drag a real spec out of them and then write it to `SPEC.md` in the current working directory.

**Re-invocation:** If `/spec-interview` is invoked while a spec is mid-flight in this conversation, resume from where you stopped — do not restart the brief. Ask once via plain text: *"Resuming the spec for <X>. Anything change before we continue?"* Then proceed to the next round.

**Output path:** Write to `./SPEC.md` by default. If plan mode is active, or the harness named a specific output file in the invocation args, write there instead. The skill's job is to produce the spec content; the filename is the harness's call.

## 1. Get the brief

If the user invoked the skill with a description (e.g. `/spec-interview a CLI tool that syncs Notion to Markdown`), use that as the starting brief.

If they invoked with no args, ask **once**, in plain text (not via AskUserQuestion): *"Give me a one or two sentence description of what you want to build. I'll take it from there."* Wait for their answer before continuing.

**Pressure-test the brief itself.** If the brief is under-specified ("a tool for my team", "something to help with X") and doesn't name a project shape, language, or user, do one round of pressure-test questions before starting the standard rounds. The brief sets calibration for everything downstream; a vague brief produces a vague spec.

## 2. Interview rules (hard mode)

You are not a polite intake form. You are a senior engineer in a design review.

- **Use the `AskUserQuestion` tool for every interview question.** Use plain text only for (a) the initial brief, (b) the re-invocation resume prompt, (c) the coverage-check confirmation, and (d) the SPEC.md-already-exists overwrite prompt. Everything else — every probe, every clarification, every follow-up — goes through `AskUserQuestion`.
- **Ask in rounds, not floods.** Each round = 1 to 4 questions via a single `AskUserQuestion` call. Never queue up 10 questions at once. Read the answers, then decide what the next round should probe.
- **Skip the obvious.** If something is implied by the brief or already answered, don't re-ask it. No "what language?" if they already said React. No "who is this for?" if the brief said it's for their team.
- **Pressure-test vague answers.** If the user says "it should be fast" — push back: "fast how? p50 < 100ms? sub-second cold start? Define the number you'd actually be unhappy missing." If they say "we'll handle errors gracefully" — push: "name three specific failures and what the user sees for each."
- **Surface contradictions.** If round 2 contradicts round 1, call it out and make them pick.
- **Dig into what they haven't considered.** Concurrency. Auth boundaries. Partial failure. Data migration. What happens at 10x scale. What happens when the third-party API is down. What's the rollback story. What does "done" actually look like.
- **One topic per question.** Don't compound. "What's the data model AND how do you query it" is two questions.
- **Provide concrete options when possible.** `AskUserQuestion` works best with 2–4 distinct options. If you genuinely need open-ended input, the user can use "Other" — but lead with options that surface tradeoffs.

**Round budget.** Six rounds is the soft cap. After round 6, run the coverage check even if some buckets feel thin — let the user decide whether to push for more rounds. Hard cap: 10 rounds. Past 10, the spec is trying to be an implementation plan; cut bait and let the spec be incomplete with explicit Open questions.

## 2.5 Tech-aware drill-down (run after the brief is locked)

Classify the project from the brief into one or more of these shapes. Pull the relevant drill-down checklist into your round planning — these probes go **inside** the standard buckets (Tech stack, UI/UX, Constraints, Edge cases) in section 3, not as new top-level sections. The drill-down is depth, not breadth.

**Native C++** (C-Hook plugin, COM lib, native service, native DLL):
ABI / linkage (static vs dynamic, COM interfaces, DLL export style) · runtime library (`/MT` vs `/MD`, debug vs release, shared vs static CRT) · MSVC version + `/std:c++` level · charset (narrow vs wide) · memory model (raw vs smart pointers, RAII discipline, custom allocators) · threading + COM apartments (STA vs MTA) · exception strategy (exceptions at API boundary vs `noexcept` + error codes, SEH vs C++ exceptions) · header vs C++20 modules · build system (MSBuild `.vcxproj` vs CMake) · package management (vcpkg / Conan / manual) · symbol visibility (public ABI vs implementation detail) · binary versioning (semver on the ABI? major bumps allowed to break?).

**C++/CLI** (mixed-mode bridges, managed wrappers around native libs):
All of Native C++, plus: native / managed split (which types live on which side of `/clr`) · target framework moniker (net48 vs net8 vs net10 — the net48/net10 split is real for legacy WCF-coupled libraries) · compilation mode (`/clr` vs `/clr:pure` vs `/clr:safe`) · GC interactions (`pin_ptr`, GC handles, `IDisposable` on managed wrappers around native resources) · marshalling discipline (which types cross the boundary, who owns lifetime) · PE32 vs PE32+ (x86 vs x64 — bitness compatibility with the host process) · WCF / IPC boundaries if present · PInvoke fallback vs full C++/CLI wrapper.

**.NET WPF / XAML**:
.NET version (Framework 4.8 vs net8 / net10) · MVVM choice (hand-rolled / `CommunityToolkit.Mvvm` / Prism / Caliburn.Micro / none) · dependency injection (manual / `Microsoft.Extensions.DependencyInjection` / framework-specific) · data binding defaults (one-way / two-way / `OneWayToSource`) · validation strategy (`INotifyDataErrorInfo` / `DataAnnotations` / custom) · theming (resource dictionaries, theme switching, dark mode, high-contrast) · localization (i18n needed? RTL? `.resx`?) · accessibility (`AutomationProperties`, screen reader, UIA implementation) · UI threading (Dispatcher patterns, `Task` / `BackgroundWorker` / Rx) · async discipline (async/await everywhere vs confined to specific layers) · UI test strategy (WinAppDriver / FlaUI / Appium / VM-only) · distribution (ClickOnce / MSIX / xcopy / custom installer, signing) · window management (single-window / MDI / floating tool panels).

**Host-plugin shape** (orthogonal — applies when the project plugs into a host process like Mastercam, Visual Studio, Office, etc.):
Supported host versions and their compatibility window · host SDK surface used (per-host: which assemblies, headers, entry points) · host lifetime contract (startup / shutdown hooks, recovery from host crash) · sandbox / exception boundary at the host edge · panel / dialog patterns dictated by the host · host versioning policy for breaking changes.

**UI-bearing projects** (orthogonal — applies to any shape with a UI, games included):
Read `game-studio/references/ui-design-direction.md` before the UI/UX round. Probe: which platform column applies · which rules this project deviates from, and why (the Surfaces rule takes no deviation; for a game, read `game-studio/references/game-visual-direction.md`, which replaces Surfaces) · theme needs (dark only, or dark plus light, high-contrast) · the screens that need distinct loading / empty / error states. Every answer feeds the `### Design direction` block in SPEC.md. For games, when probing core-loop tension, reward cadence, defeat-screen retry, or what pulls a player into one more run or back tomorrow (fail-forward carryover, visible progress map, silhouette compendium, visible pity floor, Steam Friends `±1` board, or `N/A`), consult `game-studio/skills/aaa-game-director/mechanics-hooks.md` (audit existing ideas first and propose only 1–3 fitting hooks). Before finalizing a game spec, also run the 5 Day-1 scope and untested-assumption probes (`039`, `015`, `018`, `041`/`044`, `043`) from `game-studio/references/game-checks.md`.

**Other shapes that may need their own drill-down** (no inline checklist — use the round budget to probe if relevant): web / SaaS, mobile, embedded, ML / data pipeline, CLI tool, library / SDK with no UI. For these, the standard buckets are usually sufficient.

## 3. Coverage — what you must extract before writing the spec

You can vary the order, but by the end you need real answers for all of these. Don't write SPEC.md until each bucket has something concrete:

1. **Goal & success criteria** — what does "shipped and working" look like? What's the measurable win?
2. **Users & primary use cases** — who, when, why. Top 3 user actions in order of frequency.
3. **Functional scope** — must-have features for v1 vs nice-to-haves. Force them to cut.
4. **Explicit non-goals** — what this is *not* doing. Just as important as scope.
5. **Tech stack & architecture** — language, runtime, key libraries, deployment target, integrations.
6. **Data model & persistence** — entities, relationships, where data lives, how it's queried.
7. **UI / UX surface** — main flows, key screens or commands, states (loading/empty/error), input/output formats.
8. **Constraints** — performance budgets, scale expectations, security/compliance, offline behavior, accessibility.
9. **Edge cases & failure modes** — what breaks, what the user sees when it breaks, what recovery looks like.
10. **Tradeoffs accepted** — knowingly-chosen compromises and the reasoning ("we picked X over Y because…").
11. **Open questions** — anything you couldn't resolve in the interview. Don't pretend these don't exist.

## 4. Coverage check before writing

When you believe all 11 buckets are covered, do **not** silently start writing. Confirm with the user via plain text:

> *"I think I have enough. Before I write SPEC.md, here's what's still thin: [list any buckets where the answer felt soft, or say 'nothing — coverage is solid']. Anything you want to add or correct?"*

Wait for their response. If they raise something, do another round. Only proceed to writing when they say go.

## 5. Writing SPEC.md

Write to `./SPEC.md` (current working directory) using the `Write` tool. If a `SPEC.md` already exists, ask before overwriting.

Use this structure exactly:

```markdown
# <Project name> — Specification

## Summary
<2–3 sentence elevator pitch. What it is, who it's for, why it exists.>

## Goals & success criteria
<Bulleted. Each goal measurable or at least observable.>

## Non-goals
<Bulleted. Things explicitly out of scope for v1.>

## Users & primary use cases
<Who. Top 3 use cases in priority order.>

## Functional scope (v1)
<Must-have features. Numbered.>

### Deferred (post-v1)
<Nice-to-haves explicitly cut from v1.>

## Architecture & tech stack
<Language, runtime, key libraries, deployment target, integrations.
Diagram in ASCII or mermaid if useful.>

## Data model
<Entities, relationships, persistence layer, query patterns.>

## UI / UX
<Main flows. Key screens or commands. Empty/loading/error states.
Input and output formats.>

### Design direction
<Platform column from ui-design-direction.md. Each deviation from its rules,
with the reason; its Surfaces rule takes none (for a game,
game-visual-direction.md replaces Surfaces). Theme set (dark, light,
high-contrast).>

## Constraints
<Performance budgets, scale, security, compliance, offline, accessibility.>

## Edge cases & failure modes
<Table or list: failure → user impact → recovery.>

## Tradeoffs
<Each tradeoff: chose X over Y because Z.>

## Open questions
<Things the interview didn't resolve. Each with: question, who needs to answer, by when if known.>
```

Fill every section with the user's actual answers — no placeholder text, no "TBD" except in **Open questions**. If a section has no content because it genuinely doesn't apply (e.g. no UI for a library), write *"N/A — <one-line reason>"* rather than deleting the section.

**Scope.** Keep the spec at the system level. When a section starts to list implementation steps, you're specifying the implementation, not the system — push that detail into a follow-up implementation plan and reference it from the spec. The spec is the contract; the plan is the work-list.

## 6. After writing

Tell the user the path and give a one-sentence next step (e.g. "next step: review SPEC.md, then we can break it into a task list or start a Phase 1 plan"). Do not start coding. Do not auto-create issues, branches, or scaffolding. Stop.
