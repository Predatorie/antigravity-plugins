# {{PROJECT}} - Audio

{{PROJECT}} plays audio through the engine's audio buses and `AudioStreamPlayer` nodes.

## Read first

`game-studio/skills/game-audio/references/dotnet-game-audio.md` records the audio lessons from the user's
MonoGame games. Its playback code and its pack are MonoGame-specific: Godot packs audio
itself (see "No loose audio" below). Its findings on loop seams and music changes are
useful here. Read those before you design music playback.
For a Defender warning, read `game-studio/references/dotnet-game-builds.md`.

## Project rules

- Buses: Master, Music, Effects (add Voice and UI if needed). Each sound plays on its bus.
- One audio autoload owns music playback and change between tracks. Scenes play effects
  through their own players on the Effects bus.
- Set the loop on music in the import settings, and check the loop seam by ear.
- Separate volume settings per bus, saved with the settings.
- Each sound has a license entry in `copyright_ip.md`.

## No loose audio

The licences of paid sound packs forbid audio that a player can copy out of the install.
Godot and Redot import each sound into `.godot/imported/` and pack it into the `.pck` (or
the executable) at export, so audio stays packed unless one of these lets it out:

- A sound loaded by path from outside `res://`, with `FileAccess` or
  `AudioStreamOggVorbis.load_from_file`. Load every sound as an imported resource.
- A non-resource file that an export preset's `include_filter` adds. Keep audio out of
  that filter.
- A file copied beside the executable after export.

Before each upload to Steam, run the release check on the export folder:

```
bash <synced-plugins>/game-studio/skills/game-audio/scripts/check-no-loose-audio.sh <export folder>
```

It fails on any audio file outside the engine's archive (`.wav`, `.ogg`, `.mp3` and
the other formats the script lists). An FMOD `.bank` is a container and passes.

## Sound list

| Name | Use | Source | Loops |
| --- | --- | --- | --- |
| | | | |
