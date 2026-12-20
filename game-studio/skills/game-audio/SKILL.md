---
name: game-audio
description: >-
  Sets up and audits the packed audio design in a MonoGame/.NET game: WAV
  cues and music in one pack, music encoded from WAV with oggenc, the
  Defender-safe OGG decode, looping SoundEffect playback, and no loose
  audio in the output. Use for /game-audio new (add it to a MonoGame
  project), /game-audio check (check a game against the audio rules, then
  list how its code differs from the templates), /game-audio release-check <dir>
  (find loose audio in any engine's export), or when adding sound or music
  to a MonoGame game.
---

# game-audio

The templates in `templates/` are the one source of the audio code. They are laid out like a
small game and build as they are: Copy `templates/` to a temp directory and run `dotnet test tests/Tests/Tests.csproj` to verify them. The rules behind them are in
`game-studio/skills/game-audio/references/dotnet-game-audio.md`; read it before you change a game's audio.

Every mode works on a MonoGame repo except `release-check`, which takes any engine's export.

## The copy map

Each row is a template, where it goes in the game, and how `check` treats it. `<Root>` is the
game's root namespace (step 1 of `new`).

| Template | Game target | `check` |
| --- | --- | --- |
| `src/Core/Audio/*.cs` | `<core project>/Audio/` | compared |
| `tools/PackAudio/*.cs` | `tools/<Root>.PackAudio/` | compared |
| `tools/PackAudio/PackAudio.csproj` | `tools/<Root>.PackAudio/<Root>.PackAudio.csproj`, with its `ProjectReference` pointed at the core project | not compared |
| `src/Game/Audio/*.cs` except `MusicCatalog.cs` | `<game project>/Audio/` | compared |
| `src/Game/Audio/MusicCatalog.cs` | `<game project>/Audio/`, once | never: the game owns it |
| `build/GameAudio.targets` | `build/GameAudio.targets` | compared |
| `tests/Tests/Audio/*.cs` | `<tests project>/Audio/` | compared |
| `content/sounds/cue.wav`, `content/music/tone.ogg`, `content/music/tone_2.ogg` | the same paths under the game's content folder, once, as placeholders | never |

The other template files (`Directory.*.props`, the harness `Core`, `Game` and `Tests` csproj
files, `content/credits.txt`) belong to the harness only. Use them as the model for the game's
wiring; do not copy them.

**Namespaces.** In every copied file, replace the literal text `GameAudioTemplate.Tests` with
`<Root>.Audio.Tests`, then `GameAudioTemplate` with `<Root>.Audio`. Use a plain string
replacement, not a regular expression. `check` reverses the two replacements before it compares.

**Build and test commands.** Build and test through the tests project:
`dotnet test <tests project csproj>` builds the game, the core project and the tool with it. Use
the solution instead when the repo has one.

## /game-audio new

1. **Find the projects.** Require a git repo with a clean tree. On `main` or `master`, create
   `feature/mg/game-audio` first. Then find:
   - the game project: the `*.csproj` that references `MonoGame.Framework.*`. More than one →
     ask which with `AskUserQuestion`.
   - `<Root>`: its `RootNamespace`, else its project name.
   - the core project: a class library the game references with no MonoGame reference. None →
     create `src/<Root>.Core/<Root>.Core.csproj` from the harness `src/Core/Core.csproj`. The
     game cannot take the Core files itself: the pack tool references the core project, and the
     game's build runs the tool, so a tool that referenced the game would build it in a loop.
   - the tests project: an xunit project that references the game. None → ask whether to create
     `tests/<Root>.Tests` from the harness `tests/Tests/Tests.csproj`, or stop.
   - the content folder: the folder of loose files the game ships (not the MGCB `Content/`
     folder of `.mgcb` sources). None → use `content/` at the repo root.
2. **Copy.** Copy each row of the copy map with the namespaces replaced. Leave a target that
   exists alone and list it as skipped; for a compared row, run `check` after `new` instead.
   The template files start with `#nullable enable`, so they build whatever the project's
   `Nullable` setting is.
3. **Wire the game project.** The harness `src/Game/Game.csproj` is the model:
   - `<ImplicitUsings>enable</ImplicitUsings>` in each project that receives template files,
     when it is not on already.
   - `<PackageReference Include="NVorbis" />` at the version MonoGame itself depends on (rule 10):
     restore, then read the `NVorbis` dependency of `MonoGame.Framework.DesktopGL` in
     `obj/project.assets.json`. Pin it where the repo pins versions. When the MonoGame reference
     floats (`3.8.*`), ask whether to pin it to the exact version that restored, because a newer
     MonoGame can move its NVorbis dependency.
   - A reference to the core project when it is separate, and
     `<InternalsVisibleTo Include="<tests assembly name>" />`.
   - When the game has a `Content` glob over the content folder, add
     `sounds\**;music\**;music-src\**` to its `Exclude`. When it has none, add none.
   - The pack settings and the import, at the end of the project:

     ```xml
     <PropertyGroup>
       <GameAudioContentRoot>$(MSBuildProjectDirectory)\<path to the content folder></GameAudioContentRoot>
       <GameAudioPackTool>$(MSBuildProjectDirectory)\<path to tools\<Root>.PackAudio\<Root>.PackAudio.csproj></GameAudioPackTool>
       <GameAudioOutputFolder>content</GameAudioOutputFolder>
     </PropertyGroup>
     <Import Project="<relative path>\build\GameAudio.targets" />
     ```

     `GameAudioOutputFolder` is where the pack lands in the output. File systems on Linux are
     case-sensitive, so use the game's own spelling of its loose-content folder.
4. **Wire the tests project** like the harness `tests/Tests/Tests.csproj`: references to the core,
   game and tool projects, and the `GameAudioContentRoot` and `GameAudioOutputDirectory`
   assembly metadata, pointing at the game's content folder and its build output.
5. **Large files.** Add `*.wav binary` and `*.ogg binary` to `.gitattributes` above any LFS
   line, then run `git lfs track "<content folder>/music-src/*.wav"`. The LFS line must come
   last for those files, because a later `binary` line would unset its filter.
6. **Verify.** Run `oggenc --version`. Missing → stop and give the install line from
   `tools/PackAudio/OggEncoder.cs`. Run the build and the full test suite, and fix the wiring
   until both are green. Then run `bash <synced-plugins>/game-studio/skills/game-audio/scripts/audio-guard.sh --scan .`:
   no output and exit 0 means clean; report each line it prints.
7. **Report and stop.** List the files added, wired and skipped. Say that:
   - the three placeholder sounds are generated tones that pass the tests, that
     `MusicCatalog.cs` names them, and that the game replaces both with its real cues and tracks;
   - nothing in the game calls the audio code yet. The game creates one `CueBank` and one
     `MusicPlayer` from `AudioPack.Open(<output content folder>/audio.gapk)` at startup, calls
     `MusicPlayer.Update` every frame, and disposes both on exit.

   Commit the green work on the branch, then ask the user for the next action.

## /game-audio check

Runs on any MonoGame repo, on request. It answers two questions, in this order: does the game
meet the rules in `game-studio/skills/game-audio/references/dotnet-game-audio.md`, and how does its code differ from the
templates? A failed rule is a finding. A template difference is information, unless the game
uses the template design. The skill reads and reports, and changes nothing until the user
approves a change. Its one write before then is the Release build of step 3, into `bin/` and
`obj/`.

1. **Find the projects and `<Root>`** as in step 1 of `new`, with no branch and no new
   project. A dirty tree is fine up to step 6; step 7 needs a clean one. Leave out `bin/`,
   `obj/` and `.worktrees/` when you search, because worktrees hold copies of every
   project. A repo with no audio pack has not adopted the design: say so, offer `new`, and stop.
   A pack with its own name and format (`audio.qpak`, `.mcpk`) is a pack.
2. **Name the design.** The game uses the **template design** when its game project imports
   `build/GameAudio.targets`. Otherwise it has its **own design**: a pack, a decoder and a
   player written before the templates or apart from them.
3. **Check the rules**, for both designs. Each line is **pass**, **fail**, **unclear** or
   **n/a**, with the `file:line` that shows it:
   - **Banned lines** (rules 1, 5 and 7): run
     `bash <synced-plugins>/game-studio/skills/game-audio/scripts/audio-guard.sh --scan <repo>`. It skips `bin/`,
     `obj/`, `.git/` and `.worktrees/`. It also finds a project item that copies audio
     to the output or publish folder, which the build below does not show. Each line it
     prints is a fail.
   - **No loose audio** (rule 1): build the game project in Release with no other
     properties, so the game's default edition builds. The build prints
     `<project> -> <path to the game's .dll>`; the output folder is the folder that holds that
     file (`Directory.Build.props` can move it). On Windows, convert the path with
     `cygpath -u` for Git Bash. Run
     `bash <synced-plugins>/game-studio/skills/game-audio/scripts/check-no-loose-audio.sh <output folder>`.
     A build that fails makes this line, the build inputs and NVorbis **unclear**: give the
     first build error, and go on with the other lines. Then find the test that fails when a WAV
     or OGG reaches the game's output (or a copy of it in the tests project's output). No such
     test is a fail.
   - **The build inputs** (rule 1): the pack target's `Inputs` see a removed file (a file list
     written with `WriteOnlyWhenDifferent`) and a change to the format code (the assembly that
     holds the pack writer).
   - **Music sources** (rule 1): WAV sources in `music-src/`, Git LFS and `oggenc` apply only
     when the game keeps WAV music sources. A game that commits encoded OGG is **n/a** here.
   - **NVorbis** (rule 10): the version against MonoGame's dependency, as in step 3 of `new`.
     The build has restored by now; find `project.assets.json` anywhere under the game
     project's `obj/`, because `Directory.Build.props` can move it into a subfolder.
   - **The pack** (rules 2 and 3): read the pack reader and writer. Check each bullet of the
     two rules: the format (no compression, encryption, XOR or embedded blob), the bounds and
     name checks, the payloads end to end, the hash check on every read and a new stream per
     read.
   - **The build check** (rule 4): find the OGG page walk that runs at build or test time.
   - **The decoder and the player** (rules 5 to 9 and 11): read them, and check each bullet
     of the six rules, one line per bullet:
     - rule 5: each looping track plays as one `SoundEffect` with `IsLooped`;
     - rule 7: reads of 16384 samples in whole frames, the clamp and the NaN map, the
       little-endian write and the size checks before the allocation;
     - rule 8: the decode is trimmed to the header's frame count, a tail of up to one long
       block is dropped, and a longer stream fails;
     - rule 6: the cancel of a stale decode, the `InstancePlayLimitException` retry and the
       fixed-step footage case, among the others. A bullet about a case the game does not
       have (seeded draws, on-demand track changes) is **n/a**;
     - rule 9: at most the playing track and the decoding one held in memory;
     - rule 11: two halves. Quiet at play time, and at startup a bad pack or a missing track
       stops the game with an error. Logging it and running silent is a **fail** of this half.
   - **Large files** (from step 5 of `new`): `*.wav binary` and `*.ogg binary` in
     `.gitattributes`, above any LFS line, when the repo commits WAV or OGG files. Git detects
     most audio as binary by itself, so a missing line is a **fail (low weight)**. The LFS
     line is part of the music-sources line above, not this one.

   Mark a line **unclear** when the code that would show it cannot be found, or when the
   answer depends on a fact the code does not hold (for example, whether the game records
   footage on a fixed frame step). Name what is missing, and do not mark it **fail** on a
   guess. Mark a line **n/a** only when the rule's subject is absent from the game.
4. **Compare with the templates.**
   - **Template design:** compare each file of a compared row of the copy map. Find the game's
     file at its copy-map target, else by file name anywhere in the matching project (core,
     game, tool or tests). More than one match → ask which with `AskUserQuestion`. Before you
     compare, drop the `#nullable`, `namespace` and `using` lines from both files, and for a
     copy-map target also reverse the namespace replacements. Then compare the two
     (`diff -u`). Each file is **same**, **differs**, **differs (whitespace only)** (`diff -w`
     finds no change) or **missing**, and the report names where a name match was found.
     Check the wiring of steps 3 to 5 of `new` the same way: each item is **ok** or
     **wrong**.
   - **Own design:** do not compare file by file. A different file layout is not a defect.
     For information, give one table with three columns: the job, the game's file for it,
     and the template files for it. Name the files only; do not read them again for this
     table. The jobs and their template files:
     - pack: `AudioPack.cs`, `AudioPackWriter.cs`;
     - pack tool: `tools/PackAudio/*.cs` except `OggCheck.cs`;
     - OGG check: `OggCheck.cs`;
     - decoder: `OggDecoder.cs`;
     - music: `MusicPlayer.cs`, `MusicDirector.cs`, `MusicPicker.cs`, `TrackPrefetch.cs`;
     - cues: `CueBank.cs`;
     - tests: `tests/Tests/Audio/*.cs`.

     A game file can do more than one job, and a job can have no game file: write "none".
5. **Report** the rules table first, then one line: "meets every rule that applies", or the
   counts, for example "3 fails (1 of low weight), 1 unclear". Then the template section of
   step 4.
6. **Ask.**
   - For each **fail** and each **unclear** line, ask with `AskUserQuestion`: fix it now, or
     leave it. Put up to four questions in one call. For an unclear line, the question names
     the fact you need. For a fix, name the template file or the step of `new` that shows the
     right form; in an own-design game, change the game's own code to meet the rule.
   - **Template design only:** ask one question per differing or missing file:
     - **Take the template**: overwrite the game's file with the template.
     - **Keep the game's file**: a game-only change.
     - **Move it into the templates**: the game holds a fix the templates lack. Record it for
       a synced-plugins change and leave the game's file alone.
   - **Own design:** ask nothing about the template differences. When every rule that applies
     passes, say that the game needs no change. A move to the template design is a separate,
     planned task the user asks for; `check` does not start it.
7. **Apply.** When the user approved no change, stop: no branch, no commit. A dirty tree → ask
   the user to commit or stash their work first, and stop until it is clean. Otherwise apply the
   approved changes on `feature/mg/game-audio-update`, run the build and the full test suite,
   and commit when green. Then stop and ask the user for the next action. List any file marked
   "move it into the templates" as a follow-up.

## /game-audio release-check `<export-dir>`

Run `bash <synced-plugins>/game-studio/skills/game-audio/scripts/check-no-loose-audio.sh <export-dir>` on the folder
that goes to Steam, for any engine. It exits 1 and lists each loose audio file, or prints one line
and exits 0. For a failure in a Godot, Redot or Unreal export, point the user at the
"No loose audio" section of that engine's `audio.md` from `/new-project`.

## Failure modes

- `oggenc` missing → the build fails with the install line for each platform; follow it
  (on Windows, the RareWares `oggenc2`, not a package).
- A music WAV is an LFS pointer → the build says to run `git lfs pull`.
- The build fails with `MSB4181: The "RestoreTask" task returned false but did not log an
  error` → restore each project alone (`dotnet restore <csproj>`) to see the real error, most
  often a csproj with no `TargetFramework`.
- The guard denies an edit → use the template file its message names; add
  `// audio-guard: allow <reason>` only for a deliberate exception the user agrees to.
- A game's layout does not fit the copy map → ask the user where the file goes; do not guess.
