#!/usr/bin/env bash
# check-steam.sh - check a Redot project's Steam layer against redot-steam.md.
#
# Usage: check-steam.sh <project dir> [--release] [--export <export dir>]
#
# Prints one line per finding and exits 1 when there is any, 0 when there is
# none, and 2 on a usage error or a folder that is not a Redot project.
# The settings checks read project.godot close to how Redot does (CRLF,
# spaces around "=", first matching feature override). A plain check covers
# the bridge, the Log class, the GodotSteam libraries and hashes, the glibc
# floor of the Linux libraries and the macOS floor of each .dylib slice
# (10.15 on x86_64, 11.0 on arm64, read with macho_minos.py), GodotSteam's own
# [steam] auto-start and app ids (both must stay off), a user:// folder of
# its own for each demo preset's exports, and the three guards of the
# project's tools/ scripts ("Release tools" in redot-steam.md).
# --release adds the checks that only matter for a build that ships: a real app
# id, a GodotSteam release library and a [dependencies] line that the export
# packs, and the notices, for every Steam preset; the app id each Steam preset
# starts Steam under (its own for a demo); and a failure when a floor cannot
# be read (no objdump or python3, or no version in the file). A plain check
# only notes that. --export also
# checks an exported build folder for files that must not ship.

set -uo pipefail

usage() { echo "usage: check-steam.sh <project dir> [--release] [--export <export dir>]" >&2; exit 2; }

project=""
release=0
export_dir=""
while [ $# -gt 0 ]; do
  case "$1" in
    --release) release=1 ;;
    --export) [ $# -ge 2 ] || usage; export_dir="$2"; shift ;;
    -*) usage ;;
    *) [ -z "$project" ] || usage; project="$1" ;;
  esac
  shift
done
[ -n "$project" ] || usage

godot="$project/project.godot"
if [ ! -f "$godot" ]; then
  echo "no project.godot in $project" >&2
  exit 2
fi
if ! grep -q '^config/features=.*"Redot"' "$godot"; then
  echo "$godot does not list the Redot feature" >&2
  exit 2
fi
if [ -n "$export_dir" ] && [ ! -d "$export_dir" ]; then
  echo "no export folder $export_dir" >&2
  exit 2
fi

scripts="$(cd "$(dirname "$0")" && pwd)"
templates="$(cd "$scripts/../templates" && pwd)"
# The files this script loads. A game that runs it from the skills folder
# pins it and each of them ("Release tools" in redot-steam.md), so a new
# file that this script loads goes in loaded_files.
minos_helper="$scripts/macho_minos.py"
bridge_templates=("$templates"/addons/steam_bridge/*.gd)
loaded_files=("$scripts/check-steam.sh" "$minos_helper" "${bridge_templates[@]}")
findings=0
finding() { echo "$1"; findings=$((findings + 1)); }

# sha256sum on Linux and Git Bash, shasum on macOS.
if command -v sha256sum >/dev/null 2>&1; then
  sha_check() { sha256sum -c --quiet SHA256SUMS >/dev/null 2>&1; }
else
  sha_check() { shasum -a 256 -c --quiet SHA256SUMS >/dev/null 2>&1; }
fi

# Whether a sums file lists <name>: its name field, after sha256sum's binary
# mark and any "./", equals it exactly. With a third argument the line must
# also start with a SHA-256. A CRLF checkout of the file reads the same.
listed() {
  awk -v n="$1" -v sum="${3:-}" '
    { sub(/\r$/, ""); f = $2; sub(/^\*/, "", f); sub(/^\.\//, "", f) }
    f == n && (sum == "" || (length($1) == 64 && $1 !~ /[^0-9A-Fa-f]/)) { found = 1 }
    END { exit !found }' "$2"
}
# True when version $1 (major.minor[.patch]) is newer than $2. sort -V is GNU-only.
newer_than() { awk -v a="$1" -v b="$2" 'BEGIN { split(a, x, "."); split(b, y, "."); for (i = 1; i <= 3; i++) if (x[i] + 0 != y[i] + 0) exit !(x[i] + 0 > y[i] + 0); exit 1 }'; }

# Each key=value line in [section] of an ini-style file, close to how Redot
# reads it: CR, the spaces in the key and around the "=", quotes and a ";"
# comment after an unquoted value removed. The settings checks read
# project.godot through this one parser.
ini_entries() { # file, section
  awk -v s="[$2]" '
    { gsub(/\r/, "") }
    /^[ \t]*[;#]/ { next }
    /^\[/ { in_s = ($0 == s); next }
    in_s && (eq = index($0, "=")) {
      k = substr($0, 1, eq - 1); v = substr($0, eq + 1)
      gsub(/[ \t]/, "", k); gsub(/^"|"$/, "", k)
      gsub(/^[ \t]+/, "", v); if (v !~ /^"/) sub(/[ \t]*;.*$/, "", v)
      gsub(/[ \t]+$/, "", v); gsub(/^"|"$/, "", v)
      print k "=" v
    }
  ' "$1"
}

# The value of key in [section], or nothing when it is unset.
ini_value() { # file, section, key
  ini_entries "$1" "$2" | awk -v k="$3" 'index($0, k "=") == 1 { print substr($0, length(k) + 2); exit }'
}

# The key=value lines of key and of its feature overrides (key.<parts>).
ini_overrides() { # file, section, key
  ini_entries "$1" "$2" | awk -v k="$3" 'index($0, k "=") == 1 || index($0, k ".") == 1'
}

# The key=value lines on stdin whose dotted key parts are all among the
# features (a comma list), in file order. An export of a .gdextension packs
# only the first [dependencies] line that matches this way (checked on Redot
# 26.3, 2026-11-05).
matching_lines() { # features
  awk -v features="$1" '
    BEGIN { n = split(features, f, ","); for (i = 1; i <= n; i++) if (f[i] != "") has[f[i]] = 1 }
    {
      key = substr($0, 1, index($0, "=") - 1)
      m = split(key, part, "."); ok = 1
      for (i = 1; i <= m; i++) if (!(part[i] in has)) ok = 0
      if (ok) print
    }
  '
}

# The key and value an export with the given features (a comma list) reads
# for key in [section]. Redot takes the first key.<parts> line, in file order,
# whose dotted parts name any of the features, else key itself.
effective_value() { # file, section, key, features
  ini_overrides "$1" "$2" "$3" | awk -v k="$3" -v features="$4" '
    BEGIN { n = split(features, f, ","); for (i = 1; i <= n; i++) if (f[i] != "") has[f[i]] = 1 }
    { eq = index($0, "="); key = substr($0, 1, eq - 1); value = substr($0, eq + 1) }
    key == k { base = value; next }
    !found {
      m = split(substr(key, length(k) + 2), part, ".")
      for (i = 1; i <= m; i++) if (part[i] in has) { found = key; found_value = value; break }
    }
    END { if (found) print found, found_value; else print k, base }
  '
}

# The app id key and value an export with the given features starts Steam
# under; an unset app_id is 0.
effective_app_id() { # file, features
  local key value
  read -r key value < <(effective_value "$1" steam_bridge app_id "$2")
  echo "$key ${value:-0}"
}

# Report a Steam preset that starts Steam under a 0 or 480 override, or, for
# a demo, under the full game's id.
check_preset_app_id() { # preset name, features, key, value
  if [ "$3" != app_id ]; then
    case "$4" in
      0|480) finding "preset \"$1\": starts Steam under steam_bridge/$3 = $4; a release needs that build's real app id" ;;
    esac
  fi
  case ",$2,:$4" in
    *:0|*:480) ;;
    *,demo,*:"${app_id:-0}")
      finding "preset \"$1\": a demo preset that starts Steam under steam_bridge/$3 = $4, the full game's id; give the demo its own app id in an app_id.demo line above any other app_id override it matches" ;;
  esac
}

# The static functions of info, warning and error the script lacks, one per
# line. Annotations and spacing before the name are allowed; the argument list
# is left to the game's compile check, which reads wrapped signatures right.
static_log_missing() { # file
  awk '
    {
      line = $0
      while (sub(/^[[:space:]]*@[^[:space:]]+[[:space:]]+/, "", line)) {}
      if (match(line, /^static[[:space:]]+func[[:space:]]+(info|warning|error)[[:space:]]*\(/)) {
        name = line; sub(/^static[[:space:]]+func[[:space:]]+/, "", name); sub(/[[:space:]]*\(.*/, "", name)
        found[name] = 1
      }
    }
    END { if (!found["info"]) print "info"; if (!found["warning"]) print "warning"; if (!found["error"]) print "error" }
  ' "$1"
}

# The .gd files under the project that Redot loads and that declare class_name
# Log, as project-relative paths. Redot skips .godot, any folder with a
# .gdignore, and a nested project (a folder with its own project.godot).
log_class_scripts() {
  local f rel dir skip
  while IFS= read -r f; do
    rel="${f#"$project"/}"
    dir="$(dirname "$rel")"
    skip=0
    while [ "$dir" != "." ]; do
      if [ -e "$project/$dir/.gdignore" ] || [ -e "$project/$dir/project.godot" ]; then skip=1; break; fi
      dir="$(dirname "$dir")"
    done
    [ "$skip" = 1 ] || echo "$rel"
  done < <(grep -rlE --include='*.gd' --exclude-dir=.godot '^class_name Log([[:space:]]|$)' "$project" 2>/dev/null | sort)
}

# --- project.godot
autoload="$(ini_value "$godot" autoload SteamBridge)"
[ "$autoload" = "*res://addons/steam_bridge/steam_bridge.gd" ] \
  || finding "project.godot: no SteamBridge autoload at res://addons/steam_bridge/steam_bridge.gd"
# The bridge calls Log.info, Log.warning and Log.error. A Log autoload gives
# them, and so does one static class_name Log; Redot rejects a project that has
# both, or two scripts with class_name Log.
log_classes="$(log_class_scripts)"
log_count=0
[ -z "$log_classes" ] || log_count="$(printf '%s\n' "$log_classes" | wc -l | tr -d ' ')"
if [ -n "$(ini_value "$godot" autoload Log)" ]; then
  while IFS= read -r f; do
    [ -z "$f" ] || finding "$f: class_name Log clashes with the Log autoload in project.godot"
  done <<<"$log_classes"
elif [ "$log_count" -gt 1 ]; then
  while IFS= read -r f; do
    finding "$f: one of $log_count scripts that declare class_name Log"
  done <<<"$log_classes"
elif [ "$log_count" = 0 ]; then
  finding "project.godot: no Log autoload or static class_name Log with info, warning and error; steam_bridge logs through it"
else
  missing="$(static_log_missing "$project/$log_classes" | tr '\n' ' ')"
  [ -z "$missing" ] || finding "$log_classes: class_name Log has no static ${missing% }; steam_bridge calls info, warning and error"
fi
app_id="$(ini_value "$godot" steam_bridge app_id)"
if [ "$release" = 1 ]; then
  case "${app_id:-0}" in
    0|480) finding "project.godot: steam_bridge/app_id is ${app_id:-unset}; a release needs the game's real app id" ;;
  esac
fi
feature="$(ini_value "$godot" steam_bridge feature)"
feature="${feature:-steam}"
# With initialize_on_startup true, GodotSteam starts Steam itself when it
# loads, before steam_bridge's debug and launch gates run, under its own app
# id. A feature override (.release) counts.
for key in initialization/initialize_on_startup initialization/processes/initialize_on_startup; do
  while IFS= read -r line; do
    case "${line#*=}" in
      true) finding "project.godot: [steam] $line starts Steam when GodotSteam loads, past steam_bridge's gates; remove it" ;;
    esac
  done < <(ini_overrides "$godot" steam "$key")
done
for key in initialization/app_id initialization/app_data/app_id initialization/app_data/demo_id \
  initialization/app_data/playtest_id initialization/app_data/tool_id; do
  while IFS= read -r line; do
    case "${line#*=}" in
      "" | 0) ;;
      *) finding "project.godot: [steam] $line; set app ids in [steam_bridge] only, GodotSteam's stay 0" ;;
    esac
  done < <(ini_overrides "$godot" steam "$key")
done

# Report a demo preset whose exports would not keep their own user://
# folder. Its release export must resolve a folder that differs from the one
# the same export resolves without the demo feature, and its debug export a
# folder that differs from the release one. Each architecture of the preset
# is resolved, since an override can name one.
check_demo_user_dir() { # preset name, features, os tags, arch sets
  local arch_tags custom key demo_dir debug_dir full_dir full_features
  full_features="$(tr ',' '\n' <<<"$2" | grep -vx demo | paste -sd , -)"
  for arch_tags in $4; do
    read -r key custom < <(effective_value "$godot" application config/use_custom_user_dir "$2,$3,template,release,template_release,$arch_tags")
    read -r key demo_dir < <(effective_value "$godot" application config/custom_user_dir_name "$2,$3,template,release,template_release,$arch_tags")
    read -r key full_dir < <(effective_value "$godot" application config/custom_user_dir_name "$full_features,$3,template,release,template_release,$arch_tags")
    read -r key debug_dir < <(effective_value "$godot" application config/custom_user_dir_name "$2,$3,template,debug,template_debug,$arch_tags")
    if [ "$custom" != true ] || [ -z "$demo_dir" ] || [ "$demo_dir" = "$full_dir" ]; then
      finding "preset \"$1\": a demo whose release export uses user:// folder '${demo_dir:-(default)}', the full game's; set config/use_custom_user_dir=true and config/custom_user_dir_name.demo to its own name, above every override the export matches except .debug"
      return
    fi
    if [ "$debug_dir" = "$demo_dir" ]; then
      finding "preset \"$1\": a debug export of this demo uses the release demo folder '$demo_dir'; keep config/custom_user_dir_name.debug above .demo"
      return
    fi
  done
}

# --- addons/steam_bridge against the templates
for f in "${bridge_templates[@]}"; do
  name="${f##*/}"
  target="$project/addons/steam_bridge/$name"
  if [ ! -f "$target" ]; then
    finding "addons/steam_bridge/$name: missing"
  elif ! cmp -s "$f" "$target"; then
    finding "addons/steam_bridge/$name: differs from the template"
  fi
done

# --- addons/godotsteam: listed libraries, hashes, glibc floor
ext="$project/addons/godotsteam/godotsteam.gdextension"
if [ ! -f "$ext" ]; then
  finding "addons/godotsteam/godotsteam.gdextension: missing"
else
  while IFS= read -r path; do
    rel="${path#res://}"
    [ -f "$project/$rel" ] || finding "godotsteam.gdextension lists $rel, which is missing"
  done < <(grep -v '^[[:space:]]*[;#]' "$ext" | grep -o '"res://[^"]*"' | tr -d '"')
  for dir in "$project"/addons/godotsteam/*/; do
    [ -d "$dir" ] || continue
    folder="${dir%/}"; folder="${folder##*/}"
    if [ ! -f "$dir/SHA256SUMS" ]; then
      finding "addons/godotsteam/$folder: no SHA256SUMS"
    elif ! (cd "$dir" && sha_check); then
      finding "addons/godotsteam/$folder: SHA256SUMS does not match its files"
    else
      for f in "$dir"*; do
        name="${f##*/}"
        case "$name" in SHA256SUMS|*.uid|*.import) continue ;; esac
        listed "$name" "$dir/SHA256SUMS" || finding "addons/godotsteam/$folder/$name: not in SHA256SUMS"
      done
    fi
  done
  # The Steam Runtime (sniper) has glibc 2.31; a newer symbol will not load on a Deck.
  if command -v objdump >/dev/null 2>&1; then
    for so in "$project"/addons/godotsteam/*/libgodotsteam.linux.*.so "$project"/addons/godotsteam/*/libsteam_api.so; do
      [ -f "$so" ] || continue
      # A library that links libc always names a GLIBC_ version. The needs are
      # unknown when objdump shows none (it cannot read the file, or an old
      # llvm-objdump prints no symbol versions) or exits non-zero, since a
      # table cut short can hide a newer version. A release check fails on
      # that as on a missing objdump; a plain check notes it. A newer version
      # in a cut-short table still counts. Only stdout is parsed, so an error
      # line that names a path cannot pass as a version.
      errors="$(mktemp)"
      status=0
      dump="$(objdump -T "$so" 2>"$errors")" || status=$?
      reason="$(grep -m 1 . "$errors" || grep -m 1 . <<<"$dump" || true)"
      rm -f "$errors"
      versions="$(grep -o 'GLIBC_[0-9.]*' <<<"$dump" | sed 's/GLIBC_//' | sort -u)"
      for v in $versions; do
        if newer_than "$v" 2.31; then
          finding "${so#"$project"/}: needs GLIBC_$v, newer than the Steam Runtime's 2.31"
        fi
      done
      unknown=""
      if [ "$status" -ne 0 ]; then
        unknown="objdump exited $status"
      elif [ -z "$versions" ]; then
        unknown="objdump shows no GLIBC_ version"
      fi
      if [ -n "$unknown" ]; then
        unknown="${so#"$project"/}: $unknown, so its glibc needs are unknown ($reason)"
        if [ "$release" = 1 ]; then finding "$unknown"; else echo "note: $unknown" >&2; fi
      fi
    done
  elif [ "$release" = 1 ]; then
    finding "objdump not found: the Linux glibc check needs it (run the release check on Linux)"
  else
    echo "note: objdump not found; the glibc check was skipped" >&2
  fi
  # A macOS library loads only on the macOS its slice was built for. The
  # floors are those of the Steamworks SDK's libsteam_api.dylib. A floor that
  # cannot be read fails a release check when a preset exports macOS, and is
  # noted otherwise.
  mac_preset=0
  grep -q '^platform="macOS"' "$project/export_presets.cfg" 2>/dev/null && mac_preset=1
  python_runs=0
  python3 -c '' >/dev/null 2>&1 && python_runs=1
  for dylib in "$project"/addons/godotsteam/*/*.dylib; do
    [ -f "$dylib" ] || continue
    rel="${dylib#"$project"/}"
    unknowns=()
    errors="$(mktemp)"
    if [ "$python_runs" = 0 ]; then
      unknowns+=("$rel: python3 does not run, so its macOS floor is unknown")
    elif ! slices="$(python3 -I "$minos_helper" "$dylib" 2>"$errors")"; then
      reason="$(grep -m 1 . "$errors")"
      unknowns+=("$rel: ${reason#"$dylib": }")
    elif [ -z "$slices" ]; then
      unknowns+=("$rel: no slice found, so its macOS floor is unknown")
    else
      while read -r arch floor; do
        floor="${floor%$'\r'}"
        case "$arch" in x86_64) max=10.15 ;; arm64) max=11.0 ;; *) max="" ;; esac
        if [ "$floor" = unknown ]; then
          unknowns+=("$rel: its $arch slice names no macOS floor")
        elif [ -n "$max" ] && newer_than "$floor" "$max"; then
          finding "$rel: the $arch slice needs macOS $floor, newer than $max (build with macos_deployment_target)"
        fi
      done <<<"$slices"
    fi
    rm -f "$errors"
    for u in "${unknowns[@]+"${unknowns[@]}"}"; do
      if [ "$release" = 1 ] && [ "$mac_preset" = 1 ]; then finding "$u"; else echo "note: $u" >&2; fi
    done
  done
fi

# --- export presets
presets="$project/export_presets.cfg"
if [ ! -f "$presets" ]; then
  finding "export_presets.cfg: missing"
else
  # One line per preset: name|platform|custom_features|include_filter|exclude_filter|architecture
  while IFS='|' read -r name platform features include exclude arch; do
    features="${features// /}"
    # The feature tags an export of this preset has at run time, before
    # template, release or debug. A macOS universal build runs as x86_64 or
    # arm64, so both are resolved.
    case "$platform" in
      Linux*) key=linux; os_tags=linux,linuxbsd,pc ;;
      Windows*) key=windows; os_tags=windows,pc ;;
      macOS) key=macos; os_tags=macos,pc ;;
      Web) key=""; os_tags=web ;;
      *) key=""; os_tags="" ;;
    esac
    # export_arch is the one architecture tag the exporter matches
    # .gdextension keys against: universal for a universal macOS build.
    export_arch="${arch:-$([ "$platform" = macOS ] && echo universal || echo x86_64)}"
    case "${arch:-}:$platform" in
      *:Web) arch_sets="wasm32,32" ;;
      x86_32:*) arch_sets="x86_32,x86,32" ;;
      arm64:*) arch_sets="arm64,arm,64" ;;
      arm32:*) arch_sets="arm32,arm,32" ;;
      universal:*|:macOS) arch_sets="x86_64,x86,64 arm64,arm,64" ;;
      *) arch_sets="x86_64,x86,64" ;;
    esac
    case ",$features," in
      *,demo,*) check_demo_user_dir "$name" "$features" "$os_tags" "$arch_sets" ;;
    esac
    has_feature=0
    case ",${features// /}," in *",$feature,"*) has_feature=1 ;; esac
    excluded=0
    case "$exclude" in *"addons/godotsteam/*"*) excluded=1 ;; esac
    if [ "$has_feature" = 0 ]; then
      [ "$excluded" = 1 ] || finding "preset \"$name\": no $feature feature, but it does not exclude addons/godotsteam/*"
      continue
    fi
    if [ "$release" = 1 ]; then
      if [ "$excluded" = 1 ]; then
        finding "preset \"$name\": a Steam preset that excludes addons/godotsteam/* ships offline (release blocker)"
      elif [ -n "$key" ] && [ -f "$ext" ]; then
        # The tags a release export matches .gdextension keys against: the
        # platform, export_arch, the build type and the custom features. A
        # release library has a release part in its key. The first matching
        # dependency line is the only one packed, so it must name the Steam
        # API library.
        ext_tags="$key,$export_arch,release,template,template_release,pc,$features"
        dependency="$(ini_entries "$ext" dependencies | matching_lines "$ext_tags" | head -n 1)"
        if ! ini_entries "$ext" libraries | matching_lines "$ext_tags" | cut -d= -f1 | tr . '\n' | grep -x -e release -e template_release >/dev/null; then
          finding "preset \"$name\": godotsteam.gdextension lists no $key release library (release blocker)"
        elif [ -z "$dependency" ]; then
          finding "preset \"$name\": no [dependencies] key in godotsteam.gdextension matches its export ($ext_tags), so the Steam API library does not ship and GodotSteam cannot load (release blocker)"
        else
          # A dictionary split over several lines shows only its first line
          # here, so it is not judged.
          case "${dependency#*=}" in
            *steam_api* | *[!\}]) ;;
            *) finding "preset \"$name\": the [dependencies] line its export packs, ${dependency%%=*}, does not name the Steam API library, so GodotSteam cannot load (release blocker)" ;;
          esac
        fi
      fi
      case "$excluded:$include" in
        1:*|*"addons/godotsteam/*.txt"*) ;;
        *) finding "preset \"$name\": include_filter leaves out the GodotSteam notices (addons/godotsteam/*.txt)" ;;
      esac
      # The id this build starts Steam under, found as the engine finds it.
      last_id=""
      for arch_tags in $arch_sets; do
        read -r id_key id_value < <(effective_app_id "$godot" "$features,$os_tags,template,release,template_release,$arch_tags")
        [ "$id_key $id_value" != "$last_id" ] || continue
        last_id="$id_key $id_value"
        check_preset_app_id "$name" "$features" "$id_key" "$id_value"
      done
    fi
  done < <(awk '
    function val(line) { v = substr(line, index(line, "=") + 1); gsub(/^"|"$/, "", v); return v }
    { gsub(/\r/, "") }
    /^\[preset\.[0-9]+\]$/ { if (seen) print n "|" p "|" f "|" i "|" e "|" a; seen = 1; n = p = f = i = e = a = ""; on = 1; next }
    /^\[preset\.[0-9]+\.options\]$/ { on = 2; next }
    /^\[/ { on = 0; next }
    on == 2 && /^binary_format\/architecture=/ { a = val($0) }
    on == 1 && /^name=/ { n = val($0) }
    on == 1 && /^platform=/ { p = val($0) }
    on == 1 && /^custom_features=/ { f = val($0) }
    on == 1 && /^include_filter=/ { i = val($0) }
    on == 1 && /^exclude_filter=/ { e = val($0) }
    END { if (seen) print n "|" p "|" f "|" i "|" e "|" a }
  ' "$presets")
fi

# --- the project's tool scripts
# "Release tools" in redot-steam.md. This part reads text: it finds what a
# script writes, not what it does at run time.
#
# tool_marks prints "<file> TAB <line> TAB <mark>" for each line of interest
# in the shell, GDScript and Python files under tools/, in one awk run. A
# comment line gives no mark. -L reads a linked folder or script too. A folder
# whose name starts with a dot (.git, .godot) is not the project's own tools.
tools_find() { find -L "$project/tools" -type d -name '.*' -prune -o -type f "$@"; }
tool_marks() {
  tools_find \( -name '*.sh' -o -name '*.bash' -o -name '*.command' -o -name '*.gd' -o -name '*.py' \) -print0 |
    LC_ALL=C xargs -0 awk '
      # The file name is the last field: a name can hold a tab.
      function mark(m) { print m "\t" FNR "\t" FILENAME }
      FNR == 1 && substr($0, 1, 3) == "\357\273\277" { $0 = substr($0, 4) }
      /^[ \t]*#/ { next }
      {
        said = ($0 ~ /^[ \t]*(echo|printf)([ \t]|$)/)
        # A tool names SteamAppId or SteamGameId only to clear it. What is
        # left of the line after its clears must not hold either name.
        rest = tolower($0)
        if (FILENAME ~ /\.gd$/) {
          gsub(/unset_environment\([ \t]*&?["\047]steam(app|game)id["\047][ \t]*\)/, "", rest)
        } else if (FILENAME ~ /\.py$/) {
          gsub(/\.pop\([ \t]*["\047]steam(app|game)id["\047]/, "", rest)
          gsub(/del[ \t]+[a-z_.]*environ\[["\047]steam(app|game)id["\047]\]/, "", rest)
        } else {
          gsub(/(^|[^a-z0-9_])unset([ \t]+-v)?([ \t]+[a-z_][a-z0-9_]*)+/, " ", rest)
          gsub(/(-u[ \t]*|--unset=)steam(app|game)id/, "", rest)
        }
        # "-eSteamAppId" is the short container option with no space.
        if (rest ~ /(^|[^a-z0-9_]|(^|[^a-z0-9_-])-e)steam(app|game)id([^a-z0-9_]|$)/) mark("name")
        if (FILENAME ~ /\.(gd|py)$/) next
        if (index($0, "[Ss][Tt][Ee][Aa][Mm][Aa][Pp][Pp][Ii][Dd]")) mark("case-app")
        if (index($0, "[Ss][Tt][Ee][Aa][Mm][Gg][Aa][Mm][Ee][Ii][Dd]")) mark("case-game")
        if ($0 ~ /(^|[^A-Za-z0-9_$])WINEPREFIX:?=/ && !said) mark("wine")
        # wine as the command: first on the line, after an operator, or
        # after a word that takes a command (exec, timeout 60, VAR=value).
        if ($0 ~ /(^|[;&|(!]|(^|[ \t])(exec|if|then|do|else|while|until|timeout[ \t]+[^ \t]+|xvfb-run([ \t]+-[^ \t]+)*|[A-Za-z_][A-Za-z0-9_]*=[^ \t]*))[ \t]*wine(64)?([ \t;)]|$)/ && !said) mark("wine")
        if ($0 ~ /(^|[^A-Za-z0-9_.-])env([ \t]+(-u[ \t]*[^ \t]+|--unset=[^ \t]+))*[ \t]+(-i|-|--ignore-environment)([ \t]|$)/ && !said) mark("empty-env")
        if (index($0, "check-steam.sh") && !said) mark("check")
        if (index($0, "skills.sha256")) mark("sums")
      }' | LC_ALL=C sort -t "$(printf '\t')" -k 3 -k 2,2n
}
# Wine hands the caller's variables to the game, and Windows finds a variable
# under any letter case of its name. A script that sets WINEPREFIX or starts
# wine clears both names with the case patterns of the doc, or it starts Wine
# with an empty environment (env -i). These two marks and the pin marks come
# from shell scripts only.
wine_finding() {
  [ "$runs_wine" = 1 ] || return 0
  [ "$empty_env" = 1 ] || [ "$case_app$case_game" = 11 ] ||
    finding "$rel: runs Wine and does not clear SteamAppId and SteamGameId in every letter case"
}
rel="" runs_wine=0 empty_env=0 case_app=0 case_game=0 check_at="" reads_sums=0 marks=""
# A script that awk cannot open ends the run before the scripts after it.
if [ -d "$project/tools" ] && ! marks="$(tool_marks)"; then
  finding "tools: a tool script could not be read (see the error above), so the check of the tool scripts is not complete"
fi
while IFS="$(printf '\t')" read -r what n f; do
  if [ "${f#"$project"/}" != "$rel" ]; then
    wine_finding
    rel="${f#"$project"/}" runs_wine=0 empty_env=0 case_app=0 case_game=0
  fi
  case "$what" in
    name) finding "$rel:$n: names a Steam launch variable; a tool names SteamAppId and SteamGameId only to clear them" ;;
    wine) runs_wine=1 ;;
    empty-env) empty_env=1 ;;
    case-app) case_app=1 ;;
    case-game) case_game=1 ;;
    check) [ -n "$check_at" ] || check_at="$rel:$n" ;;
    sums) reads_sums=1 ;;
  esac
done <<<"$marks"
wine_finding
# A build script that runs this check from the skills folder runs whatever
# that checkout holds. The project pins this script, and each file it loads,
# in a skills.sha256 under tools/ that a tool script reads.
if [ -n "$check_at" ]; then
  sums="$(tools_find -name skills.sha256 -print 2>/dev/null | LC_ALL=C sort)"
  if [ -z "$sums" ] || [ "$reads_sums" = 0 ]; then
    finding "$check_at: runs check-steam.sh from the skills folder with no pin; a tool compares it with a skills.sha256 under tools/ before and after the checks"
  elif [ "$(printf '%s\n' "$sums" | wc -l)" -gt 1 ]; then
    names=""
    while IFS= read -r s; do names="$names${names:+, }${s#"$project"/}"; done <<<"$sums"
    finding "tools: more than one skills.sha256 ($names); keep one, so that the build and this check read the same sums"
  else
    for loaded in "${loaded_files[@]}"; do
      case "$loaded" in
        "$scripts"/*) loaded="redot-steam/scripts/${loaded#"$scripts"/}" ;;
        *) loaded="redot-steam/templates/${loaded#"$templates"/}" ;;
      esac
      listed "$loaded" "$sums" sha256 || finding "${sums#"$project"/}: does not pin $loaded, which the Steam check loads"
    done
  fi
fi

# --- an exported build
if [ -n "$export_dir" ]; then
  while IFS= read -r f; do
    finding "export: ${f#"$export_dir"/} must not ship (it is for the app 480 check only)"
  done < <(find "$export_dir" -iname steam_appid.txt)
fi

if [ "$findings" -gt 0 ]; then
  echo "$findings finding(s)"
  exit 1
fi
echo "Steam layer OK"
