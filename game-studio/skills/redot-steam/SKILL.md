---
name: redot-steam
description: >-
  Adds and checks the Steam layer in a Redot game: the steam_bridge addon,
  the GodotSteam extension, the autoload and the export presets. Use for
  /redot-steam new (add Steam to a Redot project), /redot-steam check (check
  a project's Steam layer), /redot-steam release-check <export dir> (before a
  Steam upload), or when a Redot game needs achievements, cloud saves, stats
  or leaderboards.
---

# redot-steam

`game-studio/skills/redot-steam/references/redot-steam-guide.md` owns the procedure: the pinned build,
the presets, the optional app 480 check and the Steam API notes. Read it before any
mode. This skill carries the two things the doc cannot:

- `templates/addons/steam_bridge/` is the one source of the bridge scripts.
  Games hold copies of it.
- `scripts/check-steam.sh` checks a project against the doc. It prints one line
  per finding and exits 1 on any finding, 2 when the folder is not a Redot
  project. Besides the bridge and the libraries, a plain check reports a
  `[steam]` section that turns on GodotSteam's auto-start or sets its app ids
  ("Add Steam to a game", step 4), a demo preset whose release export
  shares the full game's `user://` folder ("Debug saves"), and a `tools/`
  script that breaks one of the three guards of "Release tools".

Every mode starts on the project root (the folder with `project.godot`). When
the project's `doc/steam.md` says the game is not on Steam, say so and stop.

## new

1. Read the project's `project.godot`, `export_presets.cfg` and `AGENTS.md`. On
   the default branch, create `feature/mg/steam-layer` first.
2. Copy `templates/addons/steam_bridge/` into the project's `addons/`. When the
   project has neither a `Log` autoload nor one static `class_name Log` with
   `info()`, `warning()` and `error()`, list that as the first open item: the
   bridge needs one. A project has one or the other; Redot rejects both.
3. Copy `addons/godotsteam/` from a game whose Steam build already passed its test
   (Border Static, `~/RedotProjects/BorderStatic/addons/godotsteam/`), or from a
   fresh build made as the doc's "Build the extension" says. Copy each platform
   folder with its `SHA256SUMS`, and the notices.
4. Do the rest of the doc's "Add Steam to a game": the autoload, the
   `[steam_bridge]` settings with `app_id=0`, the presets, the compile check, a
   test through `use_backend()`, and the game's `doc/steam.md`.
5. When the project has export, boot or upload scripts under `tools/`, or
   gets them now, apply the doc's "Release tools" to them.
6. Run the editor once headless (`--headless --editor --quit`) so it imports the
   extension and writes the `.uid` files, then run the project's test gate.
7. Run `bash <skill-folder>/scripts/check-steam.sh <project>` until it prints
   `Steam layer OK`.

Done when the check passes, the test gate is green, and `doc/steam.md` lists
the open items: the app id, the dashboard setup, and each platform still
without a checked build.

## check

1. Run `bash <skill-folder>/scripts/check-steam.sh <project>`.
2. For each finding, name the doc section that fixes it. For a bridge script
   that differs from the template, show the diff, then say which side should
   change: a fix made in the game goes back into the template, on a
   synced-plugins branch, so every game gets it.
3. Report the findings. Change nothing until the developer says which to fix.

## release-check <export dir>

1. Test the checker first: `REDOT_STEAM_TESTS=1 bash <synced-plugins>/game-studio/skills/redot-steam/tests/redot-steam.test.sh`.
   It must print `all redot-steam checks passed`. The synced-plugins commits skip it, so
   this is where it runs. When it fails, stop: the check below cannot be trusted.
2. Run `bash <skill-folder>/scripts/check-steam.sh <project> --release --export <export dir>`.
   It adds a real app id (not 0, not 480), a GodotSteam release library and the
   notices for each Steam preset, the app id each Steam preset starts Steam
   under after its feature overrides (a demo preset's must not be the full
   game's), a `[dependencies]` line that each Steam preset's export packs (so
   the Steam API library ships), the glibc floor of the Linux libraries (it
   needs `objdump`, so run it on Linux), the macOS floor of each `.dylib`
   slice (it needs `python3`), and no `steam_appid.txt` in the export. The
   packed dependency line must name the Steam API library, and the release
   library's key must have a `release` part. A floor that cannot be read fails
   only a release check of a project with a macOS preset; otherwise it is
   noted.
3. Run the loose-audio check on the same folder:
   `bash <synced-plugins>/game-studio/skills/game-audio/scripts/check-no-loose-audio.sh <export dir>`.
4. Walk the doc's "Release checklist" for the items a script cannot see: the
   Steam test-branch check per platform, the credits screen and the Steam ID
   log check.

Report each blocker with its fix. The upload waits until the three scripts pass and
every checklist item is checked.
