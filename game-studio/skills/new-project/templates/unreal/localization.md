# {{PROJECT}} - Localization

{{PROJECT}} ships in English first. Build every text path so that a new language is a
data change, not a code change.

## Rules

- Use `FText` for every player-facing string, never `FString` or `FName`. Put text in
  String Tables, or in `LOCTEXT` / `NSLOCTEXT` in C++.
- Gather and compile translations with the Localization Dashboard.
- Use `FText::Format` with named arguments for placeholders and plurals. Do not join
  strings.
- Text grows in translation: let UMG widgets size to content, and leave about 30% more
  width for each label.
- Fonts: use composite fonts with fallback fonts for scripts the main font lacks.
- Let the player pick the language in settings. Default to the OS language when there
  is a translation for it, otherwise English.

## Test

- Use a debug culture or pseudo-localized text before each release, to find hard-coded
  text and clipped labels.
- Run `/localize check` before each release and after each translation. It finds
  missing keys, changed placeholders, text over its max and missing plural forms.

## Open items

- Target languages after English: `/localize plan` picks them from Steam data and
  writes a Target languages section here.
- Right-to-left languages (Arabic, Hebrew): in scope or not. When they are, the text
  path needs bidirectional shaping, and each layout needs a right-to-left form.
