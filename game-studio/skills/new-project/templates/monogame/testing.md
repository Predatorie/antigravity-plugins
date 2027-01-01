# {{PROJECT}} - Testing

Tests in {{PROJECT}} catch a real regression or they do not exist. Do not write tests
that restate the code, test MonoGame itself, or check trivial accessors.

## Unit tests

- **Framework:** xUnit, in `tests/{{PROJECT_ID}}.Tests/`, run with `dotnet test`.
- **Target:** `{{PROJECT_ID}}.Core` - combat math, loot rolls, inventory, save and load,
  data checks. These have no MonoGame types, so they run without a graphics device.
- **Coverage:** cover every rule in `Core` that changes game state. A bug fix adds the
  test that would have caught it.
- **Random numbers:** pass the random source in, so a test can fix the seed.
- **Saves:** test that each save version loads, and that a bad file gives the error
  `error-handling.md` sets.

## UI and scene tests

- Keep UI logic (menu state, inventory screen rules) in classes that do not draw, and
  unit test them.
- Test drawing by hand: each release, play the screens in the checklist below at 1080p
  and 4K, with keyboard and with controller.

## Checklist for each release

| Screen | Keyboard | Controller | 1080p | 4K |
| --- | --- | --- | --- | --- |
| Title | | | | |
| Settings | | | | |
| Game HUD | | | | |
| Inventory | | | | |

## Game technical & tooling invariants

Before a playable milestone or release, verify the applicable game checks from
`game-studio/references/game-checks.md` (Stage 2) and mark any inapplicable item `N/A`
or `untested`:
- **Saves (`019`, `020`):** saving succeeds with network/telemetry offline; previous save versions load or fall back safely.
- **Simulation (`024`, `025`, `026`):** deterministic seed replay (if procedural), frame-rate-independent physics parity (`30`/`60`/`144+` fps), and no fast-projectile wall tunneling.
- **Runtime & input (`021`, `022`, `023`):** busiest scene profiled on minimum spec (p99/1% low), input survives device hot-swap, and clean-machine build passes.
- **Tuning & debug (`047`, `050`):** balance data tunes without rebuilding code; dev-only active-frame hitbox/hurtbox overlay toggles cleanly.

## Rules

- All tests pass before each commit.
- Keep each assertion at its first strength. Do not weaken a test to make it pass.
