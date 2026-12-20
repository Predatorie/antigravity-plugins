---
trigger: model_decision
description: Apply when building, exporting, or releasing a Redot Game Jam or itch.io build.
---

## Redot Builds for itch.io Go Up as a Zip

This applies only to a Redot game whose plan, README, or store docs name itch.io as a target (for example a Redot Game Jam entry). Full desktop games target Steam only (`store-pages.md`). A browser game with its own deploy flow follows its own plan and this rule does not apply to it.

The creator uploads each itch.io build of a Redot game by hand as a zip file on the game's itch.io edit page. Do not install `butler`, ask the user to run `butler login`, or push a build to itch.io.

**In a plan or milestone:**
- Do not add a task to push, publish, or upload a build to itch.io during development. A release milestone may include a step to produce the uploadable zip file locally.
- For play testing during development, test in the Redot desktop app or serve the exported web folder on localhost (for example `python3 -m http.server`). Do not upload test builds to itch.io.

**When preparing a release for itch.io:**
- For Web exports, keep **thread support off** in the export preset so itch.io embeds do not require `SharedArrayBuffer` / COOP+COEP headers.
- Run `<synced-plugins>/game-studio/skills/game-audio/scripts/check-no-loose-audio.sh <export dir>` and verify the export folder has no `.import` cache, no `steam_appid.txt`, and no loose debug files.
- Test a Web export locally on localhost in Chrome or Firefox before zipping.
- Zip the export with `index.html` at the zip root (Web) or the executable and `.pck` at the zip root (desktop).
- Hand the zip path to the user along with the required itch.io Web settings (Kind of project: **HTML**, check **"This file will be played in the browser"**, and the game's viewport dimensions).
