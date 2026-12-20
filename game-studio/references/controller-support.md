# Controller Support: Recipes, Sources and the Pad Pass

This guide (`game-studio/references/controller-support.md`) covers the controller
support rules, engine recipes, Valve requirements, and pre-submission pad pass.

## What Valve asks for

The rejection text (The Dark Cafe, 2026-11-28): "For Full Controller Support,
it is expected that the app works entirely with an Xbox, PlayStation, or
similar controller from installation to play and beyond. Keyboard/mouse must
not be required to use or quit game." Store page categories must match the
current build.

From the Steamworks docs (read 2026-11-28):
- No launcher that needs a mouse or keyboard
  ([Steam Input, Getting Started](https://partner.steamgames.com/doc/features/steam_controller/getting_started_for_devs)).
- The default controller configuration gives access to all content, with no
  in-game setting to change first. A game that needs text entry either calls
  a Steamworks text-entry API so the on-screen keyboard opens for a pad, or
  has its own entry that works with only a pad
  ([Steam Deck and Steam Machine Compatibility Review](https://partner.steamgames.com/doc/steamhardware/compat)).
- No mouse or keyboard glyph while that device is not the active input. No
  text under 9 px tall at 1280x800, and 12 px is the aim. Show the keyboard
  by itself when text is needed: `ShowFloatingGamepadTextInput` sends key
  presses, `ShowGamepadTextInput` returns the text in a callback
  ([Getting your game ready for Steam Deck](https://partner.steamgames.com/doc/steamdeck/recommendations)).
- A check of text size: run at 1280x800 and shrink the window to 7 inches
  across on the monitor
  ([Developing for Steam Deck without a Dev-Kit](https://partner.steamgames.com/doc/steamdeck/testing)).

## The bug classes behind the rejections

| Class | What happens | Example | Caught by |
|---|---|---|---|
| Focus lost after an overlay closes | Nothing has focus, so the D-pad moves nothing | The Dark Cafe, Settings on the title (Nov 28) | audit test (focus after close), scan `bind-unbuilt` |
| Control out of reach | A button the mouse can press but focus never lands on | Toxicode, a hint's "Got it" (Nov 26) | audit test (reach), scan `mouse-only` |
| Text with no keys | A pad reaches a field but cannot type | Toxicode, the manual's search (Nov 26) | audit test (typed), scan `text-input` |
| Mouse-only input | A click handler with no action or pad path | | scan `mouse-input` |
| A setting gates the pad | The pad works only after a menu toggle | | pad pass |
| Direction blocked | A control is reached only the long way round | The Dark Cafe, up from the bottom station row (Nov 28) | audit test (directions in a grid) |
| Frozen after a focus loss | A hold that waits for the window's focus ignores the pad | The Dark Cafe, the rush after alt-tab (Nov 28) | unit test (pad press with the window away) |

The `bind-unbuilt` trap in GDScript: `x.signal.connect(f.bind(x.button))`
reads `x.button` at that line. When `x` builds its buttons in `_ready` or
`_build`, which run when `x` enters the tree, the bound value is null. Use
`x.signal.connect(func() -> void: f(x.button))`, which reads it when the
signal fires.

## Redot recipe

**Focus.** Each screen sets `first_focus` (or grabs focus on open). Each
overlay grabs focus on open. The code that closes an overlay gives the focus
back to the control that opened it, read when the overlay closes, and else to
the first focusable control of the screen under it when the last device was
a pad. A mouse player gets no focus ring they did not ask for. The Dark Cafe:
`App._focus_back` (`app/app.gd`).

**Pad audit test** (`tests/smoke/test_pad_focus.gd`; Toxicode has the
reference version):
- For each screen in the game's screen list, and each overlay it can open,
  wait for the start focus and assert that one exists inside the scope.
- Walk from the start with `find_valid_focus_neighbor` on the four sides,
  grabbing focus on each control so a scroll that follows focus works as in
  play. Every pressable control in the scope must be seen.
- A pressable control: visible, a `BaseButton` that is not disabled, or a
  `LineEdit` or `TextEdit`. A button with `FOCUS_NONE` that the mouse can
  click counts, so it shows as unreached. Leave out scroll bars and controls
  inside another overlay.
- Each text field must be in the pad keyboard's group.
- For each overlay: open it from a real control with a pad press
  (`InputEventJoypadButton`, press and release, since a button fires on the
  release), close it with pad B, and assert the focus owner. Use real pad
  events, not only actions, so the app hears a pad.
- Mouse-only extras that gate nothing go in an allow-list in the test, each
  with its reason.
- Reach is not enough for a grid or a row of buttons: assert that each
  direction from each control lands on its neighbor beside it, at each column
  count the layout can fit. A blocked direction still passes a reach walk.

**Pad keyboard.** Steam's keyboard when the Steam bridge is running:
`SteamBridge.show_text_input(description, max_length, preset)`, and fill the
field from the bridge's `text_input_closed(submitted, text)` signal. The
bridge opens GodotSteam's modal `showGamepadTextInput`, whose text comes back
whole as UTF-8. Do not call the `Steam` singleton from game code: the bridge
is the one place a game talks to Steam. The call returns false offline and
when Steam shows no keyboard (outside Big Picture, for one). Then open the
game's own on-screen keyboard (Toxicode: `ui/pad_keyboard.gd`). A or the
field's press opens it, and B closes it with no change. Steam's answer comes
later, so take it only while the field still waits for it: a screen that
closed in between ignores it.

**Glyphs.** One owner tracks the last device (The Dark Cafe:
`PromptChip.note_device`) and every prompt reads it.

## MonoGame and .NET recipe

- One input layer reads keyboard, mouse and `GamePad.GetState` and gives the
  game actions (Confirm, Back, Up, Down, TabNext...). Screens read actions,
  never raw devices. A raw `Mouse.GetState` outside that layer is a scan
  finding.
- Each menu screen exposes its items as a focus list or grid, with the
  focused index as state. The test project builds each screen with a fake
  input source and drives it with pad actions only:
  - every item can be focused with Up, Down, Left and Right;
  - Confirm on each item does what a click does;
  - Back closes each overlay, and the focused item afterwards is the one that
    opened it;
  - no screen is left with no focused item.
- Text entry: Steamworks.NET `SteamUtils.ShowGamepadTextInput` or
  `ShowFloatingGamepadTextInput` when Steam runs. When Steam is off or the
  call returns false, open the game's own on-screen keyboard screen.

## GameMaker recipe

GameMaker has no headless test runner, so the audit runs in the game:
- All input goes through one script (`input_check(action)`,
  `input_pressed(action)`) that reads keyboard, mouse and `gamepad_*`. No
  object reads `mouse_check_button` or `keyboard_check` directly; the scan
  flags a `mouse_check_button` in a file with no `gamepad_` call.
- Each menu object keeps its items in an array and a focus index, so a pad
  moves the index and Confirm presses the focused item.
- A debug-only room `rm_pad_audit` (left out of release builds) creates each
  menu in turn, sends pad actions through the input script, and writes
  `pad_audit: pass` or each unreached item to the output log. Run it before
  each Steam build: `-room rm_pad_audit` from the IDE's run arguments, or a
  debug launch option. Record the log line in the release notes.
- Text entry: Steam's keyboard through the Steamworks extension
  (`steam_show_floating_gamepad_text_input` or
  `steam_show_gamepad_text_input`; check the names against the extension's
  version). When Steam is off or the call returns false, open the game's own
  on-screen keyboard object.

## Defold recipe

- **Bindings.** Add `gamepad_trigger` entries to `input/game.input_binding` for the
  D-pad, the left stick, A (confirm), B (back), Start (pause) and any shortcut.
  The engine maps each pad through its `.gamepads` file; the default
  (`/builtins/input/default.gamepadsc`) covers Xbox and PlayStation pads. The scan
  flags a binding with no gamepad trigger.
- **Focus.** Keep the focus model in pure Lua (in `game/`, where the headless
  tests load it): each screen lists its controls with their centres, and a move
  picks the nearest control in the pressed direction. The view in `main/` draws
  the focus ring and sends Confirm to the focused control. An overlay sets the
  focus on open and gives it back to its opener on close, read when it closes.
- **Pad audit test.** A headless test (LuaJIT, beside the game's other tests)
  builds each screen's control list from the same layout values the view uses,
  then walks the D-pad from where focus starts and fails on any control it never
  reaches, and on an overlay that closes with no focus.
- **Mouse tests.** A node hit test (`gui.pick_node`) is fine beside a pad
  path. The scan accepts a file that uses an action the binding maps from a
  `gamepad_trigger` in the binding `game.project` names, in the form
  `hash("confirm")` (when pad A sends `confirm`), or a pad module (`pad.press`). A pointer position read alone (hover, parallax) is not
  a finding. A hit test that gates nothing takes `pad-scan: ok <reason>`. The scan
  reads Lua only in a project with a `game.project`, outside `tools/` and `doc/`.
- **Glyphs.** Track the last device from each action (a pad action, a key, a
  pointer move) and redraw the prompts when it changes.
- **Text entry.** Steam's keyboard through the Steamworks extension when Steam
  runs, and the game's own on-screen keyboard when it does not.

## Wiring the scan into a game's gate

Run the scan with the rest of the gate and fail on any finding:

```bash
scan="${SYNCED_PLUGINS:-$HOME/.gemini/config/synced-plugins}/game-studio/scripts/pad_scan.py"
[ -f "$scan" ] || { echo "pad_scan.py not found: sync antigravity-plugins"; exit 1; }
python3 "$scan" --root . || exit 1
```

On Windows, Git Bash gives `$HOME`; use `python` when `python3` is the Store
alias (`find_python3` in `game-studio/skills/redot-steam/tests/lib.sh` shows the check).

A line that is fine takes `pad-scan: ok <reason>` in a trailing comment. On a
mouse test, the mark covers the rest of its function (gd) or file (cs, gml, lua). In a
`.tscn`, give the node `metadata/pad_scan_ok = "<reason>"`. The reason names
the pad path or says why the control gates nothing.

## the developer's pad pass (before each review submit)

Run it on the build on the private beta branch, with only an Xbox pad
connected and the keyboard and mouse out of reach. Record the date, the
BuildID and the result in the project's Steam doc.

1. Launch from the Steam library with the pad. The game starts with no
   launcher click and no setting to change.
2. On the title: move to every button with the D-pad. Open and close each
   one (Settings, Credits, slots) and check that the focus comes back each
   time.
3. In Settings: change one setting on each tab, then leave Settings. The pad
   still moves the focus.
4. Start a new game and play the first session: every screen, popup, hint
   and tutorial card. Open and close each overlay (pause, board, map,
   inventory) with the pad.
5. Type a name or a search with the on-screen keyboard if the game has a text
   field.
6. Alt-tab away and back with the mouse, then put the mouse down: the pad
   still works.
7. Save, quit to the title, continue the save, then quit to the desktop with
   the pad.
8. On a Steam Deck or at 1280x800: no text is too small to read, and no
   prompt shows a keyboard or mouse glyph while the pad is in use.

A failed step is a fix and a new build, not a note.

## Steamworks ticks

Before each submit, in the Basic Info tab's Supported Features: tick Full
Controller Support only when all four gates passed on this build. Tick only
the pad families tested (Xbox; PlayStation only when a PlayStation pad was
tested). If the game cannot pass in time, untick Full Controller Support and
remove a recommended Steam Input template, then submit.
