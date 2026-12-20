# Redot Games on Steam

The Redot games here ship on Steam (a jam game may not; its `doc/steam.md`
says so). This doc owns the Steam layer they share:
the GodotSteam build, the `steam_bridge` addon, the export presets, and how to
use Steam Cloud, stats, leaderboards and the rest. A game's own `doc/steam.md`
keeps only its decisions, its app id and its status, and points here.

The `redot-steam` skill's templates are the one source of the bridge scripts.
Border Static (`~/RedotProjects/BorderStatic`) was the first game to use this
layer; its `addons/godotsteam/` holds the checked Linux libraries, and its
project files show the settings and presets below. Toxicode
(`~/RedotProjects/Toxicode`) holds the first macOS and Windows libraries.

## Layers

```mermaid
flowchart LR
  Game[Game code] -->|unlock api_name| Bridge[SteamBridge autoload]
  Bridge -->|start, pump, set_unlocked| Native[NativeSteamBackend]
  Bridge -->|no steam feature or extension| Offline[SteamBackend, offline]
  Bridge -->|use_backend, tests| Fake[Fake backend]
  Native -->|call by name| Steam["Steam singleton (GodotSteam 4.21)"]
  Steam -->|C API| Lib[libsteam_api]
  Lib -->|IPC| Client[Steam client]
```

- The game calls only `SteamBridge` (`addons/steam_bridge/steam_bridge.gd`).
- The bridge picks the native backend only when the build has the `steam`
  feature and the `Steam` singleton exists (`steam_bridge.gd`, `_ready`).
  Anything else runs offline, and the game plays the same. The native backend
  refuses to start in a debug build, and in a release build the Steam client
  did not launch for the build's app id (`native_steam_backend.gd`, `start`
  and `launched_by_steam`). A debug build or a local run of a release export
  cannot write to the live app (`game-studio/rules/game-build-isolation.md`).
- The native backend looks the singleton up at run time, so its script parses
  in a build without the extension (`native_steam_backend.gd`, `start`).
- Callbacks are pumped from the bridge's `_process` with `run_callbacks`, not
  embedded, and the bridge runs while the tree is paused.

The bridge wraps achievements, INT stats with the progress pop-up,
leaderboards (KeepBest upload) and rich presence (the template README says how
each behaves). Cloud and the other calls below are raw `Steam` singleton
calls. When a game needs one of them, add it to the bridge (a backend method
plus a fake), so the game still calls only the bridge and the tests still run
without Steam.

## Pinned inputs

| Input | Pin |
| --- | --- |
| RedotSteam port | https://github.com/dominicbytes/redot-steam (MIT), commit `0c03c09` |
| GodotSteam | 4.21 (upstream `8e0b976d`), inside the port |
| redot-cpp bindings | `9e7161bd7a3572a36ffa93109e73169861e9f834` |
| Steamworks SDK | 1.65, at `~/RedotProjects/sdk` (the Win11 machine: `~/RedotProjects/steamworks_sdk_165/sdk`, in `STEAM_SDK`) |
| Engine | Redot 26.3 (`~/RedotProjects/engines/redot-26.3/`) |

- Get the SDK only from the Steamworks partner site; the developer downloads it.
  Never use a mirror. Keep it out of every repo.
- GodotSteam 4.21 does not compile against SDK 1.64
  (`SteamAPI_ISteamNetworkingSockets_SendMessages` has the 1.65 arguments). The
  1.64 SDK at `~/RiderProjects/sdk` is for the MonoGame games only.
- Build from source. Do not ship the port's prebuilt binaries: by its own status
  the port is alpha, and its Linux and macOS builds are not checked on 26.3.
- The port's `scripts/sdk-input-lock.json` matches the official SDK's
  `redistributable_bin` but not its `public/steam` headers. The official SDK wins.

## Build the extension

Build each platform once per pin change, then copy the result into each game.

### Linux x86_64 (and Steam Deck)

Build in the Steam Runtime container, never on the host. A library built on
Fedora links to a newer glibc than the Deck has.

Get the port at its pin first:

```bash
P="$HOME/RedotProjects/vendor/redot-steam"
git clone https://github.com/dominicbytes/redot-steam "$P"
git -C "$P" checkout 0c03c09 && git -C "$P" submodule update --init
git -C "$P" submodule status   # godot-cpp at 9e7161b
```

Then build both targets in the container:

```bash
P="$HOME/RedotProjects/vendor/redot-steam"
IMAGE=registry.gitlab.steamos.cloud/steamrt/sniper/sdk
DIGEST=sha256:bb30053d3cd19d35c76ae69b2790dbaa1430448006f8240cb6d7e723f2d1940e
podman run --rm --userns=keep-id -v "$P":/src:Z \
  -v "$HOME/RedotProjects/sdk":/sdk:ro,z -w /src \
  "$IMAGE@$DIGEST" \
  bash -c 'for t in template_debug template_release; do
    TARGET=$t STEAMWORKS_SDK_PATH=/sdk JOBS=8 bash scripts/build_linux.sh || exit $?
  done'
```

- The digest is the sniper SDK image that made the 2026-11-02 build (created
  2026-10-21). To move to a newer image, rebuild, repeat every check below, and
  record the new digest here.
- `build_linux.sh` reads the SDK folder from `STEAMWORKS_SDK_PATH` and passes it
  to scons as `steam_sdk_path`.
- `build_linux.sh` builds against `redot-api/26.2`; Redot 26.3 loads the result.
- The libraries land in `bin/addons/godotsteam/`.
- Check the glibc floor. The sniper runtime has glibc 2.31; the 2026-11-02 build
  needs at most `GLIBC_2.14`:

  ```bash
  objdump -T libgodotsteam.linux.template_release.x86_64.so \
    | grep -o 'GLIBC_[0-9.]*' | sort -Vu | tail -1
  ```

  Run the same line on `libsteam_api.so` from the SDK; `check-steam.sh` checks
  both.

### Windows x86_64

Build on a Windows machine with the Visual Studio Build Tools (MSVC, C++ x64
tools), Python and `scons` from pip (`python -m SCons`). Use the port's
`scripts/build_windows.ps1`. Toxicode has the first build, from a Win11
machine with VS 18 Build Tools (2026-11-05). The Windows editor loads its
debug library, but no Windows export has booted yet.

Get the port at its pin as in the Linux section (Git Bash), then build both
targets in PowerShell. The script takes the SDK folder as `-SdkPath`.

On a fresh clone, run the first build with `-Jobs 1`. With more jobs, MSVC
compiles before the godot-cpp headers are generated, and the build fails with
`Cannot open include file: 'godot_cpp/variant/array.hpp'`. Later builds can
use more jobs:

```powershell
$P = "$HOME\RedotProjects\vendor\redot-steam"
$Sdk = $env:STEAM_SDK   # the SDK 1.65 folder
$Jobs = 1               # 8 once the headers exist
foreach ($t in "template_debug", "template_release") {
  pwsh -NoProfile -File "$P\scripts\build_windows.ps1" -Target $t -SdkPath $Sdk -Jobs $Jobs
  if ($LASTEXITCODE -ne 0) { throw "build failed: $t" }
}
```

- The script reads `REDOTSTEAM_PYTHON` for the Python to run. When the
  port's `.work/python` or `.work/toolchain/winlibs/mingw64/bin` exist
  (other port scripts make them), it sets `PYTHONPATH` to the first and puts
  MinGW first on `PATH`. Build from a clone without `.work/`, so the build
  uses MSVC and the pip `scons`.
- The script defaults to `redot-api/26.2`, `target_path=bin` and
  `include_steam_runtime=no`, as `build_linux.sh` does.
- The libraries land in `$P\bin\addons\godotsteam\win64\`. Copy only the
  two `.dll` files; the `.lib` and `.exp` files are link inputs.
- Copy `steam_api64.dll` from the `redistributable_bin\win64\` folder of
  the same SDK as `-SdkPath`, beside them in the game's
  `addons/godotsteam/win64/`. Then hash the three files there. `--text`
  keeps the two-space form of the Linux file; Git Bash's default writes a
  `*` before each name:

  ```bash
  cd addons/godotsteam/win64
  sha256sum --text *.dll > SHA256SUMS && sha256sum -c SHA256SUMS
  ```

- Add these lines to the existing sections of the game's `.gdextension`:

  ```ini
  [libraries]
  windows.debug.x86_64 = "res://addons/godotsteam/win64/libgodotsteam.windows.template_debug.x86_64.dll"
  windows.release.x86_64 = "res://addons/godotsteam/win64/libgodotsteam.windows.template_release.x86_64.dll"

  [dependencies]
  windows.x86_64 = { "res://addons/godotsteam/win64/steam_api64.dll": "" }
  ```

- Check the load: in a headless script run of the Windows editor,
  `Engine.has_singleton("Steam")` is true.
- The two GodotSteam DLLs are not signed; `steam_api64.dll` has Valve's
  signature. A Windows build needs no signing for Steam.

### macOS universal

Build on a Mac with Xcode and Homebrew `scons` (`brew install scons`). The
port has no macOS script, so call scons directly. Toxicode
(`~/RedotProjects/Toxicode`) has the first build, from an Intel Mac with
Xcode 26.3 (2026-11-05). The Mac editor loads its debug library, but no
macOS export has booted yet and no arm64 slice has run.

Get the port at its pin as in the Linux section, then build both targets. The
subshell stops at the first failed target and returns its exit code:

```bash
P="$HOME/RedotProjects/vendor/redot-steam"
(cd "$P" && for t in template_debug template_release; do
  scons platform=macos arch=universal macos_deployment_target=10.15 \
    target=$t redot_api_dir=redot-api/26.2 \
    steam_sdk_path="$HOME/RedotProjects/sdk" include_steam_runtime=yes \
    target_path=bin target_name=godotsteam -j"$(sysctl -n hw.ncpu)" || exit $?
done)
```

- `redot_api_dir`, `target_path` and `target_name` repeat the SConstruct
  defaults, as `build_linux.sh` does.
- The build writes three flat universal `.dylib` files (x86_64 + arm64) to
  `$P/bin/addons/godotsteam/osx/`: the two GodotSteam libraries, and
  `libsteam_api.dylib` from the same SDK (`include_steam_runtime=yes`).
- Set `macos_deployment_target`. Without it the floor is the build host's
  macOS (15.0 on the first build). 10.15 is the floor of the SDK's
  `libsteam_api.dylib`; arm64 is 11.0 either way. Check every slice of the
  three files:

  ```bash
  cd "$P/bin/addons/godotsteam/osx"
  for f in *.dylib; do for a in x86_64 arm64; do
    echo "$f $a $(otool -arch $a -l "$f" | grep -A4 LC_BUILD_VERSION | grep minos)"
  done; done
  ```

- Copy the three files from `osx/` into the game's
  `addons/godotsteam/macos/`. Then hash them there with
  `shasum -a 256 *.dylib > SHA256SUMS`.
- The GodotSteam libraries load `@loader_path/libsteam_api.dylib`
  (`otool -L`), so `libsteam_api.dylib` must sit beside them in the app.
  Add these lines to the existing sections of the game's `.gdextension`.
  The plain `macos` key packs the dependency for every macOS architecture.
  An export packs only the first `[dependencies]` line whose dotted parts are
  all among its tags. A universal build has the `universal` tag, not `x86_64`
  or `arm64` (checked on Redot 26.3, 2026-11-05). So `macos.universal` works
  for a universal preset only, and a universal export drops `macos.x86_64`.
  `check-steam.sh --release` reports a Steam preset whose packed dependency
  line is missing or does not name the Steam API library:

  ```ini
  [libraries]
  macos.debug = "res://addons/godotsteam/macos/libgodotsteam.macos.template_debug.universal.dylib"
  macos.release = "res://addons/godotsteam/macos/libgodotsteam.macos.template_release.universal.dylib"

  [dependencies]
  macos = { "res://addons/godotsteam/macos/libsteam_api.dylib": "Contents/Frameworks" }
  ```

- Check the load: in a headless script run of the Mac editor,
  `Engine.has_singleton("Steam")` is true.
- Signing: only the arm64 slices of the GodotSteam libraries have the
  linker's ad-hoc signature, and `libsteam_api.dylib` has Valve's. The macOS
  export signs every library in the app with the game's Developer ID, then
  the app is notarized. Keep code signing on in the macOS preset.
- Notarize only a release build that goes to Steam: the build script signs
  with the Developer ID and notarizes only for `--release` or `--upload`. A local export
  stays ad-hoc signed and gets no check record, so no upload takes it
  (the developer's rule, 2026-11-19; Neuro-Market `tools/steam/build.sh`).
- `check-steam.sh` reads the floor of every slice (`macho_minos.py`, no
  `otool` needed) and reports one newer than 10.15 on x86_64 or 11.0 on
  arm64.

A platform without a checked build ships offline (no achievements). Shipping a
Steam build that way is a release blocker.

## Add Steam to a game

`/redot-steam new` does these steps, with the bridge scripts from its
templates. `/redot-steam check` checks a project against them.

1. Copy `addons/steam_bridge/` from the `redot-steam` skill's templates. It needs the game's
   `Log` autoload with `info()`, `warning()` and `error()`, or one static
   `class_name Log` with the same three functions, each taking a category and
   a message. Not both: Redot rejects a `Log` autoload beside a `class_name Log`.
2. Copy `addons/godotsteam/`: the `.gdextension`, each platform folder with its
   own `SHA256SUMS` (for example `linux64/SHA256SUMS`), `LICENSE.txt`,
   `LICENSE-redot-cpp.txt` and `THIRD_PARTY_NOTICES.txt`. Keep the notices as `.txt`, so a filter can ship
   them. List in the `.gdextension` only the platforms that passed their check.
3. Add the autoload `SteamBridge` = `res://addons/steam_bridge/steam_bridge.gd`.
4. Set `steam_bridge/app_id` in the project settings. Leave it at 0 until the
   game has an app id; with 0 the bridge never starts Steam. The bridge also
   reads `steam_bridge/feature`, the export feature that turns Steam on
   (default `steam`).
   Both settings honor feature overrides (`get_setting_with_override`): a
   demo export with a `demo` feature sets `steam_bridge/app_id.demo` to the
   demo's own app id. Without that line the demo starts Steam as the full
   game. In `project.godot` the first matching override wins and the dotted
   parts of one key are OR, so keep `.debug` lines above `.demo` lines.
   Leave GodotSteam's own `[steam]` settings at their defaults:
   `initialization/initialize_on_startup` (and its
   `processes/initialize_on_startup` form) off, and its `app_id`, `demo_id`,
   `playtest_id` and `tool_id` at 0. With auto-start on, GodotSteam starts
   Steam when it loads, under those ids, before the bridge's debug and launch
   gates run. The bridge never reads them. `check-steam.sh` reports both.
5. Set up the export presets:

   | Preset | `custom_features` | Filters |
   | --- | --- | --- |
   | Linux (Steam) | `steam` | `include_filter="addons/godotsteam/*.txt"` |
   | Windows (Steam), macOS (Steam) | `steam` | Exclude `addons/godotsteam/*` until the platform's build passes; then include the notices |
   | Web, DRM-free | none | Exclude `addons/godotsteam/*` |

6. Add `addons/steam_bridge/` to the game's compile check, and test the game's
   Steam calls through `SteamBridge.use_backend()` with a fake backend. Also
   check that `use_backend(NativeSteamBackend.new())` leaves the bridge
   offline: the tests run in a debug build, so this proves a debug build
   never starts Steam. Test `NativeSteamBackend.launched_by_steam` too: true
   only when `SteamAppId` or `SteamGameId` equals the build's app id, and
   never for app id 0.
7. Write the game's `doc/steam.md`: the app id, the achievement list, the cloud
   paths and the status per platform, with a pointer to this doc.

Opening the project in the editor on a platform with no library logs a load
error for the extension. It is harmless.

## Debug saves

A debug build keeps its own `user://` folder
(`game-studio/rules/game-build-isolation.md`). Debug and release builds of one
project share `user://` by default, because both read
`application/config/name`. Split them with a `debug` feature override in
`project.godot`:

```ini
[application]
config/use_custom_user_dir=true
config/custom_user_dir_name="<Game>"
config/custom_user_dir_name.debug="<Game>-Debug"
config/custom_user_dir_name.demo="<Game>-Demo"
```

A game with a demo also needs the `.demo` line, so the demo's release export
keeps its saves, settings and achievement record apart from the full game's.
For each preset with the `demo` feature, `check-steam.sh` resolves the folder
its release and debug exports use, first matching override first, on each
architecture of the preset. It reports the release folder when it is the full
game's or `use_custom_user_dir` is not true, and the debug folder when it is
the release demo folder. Keep `.debug` first, then `.demo`, then any other
override a demo export matches (`.release`, `.pc`, a platform).

The dotted parts of one key are OR, so no line can name "debug and demo". A
debug export of the demo uses `<Game>-Debug`, the full game's debug folder.
Both are debug builds, so no release data is touched.

Verified on Redot 26.3 (Toxicode PR #149): the override applies before
`user://` opens. A run from the editor, the test run and a debug export use
`<Game>-Debug`; a release export uses `<Game>`. In a release Web export,
`user://` is `/userfs/<Game>` in IndexedDB; a debug Web run uses
`/userfs/<Game>-Debug`.

- A project test checks the debug folder name: in the test run,
  `OS.get_user_data_dir().get_file()` is `<Game>-Debug`.
- With a custom folder there is no `app_userdata` path. An export check that
  boots the game with `user://` redirected to a temp folder (on Linux, set
  `XDG_DATA_HOME` and `HOME` to it) must look for the custom folder name:
  `<Game>` for a release binary, `<Game>-Debug` for a `.pck` run on the editor
  binary, which is a debug build.
- Saves made before the split stay in the old `app_userdata/<name>` folder,
  and the game no longer reads them.

Until a game has this split, testing in it can touch the release saves, so say
so before Steam work in that game.

## Check a build with app 480

This check is optional. The required Steam test is the release build on a
private Steam test branch (see "Keep Demo, Debug and Release Builds Apart").
Use this check for a fast local test of Steam start-up before an upload.

1. Start the Steam client and sign in (the developer does this).
2. Set `steam_bridge/app_id` to 480 for the check, and set the real id back
   after it. The release check refuses 480, so a build cannot ship with it.
   A feature override that the preset matches (`app_id.demo`, a platform
   override) wins over `app_id`: set that key instead.
3. Make a release export of the Steam preset: a debug build never starts
   Steam. Move the game's release save folder aside first and put it back
   after, so the game sends none of its own achievement names to Spacewar.
4. Start the game with `SteamAppId=480` in its environment, as the Steam
   client would set it (the developer does this, by hand: no script or
   agent sets this variable for a build). Without it, the bridge stays
   offline. The log shows `[steam] online`.
   - Linux: `SteamAppId=480 ./Game.x86_64`
   - Windows (PowerShell): `$env:SteamAppId = "480"; .\Game.exe`
   - macOS: `SteamAppId=480 ./Game.app/Contents/MacOS/Game` (the `open`
     command does not pass the variable on), from the folder that holds
     the `.app`, never the project folder: there the build loads the
     project's GodotSteam ("A Dock Icon With No Window From the Start" in
     `rules/redot-window-focus.md`)
5. Unlock and clear a Spacewar achievement, for example `ACH_TRAVEL_FAR_ACCUM`
   (`setAchievement`, `storeStats`, `getAchievement`, `clearAchievement`).
6. For a leaderboard, use `findOrCreateLeaderboard` on a test name, so the check
   does not depend on a board that Spacewar defines.

The Steam API prints the player's Steam ID to stdout at start. On Linux that
text does not reach `user://logs` (checked 2026-11-02). Check again on Windows
and macOS. Never pass the Steam ID, or the persona name, to the game's log.

## Steam Cloud

### Auto-Cloud (the default, no code)

Set it up in the Steamworks dashboard (Application > Steam Cloud). Steam syncs
the files that match a root, a path and a pattern on each OS. Sync the saves and
the settings; leave the logs local.

A game with the debug split ("Debug saves") sets
`application/config/use_custom_user_dir`, and its release `user://` is then the
OS data folder plus `<Game>`:

| OS | Release `user://` | Auto-Cloud root |
| --- | --- | --- |
| Windows | `%APPDATA%\<Game>\` | `WinAppDataRoaming` |
| Linux | `$XDG_DATA_HOME/<Game>/`, default `~/.local/share/<Game>/` (checked on 26.3) | `LinuxXdgDataHome` |
| macOS | `~/Library/Application Support/<Game>/` | `MacAppSupport` |

For each root, set Subdirectory to `<Game>` or a folder inside it (for
example `<Game>/saves`), Pattern to the file names, and Recursive off. The
literal `<Game>` subdirectory keeps `<Game>-Debug` out. Never sync the bare
root with Recursive on: it would also sync `<Game>-Debug`.

Without a custom folder, `user://` is the Redot data folder plus
`app_userdata/<project name>` (`application/config/name`):

- Windows: `%APPDATA%\Redot\app_userdata\<name>\`
- Linux: `~/.local/share/redot/app_userdata/<name>/`
- macOS: `~/Library/Application Support/Redot/app_userdata/<name>/`

That folder is `Redot`, not `Godot`. Pick the dashboard's root for each OS and
check the paths in Steamworks when you set it up, then confirm on each OS that a
save made on one machine loads on another.

### Remote Storage (when the game needs control)

Use the API only when Auto-Cloud cannot do the job, for example a save that must
merge or a file the game names at run time. The game then writes to Steam
instead of to `user://`, so keep a local copy for the offline build.

| Call | Use |
| --- | --- |
| `isCloudEnabledForAccount()`, `isCloudEnabledForApp()` | Check that the player has cloud on |
| `fileWrite(file, data, size)` | Write a `PackedByteArray` |
| `fileRead(file, data_to_read)` | Read; returns a Dictionary |
| `fileExists(file)`, `fileDelete(file)`, `fileForget(file)` | Manage one file |
| `beginFileWriteBatch()`, `endFileWriteBatch()` | Group the writes of one save |
| `fileWriteAsync`, `fileReadAsync` | Signals `file_write_async_complete`, `file_read_async_complete` |
| `getQuota()`, `getFileCount()`, `getFileNameAndSize(index)` | Space and listing |

Never mix Auto-Cloud and Remote Storage on the same file.

## Stats and achievements

Set up each stat and achievement in the dashboard first, and publish it there.
Use the API names in code.

| Call | Use |
| --- | --- |
| `setAchievement(name)`, `getAchievement(name)` | Unlock; read (`achieved` key) |
| `getAchievementAndUnlockTime(name)` | Read with the unlock time |
| `clearAchievement(name)`, `resetAllStats(achievements_too)` | Tests only |
| `setStatInt`, `setStatFloat`, `getStatInt`, `getStatFloat` | Stats |
| `indicateAchievementProgress(name, current, max)` | The progress pop-up |
| `storeStats()` | Send the changes; signal `user_stats_stored` |
| `requestGlobalStats(history_days)`, `getGlobalStatInt` | Global stats |

- GodotSteam 4.21 has no `requestCurrentStats`. Steam loads the current
  player's stats at start (SDK 1.61 and later).
- Signals: `user_stats_received`, `user_stats_stored`, `user_achievement_stored`.
- Call `storeStats()` after a batch of changes, not after each one.
- With Steam in offline mode, Steam keeps unlocks for the signed-in account and
  sends them later, so the bridge keeps no local ledger. It retries an unlock
  that Steam refuses, or a failed store, every 10 seconds for the rest of the
  session. The bridge stores at most once a frame, so a burst of unlocks shares
  one `storeStats()`. As it shuts down, it tries the refused unlocks once more
  and stores what is left.

## Leaderboards

Create each board in the dashboard (name, sort method, display type), or with
`findOrCreateLeaderboard` during development.

| Call | Result signal |
| --- | --- |
| `findLeaderboard(name)` | `leaderboard_find_result(leaderboard_handle, found)` |
| `findOrCreateLeaderboard(name, sort_method, display_type)` | `leaderboard_find_result` |
| `uploadLeaderboardScore(score, keep_best, details, handle)` | `leaderboard_score_uploaded(success, this_handle, this_score)` |
| `downloadLeaderboardEntries(start, end, type, handle)` | `leaderboard_scores_downloaded(message, leaderboard_handle, leaderboard_entries)` |
| `downloadLeaderboardEntriesForUsers(users_id, handle)` | `leaderboard_scores_downloaded` |

- Enums: `LEADERBOARD_SORT_METHOD_ASCENDING` / `_DESCENDING`,
  `LEADERBOARD_DISPLAY_TYPE_NUMERIC` / `_TIME_SECONDS` / `_TIME_MILLISECONDS`,
  `LEADERBOARD_DATA_REQUEST_GLOBAL` / `_GLOBAL_AROUND_USER` / `_FRIENDS` /
  `_USERS`.
- Always pass the handle. A handle of 0 means the board of the last find or
  upload result, so with two boards in flight a score can go to the wrong one
  (`godotsteam.cpp:6895`, `:8970`, `:9041`).
- These are call results: they arrive through `run_callbacks`, so `await` the
  signal and give it a timeout. The bridge pumps callbacks every frame.
- `this_score` holds `score`, `score_changed`, `global_rank_new` and
  `global_rank_prev`. Each downloaded entry holds `score`, `steam_id`,
  `global_rank`, `details` and `ugc_handle`.
- `keep_best` true keeps the player's best score; false overwrites it.
- Show other players by persona name from Steam, never by a name the game stores.

## Other features

- **Rich presence:** `setRichPresence(key, value)`, `clearRichPresence()`. Set
  up the localization tokens in the dashboard first.
- **Overlay:** `isOverlayEnabled()`, `activateGameOverlay(type)`. The signal
  `overlay_toggled(active, user_initiated, app_id)` is the place to pause the
  game.
- **Language:** `getCurrentGameLanguage()` gives the language the player picked
  in Steam. Map it to the game's locale at start.
- **Ownership:** `isSubscribed()`, `isSubscribedApp(app_id)` for a DLC check.

## Release tools

A game's export, boot and upload scripts are in its `tools/` folder. No skill
holds them yet, so a new game copies them from a game whose Steam build
passed (`tools/redot.sh`, `tools/export-steam.sh`, `tools/steam/`). The
copy keeps these three guards. Run `check-steam.sh` on the game that you
copy from first: it must print `Steam layer OK`.

In a plain check, `check-steam.sh` reads the files under `tools/` for the
guards (not a folder whose name starts with a dot). For guard 1 it reads the
shell, GDScript and Python files (`.sh`, `.bash`, `.command`, `.gd`, `.py`).
For guards 2 and 3 it reads the shell files only. It stops with a finding
when it cannot read one of these files.

The check reads text, one line at a time. Its limits:

- It does not prove that a clear or a pin runs.
- It does not find a name that a script builds from parts, an environment
  file, a script of another type or in another folder, or text after a NUL
  byte.
- It takes each word after `unset` as a clear, so it does not report
  `FOO=unset SteamAppId=480 ./game`.
- It reports a message or a here-document line that holds `WINEPREFIX=`,
  unless the line starts with `echo` or `printf`.

1. **A tool starts every build with no Steam launch variable**
   (`game-studio/rules/game-build-isolation.md`). The script that each tool
   sources (`tools/redot.sh`) clears both, and so does each place that starts
   an exported build:

   ```bash
   unset SteamAppId SteamGameId
   ```

   The boot check proves that the build loaded GodotSteam by the launch
   gate's log line, `not launched by Steam: Steam stays off`, and fails on a
   log with `online`, `Steam did not start` or `steamInitEx returned`: the
   bridge logs the first and its backend the two others, only past the gate
   (The Dark Cafe: `boot_steam_check` in `tools/redot.sh`).

   A tool names `SteamAppId` or `SteamGameId` only to clear it.
   `check-steam.sh` reports each other line that names one, in any letter
   case: a set, an export, a container option, a read or a message. The
   clears it knows are `unset`, `env -u` and `env --unset=` in a shell
   script, `OS.unset_environment` in GDScript, and `os.environ.pop` and
   `del os.environ[...]` in Python. Write each clear on one line, with the
   bare names and no comment after it. The check reports a quoted name
   (`unset "SteamAppId"`), a loop over the names, an `unset` that goes on
   to the next line, and `os.unsetenv`. A comment line does not count. In a
   message, write "the Steam launch variables".
2. **A Wine runner clears both names in every letter case.** Wine hands the
   caller's variables to the game, and Windows finds a variable under any
   case of its name, so `STEAMAPPID` opens the gate too. Use shell builtins:
   a `grep` here clears nothing under `GREP_OPTIONS=--color=always`.

   ```bash
   while IFS= read -r name; do
   	case $name in
   	[Ss][Tt][Ee][Aa][Mm][Aa][Pp][Pp][Ii][Dd] | [Ss][Tt][Ee][Aa][Mm][Gg][Aa][Mm][Ee][Ii][Dd]) unset "$name" ;;
   	esac
   done < <(compgen -v)
   ```

   `check-steam.sh` reports a shell script under `tools/` that assigns
   `WINEPREFIX` or has `wine` or `wine64` as a command, and has neither
   these two case patterns outside a comment nor an `env -i` start. The
   patterns go in the script that runs Wine: a clear in a file that it
   sources does not count. The check does not see Wine behind a variable
   (`"$wine" game.exe`) in a script that assigns no `WINEPREFIX`.
3. **The build pins the checks it runs from the skills folder.** A build
   script that runs `check-steam.sh` from `game-studio/skills/redot-steam/scripts/` runs whatever
   that checkout holds. Under `tools/`, a tracked `skills.sha256` holds
   the SHA-256 of `check-steam.sh`, of each file it loads (`macho_minos.py`
   and each `.gd` file of the bridge templates) and of each other check the
   build runs. The build compares the sums before the first check and again
   after the last one, and stops on a file that is missing or has another
   sum (Toxicode: `tools/steam/skills.sh`, with `--pin` to write the sums
   after a review of a synced-plugins change). `check-steam.sh` reports a
   shell script that names `check-steam.sh` when `tools/` has no
   `skills.sha256` or no shell script names that file, a second
   `skills.sha256` under `tools/`, and each file it loads that the sums
   file does not pin with a SHA-256. It does not compare the sums: the
   build does.

## Release checklist

`/redot-steam release-check <export dir>` checks the items a script can see.

- When the store page ticks Full Controller Support, the four gates of
  `game-studio/references/controller-support.md` passed on this build (audit test, scan,
  manual pad pass, store ticks).

- The `.gdextension` lists each shipped platform, and that platform's build
  passed its test on a private Steam test branch.
- Each platform folder's `SHA256SUMS` matches its libraries
  (`sha256sum -c SHA256SUMS` in that folder).
- The Linux GodotSteam library and `libsteam_api.so` need no glibc newer than
  the Steam Runtime's.
- No `steam_appid.txt` in the export folder.
- `steam_bridge/app_id` holds the game's real app id, not 0 or the 480 of
  the optional app 480 check.
- The app id each Steam preset starts Steam under, after its feature
  overrides, is a real one, and a preset with a `demo` feature starts under
  its own app, not the full game's.
- The notices (`addons/godotsteam/*.txt`) are in the pack, and the credits
  screen shows them.
- The web and DRM-free builds log `[steam] offline` and make no Steam calls.
- A release export started outside the Steam client logs `not launched by
  Steam: Steam stays off` under the `steam` tag. The launch check assumes the Steam
  client sets `SteamAppId` for the game it starts, as `steam_api` itself
  expects. On each platform's private test branch, check that the log
  shows `[steam] online`.
