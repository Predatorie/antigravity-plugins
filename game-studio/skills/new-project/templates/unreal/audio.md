# {{PROJECT}} - Audio

{{PROJECT}} routes all audio through Sound Classes and a Sound Mix.

## Project rules

- Sound Classes: Master, Music, Effects (add Voice and UI if needed). Each sound is in
  one class.
- One audio subsystem owns music playback and change between tracks.
- Use MetaSounds for sounds that need runtime change (random pitch, layered loops).
- Check each music loop seam by ear in a packaged build.
- Separate volume settings per class, saved with the settings.
- Each sound has a license entry in `copyright_ip.md`.

## No loose audio

The licences of paid sound packs forbid audio that a player can copy out of the install.
Unreal cooks each sound into the `.pak` (or the IoStore `.utoc`/`.ucas`) at packaging, so
audio stays packed unless one of these lets it out:

- "Use Pak File" turned off in the packaging settings.
- A folder in "Additional Non-Asset Directories to Copy" (`NonUFS`) that holds audio.
- Wwise or FMOD media staged outside the pak.

Before each upload to Steam, run the release check on the export folder:

```
bash <synced-plugins>/game-studio/skills/game-audio/scripts/check-no-loose-audio.sh <export folder>
```

It fails on any audio file outside the engine's archive (`.wav`, `.ogg`, `.mp3` and
the other formats the script lists). An FMOD `.bank` is a container and passes.

Not yet checked on a real Unreal export: confirm the check passes on the first packaged
build.

## Sound list

| Name | Use | Source | Loops |
| --- | --- | --- | --- |
| | | | |
