# Audio Design

Read this from section 8 of [`framework.md`](framework.md). It holds the
sound design, mix, music and haptics rules. The project's `audio.md` owns
the cue list (the Sound list) and the pipeline; `/game-audio` sets up the
pipeline in a MonoGame game. Rules and references are marked as in
[`juice.md`](juice.md).

## Every event has a sound

- The event table of `juice.md` gives each gameplay event a sound cue. An
  event with a sound and no visual fails (no information by sound alone).
- A key impact has two layers at least, a transient and a body, both on the
  hit frame. The tail comes from a reverb bus where the engine has one.
- Each repeated cue (footsteps, shots, coins, hits) has variants (reference:
  3 or more) and a small random pitch and volume spread, and does not play the same
  variant twice in a row (Godot `AudioStreamRandomizer`, no-repeat mode).
  Reference: about +/-1 semitone of pitch.

## Voices

- Every cue states its most instances at one time and its steal rule
  (oldest, quietest, furthest, none). No cue has unlimited instances.
  Reference: 4 for a one-shot, 1 for a loop, 1-2 for a UI cue.
- A rapid cue has a retrigger floor, so it cannot stack on one frame.
- A stolen voice fades out over a few ms; it never cuts with a click.

## Mix

- Buses: Master > Music, SFX, Ambience, UI, Voice, each with a player
  volume slider (XAG 105), and a mono toggle (Game Accessibility
  Guidelines).
- Voice ducks music and ambience (sidechain or snapshot). Reference: -6 to
  -12 dB, release 250 ms or more.
- Loudness. Rule (Sony ASWG-R001): an average loudness of -24 LKFS (LUFS),
  +/-2, on console, measured on the whole mix over a long capture; true
  peak -1 dBTP or lower. Reference: a limiter on Master holds the peak. Reference: the same target on PC (no
  published PC number); -18 LUFS on a handheld.
- Each area has an ambience bed, so no screen is silent unless silence is
  the design.

## UI sound

- Every UI cue comes from one tonal family (same source, same key).
  Reference (Microsoft UX sound guidance): each UI cue is under 1 s.
- Confirm, back, error, locked and focus move each have their own cue; focus
  move is the quietest. Scrolling a list rate-limits its focus cue.
- The cue names are rows of Feedback cues in `theme.md`.

## Music

- Adaptive music changes layers, not tracks: each intensity step adds a
  layer (explore, threat seen, combat, boss). Layers of one cue share tempo,
  meter and length to the sample.
- A state change waits for the next beat or bar (Godot
  `AudioStreamInteractive`, FMOD quantized regions); only a hard cut, such
  as death, switches at once. Each music file records its tempo and beats.
- Loops are gapless: no MP3 for a loop (the encoder adds silence at the
  start); a browser game loops with Web Audio `loopStart` and `loopEnd`.
  Test the seam by playing the loop end into its start.

## Haptics

- Rumble presets live in a table (tick, light hit, heavy hit, explosion) as
  weak and strong motor strength and a duration, never as inline values.
- Rumble starts on the same frame as the hit-stop and the sound.
- No information by rumble alone. Rumble stops on pause, focus loss and a
  scene change.
- The rumble slider of `juice.md` scales every call.

## Sources of sound

In order: owned audio packs (`resources.md`), then cues built by layering,
pitching and filtering owned samples, with synthesis (for example a
jsfxr-style tool) for UI blips. A stand-in is labelled in the Sound list.
