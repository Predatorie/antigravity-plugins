# {{PROJECT}} - Audio

{{PROJECT}} uses the audio design from the user's earlier MonoGame games.

## Read first

Before you add, change or ship sound or music, or look into a music stutter or a loop
gap, read `game-studio/skills/game-audio/references/dotnet-game-audio.md`. It sets the packing and
playback design and names the reference project. For a Defender warning about an audio
decoder, read `game-studio/references/dotnet-game-builds.md` first.

## Audio code

`/game-audio new` adds the audio code from the skill's templates: the pack, the pack tool,
the music encoder, the decoder and the players. `/game-audio check` compares the game's copy
with the templates later. Music sources go in `content/music-src/` as WAV, tracked with Git
LFS; the build encodes them with `oggenc -q 6`, so every machine needs `oggenc` on PATH
(`game-studio/skills/game-audio/references/dotnet-game-audio.md` has the install line per platform).

The `audio-guard.sh` hook denies `MediaPlayer`/`Song` playback, the byte-shift decode that
Defender matched, audio copied to the output, and loads from loose audio files. Its message
names the template that gives the safe form.

## Project rules

- One audio service owns all playback. Scenes ask it to play; they do not hold sound
  objects.
- Separate volume settings for master, music and effects, saved with the settings.
- Each sound has a license entry in `copyright_ip.md`.

## Sound list

| Name | Use | Source | Loops |
| --- | --- | --- | --- |
| | | | |
