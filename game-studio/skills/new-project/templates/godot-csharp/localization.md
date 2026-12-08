# {{PROJECT}} - Localization

{{PROJECT}} ships in English first. Build every text path so that a new language is a
data change, not a code change.

## Rules

- Do not put player-facing text in code or in scenes as literal text. Use translation
  keys and the engine's translation system (`tr()`, and the auto-translate of Control
  nodes).
- Store translations as CSV or gettext `.po` files, imported in Project Settings. Pick
  one at the start and record it below.
- Use named placeholders, not string joins. Word order changes per language.
- Plurals differ per language. Use the plural support of gettext, or a key per form.
- Text grows in translation: let Control nodes size to content, and leave about 30%
  more width for each label.
- Fonts: pick fonts that cover the target languages, and set fallback fonts in the theme
  for scripts the main font lacks.
- Let the player pick the language in settings. Default to the OS language when there
  is a translation for it, otherwise English.

## Test

- Run the engine's pseudolocalization before each release, to find hard-coded text and
  clipped labels.
- Run `/localize check` before each release and after each translation. It finds
  missing keys, changed placeholders, text over its max and missing plural forms.

## Open items

- Target languages after English: `/localize plan` picks them from Steam data and
  writes a Target languages section here.
- Right-to-left languages (Arabic, Hebrew): in scope or not. When they are, the text
  path needs bidirectional shaping, and each layout needs a right-to-left form.
- CSV or `.po` files.
