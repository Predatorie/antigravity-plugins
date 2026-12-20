# Capture Hook

Read this from step 2 of [`pass.md`](pass.md). A pass judges the game from
captures, never from code alone. The capture hook lets the agent open each
screen and state of the game, save a still, and film play, with no input.

## Contract

The contract is the same for every engine:
- **Debug only.** The hook exists only in a debug or profile build, behind
  the engine's debug flag. A release build does not contain it, and a test
  or an export check proves that.
- **One command, many shots.** Started with the shot list, it opens each
  named screen or state (in one run, or one run per shot from a script),
  waits for its entry motion to settle, saves a PNG at the game's reference
  resolution, and moves on.
- **Own settings.** Each run starts with its own settings file: windowed at
  the reference resolution, every effect at its default. The hook checks
  each still's size and skips a shot that does not match.
- **Film.** A shot can be a film of N seconds of autoplay or idle, saved as
  frames or a video, with the game's audio when the engine can record it.
  Every bus plays at its default volume; a trailer tool that mutes a bus is
  not the pass film. With no autoplay that long, film what the hook reaches,
  mark the loudness check `short film: <n> s`, and add an autoplay state to
  the polish list.
- **Ends by itself.** After the last shot it prints `# done` and exits 0.
- **Safe.** It never starts Steam, and it reads and writes its own save,
  settings and log folder (`game-studio/rules/game-build-isolation.md`). The run
  clears `SteamAppId` and `SteamGameId`, takes stdin from `/dev/null`, and
  has a time limit (`game-studio/rules/background-jobs.md`).
- **Named states.** The shot names are the screen and state names of the
  pass's shot list: `title` (the first screen with the game's name),
  `play-start`, `play-busy`, `pause`, `settings`, `results`, plus one for
  each screen the game has. A game state that already has one of these
  names gets a prefix, and a state with variants gets a shot each
  (`results-<variant>`). A state the
  hook cannot reach is printed as `# skipped <name>: <reason>`.
- **Text rects.** For each still, it prints one line per visible text of
  the top layer (under an open modal, only the modal's text):
  `# text <shot> <x>,<y>,<w>,<h> <r>,<g>,<b> <label>`, in capture pixels,
  with the colour as rendered (alpha and modulate applied). The box and
  colour are `--fore` and `--fore-color` of `scripts/measure.py contrast`.
  When the UI draws its text in code, an inert switch in game code that
  only the hook turns on is allowed, with a test that it is off by default.

The pass adds the hook as its own commit, with build and tests green,
before the baseline capture. When the game already has screenshot or film
tools, check each contract line against them and extend them; add a new
hook only for what they cannot do, and list the gaps in the commit.

## Recipes

The API names below were read from each engine's manual on 2026-12-01.
"Not verified" means the manual did not show it; check it in the engine.

| Engine | Gate | Start | Still | Film |
|---|---|---|---|---|
| Redot / Godot 4 | `OS.is_debug_build()` or a custom feature `capture` in a debug export preset | `OS.get_cmdline_user_args()`: `-- --capture=<shots.txt> --out=<dir>` | `get_viewport().get_texture().get_image().save_png(path)` | `--write-movie <file>` (Movie Maker, fixed fps) for one shot per run. Names read in the Godot 4.7 docs; Redot's own docs did not render, so check them in Redot |
| MonoGame 3.8 | `#if DEBUG` | args `--capture <shots.txt> --out <dir>` | draw the frame to a `RenderTarget2D`, then `SaveAsPng(stream, w, h)`; or `GraphicsDevice.GetBackBufferData` | save numbered PNG frames, then `ffmpeg -framerate <fps> -i %05d.png` |
| GameMaker (LTS) | `debug_mode` or a config `Capture` | a command-line parameter (`parameter_string`, not verified here) or a shots file in the save area | `screen_save(fname)` in Draw GUI End, or `surface_save(surface, fname)`; not on HTML5 | numbered `screen_save` frames, then ffmpeg |
| Defold | a debug-only bootstrap collection or `sys.get_engine_info().is_debug` (not verified) | a shots file read at start | no native screenshot; the community "Screenshot" extension (names not verified) or an HTML5 build captured by Playwright | Playwright film of the HTML5 build |
| Browser | a `profile` or debug build mode | URL `?capture=<shots>` | Playwright `page.screenshot({ path })` | `browser.newContext({ recordVideo: { dir } })`, then `close()` to save |

An engine game that ships as a web export is captured with the engine's
hook in a native debug run; run the flash and performance checks on the web
build too. For a browser game, run headed Chromium; a software renderer (SwiftShader,
llvmpipe) is reported, as `aaa-game-stress-profile` does.

## What the pass does with captures

- Stills go to `doc/aaa/<date>/captures/before/` and `after/` as half-size
  JPG, named `<shot>.jpg`; full-size PNGs stay in the scratchpad.
- `scripts/measure.py` runs on the full-size PNGs and films.
- The same shot list runs before and after, so each sheet compares the same
  states.
