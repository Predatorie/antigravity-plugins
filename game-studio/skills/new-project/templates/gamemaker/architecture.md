# {{PROJECT}} - Architecture

{{PROJECT}} is a {{STACK}} game targeting {{PLATFORMS}}. This doc sets the stack, structure, patterns and build
rules. When the code and this doc disagree, fix one of them in the same change.

## Tech stack

- **Engine:** GameMaker, on the LTS release in use. Record the IDE and runtime versions
  below, and change them only in a commit of their own.
- **Language:** GML (GameMaker Language): script functions, structs and constructors,
  and object events.
- **Data:** item, enemy and loot data in JSON files under Included Files (`datafiles/`),
  read at start-up with `json_parse`.
- **Tests:** a test room and a test framework (see `testing.md`).

## Build and platform rules

- Build from the command line with Igor, for both the VM and the YYC target. Record the
  exact commands below, so a session can build without the IDE.
- Igor exits 0 on some failures (an unknown command, for one). Read its log for errors;
  do not trust the exit code alone.
- On Linux, ship the AppImage that `Linux Package` makes. It carries its own libraries;
  the bare runner in the package zip needs old system libraries that many distros lack.
- Use two configurations, Debug and Release. Put the values that differ (log level,
  Steam start, the save prefix) in config macros (`#macro Debug:NAME value`), not in
  `if` checks spread through the code.
- GameMaker's file sandbox sets one save root for both configurations. Build every save,
  settings and log path through one function that adds the save prefix (`debug/` in
  Debug, empty in Release), so a Debug run never touches release files.

## Structure

On disk, GameMaker keeps one folder per asset under a folder per asset type
(`rooms/rm_title/`), with `datafiles/` for Included Files and `options/` for platform
settings. The `.yyp` file registers each asset. Add, rename and delete assets in the
IDE, not on disk, so the `.yyp` stays in step.

- `{{PROJECT_ID}}/{{PROJECT_ID}}.yyp` - the GameMaker project.
- Asset browser groups (virtual, not disk folders): `Rooms`, `Objects`, `Scripts`,
  `Sprites`, `Sounds`, `Fonts`, with a sub-group per system (`Scripts/Combat`,
  `Objects/UI`).
- The `Scripts/Core` group - game rules as plain functions and constructors, with no
  instance, room or draw calls (combat, items, save data). Tests target these, so most
  logic runs without a room.
- The `Scripts/Tests` group and `rm_tests` - the tests (see `testing.md`).
- `{{DOCROOT}}/` - these docs.

## Patterns

- **One boot object.** The first room creates one persistent controller object. It makes
  the shared services (audio, input, save, settings, log) once and keeps them as structs.
  Code reaches them through that controller, not through loose `global` variables.
- **Rooms as scenes.** One room is the title, one is the game, and so on. A room's
  controller object sets it up and cleans it up in its Room End event.
- **Logic in functions, not events.** Events call named functions. Keep a Step or Draw
  event to a few calls, so the rule inside can be tested alone.
- **Data-driven content.** Items, enemies and loot tables live in JSON data, not in code.
  Code checks the data on load (see `error-handling.md`).
- **Input mapping.** Code reads actions ("Confirm", "Attack"), not keys. The map supports
  keyboard and gamepad, and the player can rebind it.
- **Fixed game speed.** Set one game speed in Game Options and keep game rules on steps,
  not on `delta_time`, so balance does not change with frame rate.
- **Clean up what you create.** Each `ds_*` structure, surface, buffer and emitter has an
  owner that destroys it. Prefer arrays and structs, which the garbage collector frees.
- **Named values.** Fixed values are `#macro` constants or `enum` values, next to the
  functions that own them. Tuning values live in the JSON data. Code refers to an asset
  by its asset name, not by a string passed to `asset_get_index`. See `named-values.md`.

## Best practices

- Name assets with a type prefix: `spr_`, `obj_`, `rm_`, `snd_`, `fnt_`, `scr_`.
- Use `static` for a constructor's methods, so each instance does not copy them.
- Turn on the Feather type checks in the IDE, and fix each warning it shows.
- Keep `with` blocks short; prefer a direct call on the instance or struct.

## Open items

- The GameMaker IDE and runtime versions, set when the project is made.
- The Igor commands for VM and YYC run and package.
- The save format (JSON text or buffer).
- When the game ships on Steam: the one place that starts Steam, as
  `game-studio/rules/game-build-isolation.md` sets out. A Debug build never starts it, a
  Release build starts it only when `SteamAppId` or `SteamGameId` matches its app id,
  and a check proves both. Settle it before Steam work.
