#!/usr/bin/env bash
# Antigravity audio guard - scans MonoGame projects for banned audio patterns
# ruled out by game-studio/skills/game-audio/references/dotnet-game-audio.md:
#
#   1. MediaPlayer / Song playback (rule 5). On DesktopGL it streams on a polling thread
#      that drops buffers at the loop and replayed track starts on Linux.
#   2. The decode shape Defender matched as Trojan:MSIL/PureLog in Out of Order (rule 7):
#      a byte-shift PCM conversion, or a float buffer sized for the whole track.
#   3. A project item that copies a .wav or .ogg to the output folder (rule 1).
#   4. A load from a loose file path: SoundEffect.FromFile, or FromStream on a file
#      (rule 1). Paid sound licences forbid audio a player can copy out of the folder.
#
# Scope: .cs, .csproj, .props and .targets files whose nearest .csproj (walking up from
# the file, stopping at the repo root) or the repo's Directory.Packages.props names a
# MonoGame.Framework package. A .props/.targets file is in scope when any project file in
# the repo names one. Silent everywhere else. The whole new text is checked, so a Write
# that keeps an old MediaPlayer call is denied too: the user chose to stop drift in every
# MonoGame repo, migrated or not.
#
# Escape hatch: a line that ends with "// audio-guard: allow <reason>" (or
# "<!-- audio-guard: allow <reason> -->" in a project file) is skipped. The reason is
# required. Whole-line comments are skipped too, so a comment may name a banned API.
#
# The patterns are a heuristic over text, not a C# parser. They aim at the shapes that
# shipped and broke in prior MonoGame DesktopGL releases.
#
#   audio-guard.sh              read a PreToolUse payload on stdin (hook mode)
#   audio-guard.sh --scan DIR   list every match under DIR as file:line: message, exit 1
#                               when there is one. /game-audio check uses this.

set -uo pipefail

# The allow comment has to close the line, so the words inside a string never count.
ALLOW_RE='(//|<!--)[[:space:]]*audio-guard: allow [^[:space:]].*$'
COMMENT_RE='^[[:space:]]*(//|/\*|\*)'
TEMPLATES='game-studio/skills/game-audio/templates'

# One rule per line: ERE|rule number|what it is|template with the safe form.
CS_RULES='MediaPlayer\.[A-Z]|Song\.FromUri|Load<Song>|5|MediaPlayer/Song playback|src/Game/Audio/MusicPlayer.cs
\(byte\)[[:space:]]*\([^)]*>>[[:space:]]*8|7|a byte-shift PCM conversion|src/Game/Audio/OggDecoder.cs
new float\[[^]]*TotalSamples|7|a float buffer sized for the whole track|src/Game/Audio/OggDecoder.cs
SoundEffect\.FromFile|SoundEffect\.FromStream\([[:space:]]*(File\.|new FileStream|TitleContainer\.OpenStream)|1|a load from a loose audio file|src/Game/Audio/CueBank.cs'

# The ERE itself holds "|", so the last three fields are cut from the right.
rule_re()       { printf '%s' "${1%|*|*|*}"; }
rule_num()      { local r=${1%|*|*}; printf '%s' "${r##*|}"; }
rule_what()     { local r=${1%|*}; printf '%s' "${r##*|}"; }
rule_template() { printf '%s' "${1##*|}"; }

message() { # rule number, what, template
  printf "audio-guard: %s (dotnet-game-audio.md, rule %s). Use the safe form in %s/%s. For a deliberate exception, end the line with '// audio-guard: allow <reason>'." \
    "$2" "$1" "$TEMPLATES" "$3"
}

# A stream opened from disk on one line and handed to FromStream on the next is the same
# loose-file load, so a file that does both has its FromStream lines reported.
FILE_OPEN_RE='File\.Open(Read)?\(|new FileStream\(|TitleContainer\.OpenStream\('
TWO_LINE_RULE='SoundEffect\.FromStream\(|1|a load from a loose audio file|src/Game/Audio/CueBank.cs'

# Every C# rule's pattern in one alternation. Most files match none, and one grep for them
# saves the per-rule pipelines, which cost seconds per file on Windows in a --scan.
ANY_CS_RE=
while IFS= read -r r; do ANY_CS_RE="${ANY_CS_RE:+$ANY_CS_RE|}${r%|*|*|*}"; done <<EOF
$CS_RULES
$TWO_LINE_RULE
EOF

# Prints "line<TAB>message" for each banned line of C# read from stdin.
cs_hits() {
  local text rule re rules=$CS_RULES
  text=$(cat)
  printf '%s\n' "$text" | grep -q -E "$ANY_CS_RE" || return 0
  if printf '%s\n' "$text" | grep -v -E "$COMMENT_RE" | grep -q -E "$FILE_OPEN_RE"; then
    rules="$CS_RULES
$TWO_LINE_RULE"
  fi
  while IFS= read -r rule; do
    re=$(rule_re "$rule")
    printf '%s\n' "$text" | grep -n -E "$re" | grep -v -E "$ALLOW_RE" |
      while IFS= read -r hit; do
        printf '%s\n' "${hit#*:}" | grep -q -E "$COMMENT_RE" && continue
        printf '%s\t%s\n' "${hit%%:*}" "$(message "$(rule_num "$rule")" "$(rule_what "$rule")" "$(rule_template "$rule")")"
      done
  done <<EOF
$rules
EOF
}

# True when a wildcard Include can pick up audio: the folder in front of its first wildcard
# or MSBuild property holds a .wav or .ogg on disk, outside bin and obj. A folder of fonts or
# text copied with "*" is not audio, so the guard looks rather than guesses.
wildcard_takes_audio() { # project folder, Include value
  local part base
  printf '%s\n' "$2" | tr ';' '\n' | while IFS= read -r part; do
    case "$part" in *'*'*) ;; *) continue ;; esac
    base=${part%%\**}
    base=${base%%\$\(*}
    base=$(printf '%s' "$base" | tr '\\' '/')
    case "$base" in */*) base=${base%/*} ;; *) base=. ;; esac
    [ -d "$1/$base" ] || continue
    if [ -n "$(find "$1/$base" \( -name bin -o -name obj \) -prune -o -type f \( -iname '*.wav' -o -iname '*.ogg' \) -print 2>/dev/null | head -1)" ]; then
      echo yes; return
    fi
  done | grep -q yes
}

# Prints "line<TAB>message" for each project item that copies audio to the output or the
# publish folder: one that names a .wav or .ogg, or a wildcard that can pick one up and whose
# Exclude names no audio. An item may span lines (the copy setting as a child element), so
# each item is joined into one record that keeps the line it starts on.
msbuild_hits() { # project file
  local projdir n kind inc
  projdir=$(dirname "$1")
  grep -n '' | grep -v -E "$ALLOW_RE" | awk -F: '
    {
      line = $0; sub(/^[0-9]+:/, "", line)
      if (rec == "" && line !~ /<(None|Content|EmbeddedResource|Compile)[[:space:]]/) next
      if (rec == "") start = $1
      rec = rec " " line
      if (line ~ /\/>|<\/(None|Content|EmbeddedResource|Compile)>/) {
        if (tolower(rec) ~ /copyto(output|publish)directory/) {
          inc = rec; sub(/.*[ \t](Include|Update)="/, "", inc); sub(/".*/, "", inc)
          exc = ""
          if (rec ~ /Exclude="/) { exc = rec; sub(/.*Exclude="/, "", exc); sub(/".*/, "", exc) }
          linc = tolower(inc); last = linc; sub(/.*[\\\/]/, "", last)
          if (linc ~ /\.(wav|ogg)(;|$)/)
            print start "\tnamed\t" inc
          else if (linc ~ /\*/ && tolower(exc) !~ /wav|ogg|sounds|music/ &&
                   !(last ~ /\.[a-z0-9]+$/ && last !~ /\.(wav|ogg)$/))
            print start "\twild\t" inc
        }
        rec = ""
      }
    }' | while IFS="$(printf '\t')" read -r n kind inc; do
      [ "$kind" = wild ] && ! wildcard_takes_audio "$projdir" "$inc" && continue
      printf '%s\t%s\n' "$n" "$(message 1 'a .wav or .ogg copied to the output folder' 'build/GameAudio.targets')"
    done
}

to_posix() {
  # A path cygpath refuses comes back unchanged, not empty.
  if command -v cygpath >/dev/null 2>&1 && cygpath -u "$1" 2>/dev/null; then :; else printf '%s' "$1"; fi
}

names_monogame() { grep -q -E 'MonoGame\.Framework\.' "$@" 2>/dev/null; }

# True when the file belongs to a MonoGame project (see Scope above).
in_monogame_project() { # file
  local dir top
  dir=$(dirname "$1")
  while [ ! -d "$dir" ] && [ "$dir" != / ] && [ "$dir" != . ]; do dir=$(dirname "$dir"); done
  # Absolute and physical like git's toplevel, so the walk below can reach $top or /.
  dir=$(cd "$dir" 2>/dev/null && pwd -P) || return 1
  # git prints C:/... on Windows; to_posix gives it pwd -P's form, so the walk stops at the
  # repo root and never reads a .csproj in a folder above the repo.
  top=$(git -C "$dir" rev-parse --show-toplevel 2>/dev/null) || top=/
  top=$(to_posix "$top")
  names_monogame "${top%/}/Directory.Packages.props" && return 0
  case "$1" in
    *.props | *.targets)
      git -C "$top" grep -q --untracked -E 'MonoGame\.Framework\.' -- '*.csproj' '*.props' 2>/dev/null
      return ;;
  esac
  local up
  while :; do
    # ${dir%/} keeps / from globbing //*.csproj, a network path in Git Bash.
    set -- "${dir%/}"/*.csproj
    if [ -e "$1" ]; then names_monogame "$@"; return; fi
    [ "$dir" = "$top" ] && return 1
    up=$(dirname "$dir")
    # dirname stops changing at / and at //, the top of a network path.
    [ "$up" = "$dir" ] && return 1
    dir=$up
  done
}

hits_for() { # file name, reads its text on stdin
  case "$1" in
    *.cs) cs_hits ;;
    *.csproj | *.props | *.targets) msbuild_hits "$1" ;;
    *) cat >/dev/null ;;
  esac
}

if [ "${1:-}" = --scan ]; then
  [ -d "${2:-}" ] || { echo "usage: audio-guard.sh --scan DIR" >&2; exit 2; }
  found=0
  # .git and build dirs (bin/obj/worktrees) are pruned.
  # Files in one folder share the answer, and each answer costs several processes (over a
  # second per file on Windows), so the scan keeps one line per folder: "<dir>=<status>".
  seen='
'
  scan_dir=$2
  case "$scan_dir" in -*) scan_dir="./$scan_dir" ;; esac
  while IFS= read -r f; do
    [ -n "$f" ] || continue
    case "$f" in
      *.props | *.targets) in_monogame_project "$f" || continue ;;
      *)
        d=${f%/*}
        case "$seen" in
          *"
$d=1
"*) continue ;;
          *"
$d=0
"*) ;;
          *)
            in_monogame_project "$f"; s=$?
            [ "$s" = 0 ] || s=1
            seen="$seen$d=$s
"
            [ "$s" = 0 ] || continue ;;
        esac ;;
    esac
    # hits_for only reads the file.
    # shellcheck disable=SC2094
    while IFS="$(printf '\t')" read -r n msg; do
      [ -n "$n" ] || continue
      printf '%s:%s: %s\n' "$f" "$n" "$msg"
      found=1
    done <<EOF
$(hits_for "$f" <"$f")
EOF
  done <<EOF
$(find "$scan_dir" \( -name bin -o -name obj -o -name .git -o -path '*/.worktrees' \) -prune -o -type f \( -name '*.cs' -o -name '*.csproj' -o -name '*.props' -o -name '*.targets' \) -print)
EOF
  exit "$found"
fi

input=$(cat)
file_path=$(printf '%s' "$input" | jq -r '.tool_input.file_path // empty' 2>/dev/null)
case "$file_path" in
  *.cs | *.csproj | *.props | *.targets) ;;
  *) exit 0 ;;
esac
# The hook runs before the permission prompt, so a cd or glob on a network share would send
# the user's credentials to that host before they could say no. Such paths are never judged.
case "$file_path" in
  //* | \\\\*) exit 0 ;;
esac
file_path=$(to_posix "$file_path")
case "$file_path" in
  //*) exit 0 ;;
esac
in_monogame_project "$file_path" || exit 0

text=$(printf '%s' "$input" | jq -r '[.tool_input.new_string, .tool_input.content, (.tool_input.edits // [] | .[].new_string)] | map(select(. != null)) | join("\n")' 2>/dev/null)
first=$(printf '%s\n' "$text" | hits_for "$file_path" | head -n 1)
[ -n "$first" ] || exit 0
jq -cn --arg r "${first#*	}" '{hookSpecificOutput: {hookEventName: "PreToolUse", permissionDecision: "deny", permissionDecisionReason: $r}}'
