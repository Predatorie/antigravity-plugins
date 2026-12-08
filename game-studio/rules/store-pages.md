---
trigger: model_decision
description: Apply when drafting or editing Steam store page copy or Game Jam itch.io page copy.
---

## Store Page Copy Goes in an HTML File

**Platform rule:** full desktop games target **Steam only** — never plan, mention, or create an itch.io page for a regular game. **itch.io is for Game Jam projects only.**

When adding or editing a Steam store page or an itch.io page (for a Game Jam project), write the text for the store's form in an HTML file so formatting pastes cleanly into the store's editor.
- **File:** one HTML file beside the notes doc (`doc/store_page.html` for Steam, `doc/itch_page.html` for itch.io).
- **One owner:** the HTML file holds the copy; the `.md` holds art, screenshot, and check notes.
- **One labelled `div` per field**, in the order of the store's form. Plain-text fields hold text only.
- **Paste source, not UI:** inside a `div`, use only `h2`, `p`, `br`, `b`, `i`, `u`, `ul`, `ol`, `li` (and `a` on itch.io) in browser default style.
- **Steam:** no external links in descriptions.
- **`humanize` skill:** scan the text of the fields without the HTML tags.

Report the file's full path when the copy is ready.
