# Role Rubrics

Read this from step 6 of [`pass.md`](pass.md). Each role reviewer scores
its items on the captures, before and after.

**Status: approved by the user on 2026-12-01.** A change to an item, the
scale or the scoring rules needs the user's approval again.

## Scoring

- Score each item 0 (fails), 1 (part met), 2 (meets the bar of the
  reference games), with evidence: a crop of a capture with a box, a
  measured number, or a log line. An item with no evidence scores 0.
- A reviewer scores the captures, the target frame and the reference notes
  only. It does not see the builder's reasoning (a separate context).
- The same reviewer brief and the same shots score before and after, so the
  scores compare.
- Scores are advice. They rank the polish list and flag every 0. Pass or
  fail rests on the measured checks and the user's sign-off.
- Items in **bold** are measured by `scripts/measure.py` or a test; the
  reviewer copies the number.

## Game director

| # | Item | Evidence |
|---|---|---|
| D1 | The fantasy and the goal are clear in the first minute | first-minute stills |
| D2 | Quality is even across screens: no screen lags the hero slice | the before/after sheet |
| D3 | The slice matches the approved target frame | target beside after |
| D4 | Each of the four areas (UI, world, motion, sound) has a shipped change or a reason | polish list |

## Art director

| # | Item | Evidence |
|---|---|---|
| A1 | **Greyscale test**: player, threats and the next action read first | `measure.py greyscale` sheet |
| A2 | Contrast ladder: background < interactables < threats < UI | greyscale sheet, crops |
| A3 | Silhouettes of player, threat classes and pickups read in solid black | silhouette crops |
| A4 | VFX strength follows the importance scale of the art bible | film frames |
| A5 | Palette, light and material match the art bible and the target frame | stills beside target |
| A6 | Every screen has ambient life | film of an idle screen |
| A7 | No ban of `game-visual-direction.md` appears | crops |
| A8 | Nothing reads by colour alone | crops |

## UI/UX lead

| # | Item | Evidence |
|---|---|---|
| U1 | Text height meets XAG 101 and the Deck floor | glyph px read from the hook's text rects |
| U2 | **Contrast** of text and icons meets XAG 102 at the worst spot | `measure.py contrast` |
| U3 | One focal point and one primary action per screen; the focal area is the strongest read | greyscale sheet |
| U4 | Feedback on every input: hover, focus, press, disabled | film frames |
| U5 | Consistency: one frame material, one icon set, one type scale | stills |
| U6 | The objective is always visible or one press away | play stills |
| U7 | The game starts without deep menus; every screen works with the game's input | focus walk log |
| U8 | Menu motion uses the motion tokens; nothing is linear | film frames |

## Gameplay designer

| # | Item | Evidence |
|---|---|---|
| G1 | The first action is obvious and answered at once | first-minute film |
| G2 | Input response within 4/60 s | frames from input to the first changed pixel, on a film at the game's fps |
| G3 | Each main event fires its feedback call on one frame (event table of `juice.md`) | film frames |
| G4 | Each mechanic is taught just before it is needed | first-run film |
| G5 | Hit-stop, shake and squash are present, scaled and capped | film frames |

## Audio director

| # | Item | Evidence |
|---|---|---|
| S1 | **Loudness and true peak** in target over a long capture | `measure.py loudness` |
| S2 | Every player action and main event has a sound | event table, film |
| S3 | Repeated cues vary; no machine-gun repeat | film audio |
| S4 | UI cues share one tonal family | cue list |
| S5 | Music follows intensity; loops have no gap | film audio |
| S6 | Separate volume sliders; no information by sound alone | settings still |

## QA/UX researcher

| # | Item | Evidence |
|---|---|---|
| Q1 | **Flash limit** passes on a busy film | `measure.py flashes` |
| Q2 | Game Accessibility Guidelines basic tier: each item met or `N/A` | settings stills, list |
| Q3 | Each new effect has its toggle or slider | settings still, `theme.md` |
| Q4 | The pad audit and `pad_scan.py` pass; `N/A` for a mouse-and-keyboard-only game | test output, or the doc that states the game's input |
| Q5 | Focus loss pauses with no menu (`game-pause.md`) | test output |
| Q6 | **Frame time** holds the `aaa-game-stress-profile` bar | its report |

Sources: `doc/aaa-game-director-research/studio-process.md`, 2.1-2.6 and
5.1 (HEP, PLAY, Hodent, Game Accessibility Guidelines), and
`verified.md` for the numbers.
