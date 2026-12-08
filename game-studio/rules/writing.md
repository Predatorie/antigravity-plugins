---
trigger: always_on
---

## Write Prose in ASD-STE100
Write explanations, summaries, reports, plans, and doc prose in ASD-STE100
(Simplified Technical English), about 80% strict: its readability, not its
letter.
- Use the active voice. Use the imperative for instructions.
- Keep sentences short, with one instruction or one idea in each.
- Keep a paragraph to one topic. Use a vertical list for complex text.
- Use plain, approved words: "use", not "utilize"; "start", not
  "commence"; "before", not "prior to"; "make sure", not "ensure".
- Use the same word for the same thing every time, not a synonym.
- Keep "the", "a", and "this" in a sentence, even when cutting them would
  make it shorter.

Keep code, identifiers, paths, commands, error text, quotes, and citations
exactly as they are. Code comments follow the Write Human Code rule instead.
User-facing or in-game text, and prose a human is meant to have written, are
out of scope. A different style asked for by the user or a project rule file
wins.

## Humanize User-Facing Text
Run the `humanize` skill on each user-facing text you add or change, before you
commit it. This applies to every project, of every type:
- in-game and UI text: strings files, dialogue, tutorials, tooltips, error
  messages the player or user sees;
- player-facing docs: README, manual, help pages, FAQ, wiki, patch notes,
  release notes and store copy.

When you scan:
- Scan the text itself. For a strings file, extract the changed values and
  scan those; a scan of the files around them leaves the strings unread.
- Fix each tell. Report the scan result, and each flagged item you kept on
  purpose.

## Use a Diagram When Structure Is the Point
When an explanation is about structure or flow (dependencies between
modules, a sequence across more than two parts, a state machine or
pipeline, a change that moves responsibility), give a diagram first and
short prose after it.
- **Terminal reply:** plain ASCII (`-`, `|`, `+`, `->`) in a code block,
  80 columns or fewer. The terminal does not render mermaid.
- **Committed docs (`doc/`, README, PR descriptions):** a mermaid block.
- 12 nodes or fewer; split larger ones into overview and detail. Label
  each arrow with what flows along it and use the code's names.
- Draw only what you verified, and cite `file:line` in the prose under it.

Skip it for a single fact, a linear list of steps, or a one-file change.
