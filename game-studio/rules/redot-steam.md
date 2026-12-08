---
trigger: glob
globs: "**/project.godot, **/export_presets.cfg, **/*.gdextension, **/addons/steam_bridge/**, **/addons/godotsteam/**"
---

## Redot Games on Steam

This applies when `project.godot` lists the `Redot` feature. A Redot game here
ships on Steam unless its `doc/steam.md` says it does not (a jam game). Before
you add or change Steam features
(achievements, cloud saves, stats, leaderboards, rich presence), build the
GodotSteam extension, change an export preset, or export a Steam build, run the
`redot-steam` skill (`check`), which owns the pinned build, the
`steam_bridge` addon, the presets, and the optional app 480 check.

- Game code calls only `SteamBridge`. The web and DRM-free builds make no Steam
  calls.
- Never use an unofficial Steamworks SDK mirror, never enter Steam credentials,
  and never ship `steam_appid.txt`.
- When a Redot project has no `addons/steam_bridge/` and no `doc/steam.md`, say
  so once and offer to add the Steam layer with the `redot-steam` skill (`new`).
  When the developer says no, write a `doc/steam.md` that says the
  game is not on Steam, so the offer does not come back.
