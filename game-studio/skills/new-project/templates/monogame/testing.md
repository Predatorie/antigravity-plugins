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

## Rules

- All tests pass before each commit.
- Keep each assertion at its first strength. Do not weaken a test to make it pass.
