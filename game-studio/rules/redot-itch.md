---
trigger: glob
globs: "**/project.godot, **/export_presets.cfg"
---

## Redot Builds for itch.io Go Up as a Zip

This applies to a Redot game that ships on itch.io: its plan, README or store
docs name itch.io as a store. A game that ships only elsewhere, such as an
OpenGame jam entry with its own deploy and preview flow, follows its own plan
for previews and browser checks, and this rule does not apply to it.

Mick uploads each itch.io build of a Redot game by hand, as a zip file, on the
game's itch.io edit page. Do not install butler, ask Mick to run `butler login`, or
push a build to itch.io.

- **Make the zips in the export script.** After a good export, the project's export
  script writes one zip for each itch.io build, in `builds/`:
  `<Game>-web.zip` and `<Game>-windows.zip` (plus `-macos` and `-linux` when the game
  ships them).
- **Web zip:** zip the files of the Web export folder, not the folder, so
  `index.html` is at the root of the zip. itch.io looks for `index.html` there. Use
  a Web preset with thread support off, so the game needs no
  `SharedArrayBuffer` headers on itch.io.
- **Check each zip:** it holds `index.html` at its root (Web), holds no `.import`
  file, and passes the loose-audio check of its folder before it is zipped.
- **Hand over:** report the full path of each zip, and the itch.io settings the
  Web build needs (kind of project HTML, "This file will be played in the browser",
  and the viewport size). Then Mick uploads it.
- **Play test in the Redot app.** During development, the game is play tested in
  the Redot app, not in a browser and not on itch.io. Plan no upload and no browser
  check before the release phase.
- **Browser check at release only:** before Mick uploads, serve the Web export
  folder on `127.0.0.1` and play it in Chrome and Firefox. A headless boot proves
  the package, not the page.

Example, 2026-11-20: in TaxonomyExe, the Phase 1 plan said to push the build to
itch.io on day 1, and the session asked Mick to install butler and test in Chrome.
Mick uploads a zip for every Redot project, play tests in the Redot app, and
uploads only at release.
