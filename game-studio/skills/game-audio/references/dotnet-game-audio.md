# .NET Game Audio: Packing and Playback

Read this before you add, change or ship sound effects or music in a
MonoGame (DesktopGL) game, or before you investigate a music stutter or a
loop-seam gap. For a Defender warning, read `dotnet-game-builds.md` first:
this doc is the audio design, not a diagnosis. It is reached from the
`game-studio/references/dotnet-game-builds.md` (.NET Game Builds: Security Warnings and Platform
Dependencies. It records what three of the user's games
learned, so each new project starts from the safe design and does not
find the same problems again.

The reference implementation is the `game-audio` skill's templates
(`game-studio/skills/game-audio/templates/`), which build and test as a
small game. `/game-audio new` adds them to a game and `/game-audio check`
compares a game with them. They were taken from GlyphRaid
(an existing MonoGame project, `docs/audio-pack.md`), which stays the
evidence for the rules below.

## The evidence

- **The Fog Below, Linux (MonoGame 3.8.4.1).** Under Steam, music
  replayed its first two or three seconds at track changes. Polling
  `MediaPlayer.PlayPosition` showed the position moving on while the old
  audio played. The fault is below the MonoGame API, in the OpenAL source
  queue. The fix, smoke-tested on Linux under Steam (2026-05-10,
  `184a262`): drop `MediaPlayer`, and play each track as a looping
  `SoundEffectInstance`. Its PCM then came pre-built from the content
  pipeline. On 2026-05-26 `4b158dd` decoded the OGG at runtime with
  NVorbis, checked on Linux as far as the menu track reaching the playing
  state, and `936c397` moved the decode off the main thread. `4b158dd`
  lists the loop point on Linux and Windows as still needing a playtest,
  and no record shows it done. Proven on Linux: the looping buffer, and a
  runtime-decoded track that plays. Not proven anywhere: the loop point
  of a runtime-decoded track.
- **The Fog Below, platform not recorded.** After a player report, the
  main menu track got a 1.5 s crossfade at its loop (`97b1b7b`,
  2026-08-09). No reproduction is recorded, so it is not evidence of a
  seam. Its overlap is timed by a wall-clock `Stopwatch`, which rule 6
  rules out for a game that records footage on a fixed step.
- **Out of Order, Windows (MonoGame 3.8.2.1105).** Defender flagged the
  game DLL as `Trojan:MSIL/PureLog.ARA!MTB`. IL masking traced the match
  to one OGG decode method: it decoded the whole track into one float
  buffer (a `ReadSamples` loop), then converted it with hand-written
  `(byte)s, (byte)(s >> 8)` shifts. Bounded
  16384-sample reads with `BinaryPrimitives.WriteInt16LittleEndian`
  cleared it, and the output stayed byte-identical (OutOfOrder
  `doc/windows-security-fix.md`; see also `dotnet-game-builds.md`).
  `MediaPlayer.IsRepeating` also left an audible gap at each loop. That
  game hid the gap with a volume duck.
- **MonoGame's own streamer (checked in 3.8.5.1).** On DesktopGL a `Song`
  wraps one `OggStream`, and the singleton `OggStreamer` thread services
  every stream: NVorbis on a lowest-priority thread that polls ten times a
  second. At a loop it reopens the file, and the
  buffers it has just filled are not queued
  (`Platform/Media/OggStream.NVorbis.cs`, `EnsureBuffersFilled`). That is
  enough to explain both the seam gap and a fragile track change.
- **Licences.** Paid sound packs forbid letting the player extract an
  asset. Examples: GameDev Market 4.2(c), the AudioHero ban on
  "unsynchronized content offered in software packages", and Arcade
  Origins' "only as an integral part of the game". A WAV or OGG next to
  the executable breaks all three.

## The rules

1. **Ship no loose audio.** Pack every recorded cue and track into one
   data file at build time. The build target's `Inputs` must also see a
   removed file and a change to the format code: write the file list with
   `WriteLinesToFile WriteOnlyWhenDifferent`, and list the tool's copy of
   the library that holds the format, as inputs. Keep the loose files in
   the repository, where tests and tools read them. The build's content
   glob leaves them out, and a test fails if a WAV or OGG reaches the
   output folder. Keep music sources as WAV in `content/music-src/`,
   tracked with Git LFS: the build encodes each one with `oggenc -q 6`
   into `obj/`, never committed, and packs the result. A `.sha256` stamp
   beside each track hashes its source and the arguments given to
   `oggenc`, so a changed setting encodes every track again. The stamp
   does not hold the `oggenc` version: after an `oggenc` update, delete
   `obj/<configuration>/<framework>/music/` to encode again. Every build machine needs `oggenc` on
   PATH:
   - Fedora/Nobara: `sudo dnf install vorbis-tools`. Debian/Ubuntu:
     `sudo apt install vorbis-tools`. macOS: `brew install vorbis-tools`.
   - Windows: scoop and winget have no vorbis-tools package. Download
     `oggenc2.88-1.3.7-x64.zip` from https://www.rarewares.org/ogg-oggenc.php,
     check its SHA-256 (`2360D2D3319760B1412906D5467BCE22A33F31615458D292023AEC7091741566`),
     rename `oggenc2.exe` to `oggenc.exe` and put its folder on PATH.
2. **Make the pack plain.**
   - Use a magic and a version, an index (name, offset, length, SHA-256)
     and the payloads end to end.
   - Store the payloads as they are: no compression, no encryption, no
     XOR, and no embedding in an assembly.
   - A decrypt loop over an embedded blob is the loader pattern that
     malware signatures look for. Obfuscation does not stop a determined
     person anyway. The pack has one job: to keep the files from being
     playable or copyable where they lie.
3. **Validate the pack like hostile content.**
   - Bound the file size, the entry count, the name length and each
     entry's size before any payload is read.
   - Allow only names of lower-case ASCII letters, digits, `_`, `-` and
     `.`, with `/` separators and no `.` or `..` segment.
   - Require the payloads to run end to end from the index to the last
     byte. Check the hash on every read.
   - Open a new stream for each read, so a worker and the update thread
     never share a position.
4. **Check the audio at build time.** For an OGG, walk the pages:
   - each page's CRC must match;
   - there must be exactly one logical stream, and it must be Vorbis;
   - the file must end on the end-of-stream page.

   A track muxed with cover art carries a second, Theora, stream, and
   NVorbis throws on it. Remux it audio-only with
   `ffmpeg -map 0:a -c:a copy`.
5. **Never play music through `MediaPlayer`/`Song` on DesktopGL.** Play
   each track as one `SoundEffect` with `IsLooped` on its instance. OpenAL
   wraps the buffer sample for sample, so the music player adds no gap to
   duck. If a click or gap is still heard at a loop, check the decode
   first (rule 8: exactly the header's frame count, no padding), then the
   file's own loop point. Do not put a duck on every loop. OpenAL also
   mixes the buffer by itself, so a stalled game loop (a dragged window on
   Windows) does not starve it.
6. **Decode off the update thread. Make every OpenAL call on it.**
   - The worker (`Task.Run`) reads the bytes and decodes them, and does
     nothing else.
   - `new SoundEffect`, `CreateInstance`, `Play`, `Volume` and `Dispose`
     all run on the update thread.
   - Start the decode when the track is requested, during the old track's
     fade-out. Hold the new track at volume 0 until it is playing.
   - Give one class the answer to "which track is next" (GlyphRaid's
     `MusicDirector.Upcoming`). The player only holds the sound and the
     one file it is waiting for, so the two cannot disagree.
   - Cancel a decode nobody wants any more, and check the token between
     chunks. Otherwise rapid screen changes run several full-track decodes
     at once, each tens of MB.
   - If the recording is chosen by seeded draws, draw when the track is
     peeked and keep that draw until the track starts. A track dropped
     before it starts then does not move every later pick.
   - When the game records footage on a fixed frame step, decode on the
     update thread instead. A worker finishes on a wall-clock frame, so
     the track would start on a different frame in each take.
   - `SoundEffectInstance.Play` throws `InstancePlayLimitException` when
     every OpenAL source MonoGame allows is in use (256 on desktop). Catch
     it, and retry next frame.
   - For a track that plays once, let the director own the "ended" state
     (`MusicDirector.MarkEnded` and `Finished`). The player reads the
     sound's `State` in `Update`, inside the catch that turns the music
     off, because the read asks OpenAL and throws on a lost device. A
     request after the end starts at once from silence, and a request for
     the ended track plays it again.
   - Do not move `Song.FromUri` alone off the thread. Out of Order tried
     it, and it made the track-change loop bug worse.
7. **Decode in bounded chunks with explicit byte order.**
   - Read 16384 samples at a time. Keep each read to a whole number of
     frames.
   - Clamp each sample to [-1, 1] before you scale it, and map NaN to 0.
     Write each sample with `BinaryPrimitives.WriteInt16LittleEndian`.
   - Before you allocate, check the channels (1 or 2), the sample rate
     (8000 to 48000 Hz) and `TotalSamples x channels x 2` against a cap.
8. **Trim to the exact frame count.** Padding at the end of a looping
   buffer is silence at every seam. Drop a tail of up to one long block
   (2048 frames) past the header's count, and fail on a longer one.
   NVorbis 0.10.4 decoded 448 frames past the end of a valid oggenc track
   that ffmpeg decodes exactly; its PCM matched ffmpeg's up to the end
   (Capsule Keeper `mus_retrigger`, 2026-11-19). The 2048 limit holds for
   oggenc output. An OGG from another encoder can use longer blocks, so
   make sure that it passes the decode test before it ships.
9. **Budget the memory.** PCM is 10.6 MB per stereo minute at 44.1 kHz
   (11.5 MB at 48 kHz). Hold the playing track and the one that is
   decoding, nothing more. OpenAL keeps its own copy, so drop the managed
   array after the sound is built. If tracks run longer than about five
   minutes, measure first. The Fog Below's 8-track cache of about 40 MB
   per track is the upper end that has shipped.
10. **Pin NVorbis to the version MonoGame depends on.** A direct
    reference at a different version moves MonoGame's copy too.
11. **Fail quietly at play time, loudly at load.** A missing device
    (`NoAudioHardwareException`, `DllNotFoundException` for OpenAL)
    silences sound or music for the session, with one line on stderr. A
    track that fails to read or decode on the worker does the same for
    music. Catch the specific types, and rethrow a worker's exception on
    the update thread. A pack whose index is bad, or that is missing a
    track the game names, is a content error: refuse it at startup, as
    any other bad content file is refused.

## Tests a project needs

- A pack round trip, a rewrite of the same files that gives the same
  bytes, and one refusal test for each damaged-index case.
- A damaged payload refused by name.
- The OGG check on every shipped track, plus a flipped byte, a truncation,
  a second stream and trailing data.
- The build output: the pack is there, no WAV or OGG is loose, and every
  entry is byte-identical to its source.
- Every shipped track decodes to exactly `TotalSamples x channels`.
  Small and large chunks give identical PCM. Clamping saturates instead
  of wrapping.
- The prefetch state machine without an audio device: one decode for
  each wanted file, an abandoned decode dropped, a failure rethrown once.
- The fade holds at silence until the track is ready.

## Before a release: checks on each platform

A Mac cannot prove the Linux or Windows behaviour. Before a build is
promoted:

- **Linux:** run the real game through at least three track changes and
  two loops of the menu track. Listen for a track that replays its
  start, and for a click or gap at each loop point. Read stderr.
- **Windows:** repeat the listening checks, loop points included, and
  drag the window while music plays. Then run the Defender scan and the
  checks in `dotnet-game-builds.md`, "Verification before sharing a
  repaired build", on the exact final folder.
- **macOS:** the listening checks.

## Enforcement

- **`audio-guard.sh`** (PreToolUse) denies an edit in a MonoGame project
  that adds `MediaPlayer`/`Song` playback (rule 5), the byte-shift or
  whole-track-buffer decode (rule 7), audio copied to the output, or a
  load from a loose audio file (rule 1). For a deliberate exception, end
  the line with `// audio-guard: allow <reason>`.
- **`/game-audio check`** checks a game against these rules, runs the
  guard over the whole repo, and then lists how the game's code differs
  from the templates.
- **`/game-audio release-check <export-dir>`** fails on loose audio in
  any engine's export. Run it before each Steam upload.

## Adopting it in an existing project

Run `/game-audio check` first. It reports each rule as pass or fail, then
the differences from the templates, and it changes only what you approve.
A game with its own design that passes every rule needs no change. A game
with no audio pack yet takes `/game-audio new`. Its MonoGame version and
existing fixes may differ from the templates: a decoder that already
follows rule 7 can stay. Then run the per-platform checks above before
the next release.

## Reference files

The templates, under `game-studio/skills/game-audio/templates/`:

- `src/Core/Audio/AudioPack.cs`, `AudioPackWriter.cs`
- `tools/PackAudio/AudioPacker.cs`, `OggCheck.cs`, `OggEncoder.cs`
- `build/GameAudio.targets`
- `src/Game/Audio/OggDecoder.cs`, `TrackPrefetch.cs`, `MusicPlayer.cs`,
  `MusicDirector.cs`, `MusicPicker.cs`, `CueBank.cs`
- `tests/Tests/Audio/AudioPackTests.cs`, `PackagedContentTests.cs`,
  `MusicTests.cs`, `OggEncoderTests.cs`
