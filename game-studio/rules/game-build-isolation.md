---
trigger: model_decision
description: Apply when building, exporting, testing, or configuring Steam, demo, debug, or release game builds.
---

## Keep Demo, Debug and Release Builds Apart

These rules apply to every game project that ships, or will ship, on Steam, and to a game with a demo on any store.

**The demo holds only demo content.**
- Build the demo from a demo-only set of content and assets. Never ship the full game's content in the demo and lock it at run time.
- Each demo export runs a check that lists what the package holds and fails on any file outside the demo's allow-list.

**The demo cannot touch the full game's data.**
- On any store, the demo has its own save, settings and log folder, and it never reads or writes a file of the full game. On Steam it also has its own app id.
- The demo makes no Steam Cloud calls, and its Steam app has Auto-Cloud off. Only the full game's release build syncs to Steam Cloud.

**A debug build cannot touch release data.**
- A debug build uses its own save, settings and log folder, never the release build's.
- A debug build never starts Steam. Gate the single call that starts Steam (behind `#if DEBUG` in .NET or `NativeSteamBackend.start` in Redot) with no opt-out.
- A release build starts Steam only when the Steam client launched it for the build's own app (`SteamAppId` or `SteamGameId` equals its app id). Otherwise it plays offline with no relaunch through Steam. App id 0 never matches.
- Scripts and automated checks never open that gate; clear `SteamAppId` and `SteamGameId` before starting a build.
- Test Steam features on a private password-protected beta branch with a developer account. Reset test stats/leaderboards before launch; never reset a live leaderboard after launch.

Back each rule with a test or export check.
