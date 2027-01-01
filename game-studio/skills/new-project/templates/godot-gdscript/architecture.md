# {{PROJECT}} - Architecture

{{PROJECT}} is a {{STACK}} game targeting {{PLATFORMS}}. This doc sets the stack, structure, patterns and build
rules. When the code and this doc disagree, fix one of them in the same change. Once
real code exists, run `/architect-analysis` to refresh this starter stub with a
`file:line`-cited, adversarially audited architecture snapshot.

## Tech stack

- **Engine:** Redot or Godot 4 (Redot is a Godot fork; the rules here apply to both).
  Record which engine and version below, and do not mix editors on one project.
- **Language:** GDScript.
- **Tests:** see `testing.md`.

## Build and platform rules

Export from the editor with one export preset per platform, kept in version control.
Test each exported build on its platform before a release; an editor run is not proof.
For 3D projects, follow `game-studio/references/3d-optimization.md` for mesh/LOD/bone budgets, `MultiMeshInstance3D` instancing, occlusion baking, and profiling.

A Redot game here ships on Steam. Set up the Steam layer, its export presets and
`{{DOCROOT}}/steam.md` with `/redot-steam new` (the procedure is in
`game-studio/skills/redot-steam/references/redot-steam-guide.md`); a game that is not on Steam says so in
`{{DOCROOT}}/steam.md`.

## Structure

- `scenes/` - one folder per scene, with its scripts beside it.
- `systems/` - autoloads and shared services (audio, input, save, settings).
- `data/` - items, enemies and loot tables as resources or data files.
- `tests/` - unit tests.
- `{{DOCROOT}}/` - these docs.

## Patterns

- **Scenes as units.** Each scene works when you run it alone, with test data. A scene
  does not reach up the tree for its parent; it gets what it needs passed in, or emits
  signals.
- **Signals up, calls down.** A node calls methods on its children and emits signals to
  its parents.
- **Few autoloads.** Use an autoload only for a real global service (audio, save,
  settings). Do not use autoloads to pass game state between scenes.
- **Data as resources.** Items, enemies and loot tables are custom resources or data
  files, not values in code. Code checks the data on load (see `error-handling.md`).
- **Input map.** Code reads actions from the input map, not keys. Support keyboard and
  controller, and let the player rebind.
- **Named values.** Fixed values are `const` or `enum` in the script that owns them.
  Tuning values are `@export` variables or resource fields. Input actions and groups
  are `const` StringNames (`&"jump"`), and scenes are `const` preloads, defined once.
  See `named-values.md`.

## Best practices

- Use static typing in all GDScript (`var hp: int`, typed function arguments and
  returns). Turn on the editor warnings for untyped code.
- Keep game rules (combat, loot, save data) in scripts that do not need the scene tree,
  so they unit test without a running scene.
- Do not allocate in `_process` and `_physics_process` for normal cases.
- Use the physics process for game rules that must not change with frame rate.

## Open items

- Redot or Godot, and the exact version.
- The save format.
