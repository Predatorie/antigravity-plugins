#!/usr/bin/env bash
# Fails when an export folder holds an audio file outside the engine's archive. Paid sound
# licences forbid audio a player can copy out of the install, and every engine packs its
# imported audio (MonoGame's audio.gapk, Godot's .pck, Unreal's .pak,
# GameMaker's game data file, game.unx on Linux), so a loose .wav, .ogg or Wwise .wem
# file beside the executable is an export mistake.
#
#   check-no-loose-audio.sh EXPORT_DIR
#
# Exits 1 and lists each loose file, 0 with one line when there is none, 2 on bad usage.

set -uo pipefail

dir=${1:-}
if [ -z "$dir" ] || [ ! -d "$dir" ]; then
  echo "usage: check-no-loose-audio.sh EXPORT_DIR" >&2
  exit 2
fi

found=$(find "$dir" -type f \( -iname '*.wav' -o -iname '*.ogg' -o -iname '*.mp3' -o -iname '*.flac' \
  -o -iname '*.opus' -o -iname '*.m4a' -o -iname '*.aac' -o -iname '*.aif' -o -iname '*.aiff' \
  -o -iname '*.wma' -o -iname '*.wem' \) | sort)

if [ -n "$found" ]; then
  echo "Loose audio in $dir (pack it into the engine's archive; see the engine's audio.md):"
  printf '%s\n' "$found" | sed 's/^/  /'
  exit 1
fi

echo "No loose audio in $dir."
