# Pass Mode

Read this from the Mode section of [`SKILL.md`](SKILL.md). A pass raises a
built game's look, juice, sound and UI to the bar of shipped AAA and top
indie games of its genre, as a studio team would: it looks at the running
game, sets a target, builds toward it, measures, and asks the user to sign
off. It changes presentation and feel only; rules, balance and content
stay (gameplay issues go in the report for `/combat-balance` or
`opengame-depth`).

The user waits for the pass at two points only: the art direction pick
(step 7) and the hero slice sign-off (step 9). Everything else that needs
the user goes on the asks list (step 14) and the pass keeps going.

## Files

Each pass writes `doc/aaa/<YYYY-MM-DD>/` in the game repo (`-2`, `-3` for a
second pass that day) and commits it with the pass:

| File | Holds | Step |
|---|---|---|
| `captures/before/`, `captures/after/` | half-size JPG stills, `<shot>.jpg` | 4, 9, 16 |
| `shots.txt` | the shot list the hook runs, before and after | 2 |
| `cues.md` | the cue list from the sound folder | 4 |
| `target/` | the target frames of the hero slice | 9 |
| `references.md` | reference games, links, trait notes | 5 |
| `rubric.md` | each role's scores before and after, with evidence | 6, 16 |
| `polish-list.md` | ranked items: area, owner role, status | 6 |
| `checks.md` | measured check results, with each target and its reason | 4, 9, 15, 16 |
| `asks.md` | what the user must source or decide | 14 |
| `report.md` | the final report | 16 |

## Team

State the team before step 4, in one short block: the role reviewers, the
builder batches and the most agents at one time.
The user typing `/aaa-game-director pass` is the opt-in to this team. When
the pass started any other way (a bare `/aaa-game-director`, or the model
invoking the skill), state the team and ask once before step 4.
- At most 6 agents at one time.
- **Role reviewers** (director, art, UI/UX, gameplay, audio, QA; run five
  at once and the sixth after, or merge two): each in its own context, with
  the captures, the target frame, `references.md`, `rubrics.md` and its
  role's files only. Never the builder's reasoning. Each returns scores,
  evidence crops and its top 5 polish items. Tell each to prove each claim
  with a crop or a number.
- **Builders**: one agent per batch of 5-8 polish items, with the items, the
  art bible, `theme.md` and the files it may touch. Builders verify with the
  build and the tests in the main loop (per `global-directives.md`).
- With no agents available, score from the captures alone, before reading
  the code, and say at the top of `rubric.md` that the reviews share one
  context.
- The main session owns the plan, the captures, the measured checks, the
  commits and every user contact.

## Steps

1. **Preconditions.** Detect the engine as step 1 of `SKILL.md` does; when
   none is found, stop and say what the project holds. The tree is a git repo with a clean working tree; when it is dirty, stop and
   ask the user to commit or stash. Create `feature/mg/aaa-pass-<date>` (with the
   same `-2` suffix as the pass folder) from the default branch, after a
   pull. Run the project's build command (the one
   its AGENTS.md or README names; for a script engine with none, the export it
   ships) and the full test suite. When either fails, stop and report the
   failures as pre-existing, with the log. When a failure comes only from this
   machine's OS (a tool of another platform), say so and ask the user once
   whether to go on with the rest of the gate as green. The pass does not fix
   the gate.
2. **Hooks.** Find the capture hook ([`capture.md`](capture.md)). When it is
   missing, add it as its own commit, with build and tests green. When the
   game has no test suite, add a smoke test (boot, open each screen,
   capture) as its own commit. Write `shots.txt`: every screen, `play-start`,
   `play-busy`, each overlay, 10 s idle films of the title and the main play
   screen, and a 10 s film of menu navigation.
3. **Team.** State the team and the cost (above).
4. **Baseline capture.** Run the shot list. Save the stills, a 30-60 s film
   of busy play with audio, and the cue list from the sound folder. Run
   `scripts/measure.py` greyscale on each still, contrast on each HUD text,
   flashes on the film, loudness on the film's audio. Write `checks.md`.
   Contrast boxes and colours come from the hook's text lines
   (`capture.md`): the box is `--fore`, the rendered colour is
   `--fore-color`, and the default ring around the box is the back. State
   each target in `checks.md`; when a rule has no published number for the
   platform (loudness on PC or web), state the target used and why.
5. **Benchmark.** Pick 2-3 shipped reference games of the genre (the ones
   the art bible or a design spec names, when they do). Write
   `references.md`: for each, links (Game UI Database, press kits, store
   pages) and the traits to learn for each area. Each trait cites a source
   you read, or is marked not verified. Never commit their images, and never copy their names, labels or
   content (`game-studio/rules/visual-references.md`).
6. **Role reviews.** Run the reviewers on the baseline. Merge their items
   into `polish-list.md`, ranked by player impact: what the player sees
   most, the first minutes, and every 0 score first. Each item names its
   area (menus and HUD, world and scene, motion and juice, sound and music)
   and its owner role. A QA item that changes input or pause behaviour
   (pad reach, focus loss) goes on the list with owner QA, though it is not
   presentation.
7. **Art direction pick (wait).** Build 3-4 distinct directions as
   throwaway themes in the engine: UI material and frames, palette and
   grading, light, motion style and sound character, each inside
   `game-visual-direction.md`. At least palette, grading and light run in the
   engine; material, motion and sound may be one line each, or a 5 s film
   when the engine can film. Capture the same 3 shots of each, beside the
   game as it is now. Publish the
   direction page ([`review/direction.html`](review/direction.html)) as a
   private artifact with the asks list so far, and wait for the user's
   pick. Revert the throwaway themes. This is the only option pick of the
   run.
8. **Art bible.** Write or update `art-bible.md` from the pick, by design
   mode's section 6 rules ([`art-direction.md`](art-direction.md)). Mark
   each value not measured on a capture as proposed. Record new tokens and
   effects in `theme.md`, and new cues in `audio.md` when it exists, else in
   `theme.md` Feedback cues with `/new-project` on the asks list.
9. **Hero slice (wait).** Choose the screen or loop the player sees most
   (often the main play screen with its HUD). Mock its target frame first:
   a paint-over or an engine mock of the finished slice (the direction plus
   the slice's polish items), made before the build and never the build
   itself. Check that the focal area is still the brightest or highest
   contrast read after the change (greyscale sheet). Build the slice
   fully: look, juice ([`juice.md`](juice.md)), sound
   ([`audio-design.md`](audio-design.md)), UI, ambient life. Re-capture,
   re-run the checks and the reviewers. Publish the sheet
   ([`review/sheet.html`](review/sheet.html)): before, after and target for
   each shot of the slice, the checks, the scores and the asks. Open the
   hero slice PR and wait for the user's sign-off; do not merge it before.
10. **Rejection.** On a rejection, revise from the user's notes and publish
    again. After 2 rejected rounds, go back to step 7 with new directions.
11. **Roll out.** Apply the approved look to every other screen and system,
    in batches from the polish list, one PR per batch, each on its own
    branch (`feature/mg/aaa-pass-<date>-batch-<n>`) from the default branch
    after the last merge. A rollout PR merges
    when its build and tests are green and Review Before Every PR passes.
    Re-capture each batch's shots, and keep a round only when its scores
    are not lower than the last kept round.
12. **Assets.** For each new asset, in order: an owned pack (`resources.md`),
    then engine-drawn (shaders, particles, 9-slice, tweens), then an
    `/image-prompts` entry. Until the asset lands, use an engine-drawn
    stand-in, label it on the sheet, and add it to `asks.md`.
13. **Audio.** Source cues from owned audio packs, or build them by layering,
    pitching and filtering owned samples, with synthesis for UI blips. Apply
    the voice, variation, ducking and loudness rules. A stand-in goes in
    `asks.md`.
14. **Asks list.** Keep `asks.md`: assets to source, choices, open issues.
    Show it at step 7, step 9 and the end.
15. **Performance.** After rollout, run the `aaa-game-stress-profile` bar
    (p99 <= 16.7 ms, max <= 33.3 ms) on the game. A failing effect is fixed,
    or put behind a quality setting, never cut without a word in the report.
16. **Final report.** Capture the full shot list again. Publish the final
    sheet for the whole game. Write `report.md`: the rubric scores before
    and after, the measured checks, what changed in each of the four areas
    (or why it needed no change), the asks
    list, the gameplay issues for other skills, and each check that did not
    run with its reason. Then run Review Before Every PR on the last batch.

## Rules

- Every claim in the report cites a capture, a measured number or a file
  line. A model's "looks good" is a flag, not a pass.
- On a first-playable or pre-release pass, run the genre-matching Stage 3
  checks from `game-studio/references/game-checks.md` (design falsification,
  playtest hygiene, colorless readability, locked-action & copy clarity) and
  record each unexecuted check honestly as `untested` in `report.md`.
- New effects get their toggle or slider (when the settings screen has no
  room, the toggle joins the nearest group, or goes on the asks list). When
  the game supports a pad, new screens pass the pad audit and `pad_scan.py`
  (`game-studio/references/controller-support.md`); a game whose spec, AGENTS.md or
  store page says mouse and keyboard only gets no controller finding; focus loss
  pauses with no menu (`game-studio/references/game-pause.md`).
- The art reviewer checks each change against
  `game-studio/rules/visual-references.md`; a name, label or object copied from a
  reference game is removed.
- When a capture state cannot be reached, mark it "not captured" with the
  reason; never fill the hole with a guess.
- When a batch fails its build or tests, revert it, report it, and go on
  with the next batch.
