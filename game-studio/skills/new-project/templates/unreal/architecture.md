# {{PROJECT}} - Architecture

{{PROJECT}} is a {{STACK}} game targeting {{PLATFORMS}}. This doc sets the stack, structure, patterns and build
rules. When the code and this doc disagree, fix one of them in the same change. Once
real code exists, run `/architect-analysis` to refresh this starter stub with a
`file:line`-cited, adversarially audited architecture snapshot.

## Tech stack

- **Engine:** Unreal Engine 5. Record the exact version below. Every machine uses the
  same engine version.
- **Language:** C++ for systems and game rules; Blueprints for content and tuning.
- **Tests:** the Automation framework (see `testing.md`).

## Build and platform rules

- Package release builds from the command line with one script, so each build is the
  same. Test each package on its platform; a play-in-editor run is not proof.
- Follow `game-studio/references/3d-optimization.md` for skeletal mesh/bone budgets, texture baking/atlasing, HISM instancing, and p99 profiling (accounting for Nanite on static opaque meshes).
- Use Git LFS for `.uasset` and `.umap` files and other large binaries. Keep `Binaries/`,
  `Intermediate/`, `Saved/` and `DerivedDataCache/` out of git.

## Structure

- `Source/{{PROJECT_ID}}/` - the game module.
- Put game rules that do not need the world (combat math, loot, save data) in plain C++
  classes or their own module, so they test without a running level.
- `Content/{{PROJECT_ID}}/` - project content, kept apart from marketplace and plugin
  content.

## Patterns

- **C++ base, Blueprint child.** Write the system in C++ and expose what designers tune.
  Blueprints hold content and tuning, not core rules.
- **Data assets and tables.** Items, enemies and loot tables live in Data Assets or Data
  Tables. Code checks the data on load (see `error-handling.md`).
- **Gameplay framework.** Use the engine's GameMode, GameState, PlayerController and
  PlayerState for the jobs they are made for. Do not put game rules in the Level
  Blueprint.
- **Subsystems for services.** Use subsystems for global services (save, settings,
  audio), not static state.
- **Enhanced Input.** Code reads input actions, not keys. Support keyboard and
  controller, and let the player rebind.
- **Named values.** Fixed values are `constexpr` or `static const` members of the class
  that owns them. Tuning values are `UPROPERTY(EditDefaultsOnly)` fields or Data Asset
  fields. Tags are Gameplay Tags, declared once in C++. Other names are
  `static const FName` values at file scope in the `.cpp` that uses them. See
  `named-values.md`.

## Best practices

- Turn off Tick on actors and components that do not need it.
- Use soft references for large assets that are not always needed, to keep load and
  memory small.
- Mark `UPROPERTY` references to objects, so garbage collection does not free them.

## Open items

- The exact Unreal Engine version.
- The save format.
