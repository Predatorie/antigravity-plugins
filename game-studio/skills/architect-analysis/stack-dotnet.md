# .NET and C++ codebases

Stack reference for [`architect-analysis`](SKILL.md). Its steps say when to read each part.

## Detect

Recognizable code: `**/*.sln`, `**/*.csproj`, `**/*.vbproj`, `**/*.vcxproj`, and source files (`**/*.cs`, `**/*.vb`, `**/*.cpp`, `**/*.h`).

The stack is in the scope when a glob finds one of these files. The source files count toward the small-tree limit.

**Search excludes:** `.vs/`, and each `bin/` and `obj/` folder beside a project file.

## Inventory

- Solution files and the projects they reference; orphan projects not in any solution.
- Per project: TFM(s), output type, project references, package references (name + version), language. For `.vcxproj`: toolset, CLR support (C++/CLI or native), configurations.
- Candidate entry points: `Main`/`Program.cs`, WinForms/WPF startup, NETHook entry classes (types derived from `NetHook` / `NETHookMain`), DLL exports for native projects.
- External touchpoints spotted by grep: file I/O paths, network calls, registry access, P/Invoke declarations, Mastercam API namespaces in use.

## Section charters

1. **Projects & dependency graph** — every project, its TFM and role, who references whom (project and package refs), a text/mermaid dependency diagram, orphans and version skews.
2. **Layers & boundary violations** — the intended layering as evidenced by structure and naming (UI / domain / infra / interop), then concrete violations: references that cross the wrong way, UI types leaking into logic, interop bleeding upward. Violations need file:line.
3. **Patterns, idioms & tech stack** — DI style (or none), error-handling convention, async usage, disposal discipline, UI framework and patterns, config/settings approach, test framework. The section a new contributor reads to write code that matches.
4. **Entry points & data flow** — how each executable/hook starts, the main execution paths, where data enters and leaves (files, network, registry, database, Mastercam API), and the lifecycle of the significant in-memory state.
5. **Security & risk posture** — architectural posture only: trust boundaries, where untrusted input enters, secrets/credential handling, risky or outdated dependencies, unsafe surface (P/Invoke, file/registry/network access, process launching). This is not a CWE-by-CWE vulnerability scan — structural risk, not exploit hunting.
