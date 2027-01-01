---
trigger: model_decision
description: Apply when drafting, editing, localizing, or preparing assets (copy, announcements, capsules, screenshots, trailers, trailer covers, GIFs, or localization JSON/CSV) for a Steam store page, Steam update announcement, or a Game Jam itch.io page.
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

## Steam Store Capsules & Trailer Covers

- **Never obscure the title logo:** Do not place a `DEMO` ribbon, green banner, or marketing badge over any part of the game title on any capsule or trailer cover (Steam rejects assets where an overlay obscures the title). Place `DEMO` or localized demo badges in a separate corner or below the logo with clear margin.
- **Gameplay trailer covers (`1920x1080` PNG/JPG):** Place the title logo in the upper band and any trailer label ribbon along the bottom edge so Steam's centered Play button overlay never covers the logo, faces, or copy. Check readability at `232x130` carousel thumbnail scale and `600x338` poster scale. Generate both localized covers (matching each trailer language) and a clean universal cover without a bottom text ribbon.

## Localized Steam Store Screenshots (`1920x1080`)

- **Frame-for-frame alignment across all languages:** Capture every store screenshot deterministically at `1920x1080` from the exact same simulation or UI frame across English and every supported language so unit positions, boss phases, cooldowns, and UI selections match identically and only the text changes.
- **Suppress locale-gated overlays in all captures (including English):** If a capture mode suppresses English-only elements (such as unlocalized overhead banter speech bubbles) for non-English locales, suppress them for English screenshot captures too so base English does not diverge visually from localized alternates.
- **Steamworks filename suffixes and slot-grouped staging:** Name localized alternates with Steamworks' exact language suffixes (`_spanish`, `_japanese`, `_brazilian`, `_russian`, `_schinese`, etc.) so Steam auto-detects each language on drop. Stage ready-to-upload screenshots **grouped by screenshot slot** (`by_slot/00_base_english/`, `by_slot/01_<shot>/`, `by_slot/02_<shot>/`, ...) alongside per-language folders. Grouping by slot lets the creator upload all localized alternates for one screenshot in a single drag-and-drop per slot instead of switching language folders for every file.
- **Visual cross-check before handoff:** Build and inspect a side-by-side contact sheet comparing English and the localized sets across every slot to verify identical framing, clean CJK/Cyrillic/Latin glyph rendering, and zero text overflow before handing files to the user.
- **No Steamworks Store Asset API:** Valve does not provide a Web API or `steamcmd` command for uploading store screenshots or capsules; keep staged upload folders flat, clearly numbered, and ready for drag-and-drop (or browser automation when requested).

## Demo Isolation, Localization JSON, GIFs & EULA

- **Strict Demo vs. Full store isolation:** Never include Full-only acts, bosses, endgame modes, trophy counts, or features in Demo screenshots, Demo GIFs, Demo trailers, or Demo store copy.
- **Store localization JSON & inline GIFs:** When translating Steam's exported store localization JSON (`storepage_*_all.json`), keep every `{STEAM_APP_IMAGE}` token intact across all languages so inline GIFs render in every locale. Use Steam's **Localized Image Groups** under **Upload Custom Images** if shipping per-language GIFs.
- **Standalone EULA:** Single-player games with no custom legal agreement do not require a custom EULA; select **My game does not include any End User License Agreements** on both the Full and Demo apps.

## Steam Update Announcements

- **Reuse artwork already stored on Steam:** Do not re-create announcement cover (`800x450`) or header (`1920x622`) images for an update announcement when usable artwork is already stored in the app's Steamworks media library. Generate new announcement images only when the user explicitly asks for new artwork or when no announcement artwork exists on Steam yet.
- **Localization CSV and field limits:** Provide the Steamworks Localization Import CSV (`language,body,subtitle,summary,title` matching Steam's exported template) alongside the HTML backup, keeping `title <= 80`, `subtitle <= 120`, and `summary <= 180` characters in every language.
## Empirical Store-Asset Validation (`game-checks.md` `009`–`014`)

Before finalizing Steam store assets or trailers, run these 6 viewer checks (mark unrun human tests `untested` rather than guessing):
- **5-second stranger capsule test (`009`):** Show the capsule for `5` seconds, hide it, and verify a viewer can state what the player actually does.
- **Muted silent-clip readability (`010`):** Mute a gameplay clip with captions hidden and pause on `3` frames to confirm player action and world effect remain visible together.
- **Trailer-to-playable promise timer (`011`):** Time a fresh save until the player performs the action in the trailer's opening shot; shorten long preambles that hide the hook.
- **Blind peer screenshot test (`012`):** Mix one unbranded screenshot with `4` genre peers and verify a distinctive visual cue makes your game recognizable.
- **Clip-to-demo tap count (`013`):** Follow a social clip on mobile to the store page or demo and cut extra link hops or hesitations.
- **Genre-fan pitch check (`014`):** Test the short pitch on `3` genre fans and verify their expectations match the core moment-to-moment verb.
