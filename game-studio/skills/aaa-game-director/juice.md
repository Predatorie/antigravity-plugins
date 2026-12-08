# Juice

Read this from section 7 of [`framework.md`](framework.md), and for the
Feedback rule of [`SKILL.md`](SKILL.md). It lists the feedback that makes a
game feel weighty and responsive. `opengame-game-feel` holds the technique
and the measurement for each one; read it before you build or tune.

Two kinds of number appear below. A **rule** comes from a source checked
word for word (`doc/aaa-game-director-research/verified.md` in the
claude-skills repo). A **reference** is a value that shipped games or open
code used: start from it, tune by play, and record the game's own value.
Frame counts are at 60 fps.

## One event, one feedback call

Each gameplay event (hit, kill, pickup, dash, land, level up, UI confirm)
maps to one feedback call that fires its visual, sound and rumble parts on
the same frame (Celeste's `SuperBounce` and `ExplodeLaunch` do this). The
spec lists the events in a table: event, visual, sound, rumble, hit-stop,
shake. A row with a sound and no visual, or a visual and no sound, is a gap.

## Catalogue

- **Input response.** Rule: at 60 fps, the first visible response to an
  input comes within 4/60 s; 3/60 s (50 ms) is the ideal (Mick West,
  "Measuring Responsiveness in Video Games").
- **Screen shake: trauma model.** Rule (Eiserloh, GDC 2016): trauma in
  [0, 1]; events add trauma (+0.2 small, +0.5 big) and never set the offset;
  trauma decays linearly; shake = trauma^2 or trauma^3; offsets come from
  smooth noise (Perlin or OpenSimplex), one seed per axis, never a random
  value each frame; 2D translates and rotates, 3D rotates only. Reference
  (Bevy example): max roll 10 degrees, max offset 20 px, decay 0.5 a second.
  The shake slider scales max angle and max offset, not trauma.
- **Hit-stop.** Rule (Sakurai): both attacker and victim freeze, the
  length grows with damage, and it has a cap. Reference (Sakurai's column,
  not checked word for word): the victim shakes with a shrinking amplitude
  while its hurtbox stays still. Reference: light hit 1-3
  frames (Celeste dash 0.05 s), heavy hit about 6 frames (Celeste explosion
  0.1 s), and a cap: Smash Bros. caps it at 20-30 frames (community wiki,
  no citation). Do not start a
  freeze while time is already slowed.
- **Hit flash.** Reference: 1-3 frames of a white or tinted sprite (no
  primary source). A flash that covers a large part of the screen obeys the
  flash rule of `game-visual-direction.md`.
- **Squash and stretch.** Stretch along the motion, squash against the
  surface, and scale the squash by impact speed. Reference (Celeste): jump
  (0.6, 1.4), landing up to (1.6, 0.4), back to 1.0 in about 0.25-0.35 s.
- **Anticipation and recovery.** A player attack has a shorter wind-up than
  an enemy attack of the same damage; wind-up grows with damage; each player
  action has a frame where control returns before its animation ends.
- **Knockback.** Direction is the hit direction; size grows with damage.
- **Particles and permanence.** Impacts throw particles; debris, shells and
  marks stay a while. Landing dust only on a hard landing (Celeste: 8
  particles at half of max fall speed or more).
- **Camera.** Ease the follow camera exponentially, `1 - exp(-k * dt)`; kick
  the camera a little against a shot; the camera rules of
  `opengame-game-feel` hold.
- **Forgiveness.** Reference (Celeste source): coyote time 0.1 s (6
  frames), half gravity near the jump apex while jump is held, corner
  correction of half a tile. A jump buffer of about 0.1 s is common practice
  (no source). One press makes one jump.
- **Time scale.** Reference (Dead Cells): a crit can freeze 1 frame, then
  slow time for a few tenths of a second. Use a time-scale multiplier with a
  fade, not a hard pause, so shake and tweens keep working.
- **Numbers and pops.** Damage numbers, score pops and counters land with an
  overshoot and settle; they use `font.numeric` and never shift their
  neighbours.
- **UI tweens.** Reference (NN/g, app guidance): about 100 ms for small
  feedback, 200-300 ms for a panel or modal, 400 ms only for a large move;
  entering takes longer than leaving; ease-out on enter. Motion is never
  linear. Durations are motion tokens in `theme.md`.

## Accessibility

- A 0-100% slider each for shake, flashes and rumble; 0 turns it off.
- Reduced motion sets shake to 0, removes camera kick and large zooms, and
  swaps moves for fades. A browser game reads `prefers-reduced-motion`.
- Hit-stop stays under reduced motion; it is not motion.
- The rumble rules are in [`audio-design.md`](audio-design.md), Haptics.
