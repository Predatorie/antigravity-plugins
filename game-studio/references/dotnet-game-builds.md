# .NET Game Builds: Security Warnings and Platform Dependencies

Apply these lessons when building or investigating .NET games. Honor each
repository's framework/SDK policy; do not upgrade unrelated projects or
rewrite working decoders solely because of this note.

## Observed OGG decoder signature trigger

Defender once flagged Out of Order's optimized `AudioService.DecodeOgg` as
`Trojan:MSIL/PureLog.ARA!MTB`. The match was traced to its whole-buffer
conversion loop. Bounded chunked reads with explicit little-endian PCM writes
cleared it, and the decoded output was unchanged. This is one observed
classifier trigger, not proof that whole-buffer decoding is unsafe or that
similar warnings are false positives. The evidence is in that repo's
`doc/windows-security-fix.md`.

For new or revised OGG decoding, prefer bounded chunks and explicit PCM byte
order when appropriate. Preserve channel count, sample rate, clipping,
advertised sample limits and valid-sample handling. Verify decoded output
against representative assets. Do not disable compiler optimization, rename
or repack files, or change protection settings merely to make a warning vanish.

For a new warning, inspect the actual detected file and raw Defender/Code
Integrity events. Compare the code, build inputs and artifact with a known
working project before attributing the problem to the runtime or build host.
Do not automatically apply this decoder diagnosis to a different project.
Keep Defender and Smart App Control enabled; do not add exclusions as a fix.
A clean scan certifies only the tested bytes under the recorded signatures.

`dotnet-game-audio.md` is the audio design (packing, decoding, looping
playback). It is not a fix for a Defender match: diagnose one here first.

## Vendored managed bindings must resolve to the selected platform

Steamworks.NET ships platform-specific managed DLLs with the same assembly
identity. MSBuild's default `None` items can expose every vendored copy as a
candidate assembly, letting another platform's DLL win before `HintPath`.
An explicit content-copy workaround with `Private=false` can put the right
file beside the executable while omitting it from `.deps.json`, causing a
startup `FileNotFoundException`.

Where a project vendors bindings in this layout, use the selected RID as a
normal copy-local reference and remove competing managed DLLs from the
default candidate items:

```xml
<ItemGroup>
  <None Remove="lib\steamworks\**\Steamworks.NET.dll" />
  <Reference Include="Steamworks.NET">
    <HintPath>lib\steamworks\$(SteamworksRid)\Steamworks.NET.dll</HintPath>
    <Private>true</Private>
  </Reference>
</ItemGroup>
```

Adapt the paths to the repository. Select the RID explicitly for native
builds and publishes; do not let a Linux development default choose Windows
or Mac bindings. Keep the matching native library in the output.

Validate the published Windows managed binding against the trusted vendored
Windows DLL, require its `steam_api64` import, and require its runtime entry
in `.deps.json`. Linux/macOS bindings use `steam_api`. Test both selection
and runtime registration: file presence and a successful build alone missed
this defect. Single-file packages need their corresponding bundle checks.

## Steam start gate

The game's Steam service init is the one call that starts Steam
(`game-studio/rules/game-build-isolation.md`). Before `SteamAPI.Init`, it
refuses in a debug build (`#if DEBUG`), and unless
`Environment.GetEnvironmentVariable("SteamAppId")` equals the app id:
`SteamAPI.Init` takes no app id and reads that variable, so the gate checks
the id Steam will use. Do not call `SteamAPI.RestartAppIfNecessary`: a game
the Steam client did not launch plays offline. Keep the check in a pure
function that takes the app id and the variable's value, and unit-test it.

## Verification before sharing a repaired build

- Build, format and run the repository's full test suite; include standalone
  tools outside the solution when changing target frameworks.
- When the store page ticks Full Controller Support, the four gates of
  `game-studio/references/controller-support.md` passed on this build.
- Check every shipping product and RID. Normalize embedded resource names
  to forward slashes, and account for Windows line endings in Bash tooling.
- Launch the real app natively with isolated save data and inspect both log
  streams. Reaching title alone is insufficient when audio failures are
  caught and logged; check skipped/failed decode messages and exercise audio.
- Scan the exact final Windows stages and record artifact hashes plus
  Defender signature versions. Distinguish malware detection from unsigned
  application policy blocks. Test clean downloaded installs before promotion.
- Cross-publishing on Mac does not replace native Windows validation. Keep
  commit, SDK, version and exported content equal when comparing build hosts.
- For a .NET 10 migration, review the supported OS floor and single-file
  native-library search behavior. Out of Order uses macOS 14 minimum and
  assembly-directory lookup for its SDL clipboard bridge; these changes still
  require native Mac startup, audio and clipboard checks.

Reference: [Out of Order PR #231](https://github.com/Predatorie/OutOfOrder/pull/231).
The portable evidence and Mac procedure live in that repository's
`doc/windows-security-fix.md`; implementation is in
`OutOfOrder.Game/Audio/AudioService.cs`, `OutOfOrder.Game.csproj`, and
`OutOfOrder.Tests/Architecture/ReleaseFlavorContractTests.cs`.
