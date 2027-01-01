# {{PROJECT}} - Testing

Tests in {{PROJECT}} catch a real regression or they do not exist. Do not write tests
that restate the code, test the engine itself, or check trivial accessors.

## Unit tests

- **Framework:** the Automation framework (Automation Spec or simple automation tests)
  in C++.
- **Target:** game rules - combat math, loot rolls, inventory, save and load, data
  checks.
- **Coverage:** cover every rule that changes game state. A bug fix adds the test that
  would have caught it.
- **Random numbers:** pass the random stream in, so a test can fix the seed.
- **Saves:** test that each save version loads, and that a bad file gives the error
  `error-handling.md` sets.

## Functional tests

- Use functional tests in a test level for behavior that needs the world: a level
  loads, an actor spawns, a menu moves to the next screen.
- Keep them few and fast. Do not test feel or visuals here.

## Checklist for each release

Play these screens in a packaged build, at 1080p and 4K, with keyboard and with
controller.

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

- All tests pass before each commit. Run them from the command line, not only in the
  editor.
- Keep each assertion at its first strength. Do not weaken a test to make it pass.
