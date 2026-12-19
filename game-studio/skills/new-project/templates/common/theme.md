# {{PROJECT}} - Theme

This doc owns the look of {{PROJECT}}: display, colors, fonts, frames, motion, feedback
cues and the item rarity colors. The spec points here for design direction. Change the
theme here, then in code.

A recorded value is locked. Add rows as the game grows. Change a row that has a value
only when the user asks for that change, and log it under Registered screens and changes.

## Baseline

Follow `~/.claude/skills/global/ui-design-direction.md`, column **Game UI**. It sets the
token, contrast, type, spacing, state and motion rules. In place of its Surfaces rule,
follow `~/.claude/skills/global/game-visual-direction.md`: light and material allowed,
the look of generated UI banned, readability first. This doc records only the
project's own values and its deviations from that baseline.

- Define every color, font, size and spacing value as a named token in one theme
  asset or style table, loaded at startup. Code reads tokens. A one-off value is a bug.
- HUDs can trade density for glanceability during play. Menus, settings and inventory
  screens follow the full baseline rules.

## Display

| Setting | Value |
| --- | --- |
| Reference resolution of the UI | |
| 3D render resolution, when it differs | |
| Scale mode (integer or smooth) | |
| Art style (pixel art, high-res 2D, 3D, or which part is which) | |
| Aspect ratios | 16:9, 16:10, 21:9 |
| Minimum font size at the reference resolution, and its rule | |
| Most effects at one time | |
| Most full-screen translucent layers | |

The last two rows are the UI budgets. A screen spec states its own use and stays inside
them.

## Item rarity colors

Item rarity uses the World of Warcraft quality colors. Use these exact values as tokens.

| Token | Rarity | Hex |
| --- | --- | --- |
| `rarity.poor` | Poor | `#9d9d9d` |
| `rarity.common` | Common | `#ffffff` |
| `rarity.uncommon` | Uncommon | `#1eff00` |
| `rarity.rare` | Rare | `#0070dd` |
| `rarity.epic` | Epic | `#a335ee` |
| `rarity.legendary` | Legendary | `#ff8000` |
| `rarity.artifact` | Artifact | `#e6cc80` |
| `rarity.heirloom` | Heirloom | `#00ccff` |

- Color must not be the only cue. Show the rarity name in the tooltip, and use a border
  or frame shape per tier, so colorblind players can tell the tiers apart.
- Check each rarity color against the background it sits on. Rare (`#0070dd`, about
  4.4:1 on black) and Epic (`#a335ee`, about 4.3:1 on black) are under 4.5:1 for body
  text on a dark background. Use them for names at large or bold sizes, or lighten them
  for small text and record that deviation below.
- Use the colors only. Do not copy Blizzard art, icons, fonts or UI frames
  (see `copyright_ip.md`).

## Project tokens

Fill these in when the art direction is set.

| Token | Value | Use |
| --- | --- | --- |
| `bg.0` - `bg.5` | | Background ramp, darkest first |
| `surface.primary` | | Panels: a `bg.*` step, its alpha and its material (flat or a texture) |
| `surface.elevated` | | Modals and tooltips, in the same form |
| `accent.interactive` | | Focus, selection, cursor |
| `accent.secondary` | | Progression, XP, currency, lore |
| `state.danger` / `state.warning` / `state.positive` / `state.info` | | Health and errors, warnings, buffs and success, neutral notices |
| `state.resource` | | Stamina, mana and other resources |
| `state.disabled` | | Disabled and locked |
| `text.primary` / `text.muted` | | Text, checked against the busiest background it sits on |
| `font.heading` | | Screen titles, banners, boss and area headers |
| `font.body` | | Descriptions, dialogue, tooltips |
| `font.numeric` | | Live counters (HP, timers, currency, score), with tabular figures |

| Scale | Values |
| --- | --- |
| Type scale (a name and a size for each step) | |
| Spacing scale, when it differs from the baseline | |
| Radius for each component class | |

## Frames and icons

One row per 9-slice frame. Corners keep their source size; the edges and the fill
stretch or tile.

| Frame | Border | Corner ornament | Inner padding | Fill |
| --- | --- | --- | --- | --- |
| | | | | |

| Icon rule | Value |
| --- | --- |
| Stroke weight | |
| Slot sizes and padding | |

- **Sharp, crisp, and optically aligned assets:** Ship UI, HUD, item, and status icons as square power-of-two RGBA textures (`128x128`, `256x256`, or `512x512`, or uniform integer cells for pixel art) with at least `6-8%` transparent border padding (never touching the outer canvas edge). Clear stray RGB in transparent pixels and pair with premultiplied alpha or importer alpha-border RGB dilation (`fix_alpha_border`) so filtering leaks no dark, white, or chroma halos. Center every icon on its opaque visual mass so sibling icons in rows and button grids share one baseline and visual weight. For smooth-scaled painted/vector UI, import downscaled icons with mipmaps, sample them with linear mipmap filtering in live viewports and offscreen capture targets (`SubViewport`s), and enable antialiasing on procedurally drawn shapes (pins, dots, badges). Deliberate integer-scaled pixel art uses nearest-neighbor point sampling with no mipmaps or antialiasing.

### Mandatory padding, margin, and breathing room (no exceptions)

Every screen, panel, HUD cluster, toast, badge, card, and modal uses these minimum spacing floors from the `4/8/12/16/24/32 px` scale at 1080p (scaled with resolution; never collapse padding below the floor to squeeze content in):

| Surface class | Min horizontal padding | Min vertical padding | Min gap / outer margin |
| --- | --- | --- | --- |
| Modals, ledgers, and full cards | `24 px` (`32 px` preferred) | `24 px` (`32 px` preferred) | `16 px` (`24 px` preferred) between sections |
| Standard cards and panels | `16 px` (`24 px` preferred) | `16 px` (`24 px` preferred) | `12 px` (`16 px` preferred) between sibling cards |
| Nested framed slots / trays | `12 px` (`16 px` preferred) | `12 px` (`16 px` preferred) | `12 px` (`16 px` preferred) between child and parent borders |
| HUD scrims and floating toasts | `16 px` (`24 px` preferred for display toasts) | `8 px` (`12 px` preferred for display toasts) | `12 px` (`16 px` preferred) between neighboring clusters |
| Compact status chips / micro-badges | `12 px` | `8 px` | `8 px` (`12 px` preferred) between sibling chips |

- Nested child and parent borders must never touch or sit within `< 8 px` of each other, and icons or uppercase display text must never graze a border.
- Prefer single-row metadata headers over stacked multi-line headers when stacking forces an unnecessary scrollbar on fixed-grid tabs.
- **Uniform left-to-right flow and zero dead space:** Lay out sibling cards and category panes uniformly left-to-right across all tabs and screens (never stacking single-column cards top-to-bottom on one tab while sibling tabs flow left-to-right). Size every card to its real content so empty whitespace never triggers an avoidable scrollbar.
- **Scrollbar gutter:** Reserve at least `16 px` right padding inside scrollable containers so right-aligned headers, labels, or badges never clip the scrollbar track or panel border. Always verify zero-scrollbar fit in the live gameplay state (with all active header or report lines shown).
- **Localized font parity:** Every localized heading font (Latin-Extended, Cyrillic, CJK) must match the source English heading font's optical cap height and line height at `100%`, `125%`, and `150%` text scales. Replace any font whose native metrics bloat localized headings instead of shipping oversized wrapped UI.

## Motion

A modal has one value for entry and one for exit.

| Token | Duration | Easing | Use |
| --- | --- | --- | --- |
| `motion.focus` | | | Focus move |
| `motion.modal` | in: / out: | in: / out: | Modal entry and exit |

## Effects

Each effect has a setting that turns it off or down.

| Effect | Trigger | Setting |
| --- | --- | --- |
| | | |

## Feedback cues

One row per UI action that the game has. SFX names come from the Sound list in
`audio.md`. A cue can be `none`. Rumble has an off setting.

| Action | SFX cue | Rumble weak / strong (0-1) | Duration (ms) |
| --- | --- | --- | --- |
| Focus move | | | |
| Confirm | | | |
| Back | | | |
| Tab switch | | | |
| Error or locked | | | |
| Equip | | | |

## Input prompts

Prompts follow the last input used. Glyph sets: those of the game's target platforms,
plus keyboard and mouse. An unknown pad gets the Xbox set.

| Action | Pad button (Xbox name) | Key or mouse |
| --- | --- | --- |
| | | |

## Deviations from the baseline

Record each one with the reason. An effect that `game-visual-direction.md` allows is not a
deviation: it gets its row under Effects. Its bans take no deviation.

| Rule | Deviation | Reason |
| --- | --- | --- |
| One accent | Two accents, one job each: `accent.interactive` and `accent.secondary` | Progression and currency need a color that never reads as focus |
| | | |

## Registered screens and changes

| Date | Screen or change | Spec | Added or changed here |
| --- | --- | --- | --- |
| | | | |
