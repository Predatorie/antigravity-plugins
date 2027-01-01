---
name: aaa-game-director
description: Production game design spec at AAA depth, written to doc/design/<topic>.md (design mode), or a pass that captures a built game, reviews it as a studio team, builds the changes and gates them on measured checks and the user's sign-off (pass mode; formerly /aaa-game-design-director). Use when raising a built game's look, juice and sound to AAA level, or when designing or reviewing a game's core loop, engagement and replayability hooks (defeat screens, reward loops, choices, risk/reward), its art direction or art bible, its juice and game feel, its sound design and music, its mechanics and systems in any genre (action, turn-based, horror, deduction, management, puzzle), enemy AI and encounters, level or play-space layout and pacing, a HUD/menu UI pass, a single game screen, or the game's UI theme (theme.md), and for the theme, framework and screen stages of /new-project. Does NOT trigger for combat balance numbers (combat-balance), or for UI in a non-game application (ui-design-direction.md covers that alone).
---

# AAA Game Director

## Mode

Read the first word of the args:
- `design`: drop the word and run design mode (below) with the rest of the
  args.
- `pass`: run pass mode, [`pass.md`](pass.md), on the built game.
- Any other first word: the args are a design brief. Run design mode.
- No args: pick the mode from the project. When an engine project from
  step 1 exists and builds, run pass mode; otherwise run design mode. Start
  the reply with the mode and why, for example "No engine project found:
  design mode." or "The game builds: pass mode."

## Design mode

Turn a game concept, mechanics overview, level outline or UI draft into a
production-ready technical spec. The bar is the best shipped work of the
game's genre. For action that is Doom Eternal, Elden Ring, Destiny 2,
Cyberpunk 2077 and Marvel's Spider-Man 2.

## Steps

1. **Read the input.** Take the concept, outline or draft from the prompt or
   from files the user names. Detect the engine from the repo to choose the
   code format for the deliverables:
   - Redot / Godot (`project.godot`, which wins over a `*.csproj` beside
     it): GDScript, or C# when the project has a `*.csproj`, and Control
     scene trees with `Theme` resources.
   - MonoGame / other .NET: C# classes.
   - Unreal (`*.uproject`): C++ and UMG/Slate trees.
   - GameMaker (`*.yyp`): GML objects and scripts, and UI layers or
     draw-event UI.
   - Defold (`game.project`): Lua scripts and GUI scenes (`.gui`).
   - Browser (a `package.json` whose served page draws the game on a canvas,
     WebGL or WebGPU): TypeScript or JavaScript in the project's framework.
   - No engine project yet: the stack that the project's `spec.md` or
     `architecture.md` names. Use engine-neutral pseudocode only when no doc
     names a stack.

   Then choose the output:
   - One named screen, a combat HUD included: a screen spec.
   - The theme only: edit `theme.md` as step 5 says, and write no spec file.
   - Every other request, a UI pass across several screens included: the
     framework.

   Then find what exists. Search the project's docs, data files and code
   for the screen, the system or the whole game that the request names.
   When a project file specifies the subject, or code builds it, read
   [`built-game.md`](built-game.md): the spec is then an audit of what
   exists. Two files are the input of a design, and do not make the run an
   audit: the project's `spec.md`, and the framework spec when the request
   is the screen spec of one of its screens. That screen spec owns the
   detail of the screen, and takes the whole-game rules from the framework.
2. **Load the UI direction.** Before you write UI (section 4 of the
   framework, a screen spec or the theme), read:
   - `game-studio/references/ui-design-direction.md`. Its tokens, contrast,
     type, spacing, motion and game-UI platform rules are the baseline.
   - `game-studio/references/game-visual-direction.md`. It replaces the
     Surfaces rule for games: light and material allowed, the look of
     generated UI banned, readability first.
   - The project's art bible, `art-bible.md` in `doc/` or `docs/` (an
     older one in the design folder counts), when it exists. Section 6 of
     the framework writes it.
   - The project's `theme.md`, in `doc/` or `docs/`, and
     [`theme-rules.md`](theme-rules.md). The first holds the game's own
     values. The second says which names and values the spec uses and how
     the file grows. When `theme.md` is missing, has no Display table, or
     the table has no reference resolution, look for the resolution, the
     scale mode and the art style in `theme.md`, in the project's `spec.md`
     and in the engine's project settings. Ask the user once for each value
     that you did not find.
     Record the values in step 5.
   - The project's `audio.md` and `localization.md`. When one is missing,
     state in the spec what the spec assumes in its place, and name
     `/new-project` in the reply as the way to write it. `theme.md` and
     `art-bible.md` are the only docs that design mode creates.
   - [`ui-2d.md`](ui-2d.md). For a 3D game, use only its "Text size on a
     handheld" and "Engine parts" sections.
   - When the `opengame-gui` MCP server is enabled (or `opengame gui` CLI is
     installed), inspect 2-3 reference screens for the target genre, art style,
     and screen type (`search_screens` / `search_sets` + `get_screen`) before
     drafting layout hierarchy. Use them strictly as visual direction per
     `visual-references.md` (never copy literal text, names, or icons).
3. **Write the spec.** For the framework, read [`framework.md`](framework.md)
   and write its eight sections. For a screen spec, read
   [`screen-spec.md`](screen-spec.md) and write its five parts.
   First name each token, frame, effect and cue that the spec needs, as
   `theme-rules.md` says, so the spec uses the names that step 5 records.
   In a new design, cite the file and line of each number that a project
   file gives, and mark each other number "proposed".
4. **Write the file.** Save to `doc/design/<kebab-topic>.md` in the project,
   with the game's name as the topic of a whole-game framework. Use `docs/`
   when the project has it and has no `doc/`. If the file
   exists, show what changes and ask before you overwrite it. End the spec
   with a Findings section. Each item that these files tell you to give in
   the reply (a stand-in, a pointer, a gap, a break of the baseline, a
   missing doc) goes there too, so that it outlives the reply.
5. **Update the theme and the art bible.** When the spec has UI, or the
   request is for the theme only, edit `theme.md` in place as
   `theme-rules.md` says. When the spec has section 6, write the art bible:
   `art-bible.md` in `doc/` or `docs/`, created from
   `game-studio/skills/new-project/templates/common/art-bible.md` when it is
   missing. When it exists, edit it in place, keep its recorded values, and
   ask before you change one.

**Done when:**
- Every framework section, or every screen-spec part, has concrete numbers,
  or is marked `N/A` with the reason (for example "N/A: request covers
  combat only"). Balance intent is the one bullet in words.
- Every design, layout and UX-hierarchy choice that the spec makes states
  its *why*.
- For a genre with a combat stage ([`genres.md`](genres.md)), the spec holds
  no damage, HP or combat growth number. Those are in the balance write-up
  of `/combat-balance`.
- When the spec has UI: every token, frame and effect that it names, and the
  cue of every UI action, has a row in `theme.md`, a value that the file
  records in prose, or a pointer row to the project file that owns it. The
  spec has a row under Registered screens and changes, and the reply shows
  the `theme.md` diff, with the `audio.md` diff when the Sound list changed.
- When the spec has section 6: the art bible has a value or `N/A` with a
  reason in each part that the request covers, and the reply shows the
  `art-bible.md` diff.
- For the theme only: every row that the request covers has a value, the
  change has a row under Registered screens and changes, and the reply
  shows the `theme.md` diff.

## Other skills

- `opengame-game-feel`: the technique and the measurement behind
  [`juice.md`](juice.md). Read it before a juice section or a feel change.
- `opengame-depth`: pacing, the economy, odds and bosses. Read it when the
  spec sets the pacing curve or a resource flow.
- `opengame-verification`: how to prove a built change on the player's
  path. Each spec's deliverables name the check that proves them.
- `image-prompts`: prompts for new art that the user makes. The art
  bible's asset sources point to it.
- `combat-balance`: the combat numbers, as Done when says.
- [`mechanics-hooks.md`](mechanics-hooks.md): engagement hooks and failure-mode checks for core loops, choices, defeat screens, pacing, and replayability (audit first, propose 1–3 fitting hooks).
- `game-studio/references/3d-optimization.md`: 3D mesh/rig/LOD/draw-call/compression budgets and profile-first gates for 3D projects (skip on 2D games).
- `game-studio/references/game-checks.md`: 50 empirical postmortem-backed verification checks (CC BY 4.0) split across spec scope, technical invariants, first-playable design/UX audits, and store-asset validation.

## UI and HUD rules

Contrast, type, spacing, motion and focus rules come from
`ui-design-direction.md`, and the game's values come from `theme.md`. These
rules add what a game needs on top. Apply a rule only when the screen has
the thing that the rule names.

### Each screen

- **Game look:** `game-visual-direction.md` sets what is allowed (light and
  material: grading, bloom, world-light glow, material gradients, ornament,
  cast shadows, animated backgrounds) and what is banned (the look of
  generated UI: glassmorphism, neon or multi-stop decorative gradients, pill
  controls, glows with no source). A screen that reads as a flat panel on a
  flat colour is below the bar. A game adds:
  - Every glow and shadow names its light or its state. Corner shape follows
    the frame material.
  - Two accents, one job each: `accent.interactive` for focus, selection and
    the cursor, and `accent.secondary` for progression, XP, currency and
    lore. This is the one standing deviation, from the one-accent rule.
- **Composition:** align every element to the grid. Build the hierarchy from
  regions of unequal weight around one focal point. A symmetric layout needs
  a reason from the game.
- **HUD visibility:** diegetic, semi-diegetic or overlay per element.
  Contextual rules: auto-dim out of combat, opacity by relevance, threat-based
  scaling. Status elements: health, shields, cooldowns, minimap, ammo. Live
  counters (HP, timers, currency, score, damage) use `font.numeric` with
  tabular figures, so a value that changes does not move its neighbors.
- **Menus and input:** gamepad-first navigation tree, hold-to-confirm for
  destructive actions, focus states on every element, sub-menu return focus,
  transitions inside the motion-token range. Mouse and keyboard get hover
  states and hotkeys. Tabs get bumper or trigger tabbing. Items that move
  get drag-and-drop and a right-click shortcut. The screen follows the last
  input used: prompts change to that device's glyph set with no restart or
  menu visit. The glyph sets are those of the game's target platforms, plus
  keyboard and mouse, with Xbox for an unknown pad.
- **Badges:** when a row or tab opens content that can be new (new item,
  unspent point, unread entry), decide if it shows a notice badge, and give
  the reason for yes or no. A badge states what sets it and what clears it.
  It rolls up to each parent tab, uses `state.info`, and carries a count or
  a shape beside the color.
- **Feedback "juice":** [`juice.md`](juice.md) holds the catalogue (hit
  flash, hit-stop, trauma shake, same-frame layering, squash and stretch,
  tweens, the input latency budget), each with a reduced-motion or
  accessibility fallback; [`audio-design.md`](audio-design.md) holds the
  sound rules. UI actions (focus
  move, confirm, back, tab switch, error or locked, equip) take their SFX
  cue and rumble profile from Feedback cues in `theme.md`. A cue can be
  `none`, with the reason. A game sound that is not a UI action keeps the
  name that the code plays, and gets no row.
- **Effects:** each effect that `game-visual-direction.md` allows (CRT
  scanlines, chromatic aberration on hit, bloom, grading, parallax depth)
  gets one row under Effects in `theme.md`, with its trigger and its
  accessibility setting. The spec names the effect and points to that row.
  An effect that `game-visual-direction.md` bans is not proposed. A break of
  another rule of `ui-design-direction.md` gets a row under Deviations from
  the baseline, with its reason.
- **Values:** UI values reference token names (color with hex and alpha,
  spacing from the 4px scale, easing as `cubic-bezier(...)`), never one-off
  numbers.

### Whole game

A framework run writes these once, in its section 4, and that spec owns the
accessibility settings table. The spec of the settings screen lays the table
out and points to it; with no framework spec, it holds the table. Every
other screen spec states only how a rule changes that screen. For a built
game, write what the game has for each rule, and list what it lacks as a
gap.

- **Teaching:** each mechanic has a first-use prompt, with its trigger and
  how it clears, and one menu where the player reads it again. Name that
  menu. A tooltip opens on focus after a delay, so a pad reaches it.
- **Comfort:** screen shake has a maximum amplitude and a strength setting.
  A first- or third-person 3D game has an FOV setting with its range.
- **Accessibility settings:** one table lists each setting with its range
  and default: UI scale or text size, subtitles, input remap, reduced
  motion, shake strength, FOV, rumble, each effect setting, and each other
  setting that the game has. Mark a name of this list `N/A` when the game
  has no such thing. `theme.md` owns the setting of an effect and of
  rumble, so the table points to that row.
