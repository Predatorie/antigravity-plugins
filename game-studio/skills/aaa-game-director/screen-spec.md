# Screen Spec

Read this from step 3 of [`SKILL.md`](SKILL.md). One screen (title, combat
HUD, inventory, loadout, shop, skill tree, pause, dialogue, settings) gets
these five parts in place of the framework.

Each part follows the "Each screen" rules of `SKILL.md` that this table
names, and for a 2D game the sections of `ui-2d.md` beside them:

| Part | Rules of `SKILL.md` | Sections of `ui-2d.md` |
|---|---|---|
| 1 | Composition, HUD visibility | Legibility over the scene, Pixel grid and resolution |
| 2 | Game look, Badges (the look), Values | Material and frames, Text size on a handheld |
| 3 | Menus and input, Badges (what sets and clears one) | Engine parts |
| 4 | Feedback, Effects | Shaders and effects |

The "Whole game" rules belong to the framework and to the settings screen.
In another screen's spec:
- List only the settings that change this screen, in part 4.
- When the screen has a control that is not obvious (a hold, a drag), state
  in part 3 how the screen teaches it. When this screen is the menu where
  the player reads the teaching prompts again, specify that list.
- When the project breaks a whole-game rule, say so in the reply. The spec
  of one screen does not own it.

1. **Layout and anchors:** the screen regions, each with its anchor and its
   safe-area margin, and the Z-layer order. For a screen over live play,
   give the gameplay sightline that the layout keeps clear. For a screen
   that stops play, give the part of the game frame that stays visible.
2. **Components and tokens:** each component with the `theme.md` tokens,
   fonts, frame and icons it uses, by name, and the UI tree of the screen in
   the format chosen in step 1 of `SKILL.md`.
3. **Navigation, input and states:** the controller focus graph, the mouse
   and keyboard behavior, and contextual triggers such as an auto-hiding
   HUD. Then a state table:
   - One row for each of these states: enter, idle, busy or loading, empty,
     error, locked, exit. For a state that the screen does not have, write
     `N/A` and the reason in the row.
   - One more row for each other state of the screen, such as a hold in
     progress or a sub-page on top.
   - Each row gives what the state shows, the input it takes and the state
     that follows.

   Then the edge cases that the table does not cover, such as a pad
   disconnect or an input in the middle of a transition, and the overflow
   behavior of each text element (wrap, shrink to a floor, ellipsis with
   tooltip, or scroll). Give each label the expansion room that the
   project's `localization.md` asks for. When it gives none, state the room
   the spec assumes.
4. **Motion and feedback:** entry and exit choreography and micro-interactions
   with exact durations and `cubic-bezier(...)` curves as motion tokens (for
   example 120ms ease-out for a focus snap, and 220ms
   `cubic-bezier(0.2, 0.9, 0.3, 1.0)` for a modal). When the engine's tween
   takes named curves only, give the named curve with its `cubic-bezier(...)`
   equivalent. Then the effects, and the SFX
   and rumble cue for each action. An effect is a row under Effects in
   `theme.md`. Give the most effects that this screen plays at one time, and
   each full-screen translucent layer, a dim included, with the reason for
   each layer after the first. Both numbers stay inside the rows "Most
   effects at one time" and "Most full-screen translucent layers" under
   Display in `theme.md`. When a row is blank, propose its value in step 5
   of `SKILL.md`.
5. **UX rationale:** how the screen serves the core loop, the theme and
   player clarity.
