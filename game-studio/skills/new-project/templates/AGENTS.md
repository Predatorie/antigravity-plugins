# {{PROJECT}}

A {{STACK}} game. The docs below hold this project's rules. Each pointer says when to
read its doc. Read the doc before you act, not after.

## Pointers

- **Spec.** Before you plan or build a feature, read `{{DOCROOT}}/spec.md`. It is the
  contract for scope, non-goals and success criteria. Made by `/spec-interview`.
- **Definition of done.** When you write a plan, give each task and each phase an
  `Expected:` line: the behavior that a player or a test sees when it works. When you
  finish the task or phase, add an `Actual:` line under it in the plan: the behavior
  you saw, and the test, command or play run that showed it. The task or phase is done
  only when Actual meets Expected. When it does not, keep it open and write what differs.
- **Architecture.** Before you add a system, a project or a dependency, read
  `{{DOCROOT}}/architecture.md`. It sets the tech stack, structure, patterns and build rules.
- **Named values.** Code has no magic numbers and no magic strings. Before you write a
  number or a string literal in code, read `{{DOCROOT}}/named-values.md`.
- **Theme.** Before you write or change UI, colors, fonts or item rarity display, read
  `{{DOCROOT}}/theme.md`.
- **Art bible.** Before you add or change art, effects, lighting, animation or a screen's
  look, read `{{DOCROOT}}/art-bible.md`. It owns how the game looks.
- **AAA pass.** When the first playable runs end to end, offer `/aaa-game-director pass`
  once: it captures the game, reviews it and raises its look, juice and sound.
- **Copyright and IP.** Before you add an asset, a name, a font, a sound or third-party
  code, read `{{DOCROOT}}/copyright_ip.md`.
- **Localization.** Before you add or change player-facing text, read
  `{{DOCROOT}}/localization.md`.
- **Humanize.** Run `/humanize` on each player-facing text you add or change, in the
  game or in a doc, before you commit it. Fix each tell it finds.
- **Error handling.** Before you write code that can fail (file, save, network, asset
  load), read `{{DOCROOT}}/error-handling.md`.
- **Testing.** Before you add or change behavior, read `{{DOCROOT}}/testing.md`. It sets
  the unit and UI test rules.
- **Logging.** Before you add a log line, a crash report or balance telemetry, read
  `{{DOCROOT}}/logging.md`.
- **Audio.** Before you add, change or ship sound or music, read `{{DOCROOT}}/audio.md`.
- **AI assets.** Before you make, edit or commit an image or a sound made with AI, read
  `{{DOCROOT}}/ai-assets.md`. Use Antigravity's built-in `image-generator` (Nano Banana)
  anchored to `{{DOCROOT}}/art/style-anchor.png`, or the Gemini API plugin for scripted batches.
- **Resources.** Before you look for art, music, sound or icons, read
  `{{DOCROOT}}/resources.md`. Use the licensed and open sources it lists first.
- **Gemini Notebook & Google Flow.** Use `{{DOCROOT}}/notebook-brief.md` for lore checks
  and Python balance simulations, and `{{DOCROOT}}/flow-brief.md` for trailer previs and
  visual exploration in Google Flow.
