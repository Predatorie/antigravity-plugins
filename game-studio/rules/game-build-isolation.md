---
trigger: model_decision
description: Apply when building, exporting, testing, or configuring Steam, demo, debug, or release game builds.
---

## Keep Demo, Debug and Release Builds Apart

These rules apply to every game project that ships, or will ship, on Steam, and to a game with a demo on any store.

**The demo holds only demo content and demo code.**
- Build the demo from a demo-only set of content and assets. Never ship the full game's content in the demo and lock it at run time.
- Gate full-only code (enums, schemas, sprite keys, UI keys, achievements, and combat behaviors) at compile time (`#if !DEMO` in .NET, export feature tags/filters in Redot/Godot, build configurations in Unreal/GameMaker) and gate all test/capture hooks behind debug flags (`#if DEBUG` in .NET).
- Each demo export runs a file allow-list check that fails on any file outside the demo's allow-list. In .NET/MonoGame builds, also run an automated binary metadata check (`PEReader` over `TypeDefinitions`, `FieldDefinitions`, `MethodDefinitions`, `Constant` blobs, and `#US` UserStrings) that fails if any full-only symbol or debug hook compiles into Release or Demo assemblies.

**Keep build variants, build tools, and packed data isolated.**
- Isolate build outputs per variant using consistent lowercase variant names so case-sensitive Linux filesystems never create duplicate build folders (in .NET/MonoGame: `ship-$(ShipVariant)/` for `IntermediateOutputPath`/`OutputPath` with `-p:ShipVariant=demo`; in Redot/Godot/Unreal/GameMaker: distinct per-variant export presets and staging folders).
- In .NET/MonoGame, strip variant and publish properties (`GlobalPropertiesToRemove="RuntimeIdentifier;SelfContained;TargetFramework;PublishSingleFile;IncludeNativeLibrariesForSelfExtract;PublishReadyToRun;ShipVariant;..."`) on helper build-tool `ProjectReference`s (such as `PackAudio`) so Demo builds never overwrite default tool binaries, and validate path properties with an MSBuild `<Error>` check rejecting shell metacharacters before every MSBuild `<Exec>` call.
- When shipping a signed data integrity manifest alongside packed audio (such as `audio.gapk` in MonoGame), include the audio pack's SHA-256 hash inside the manifest (ordered after audio packing) and derive separate HKDF-SHA256 subkeys for save envelopes vs data manifests.

**The demo cannot touch the full game's data.**
- On any store, the demo has its own save, settings and log folder, and it never reads or writes a file of the full game. On Steam it also has its own app id.
- The demo makes no Steam Cloud calls, and its Steam app has Auto-Cloud off. Only the full game's release build syncs to Steam Cloud.

**A debug build cannot touch release data.**
- A debug build uses its own save, settings and log folder, never the release build's.
- A debug build never starts Steam. Gate the single call that starts Steam (behind `#if DEBUG` in .NET or `NativeSteamBackend.start` in Redot) with no opt-out.
- A release build starts Steam only when the Steam client launched it for the build's own app (`SteamAppId` or `SteamGameId` equals its app id). Otherwise it plays offline with no relaunch through Steam. App id 0 never matches.
- Scripts and automated checks never open that gate; clear `SteamAppId` and `SteamGameId` before starting a build.
- Test Steam features on a private password-protected beta branch with a developer account. Never build or push Steam depots automatically unless the user asks; debug and verify locally first. Reset test stats/leaderboards before launch; never reset a live leaderboard after launch.

- A missing or corrupt packed audio file (`audio.gapk`) at startup must degrade gracefully to silent audio without crashing, and a signed profile that enters an unrecoverable tamper-locked state must present an explicit, localized in-game reset confirmation flow.

Back each rule with a test or export check.
