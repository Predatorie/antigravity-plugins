## Lost Window Focus Pauses Without a Menu

In every game, a window that loses focus (alt-tab, a click on another
window, a system dialog) pauses the game with no menu.
- Freeze the play: stop the timers, the clocks and the screen's input, as the
  pause does. Show no pause menu, no overlay and no prompt.
- When the focus comes back, the game goes on by itself. The player presses
  nothing.
- When a menu opened while the window was away (the player pressed the pause
  key), the menu keeps the game frozen. Its own close lets the game go.
- Any pad button press also lets the game go, even while the window is still
  out of focus. A pad reaches a window with no focus, and a player with only a
  pad cannot click the window back, so a hold that waits for the focus leaves
  that player frozen for good (Full Controller Support,
  `controller-support.md`). A button release does not count: the Guide
  button's release opens the Steam overlay.
- The pause key (Escape, pad Start) still opens the pause menu. A pad that
  drops out mid-play may still open it: the player must reach for the pad.
- Back the rule with a test: focus out freezes the play with no menu, and
  focus in lets it go. A pad press with the window still away lets it go too.

Example, 2026-11-24: The Dark Cafe opened its pause menu on each focus loss.
The user had to press Resume after every switch to another window, and said
it was annoying. The fix freezes the screen on focus out and lets it go on
focus in (`App._hold_while_away`, `App._release_hold`).

Example, 2026-11-28: on the beta branch, The Dark Cafe's rush froze when the
window lost focus, and no pad button brought it back until a mouse click. The
hold took a pad press only while the window had the focus. Toxicode does not
freeze on focus loss, so its pad kept working.
