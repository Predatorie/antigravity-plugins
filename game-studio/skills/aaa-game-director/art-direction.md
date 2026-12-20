# Art Direction

Read this from section 6 of [`framework.md`](framework.md). It says what the
game's art bible, `art-bible.md` in `doc/` or `docs/`, holds and how each part is
checked. The art bible owns how the game looks; `theme.md` owns the UI
tokens; `game-visual-direction.md` sets the bounds for both.

For a built game, audit what exists as [`built-game.md`](built-game.md)
says: capture the screens, describe what they show, and list each gap.

## What the art bible holds

Each part gives the game's own values and a check that a reviewer runs on a
capture.

- **Pillars of the look.** 2-3 words or phrases the look is built on (for
  example "warm lamplight against cold stone"). Check: every capture shows
  each pillar, or the bible says why a screen leaves one out.
- **Reference games.** 2-3 shipped games of the genre and the one trait to
  learn from each. Links and notes only, never their images, names or
  content (`game-studio/rules/visual-references.md`).
- **Value and colour script.** For each area, level or screen group: the
  key hue, the value range, and the mood beat it serves. One identity
  colour; every other hue has a stated meaning. Check: the greyscale test
  of `game-visual-direction.md` on each area.
- **Lighting.** Key light direction and colour, the ambient level, and each
  light source that glows. Hand-placed light beats a uniform fill. Check:
  every glow names its light or its state.
- **Shape language and silhouette.** The shapes that mean safe, threat and
  pickup (round, angular, and so on), and the silhouette rule: the player,
  each threat class and each pickup read in solid black at the game's
  smallest on-screen size.
- **Readability ladder.** The contrast ladder and the read order of
  `game-visual-direction.md`, with this game's layers named.
- **VFX importance scale.** This game's effects placed on the scale idle <
  basic < defensive < damage < game-changer, with the size, value and
  opacity of each step. Every effect has an anticipation, an impact and a
  dissipation, and its tail is lower in value than its peak.
- **Animation principles.** Which of squash and stretch, anticipation,
  follow-through, overlap and ease the game uses, and their size (squash
  lasts a few frames, not a held pose). Idle poses breathe.
- **Ambient life.** What moves on each screen when the player does nothing:
  particles, wind, light flicker, background characters, parallax drift.
  A still screen is a gap, unless the bible gives a reason.
- **UI material family.** The material of every frame, button and divider
  (`ui-2d.md`, Material and frames), tied to the game's world.
- **Screen transitions.** The transition between screens (wipe, ink bleed,
  dissolve, camera move) and its duration token.
- **Asset sources.** Where art comes from, in order: owned packs
  (`resources.md`), engine-drawn (shaders, particles, 9-slice, tweens), then
  `/image-prompts` for the user to make. A stand-in is labelled as one.

## Rules

- Every value is a number, a hex colour or a named token. Words alone do
  not count, except the pillars.
- A part the game does not need is `N/A` with the reason.
- Each new effect gets its row under Effects in `theme.md` with its
  accessibility setting.
- Asset packs set the ceiling of hand-made art. When the art bible asks for
  more than the packs give, say so in Findings and list the assets to
  source.
