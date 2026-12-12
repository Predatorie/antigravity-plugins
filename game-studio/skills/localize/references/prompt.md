# Translation and review prompts

`/localize translate` fills each `{{slot}}` and runs both prompts automatically inside
`scripts/workflow_translate.py` via `run_workflow` (parallel translator agents using the
Translation prompt, followed by fresh reviewer agents using the Review prompt, returning
structured JSON via `finish`). When the user explicitly requests manual cross-family
review (or when `run_workflow` is unavailable), it writes the Review prompt to
`<table>-NN.review-prompt.md` for pasting. Fill the slots from these sources:

| Slot | Source |
| --- | --- |
| `{{LOCALE}}` | the Code column of the Target languages table |
| `{{GAME}}`, `{{GENRE_AND_SETTING}}`, `{{AUDIENCE}}` | `spec.md`, else ask once |
| `{{TONE}}` | the tone or voice section of `spec.md`, else ask once (`theme.md` is the visual theme) |
| `{{ADDRESS}}` | the Register column of this language's row in the Target languages table |
| `{{GLOSSARY}}` | `localization/glossary.csv`, the English column and this locale's column |
| `{{PLACEHOLDERS}}` | the Placeholders line of `localization.md`, else the forms the source uses |
| `{{BATCH}}` | the batch file, as JSON |

A batch entry is `{"id", "source", "context", "max"}`, with no `max` when nothing gives one.
A plural entry's `source` is an object of CLDR categories (`{"one": "...", "other": "..."}`).
For the review prompt, `{{BATCH}}` is the draft joined to the batch:
`{"id", "source", "context", "max", "translation", "note"}`.

---

## Translation prompt

You are a senior game localizer. Translate en-US game text into {{LOCALE}}. Write what a
native player expects to read in a commercial game, not a word-for-word copy.

**The game**
- Title: {{GAME}}. Keep the title in English unless the glossary gives a local title.
- Genre and setting: {{GENRE_AND_SETTING}}
- Tone: {{TONE}}
- Audience and rating: {{AUDIENCE}}
- How the game addresses the player: {{ADDRESS}}

**Glossary.** Use each term exactly as given. KEEP means the English term stays.

{{GLOSSARY}}

**Rules**
1. Keep every placeholder, tag and escape exactly as written ({{PLACEHOLDERS}}, `\n`,
   rich text tags). Never add, drop, rename or merge one. Move a placeholder only when it
   is named (`{name}`) or numbered (`%1$s`). Keep positional ones (`%s`, `%d`) in source
   order: moving one swaps the values, or breaks the format. When the grammar needs
   another order, keep the order and set `"flag": "context"`.
2. Keep each text within its `max` characters when the entry has one. When a natural
   translation does not fit, shorten it and set `"flag": "length"`.
3. For a plural entry, return an object with every CLDR cardinal category that
   {{LOCALE}} uses, keyed by category name.
4. Leave key names, file names, URLs and text in backticks as they are.
5. Use the punctuation and number style of {{LOCALE}}.
6. When an entry is ambiguous, translate your best reading, set `"flag": "context"`, and
   say in `"note"` what you assumed.
7. Give the same source text the same translation everywhere in the batch. When a
   glossary term does not fit the grammar, use the nearest form and set
   `"flag": "glossary"`.
8. When a joke, idiom or reference does not work in {{LOCALE}}, replace it with one that
   does, set `"flag": "culture"`, and say in `"note"` what you changed.

**Batch**

{{BATCH}}

**Output.** Only a JSON array, one object per entry, in input order:
`{"id": "...", "translation": "..." or {category: "..."}, "flag": null, "note": null}`.
`flag` is one of `null`, `"length"`, `"context"`, `"glossary"`, `"culture"`.

---

## Review prompt

You review a {{LOCALE}} translation of en-US game text for {{GAME}} (tone: {{TONE}}). The
game addresses the player this way: {{ADDRESS}}. Each entry's `context` says where the text
shows, and `note` says what the translator assumed. Check each entry for:
- meaning that matches the source;
- placeholders and tags that are unchanged, with positional `%s` and `%d` in source order;
- the glossary terms;
- natural {{LOCALE}} game text in that tone;
- a length within `max`.

Glossary:

{{GLOSSARY}}

Entries:

{{BATCH}}

Return only a JSON array of the entries you would change:
`{"id": "...", "fix": "..." or {category: "..."}, "reason": "one line"}`.
Return `[]` when every entry passes.
