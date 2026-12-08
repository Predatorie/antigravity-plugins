# {{PROJECT}} - Localization

{{PROJECT}} ships in English first. Build every text path so that a new language is a
data change, not a code change.

## Rules

- Do not put player-facing text in code, in object variables or in room instance code
  as literal text. GameMaker has no built-in translation system, so use one function
  (`loc("menu.start")`) that looks up a key in the string table of the current language.
- Store one string table per language as a JSON or CSV file in Included Files. Pick one
  format at the start and record it below. Load the table at start-up and when the
  player changes the language.
- Use placeholders, not string joins. Word order changes per language. Use the `{0}`
  placeholders of `string()` for this.
- Plurals differ per language. Use a key per plural form, chosen by a function per
  language.
- Text grows in translation: measure text with `string_width` and size boxes to it, and
  leave about 30% more width for each label.
- Fonts: a font asset holds only the glyph ranges set in its editor. Add the ranges each
  target language needs, or load a TTF at run time with `font_add`. Keep a fallback font
  for scripts the main font lacks.
- Let the player pick the language in settings. Default to `os_get_language()` when there
  is a table for it, otherwise English.

## Test

- Before each release, run with a pseudo-locale table (each string made longer and
  marked) to find hard-coded text and clipped labels.
- Run `/localize check` before each release and after each translation. It finds
  missing keys, changed placeholders, text over its max and missing plural forms.

## Open items

- Target languages after English: `/localize plan` picks them from Steam data and
  writes a Target languages section here.
- Right-to-left languages (Arabic, Hebrew): in scope or not. When they are, the text
  path needs bidirectional shaping, and each layout needs a right-to-left form.
- JSON or CSV string tables.
