# {{PROJECT}} - Audio

{{PROJECT}} plays audio through GameMaker sound assets, audio groups and emitters.

## Project rules

- Audio groups: Music, Effects (add Voice and UI if needed). Each sound asset is in one
  group. `audio_group_load` loads in the background: play a group's sounds only after
  `audio_group_is_loaded` returns true, or after its Async Save/Load event.
- One audio service on the boot object owns music playback and the change between
  tracks. Rooms play effects through it, not with loose `audio_play_sound` calls.
- Set music loop points in code (`audio_sound_loop_start`, `audio_sound_loop_end`) in the
  audio service, and check the loop seam by ear.
- Separate volume settings per group (`audio_group_set_gain`), saved with the settings.
- Each sound has a license entry in `copyright_ip.md`.

## No loose audio

The licences of paid sound packs forbid audio that a player can copy out of the install.
GameMaker packs sound assets into its game data (`assets/game.unx` in a Linux build) at
build time, so audio stays packed unless one of these lets it out:

- A sound file added to Included Files. Import every sound as a sound asset.
- A sound loaded at run time from a file, with `audio_create_stream`. Load every sound
  as a sound asset.
- A sound asset with the "Compressed - Streamed" attribute, which can be written as its
  own file in the build. Set music to "Compressed - Not Streamed" until the open item
  below shows that streamed sounds stay packed.
- A file copied beside the game after export.

Before each upload to Steam, run the release check on the extracted build folder (for
an AppImage, extract it first with `--appimage-extract`):

```
bash <synced-plugins>/game-studio/skills/game-audio/scripts/check-no-loose-audio.sh <build folder>
```

It fails on any audio file outside the engine's archive (`.wav`, `.ogg`, `.mp3` and
the other formats the script lists).

## Sound list

| Name | Use | Group | Source | Loops |
| --- | --- | --- | --- | --- |
| | | | | |

## Open items

- Not verified: which sound attributes GameMaker writes as separate files in the
  build. Export a build with one streamed and one uncompressed sound, run the release
  check, and record the result here.
