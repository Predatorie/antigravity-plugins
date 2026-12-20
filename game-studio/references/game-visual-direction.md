# Game Visual Direction

Read this before you write a spec, a plan or UI code for a game. It replaces
the Surfaces rule of `ui-design-direction.md` for games. Every other rule of
that file (tokens, type scale, spacing, focus, states, motion tokens, the
Game UI column) still holds. A project's `art-bible.md` (in `doc/` or `docs/`) holds the
game's own values, inside these rules.

The bar is shipped AAA and top indie work of the game's genre. A game screen
that reads as a flat app panel on a flat colour is below the bar.

## Light and material: allowed

A game may use each of these, when the art bible names it and it has a
toggle where `ui-design-direction.md` or `theme.md` asks for one:
- Glow from a light source of the game world, or glow that marks a state
  (focus, rarity, damage, a charged ability).
- Colour grading, vignette, bloom, film grain, CRT and other post effects.
- Painted or material gradients: light falling across a surface, a metal
  sheen, a sky.
- Ornament and material frames (`aaa-game-director/ui-2d.md`, Material and
  frames).
- Cast and soft shadows that come from a light, and shadows that lift a
  floating layer.
- Animated backgrounds, parallax layers, ambient particles and idle motion.

Riot's VFX guide calls glow a core tool: "adding a simple glow can greatly
enhance the expression of a magical effect"
(`doc/aaa-game-director-research/visual-ui.md`, 1.4.8).

## The look of generated UI: banned

Each ban has a test a reviewer applies to a capture.
- **Glassmorphism.** A blurred translucent panel. Test: the panel blurs what
  is behind it. A flat fill with alpha and no blur passes, when the text on
  it meets the contrast rule below.
- **Neon or multi-stop decorative gradients.** Test: the gradient has more
  than two stops, or saturated hues, and no light or material in the scene
  explains it.
- **Pill-shaped controls.** Test: the corner radius is half the control's
  height, and the art bible names no material that is round.
- **Decorative glows.** Test: you cannot name the light or the state that
  makes the glow.

## Readability bounds

Richness never costs the read. Check each on a capture of the busiest
moment of the screen, not on a flat colour.
- **Greyscale test.** Desaturate the capture. The player, threats and the
  next action are the highest-contrast reads; background reads lowest.
- **Contrast ladder.** Background < interactables < threats < UI (Dead
  Cells). Read order: environment < characters < VFX < UI (Riot).
- **VFX importance scale.** Size, value, saturation and opacity rise with
  gameplay weight: idle < basic attack < defensive < damage < game-changer.
  Effects avoid 0% and 100% value, so they do not read as the world or the
  UI (Riot).
- **Text and icon contrast.** Text and gameplay icons meet 4.5:1 against
  the lowest-contrast area behind them; only large-scale text and elements
  (52 px tall on console, 36 px on PC, at 1080p) may drop to 3:1 (XAG 102).
  Text over art sits on a backplate or an outline.
- **Text size.** Body text is at least 18 px tall on PC and 26 px on
  console at 1080p (XAG 101), and the Steam Deck floor of `ui-2d.md` holds
  on a handheld.
- **Flashes.** A flash is a luminance change of 10% or more over about 20%
  of the screen or more, with a lower bar for saturated red (XAG 118). No
  more than three such flashes in any one second; a flash below those
  thresholds passes (WCAG 2.3.1).
- **One identity colour.** Every other hue carries a stated meaning in the
  art bible.

All thresholds above follow WCAG 2.1/2.3.1 and verified game UI direction notes.
