# {{PROJECT}} - Localization

{{PROJECT}} ships in English first. Build every text path so that a new language is a
data change, not a code change.

## Rules

- Do not put player-facing text in code. Each string has a key in a string table.
- Store the tables as `.resx` resource files (`Strings.resx`, `Strings.de.resx`), or as
  one JSON file per language. Pick one at the start and record it below.
- Use named placeholders (`{item} x{count}`), not string joins. Word order changes per
  language.
- Plurals differ per language. Use a key per plural form, or a plural rule library.
- Format numbers and dates with the player's culture.
- Text grows in translation: leave about 30% more width in UI for each label.
- Fonts: a MonoGame `SpriteFont` holds only the characters you put in its range. Add
  the ranges each language needs to the `.spritefont` file, or use a runtime font
  library for large sets (for example CJK).
- Let the player pick the language in settings. Default to the OS language when there
  is a table for it, otherwise English.

## Test

- A pseudo-locale (text made longer and with accented letters) shows hard-coded text
  and clipped labels. Run it before each release.
- Run `/localize check` before each release and after each translation. It finds
  missing keys, changed placeholders, text over its max and missing plural forms.

## Open items

- Target languages after English: `/localize plan` picks them from Steam data and
  writes a Target languages section here.
- Right-to-left languages (Arabic, Hebrew): in scope or not. When they are, the text
  path needs bidirectional shaping, and each layout needs a right-to-left form.
- `.resx` or JSON tables.
