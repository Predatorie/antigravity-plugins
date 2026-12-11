# Review Rules for Game Repositories

These engine-specific bug checks tune `/code-review` across .NET / MonoGame, Redot (GDScript), Defold (Lua / HTML5), and GameMaker repos. They pair with `engineering-standards.md`, `aaa-screen-quality-bar.md`, `named-values.md`, `code-comments.md`, and `agents/code-reviewer.md`.

## What Important Means Here

Important is a finding that a player, a store reviewer, or a save file would feel:

- a crash, a hang, or a soft lock (a state with no exit);
- a lost or damaged save, or a write to the wrong build's save folder;
- a debug, demo, or test build that reaches Steam or release data;
- full-game content that ships in a demo package;
- a control that a pad cannot reach, or focus that is lost, in a game claiming Full Controller Support;
- input that leaks: one click or key that acts twice, or acts on the screen under a new overlay;
- a gate, check, or test that passes when it should fail;
- a break on Windows, Linux, macOS, or the web build (each release targets all supported platforms).

One value with two owners (a literal, table, or rule copied in two places that must agree) is Important.

## Scope a Rule to What the Game Claims

Before reporting findings on pads, Steam, or web builds, check what the game claims:

- Pad findings only when the game claims Full Controller Support.
- Steam findings only when the game ships on Steam.
- HTML5 findings only when the game has a web export.

## Do Not Report

- Missing or suggested CI, GitHub Actions, status checks, or branch protection (repos do not use CI by design).
- Generated files: `.tscn` and `.tres` built by `tools/build_*.gd`, `.uid` files, vendored `addons/gut/`, lock files.
- `TreatWarningsAsErrors`, exact package pins, and NU1900 as a warning.
- Plain ASCII in comments and docs, short plain sentences in docs (ASD-STE100), and "Review fixes: ..." commits.
- Template copies of `addons/steam_bridge` in a Redot game (fix bridge bugs in the template).
- Debug-only hooks (`#if DEBUG`, F-key tools, capture and telemetry hooks) unless reachable in a release build.
- Gameplay numbers in content JSON, `.tres` configs, `*Spec` classes, or a tuning module (that follows the named-values convention).
- Missing Steam Deck hardware checks that require physical hardware.
- Suggestions to auto-upload to itch.io or make an itch.io page for a Steam-only full game.

## Always Check

### Saves and Build Isolation

- A path, flag, env var, or test that can reach another build's save folder (Full, Demo, Debug, tests). Tests must resolve saves through a dedicated temporary/test folder, never real user data.
- A load path that throws on bad data (null list item, empty slot, unknown enum or key code). A bad save must degrade safely, never crash.
- A save that is not atomic (write to a temp file, then replace), or that overwrites a newer build's file or the backup.
- A new field in session state that is missing from save data or from an equality check.
- New full-game content (text, scenes, data files) reachable from a demo package (shared strings files included).
- A Steam call outside the single gate that initializes Steam.

### Input and Focus

- A prompt or overlay that consumes the click or key that opened it, or a key release that activates the focused button.
- A hold-to-confirm control that counts a press started on another control.
- A signal bound to a control the screen has not built yet, or focus that does not return to the opener when an overlay closes.
- A focus-loss hold that a pad press cannot dismiss, that a button release dismisses, or that releases a frame early/late against a lagging window focus flag.

### Lifecycle and Time

- An `await` on a timer inside a node that can be freed during the wait (use a Timer child or a method on the node).
- A static event subscribed without a stored handler and matching unsubscribe in `Dispose`.
- A clock accumulated by summing float frame times instead of counting whole steps.
- Wall-clock time, `System.Random`, or `Guid.NewGuid` inside pure core simulation code.
- Heavy work in `_ready`, `init`, or a first-use path causing a boot or first-sound hitch.

### One Owner and Matching Docs

- A second copy of a predicate, table, formula, or path rule that code or docs claim is shared.
- A doc, catalog, test count, or status line left stale by the diff.

### Tests and Gates

- A test or gate that cannot fail (gating on `grep` output instead of exit status, mocking the unit under test, leaking static state between tests).
- An assertion weakened in the same diff as a fix.
- A bug fix without a regression test that would have caught it.
- A performance or render check that passes when its setup never ran (for example a hidden window reporting synthetic high FPS).

### Window and Canvas Scale

- A UI scale that is not aligned to whole pixel steps of pixel-art assets, causing blurry pixel fonts.
- A base viewport smaller than the target, causing stretched tokens.
- A layout that breaks on window resize or lacks a minimum window size.

## .NET and MonoGame

- Culture bugs: `ToUpper`, `ToLower`, `StartsWith(string)`, `Parse`, or `string.Format` without `CultureInfo.InvariantCulture` or `StringComparison.Ordinal` for internal data/keys.
- `Math.Clamp` where `min` can exceed `max`.
- Music played via `MediaPlayer` or streamed OGG (seams on Linux) instead of one looping buffer from the pack; loose WAV or OGG files in build output.
- Linux/macOS shutdown hangs caused by OpenAL finalizers.
- Moving/replacing a file before its stream is closed (fails on Windows), building paths without `Path.Combine`, or content paths whose casing differs from disk (fails on Linux).
- Allocations in per-frame paths in repos with a zero-allocation rule.

## Redot (GDScript)

- Calling `AudioServer.add_bus` at run time instead of defining buses in `default_bus_layout.tres` (silences web builds).
- A new screen or overlay missing from the pad reachability audit test.
- Hand edits to a scene generated by `tools/build_*.gd`.
- Untyped GDScript in a repo that enforces static typing.

## Defold and HTML5 Builds

- Sound played before the first user click or tap (blocked by browsers).
- `Escape` as the only pause key (browsers consume `Escape` to exit fullscreen).
- `sys.save` without `pcall` (blocked browser storage must keep values in memory and warn once).
- Release warnings emitted via `print()` (stripped in release builds) instead of `html5.run` with `console.warn`.
- Focus-loss fallback that freezes and releases in one frame so audio never observes the freeze.
- Redot web: deletes or renames in `user://` without `WebFs.persist()`.
- A Quit button or Steam call reachable on the web path.
- An export exceeding the size budget or a zip without `index.html` at its top level.
- Web exports built with threads enabled when targeting static hosts (such as itch.io) without cross-origin isolation headers.

## GameMaker

- A `#macro` with no space after its name (silently ignored by GameMaker).
- A draw event reading a local variable from another event instead of the shared layout value.
