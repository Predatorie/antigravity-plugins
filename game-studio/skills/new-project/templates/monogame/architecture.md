# {{PROJECT}} - Architecture

{{PROJECT}} is a {{STACK}} game targeting {{PLATFORMS}}. This doc sets the stack, structure,
layer boundaries, patterns, and build rules. When the code and this doc disagree, fix one of
them in the same change. Once real code exists, run `/architect-analysis` to refresh this
starter stub with a `file:line`-cited, adversarially audited architecture snapshot.

## Tech stack

- **Engine:** MonoGame, DesktopGL platform. One codebase targeting {{PLATFORMS}}; publish a
  separate build per target runtime identifier (RID), following `game-build-isolation.md`.
- **Language:** C#, on the .NET version the MonoGame templates target. Pin the SDK in
  `global.json`, centralize shared compiler settings (`TargetFramework`, `Nullable`,
  `ImplicitUsings`, `TreatWarningsAsErrors`, `LangVersion`, and `RestorePackagesWithLockFile`)
  in `Directory.Build.props`, commit `packages.lock.json` for `--locked-mode` restores, and
  set `<RollForward>Minor</RollForward>` on the game project.
- **Content:** Runtime PNG art/sprites/UI under `assets/` plus HLSL shaders compiled via
  `build/GameShaders.targets` and a repo-local `.config/dotnet-tools.json` (`dotnet-mgfxc`),
  or the MonoGame Content Pipeline (`.mgcb`). Keep every shipped runtime asset under a
  declared shipping root (`assets/`, `data/`, or `content/`); never ship runtime copies
  directly from `{{DOCROOT}}/`. Audio follows `audio.md`.
- **Tooling:** Pin Python asset/build script dependencies in `tools/requirements-dev.txt`
  and resolve external tools (`ASEPRITE`, `mgfxc`) from environment variables, repo-local
  tool manifests, or `PATH` (never machine-local paths).
- **Tests:** A separate xUnit test project (see `testing.md`), including an automated
  Core namespace-cycle gate and release/demo binary metadata checks when shipping a Demo.

## Build and platform rules

Before you build, package, or publish, follow `game-build-isolation.md` and
`engineering-standards.md`.

- Isolate `IntermediateOutputPath` and `OutputPath` per build variant using consistent
  lowercase variant names (`-p:ShipVariant=demo`), and strip variant properties from helper
  build-tool `ProjectReference`s (such as `PackAudio`).
- Guard every MSBuild `<Exec>` call with an `<Error>` check rejecting shell metacharacters,
  and pass environment variables via `<Exec EnvironmentVariables="...">` instead of shell
  prefixes.
- When shipping a Demo, gate Full-only Core enums, schemas, asset keys, and behaviors behind
  `#if !DEMO` (and test hooks behind `#if DEBUG`), and verify via `PEReader` tests that zero
  Full-only symbols or debug hooks compile into Release Demo assemblies.

## Structure

- `src/{{PROJECT_ID}}/` - the game host: composition root (`Game`), scenes, UI, Fx, audio,
  input, profile/save coordinators, platform adapters (e.g., Steamworks bridge, external URL
  launcher), and symlink-contained asset/texture loaders.
- `src/{{PROJECT_ID}}.Core/` - pure C# game rules with no MonoGame types, no `Process.Start`,
  no direct `Environment.GetEnvironmentVariable` reads, and zero namespace cycles (enforced
  by an automated cycle test).
- `tests/{{PROJECT_ID}}.Tests/` - unit, UI state-machine, architecture cycle, security, and
  Demo/Release contract tests.
- `{{DOCROOT}}/` - project docs (never copied into shipped runtime content).

## Patterns

- **Scenes.** One scene (title, game, inventory) is active at a time. A scene manager owns
  the scene stack and calls `Update` and `Draw` on the top scene.
- **Services, not singletons.** Create shared services (logger, audio, input, save,
  settings, run-save coordinator) in one place at start-up and pass them in. Do not use
  static mutable state.
- **Acyclic layers and focused collaborators.** Keep `UI` free of imports from `Scenes`,
  `Audio`, or `Platform`. Keep `Core` namespaces acyclic. Split large simulation engines and
  gameplay scenes into focused collaborators early instead of growing multi-thousand-line
  monoliths.
- **Data-driven content.** Items, enemies, and loot tables live in data files, not in code.
  Load them through symlink-safe, single-open bounded readers (see `error-handling.md`).
- **Input mapping.** Code reads actions ("Confirm", "Attack"), not keys. The map supports
  keyboard and controller, and the player can rebind it.
- **Fixed update.** Keep game rules on a fixed time step, so balance does not change with
  frame rate.
- **No allocation in the frame loop.** Reuse lists and buffers in `Update` and `Draw`.
- **Named values.** Fixed values are `const` or `static readonly` fields in the class that
  owns them. Tuning values live in data files. Content asset names are constants in the
  system or scene that loads them. See `named-values.md`.

## Best practices

- Keep the `Game` class small: it wires services and runs the scene manager.
- Load content once per scene through symlink-contained safe asset/texture loaders, and
  unload and null GPU textures when the scene ends.
- Use `SpriteBatch` with as few `Begin`/`End` pairs per frame as you can.
- Turn on nullable reference types and treat warnings as errors.

## Open items

- The .NET and MonoGame versions, set when the project is made.
- The save format (JSON or binary) and HKDF-SHA256 signing domains for saves vs data manifests.
