# steam_bridge

A small GDScript layer between a Redot game and Steam. Copy this folder into a
project to use it there; it has no game code in it.

## Use

1. Add the autoload `SteamBridge` = `res://addons/steam_bridge/steam_bridge.gd`.
2. Set `steam_bridge/app_id` in the project settings (0 keeps Steam off).
3. Give each Steam export preset the custom feature `steam`. Other presets
   (web, DRM-free) run on the offline backend and make no Steam calls.
4. Call the bridge where the game earns something:
   - `unlock("ACH_NAME")` for an achievement;
   - `add_stat("STAT_NAME", delta)` for an INT stat, and
     `show_progress("ACH_NAME", current, maximum)` for Steam's progress pop-up;
   - `post_score("BOARD", score, details)` for a leaderboard (KeepBest);
   - `set_presence(key, value)` and `clear_presence()` for rich presence.
   Create every stat, achievement and board in the Steamworks dashboard first.

## Behavior

- The native backend runs only when a release build has the `steam` feature
  and the GodotSteam extension singleton `Steam` is loaded. Anything else is
  offline. A debug build, and a release build the Steam client did not
  launch for its app id, never start Steam (`NativeSteamBackend.start`; the
  rule is in `~/.claude/rules/game-build-isolation.md`). Test Steam with the
  release build on a private Steam test branch, or locally under app 480
  ("Check a build with app 480" in `~/.claude/skills/global/redot-steam.md`).
- No local ledger. Steam in offline mode caches unlocks for the signed-in account
  and sends them later. While online, an unlock Steam refuses (stats not loaded
  yet, or no such API name) and a failed store are tried again every 10 seconds
  for the rest of the session. The bridge stores at most once a frame, so the
  unlocks of one frame share one store, and an achievement Steam already has
  costs none. As it shuts down, it gives the refused unlocks one more try and
  stores what is left.
- Stats: each add is its own `setStatInt` (the stat read from Steam's cache
  plus the delta), in order, so the dashboard's Max Change holds. Steam takes
  no stat write before it has loaded the player's stats, so adds wait and are
  tried again with the refused unlocks. A refused stat holds up only its own
  later adds, and an add still refused after 6 retries (a wrong API name, or
  past the stat's Max Change) is dropped and logged. `stat_changed(api_name, value, before)` reports each new total and the one before it.
- Boards: one find or upload is in flight at a time, because Steam's answer to
  a find does not name the board. Found handles are kept, and an upload never
  sends handle 0 (GodotSteam reads 0 as "the last board found"). A call with
  no answer in 10 seconds is dropped and logged; `score_posted(board, ok)`
  reports each score. Scores still queued when the game closes are logged and
  dropped.
- Logs go through the game's `Log` (system `steam`): a `Log` autoload, or a
  static `class_name Log`, with `info()`, `warning()` and `error()` that each
  take a category and a message. A game has one or the other, not both.
- Callbacks are pumped from `_process`, not embedded in the extension, and the
  bridge runs while the tree is paused.
- Tests swap in a fake backend with `use_backend()`.

## The extension

The native backend calls the GodotSteam 4.21 API (`steamInitEx`,
`run_callbacks`, `getAchievement`, `setAchievement`, `storeStats`,
`getStatInt`, `setStatInt`, `indicateAchievementProgress`, `findLeaderboard`,
`uploadLeaderboardScore`, `setRichPresence`, `clearRichPresence`,
`steamShutdown`, and the signals `leaderboard_find_result` and
`leaderboard_score_uploaded`). The extension itself is not in this folder. It is built from
pinned source per platform, as `~/.claude/skills/global/redot-steam.md` says
(`global/redot-steam.md` in the claude-skills repo). The project's
`doc/steam.md` records the pins its libraries were built from.

## Cloud saves

Saves need no code: use Steam Auto-Cloud in the Steamworks dashboard and point
it at the game's `user://` save folder for each OS.
