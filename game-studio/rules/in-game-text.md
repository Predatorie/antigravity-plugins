---
trigger: model_decision
description: Apply whenever adding or editing player-facing in-game text (strings tables, UI labels, dialogue, tutorials, coach marks, tooltips, notifications, item/lore text, or in-game error messages) in any game project.
---

## Humanize In-Game Player-Facing Text

Run the `/humanize` skill on all new or changed player-facing text used inside a game before you commit it. This applies to every game project:
- strings tables, UI labels, dialogue, tutorials, coach marks, tooltips, notifications, item/lore text, and in-game error messages.

Do **not** run `/humanize` on PR descriptions, PR comments, or technical docs not used inside the game (READMEs, architecture docs, changelogs, internal notes) unless explicitly asked. For non-game app UI text or store/patch copy, run `/humanize` only when requested or required by a project rule.

When scanning a strings file (JSON, CSV, RESX, PO, or YAML):
- Extract only the changed prose values and scan those so keys, `{placeholders}`, `%s`/`{0}` tokens, escape sequences, and markup stay untouched.
- Fix each tell. Report the scan result and each flagged item kept on purpose.
