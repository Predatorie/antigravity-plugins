# Theme Rules

Read this from step 2 of [`SKILL.md`](SKILL.md), with the project's
`theme.md`, the one owner of the game's UI look. Its structure comes from
`game-studio/skills/new-project/templates/common/theme.md`. Step 5 edits it in
place, and the reply shows the `theme.md` diff.

- **Missing file, section or row.** Create a missing file from the template,
  with `{{PROJECT}}` replaced and the Display values of step 2. Add a
  section or row only when the spec uses it, in the template's order, keep
  the project's own sections where they are, and list the other missing
  sections in the reply.
- **Template defaults** (aspect ratios, rarity colors) are checked against
  the project, or marked "default, not checked".
- **Recorded values are locked.** A row with a value, or a value the file
  records in prose, keeps its name and value; point to it, do not repeat it.
  Change it only when the user asks, and log the change under Registered
  screens and changes.
- **Recorded in another file.** A name that another doc or the code owns
  gets one pointer row (name and owner file, no value), listed in the reply.
  `spec.md` is input, not an owner: copy its look values into `theme.md`
  with their file and line.
- **Older names stand in** for template tokens; use them, add no row beside
  them, and list each stand-in in the reply: `accent` for
  `accent.interactive`; `error`, `success`, `warning`, `info` for
  `state.danger`, `state.positive`, `state.warning`, `state.info`; `text`,
  `text_muted` for `text.primary`, `text.muted`; `bg[0]`-`bg[5]` for
  `bg.0`-`bg.5`; Heading font, Body font for `font.heading`, `font.body`;
  Reference resolution for Reference resolution of the UI; Minimum glyph
  height for Minimum font size at the reference resolution (compare a
  font's cap height with a recorded glyph height, not its size).
- **Deviations from the baseline.** The two-accent row goes there only when
  `accent.secondary` has a value. A break of a rule that you find in a
  recorded row or a built value is not yours to settle: state the rule, the
  value and the fix in the reply; add the row only when the user gives the
  reason. Effects that `game-visual-direction.md` allows are not deviations.
- **Extend in place.** Add the tokens, frames, effects and cues that the
  spec introduces, in dotted lowercase names. A new design proposes a value
  for each blank row it needs; a built game records the built value or
  `none`. Feedback cues gets one row per UI action of the covered screens.
  Input prompts gets binding rows only when no project file lists the
  bindings, and one pointer row otherwise. Add the spec under Registered
  screens and changes.
- **Budget rows** of a built game take the highest count on one screen,
  named.
- **SFX cue names.** A cue takes the name the code plays (check the sound
  folder), or with no code the name in the Sound list of `audio.md`. Correct
  the Sound list when it differs and show that diff; when `audio.md` says
  the list is generated, name the difference in the reply instead. A cue is
  new only when no file and no code has it.
