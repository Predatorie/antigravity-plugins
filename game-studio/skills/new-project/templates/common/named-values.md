# {{PROJECT}} - Named Values

{{PROJECT}} has no magic numbers and no magic strings. Each value in code that has a
meaning has a name, and it is defined in one place. Every reader reads that one place.
`architecture.md` says how {{STACK}} does this.

## What counts

- **Magic number:** a number literal in logic whose meaning the reader must guess. For
  example `speed * 1.35`, `if (hp < 20)` or `wait(0.4)`.
- **Magic string:** a string literal that code matches against or looks up. For example
  an input action, a scene or asset path, a tag, a group, an animation or state name,
  an event or signal name, a save key, a shader parameter or a file name.

These literals are not magic, and can stay in code:
- `0`, `1` and `-1` used as "none", "one", "first", a step or a sign.
- A literal in a test that is the input or the expected result of that test.
- A literal that is the name's own definition, in the one place that defines it.
- A log or exception message, a format string, a command-line flag or a regex, in the
  one place that uses it. Player-facing text is not on this list (see `localization.md`).

## Where each value lives

| Kind of value | Owner |
| --- | --- |
| Tuning: balance, speeds, timings, costs, drop rates | Data that a designer can change without a code change (see `architecture.md`) |
| Content: items, enemies, loot tables | Data files (see `architecture.md`) |
| Fixed fact: buffer size, save format version, layer or channel number | A named constant in the code that owns its meaning |
| Engine name: input action, scene, tag, animation parameter, node path | A named constant or a typed engine reference, defined once |
| Player-facing text | Translation keys (see `localization.md`) |
| Color, font, size, spacing | Theme tokens (see `theme.md`) |

## Rules

1. **Name the meaning and the unit.** `RespawnDelaySeconds`, `MaxStackSize`,
   `JumpHeightPx`, not `Delay`, `Max` or `Value2`.
2. **Define it once.** When two places need the same value, both read the one name.
   A copy of a value is a bug that waits for the first change.
3. **Put it with its owner.** A constant lives in the class or module whose rule it is.
   Do not collect every constant of the game in one file.
4. **Derive, do not repeat.** When a value follows from another (a half width, a frame
   count from a duration), compute it from the name.
5. **Fix a magic value you touch.** When a change edits a line with a magic value,
   name the value in the same change.

## Check

Code review checks each diff against these rules. A literal that is magic under "What
counts" and is not on the list of literals that can stay is a finding.
