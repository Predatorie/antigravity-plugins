# {{PROJECT}} - Architecture

{{PROJECT}} is a {{STACK}} game. This doc sets the stack, structure, patterns and build
rules. When the code and this doc disagree, fix one of them in the same change. Once
real code exists, run `/architect-analysis` to refresh this starter stub with a
`file:line`-cited, adversarially audited architecture snapshot.

## Tech stack

- **Engine:** MonoGame, DesktopGL platform. One code base for Linux, Windows and
  macOS; publish a separate build per platform runtime identifier (RID), as
  `dotnet-game-builds.md` sets out.
- **Language:** C#, on the .NET version the MonoGame templates in use target. Pin the
  SDK in `global.json`.
- **Content:** the MonoGame Content Pipeline (`.mgcb`) for textures, fonts and effects.
  Audio follows `audio.md`.
- **Tests:** a separate test project (see `testing.md`).

## Build and platform rules

Before you build, package or publish, or when you look into a Defender warning or a
missing-assembly crash at start-up, read `~/.claude/skills/global/dotnet-game-builds.md`.

## Structure

- `src/{{PROJECT_ID}}/` - the game project: the `Game` class, scenes, systems.
- `src/{{PROJECT_ID}}.Core/` - game rules with no MonoGame types (combat, items, save data).
  Tests target this project, so most logic can run without a graphics device.
- `tests/{{PROJECT_ID}}.Tests/` - unit tests for `Core`.
- `{{DOCROOT}}/` - these docs.

## Patterns

- **Scenes.** One scene (title, game, inventory) is active at a time. A scene manager
  owns the scene stack and calls `Update` and `Draw` on the top scene.
- **Services, not singletons.** Make shared services (audio, input, save, settings) in
  one place at start-up and pass them in. Do not use static mutable state.
- **Data-driven content.** Items, enemies and loot tables live in data files, not in
  code. Code checks the data on load (see `error-handling.md`).
- **Input mapping.** Code reads actions ("Confirm", "Attack"), not keys. The map supports
  keyboard and controller, and the player can rebind it.
- **Fixed update.** Keep game rules on a fixed time step, so balance does not change with
  frame rate.
- **No allocation in the frame loop.** Reuse lists and buffers in `Update` and `Draw`.
- **Named values.** Fixed values are `const` or `static readonly` fields in the class
  that owns them. Tuning values live in the data files. Content asset names are
  constants in the system or scene that loads them. See `named-values.md`.

## Best practices

- Keep the `Game` class small: it wires services and runs the scene manager.
- Load content once per scene, and unload it when the scene ends.
- Use `SpriteBatch` with as few `Begin`/`End` pairs per frame as you can.
- Turn on nullable reference types and treat warnings as errors.

## Open items

- The .NET and MonoGame versions, set when the project is made.
- The save format (JSON or binary).
