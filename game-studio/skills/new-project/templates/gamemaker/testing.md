# {{PROJECT}} - Testing

Tests in {{PROJECT}} catch a real regression or they do not exist. Do not write tests
that restate the code, test the engine itself, or check trivial accessors.

## Unit tests

- **Framework:** GameMaker has no built-in test framework. Pick a GML test library at
  the start, or a small assert script of your own, and record the choice below.
- **Runner:** a test room `rm_tests` runs every test, writes the results to a file and
  ends the game with a non-zero exit code when one fails. Start it with a command-line
  parameter (read with `parameter_string`), and only in the Debug configuration (a
  config macro), so a release build never runs it.
- **Target:** game rules in the `Scripts/Core` group - combat math, loot rolls,
  inventory, save and load, data checks.
- **Coverage:** cover every rule that changes game state. A bug fix adds the test that
  would have caught it.
- **Random numbers:** pass a seeded random source in, or call `random_set_seed` in the
  test, so a test can fix the result.
- **Saves:** test that each save version loads, and that a bad file gives the error
  `error-handling.md` sets.

## Room and UI tests

- Test a room's controller alone: start it with test data and check its state.
- Test drawing and feel by hand: each release, play the screens in the checklist below
  at 1080p and 4K, with keyboard and with gamepad, from a packaged build.
- Play each release check on both the VM and the YYC build. YYC compiles GML to C++,
  and a bug can show in one target only.

## Checklist for each release

| Screen | Keyboard | Gamepad | 1080p | 4K |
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

- All tests pass before each commit. Run them from the command line with Igor, not only
  in the IDE.
- Keep each assertion at its first strength. Do not weaken a test to make it pass.

## Open items

- The test library, and the Igor command line that runs `rm_tests`.
- Not verified: how the test room passes its exit code back through Igor. Until one
  deliberately failing test makes the Igor run fail, a green run proves nothing: also
  read the results file the test room writes.
