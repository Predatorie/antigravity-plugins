#!/usr/bin/env bash
# Runs the redot-steam project check on fake Redot projects. It matters only when a Redot
# game is built for a Steam release, so it runs only with REDOT_STEAM_TESTS=1, which
# /redot-steam release-check sets; the pre-commit suite prints one skip line instead.

set -uo pipefail

if [ "${REDOT_STEAM_TESTS:-}" != 1 ]; then
  echo "redot-steam: skipped (set REDOT_STEAM_TESTS=1, or run /redot-steam release-check)"
  exit 0
fi

skill_dir="$(cd "$(dirname "$0")/.." && pwd)"
script="$skill_dir/scripts/check-steam.sh"
templates="$skill_dir/templates"
. "$(dirname "$0")/lib.sh"

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

says() { bash "$script" "$@" >"$tmp/out" 2>&1; echo $?; }
said() { grep -qF "$1" "$tmp/out" && echo yes || echo no; }
said_line() { grep -qxF "$1" "$tmp/out" && echo yes || echo no; }
# In-place edits with perl: sed -i takes a different argument on macOS.
edit() { perl -pi -e "$1" "$2"; }
hash_files() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$@"; else shasum -a 256 "$@"; fi; }
# A stub objdump in <dir> that prints <lines>, standing in for the tool on an ELF library.
stub_objdump() { # dir, lines...
  local d="$1"; shift
  mkdir -p "$d"
  { echo '#!/usr/bin/env bash'; for l in "$@"; do printf 'echo "%s"\n' "$l"; done; } >"$d/objdump"
  chmod +x "$d/objdump"
}
# The fake libraries are not ELF, and a release check fails a library whose GLIBC_ versions it cannot read, so a
# stub with old symbols always stands in for objdump; every other case then tests its own rule. The real objdump is
# kept for the case that runs it on a real ELF.
real_objdump="$(command -v objdump || true)"
stub_objdump "$tmp/bin" "(GLIBC_2.17) memcpy"
PATH="$tmp/bin:$PATH"

# A project that passes every check, release included: a Linux Steam preset
# with the notices, and a web preset that leaves the extension out.
make_project() { # dir
  local d="$1"
  mkdir -p "$d/addons/godotsteam/linux64"
  cp -r "$templates/addons" "$d/"
  cat >"$d/project.godot" <<'END'
[application]

config/name="Fake"
config/features=PackedStringArray("26.3", "Redot")
config/use_custom_user_dir=true
config/custom_user_dir_name="Fake"
config/custom_user_dir_name.debug="Fake-Debug"
config/custom_user_dir_name.demo="Fake-Demo"

[autoload]

Log="*res://systems/logging/logger.gd"
SteamBridge="*res://addons/steam_bridge/steam_bridge.gd"

[steam_bridge]

app_id=1234560
feature="steam"
END
  cat >"$d/addons/godotsteam/godotsteam.gdextension" <<'END'
[configuration]
entry_symbol = "godotsteam_init"

[libraries]
linux.release.x86_64 = "res://addons/godotsteam/linux64/libgodotsteam.linux.template_release.x86_64.so"

[dependencies]
linux.x86_64 = { "res://addons/godotsteam/linux64/libsteam_api.so": "" }
END
  printf 'lib\n' >"$d/addons/godotsteam/linux64/libgodotsteam.linux.template_release.x86_64.so"
  printf 'api\n' >"$d/addons/godotsteam/linux64/libsteam_api.so"
  # Hashed as ./*.so, so the list carries "./" as sha256sum writes it for that command.
  (cd "$d/addons/godotsteam/linux64" && hash_files ./*.so >SHA256SUMS)
  cat >"$d/export_presets.cfg" <<'END'
[preset.0]

name="Web demo"
platform="Web"
custom_features="demo"
exclude_filter="tests/*, addons/godotsteam/*"

[preset.0.options]

custom_features="not a preset field"

[preset.1]

name="Linux (Steam)"
platform="Linux"
custom_features="steam"
include_filter="addons/godotsteam/*.txt"
exclude_filter="tests/*"
END
}

add_windows_preset() { # dir
  cat >>"$1/export_presets.cfg" <<'END'

[preset.2]

name="Windows (Steam)"
platform="Windows Desktop"
custom_features="steam"
include_filter="addons/godotsteam/*.txt"
exclude_filter="tests/*"
END
}

echo "redot-steam check"
make_project "$tmp/ok"
check "a complete project passes" 0 "$(says "$tmp/ok")"
check "...and passes a release check" 0 "$(says "$tmp/ok" --release)"

check "a folder with no project.godot is a usage error" 2 "$(says "$tmp/nope")"
mkdir -p "$tmp/godot" && printf '[application]\nconfig/features=PackedStringArray("4.3")\n' >"$tmp/godot/project.godot"
check "a Godot project without the Redot feature is a usage error" 2 "$(says "$tmp/godot")"
check "an unknown flag is a usage error" 2 "$(says "$tmp/ok" --fast)"

make_project "$tmp/noauto"
edit 's/^SteamBridge=.*\n//' "$tmp/noauto/project.godot"
check "a missing SteamBridge autoload fails" 1 "$(says "$tmp/noauto")"
check "...and names it" yes "$(said "no SteamBridge autoload")"

make_project "$tmp/nolog"
edit 's/^Log=.*\n//' "$tmp/nolog/project.godot"
check "a missing Log autoload fails" 1 "$(says "$tmp/nolog")"

# A static class_name Log with the three calls stands in for the autoload.
mkdir -p "$tmp/nolog/core"
cat >"$tmp/nolog/core/log.gd" <<'END'
class_name Log

static func info(category: StringName, message: String) -> void:
	print(category, message)


static func warning(category: StringName, message: String) -> void:
	push_warning(message)


static func error(category: StringName, message: String) -> void:
	push_error(message)
END
check "a static class_name Log passes" 0 "$(says "$tmp/nolog")"

# The argument list is the compile check's job: wrapped signatures, an
# annotation on the line and extra optional parameters all pass here.
cat >"$tmp/nolog/core/log.gd" <<'END'
class_name Log

@warning_ignore("unused_parameter") static func info(category: StringName, message: String) -> void:
	pass


static  func warning (
	category: StringName,
	message: String,
	data: Dictionary = {}
) -> void:
	pass


static func error(category: StringName, message: String = ", ") -> void:
	pass
END
check "a wrapped or annotated static Log passes" 0 "$(says "$tmp/nolog")"

mkdir -p "$tmp/nolog/addons/logger"
mv "$tmp/nolog/core/log.gd" "$tmp/nolog/addons/logger/log.gd"
check "a static Log in an addon passes" 0 "$(says "$tmp/nolog")"
cp "$tmp/nolog/addons/logger/log.gd" "$tmp/nolog/core/log.gd"
check "two class_name Log scripts fail" 1 "$(says "$tmp/nolog")"
check "...and names each one" yes "$(said "addons/logger/log.gd: one of 2 scripts that declare class_name Log")"
mkdir -p "$tmp/nolog/samples"
mv "$tmp/nolog/addons/logger/log.gd" "$tmp/nolog/samples/log.gd"
touch "$tmp/nolog/samples/.gdignore"
check "a class_name Log under .gdignore is not counted" 0 "$(says "$tmp/nolog")"
rm -r "$tmp/nolog/samples" "$tmp/nolog/addons/logger"

edit 's/^static  func warning \(/static func warn(/' "$tmp/nolog/core/log.gd"
check "a static Log without warning() fails" 1 "$(says "$tmp/nolog")"
check "...and names the script and the function" yes "$(said "core/log.gd: class_name Log has no static warning")"
edit 's/^static func warn\(/func warning(/' "$tmp/nolog/core/log.gd"
check "an instance warning() fails" 1 "$(says "$tmp/nolog")"

make_project "$tmp/bothlog"
mkdir -p "$tmp/bothlog/core"
printf 'class_name Log\n' >"$tmp/bothlog/core/log.gd"
check "a Log autoload beside a class_name Log fails" 1 "$(says "$tmp/bothlog")"
check "...and names the script" yes "$(said "core/log.gd: class_name Log clashes with the Log autoload")"

make_project "$tmp/appid"
edit 's/^app_id=.*/app_id=0/' "$tmp/appid/project.godot"
check "app_id 0 passes a plain check" 0 "$(says "$tmp/appid")"
check "app_id 0 fails a release check" 1 "$(says "$tmp/appid" --release)"
edit 's/^app_id=.*/app_id=480/' "$tmp/appid/project.godot"
check "app_id 480 (Spacewar) fails a release check" 1 "$(says "$tmp/appid" --release)"

# A demo preset: the steam preset with a demo feature, and its own app id.
make_project "$tmp/demo"
perl -0pi -e 's/custom_features="steam"/custom_features="steam,demo"/' "$tmp/demo/export_presets.cfg"
check "a demo preset without app_id.demo passes a plain check" 0 "$(says "$tmp/demo")"
check "...and fails a release check" 1 "$(says "$tmp/demo" --release)"
check "...as the full game" yes "$(said "the full game's id")"
printf 'app_id.demo=1234570\n' >>"$tmp/demo/project.godot"
check "a demo with its own app id passes a release check" 0 "$(says "$tmp/demo" --release)"
for bad in 0 480; do
  edit "s/^app_id.demo=.*/app_id.demo=$bad/" "$tmp/demo/project.godot"
  check "app_id.demo $bad fails a release check" 1 "$(says "$tmp/demo" --release)"
  check "...naming it" yes "$(said "steam_bridge/app_id.demo = $bad")"
done
check "...but passes a plain check" 0 "$(says "$tmp/demo")"
edit 's/^app_id.demo=.*/app_id.demo=1234560/' "$tmp/demo/project.godot"
check "app_id.demo equal to the base fails a release check" 1 "$(says "$tmp/demo" --release)"
# Redot takes the first override whose dotted parts name a feature of the build.
edit 's/^app_id.demo=.*/app_id.demo.playtest=1234570/' "$tmp/demo/project.godot"
check "a dotted demo override passes a release check" 0 "$(says "$tmp/demo" --release)"
edit 's/^app_id.demo.playtest=.*/app_id.linux=1234560\napp_id.demo=1234570/' "$tmp/demo/project.godot"
check "an app_id.linux line above app_id.demo fails a release check" 1 "$(says "$tmp/demo" --release)"
check "...naming the line that wins" yes "$(said "steam_bridge/app_id.linux = 1234560")"
edit 's/^app_id.linux=.*\n//; s/^app_id.linux=1234560$//' "$tmp/demo/project.godot"
check "...and passes once it is gone" 0 "$(says "$tmp/demo" --release)"
edit 's/^app_id.linux=.*//' "$tmp/demo/project.godot"
printf 'app_id.editor=480\napp_id.debug=480\n' >>"$tmp/demo/project.godot"
check "editor and debug overrides do not count for a release" 0 "$(says "$tmp/demo" --release)"
perl -0pi -e 's/custom_features="steam,demo"/custom_features="steam, demo"/' "$tmp/demo/export_presets.cfg"
check "a space after the comma in custom_features passes" 0 "$(says "$tmp/demo" --release)"
printf 'app_id.linuxbsd=1234560\n' >>"$tmp/demo/project.godot"
check "an app_id.linuxbsd line below app_id.demo passes" 0 "$(says "$tmp/demo" --release)"
perl -0pi -e 's/app_id.demo=1234570\n//; s/(app_id.linuxbsd=1234560\n)/$1app_id.demo=1234570\n/' "$tmp/demo/project.godot"
check "...and fails above it" 1 "$(says "$tmp/demo" --release)"
make_project "$tmp/arm"
printf 'app_id.arm64=480\n' >>"$tmp/arm/project.godot"
check "an arm64 override passes an x86_64 preset" 0 "$(says "$tmp/arm" --release)"
printf '\n[preset.1.options]\n\nbinary_format/architecture="arm64"\n' >>"$tmp/arm/export_presets.cfg"
check "...and fails an arm64 preset" 1 "$(says "$tmp/arm" --release)"
make_project "$tmp/template"
printf 'app_id.template=480\n' >>"$tmp/template/project.godot"
check "an app_id.template of 480 fails a release check" 1 "$(says "$tmp/template" --release)"
make_project "$tmp/playtest"
perl -0pi -e 's/custom_features="steam"/custom_features="steam,playtest"/' "$tmp/playtest/export_presets.cfg"
check "a playtest preset with no override passes a release check" 0 "$(says "$tmp/playtest" --release)"
printf 'app_id.playtest=1234560\n' >>"$tmp/playtest/project.godot"
check "a non-demo override equal to the base passes a release check" 0 "$(says "$tmp/playtest" --release)"
edit 's/^app_id.playtest=.*/app_id.playtest=0/' "$tmp/playtest/project.godot"
check "app_id.playtest 0 fails a release check" 1 "$(says "$tmp/playtest" --release)"

make_project "$tmp/drift"
echo "# local edit" >>"$tmp/drift/addons/steam_bridge/steam_bridge.gd"
check "a bridge script that differs from the template fails" 1 "$(says "$tmp/drift")"
check "...and names the file" yes "$(said "steam_bridge.gd: differs from the template")"

make_project "$tmp/hash"
printf 'changed\n' >"$tmp/hash/addons/godotsteam/linux64/libsteam_api.so"
check "a library that no longer matches SHA256SUMS fails" 1 "$(says "$tmp/hash")"

make_project "$tmp/nosums"
rm "$tmp/nosums/addons/godotsteam/linux64/SHA256SUMS"
check "a platform folder with no SHA256SUMS fails" 1 "$(says "$tmp/nosums")"

make_project "$tmp/unhashed"
printf 'new\n' >"$tmp/unhashed/addons/godotsteam/linux64/libgodotsteam.linux.template_debug.x86_64.so"
check "a library that SHA256SUMS does not list fails" 1 "$(says "$tmp/unhashed")"
check "...and names it" yes "$(said "template_debug.x86_64.so: not in SHA256SUMS")"

make_project "$tmp/listed"
rm "$tmp/listed/addons/godotsteam/linux64/libgodotsteam.linux.template_release.x86_64.so"
(cd "$tmp/listed/addons/godotsteam/linux64" && hash_files libsteam_api.so >SHA256SUMS)
check "a library the .gdextension lists but is missing fails" 1 "$(says "$tmp/listed")"

make_project "$tmp/comment"
printf '; windows.release.x86_64 = "res://addons/godotsteam/win64/planned.dll"\n' >>"$tmp/comment/addons/godotsteam/godotsteam.gdextension"
check "a commented-out library line is not read as listed" 0 "$(says "$tmp/comment")"

make_project "$tmp/web"
edit 's|exclude_filter="tests/\*, addons/godotsteam/\*"|exclude_filter="tests/*"|' "$tmp/web/export_presets.cfg"
check "a non-Steam preset that ships the extension fails" 1 "$(says "$tmp/web")"
check "...and names the preset" yes "$(said 'preset "Web demo"')"

make_project "$tmp/win"
add_windows_preset "$tmp/win"
check "a Windows Steam preset with no Windows library passes a plain check" 0 "$(says "$tmp/win")"
check "...and fails a release check" 1 "$(says "$tmp/win" --release)"
check "...as a release blocker" yes "$(said "lists no windows release library (release blocker)")"
printf 'windows.debug.x86_64 = "res://addons/godotsteam/win64/w.dll"\n' >>"$tmp/win/addons/godotsteam/godotsteam.gdextension"
mkdir -p "$tmp/win/addons/godotsteam/win64" && printf 'w\n' >"$tmp/win/addons/godotsteam/win64/w.dll"
(cd "$tmp/win/addons/godotsteam/win64" && hash_files w.dll >SHA256SUMS)
check "a debug-only Windows library still fails a release check" 1 "$(says "$tmp/win" --release)"

make_project "$tmp/offline"
edit 's|^exclude_filter="tests/\*"$|exclude_filter="tests/*, addons/godotsteam/*"|' "$tmp/offline/export_presets.cfg"
check "a Steam preset that excludes the extension fails a release check" 1 "$(says "$tmp/offline" --release)"

make_project "$tmp/notices"
edit 's|^include_filter=.*|include_filter=""|' "$tmp/notices/export_presets.cfg"
check "a Steam preset without the notices passes a plain check" 0 "$(says "$tmp/notices")"
check "...and fails a release check" 1 "$(says "$tmp/notices" --release)"

make_project "$tmp/glibc"
stub_objdump "$tmp/glibcbin" "0000 DF *UND* 0000 (GLIBC_2.34) memcpy"
check "a Linux library that needs GLIBC_2.34 fails" 1 "$(PATH="$tmp/glibcbin:$PATH" says "$tmp/glibc")"
check "...and names the version" yes "$(said "needs GLIBC_2.34")"
stub_objdump "$tmp/glibcbin" "(GLIBC_2.14) memcpy" "(GLIBC_2.2.5) free"
check "a library that needs GLIBC_2.14 passes" 0 "$(PATH="$tmp/glibcbin:$PATH" says "$tmp/glibc")"
# An objdump that shows no versions (an old llvm-objdump that prints none, or a file it cannot read) must not pass a
# release check as "no newer glibc needed". A plain check only notes it.
stub_objdump "$tmp/glibcbin" "0000 DF *UND* 0000 memcpy"
check "a library with no readable GLIBC_ version fails a release check" 1 "$(PATH="$tmp/glibcbin:$PATH" says "$tmp/glibc" --release)"
check "...and says the needs are unknown" yes "$(said "objdump shows no GLIBC_ version")"
check "...and only notes it in a plain check" 0 "$(PATH="$tmp/glibcbin:$PATH" says "$tmp/glibc")"
check "...with a note line" yes "$(said "note: ")"
{ echo '#!/usr/bin/env bash'; echo 'echo "objdump: not an object file" >&2; exit 1'; } >"$tmp/glibcbin/objdump"
check "a library objdump cannot read fails a release check" 1 "$(PATH="$tmp/glibcbin:$PATH" says "$tmp/glibc" --release)"
check "...and gives objdump's reason" yes "$(said "not an object file")"
# A table objdump cut short with an error still counts, but it can hide a newer version, so the exit makes the needs
# unknown too. Error text is not read as a version.
{ echo '#!/usr/bin/env bash'; echo 'echo "(GLIBC_2.34) memcpy"; echo "objdump: warning: odd section" >&2; exit 1'; } >"$tmp/glibcbin/objdump"
check "a newer version before an objdump error still fails" 1 "$(PATH="$tmp/glibcbin:$PATH" says "$tmp/glibc")"
check "...and names the version" yes "$(said "needs GLIBC_2.34")"
{ echo '#!/usr/bin/env bash'; echo 'echo "(GLIBC_2.14) memcpy"; echo "objdump: GLIBC_2.17: bad section" >&2; exit 1'; } >"$tmp/glibcbin/objdump"
check "an old table cut short by an error fails a release check" 1 "$(PATH="$tmp/glibcbin:$PATH" says "$tmp/glibc" --release)"
check "...and says objdump exited" yes "$(said "objdump exited 1, so its glibc needs are unknown (objdump: GLIBC_2.17: bad section)")"
# The positive control on a real ELF: the check must reach the copied libraries with the real objdump and judge them
# by the newest GLIBC_ version that objdump reads, or every stubbed case above tests a parse that real output no
# longer matches. Skipped where there is no objdump or no glibc-linked ls (macOS, musl).
elf="$(command -v ls)"
newest=""
if [ -n "$real_objdump" ]; then
  newest="$("$real_objdump" -T "$elf" 2>/dev/null | grep -o 'GLIBC_[0-9.]*' | sed 's/GLIBC_//' | sort -t. -k1,1n -k2,2n | tail -n 1)"
fi
if [ -n "$newest" ]; then
  make_project "$tmp/realelf"
  for lib in "$tmp"/realelf/addons/godotsteam/linux64/*.so; do cp "$elf" "$lib"; done
  (cd "$tmp/realelf/addons/godotsteam/linux64" && hash_files *.so >SHA256SUMS)
  mkdir -p "$tmp/realbin" && ln -sf "$real_objdump" "$tmp/realbin/objdump"
  if awk -v v="$newest" 'BEGIN { split(v, a, "."); exit !(a[1] > 2 || (a[1] == 2 && a[2] > 31)) }'; then
    check "the real objdump finds this host's newest glibc need in a real ELF" 1 "$(PATH="$tmp/realbin:$PATH" says "$tmp/realelf" --release)"
    check "...and names GLIBC_$newest" yes "$(said "needs GLIBC_$newest,")"
  else
    check "a real ELF with an old glibc need passes with the real objdump" 0 "$(PATH="$tmp/realbin:$PATH" says "$tmp/realelf" --release)"
  fi
  check "...with no unknown needs" no "$(said "glibc needs are unknown")"
else
  echo "  skip  the real objdump case (no objdump or no glibc-linked ELF here)"
fi

# SHA256SUMS written with plain names, as GodotSteam ships it, is read the same; a name that only matches as a
# pattern is not.
make_project "$tmp/plain"
(cd "$tmp/plain/addons/godotsteam/linux64" && hash_files *.so >SHA256SUMS)
check "a list with plain names passes" 0 "$(says "$tmp/plain")"
make_project "$tmp/pattern"
(cd "$tmp/pattern/addons/godotsteam/linux64" && hash_files *.so | sed 's|libsteam_api\.so|libsteam_apiXso|' >SHA256SUMS && cp libsteam_api.so libsteam_apiXso)
check "a library listed only under a look-alike name fails" 1 "$(says "$tmp/pattern")"
check "...and names it" yes "$(said "libsteam_api.so: not in SHA256SUMS")"

# A checkout with CRLF line ends must not hide the preset checks.
make_project "$tmp/crlf"
perl -0pi -e 's/custom_features="steam"/custom_features="steam,demo"/' "$tmp/crlf/export_presets.cfg"
perl -pi -e 's/\n/\r\n/' "$tmp/crlf/export_presets.cfg" "$tmp/crlf/project.godot"
check "a CRLF demo preset without app_id.demo fails a release check" 1 "$(says "$tmp/crlf" --release)"
check "...naming the demo finding" yes "$(said "a demo preset that starts Steam under steam_bridge/app_id = 1234560")"
check "...and no CRLF misread of project.godot" no "$(said "no SteamBridge autoload")"

# GodotSteam starts Steam itself when it loads with initialize_on_startup.
for key in initialization/initialize_on_startup initialization/processes/initialize_on_startup \
  initialization/processes/initialize_on_startup.release; do
  make_project "$tmp/autoinit"
  printf '\n[steam]\n\n%s=true\n' "$key" >>"$tmp/autoinit/project.godot"
  check "[steam] $key=true fails" 1 "$(says "$tmp/autoinit")"
  check "...naming it" yes "$(said "[steam] $key=true starts Steam")"
  rm -rf "$tmp/autoinit"
done
make_project "$tmp/autoinit"
printf '\n[steam]\n\ninitialization/processes/initialize_on_startup=false\ninitialization/app_data/app_id=0\n' >>"$tmp/autoinit/project.godot"
check "[steam] auto-start off and app id 0 pass" 0 "$(says "$tmp/autoinit")"
printf 'initialization/app_idx=5\n' >>"$tmp/autoinit/project.godot"
check "...and a look-alike key passes" 0 "$(says "$tmp/autoinit")"
make_project "$tmp/spaced"
printf '\n[steam]\n\ninitialization/initialize_on_startup = true\n' >>"$tmp/spaced/project.godot"
check "[steam] auto-start with spaces around the = fails" 1 "$(says "$tmp/spaced")"
make_project "$tmp/commented"
printf '\n[steam]\n\ninitialization/initialize_on_startup=true ; on\n' >>"$tmp/commented/project.godot"
check "[steam] auto-start with a ; comment fails" 1 "$(says "$tmp/commented")"
for key in initialization/app_id initialization/app_data/app_id initialization/app_data/demo_id initialization/app_data/app_id.release; do
  edit 's/^initialization\/.*_id.*=.*\n//' "$tmp/autoinit/project.godot"
  printf '%s=1234560\n' "$key" >>"$tmp/autoinit/project.godot"
  check "[steam] $key=1234560 fails" 1 "$(says "$tmp/autoinit")"
  check "...naming it" yes "$(said "[steam] $key=1234560; set app ids in [steam_bridge] only")"
done

# A demo keeps its own user:// folder: the name its release export resolves
# differs from the full game's.
demo_dir_case() { # name, want, edit
  make_project "$tmp/demodir"
  edit "$3" "$tmp/demodir/project.godot"
  check "$1" "$2" "$(says "$tmp/demodir")"
  rm -rf "$tmp/demodir"
}
demo_dir_case "a demo preset with no demo user:// folder fails" 1 's/^config\/custom_user_dir_name.demo=.*\n//'
check "...naming the preset and the folder" yes "$(said "preset \"Web demo\": a demo whose release export uses user:// folder 'Fake'")"
demo_dir_case "a look-alike key (.nodemo) is not a demo folder" 1 's/custom_user_dir_name.demo=/custom_user_dir_name.nodemo=/'
demo_dir_case "an empty .demo folder fails" 1 's/^config\/custom_user_dir_name.demo=.*/config\/custom_user_dir_name.demo=""/'
demo_dir_case "a .demo folder equal to the full game's fails" 1 's/"Fake-Demo"/"Fake"/'
demo_dir_case "a .release override above .demo fails" 1 's/^(config\/custom_user_dir_name.demo=)/config\/custom_user_dir_name.release="Fake"\n$1/'
demo_dir_case "a .release override below .demo passes" 0 's/^(config\/custom_user_dir_name.demo=.*)$/$1\nconfig\/custom_user_dir_name.release="Fake"/'
demo_dir_case "a .debug override above .demo passes" 0 's/^(config\/custom_user_dir_name.demo=)/config\/custom_user_dir_name.debug="Fake-Debug"\n$1/'
demo_dir_case "a demo folder without use_custom_user_dir fails" 1 's/^config\/use_custom_user_dir=true\n//'
demo_dir_case "an arch (.wasm32) override above .demo fails" 1 's/^(config\/custom_user_dir_name.demo=)/config\/custom_user_dir_name.wasm32="Fake"\n$1/'
demo_dir_case ".demo above .debug fails, so a debug demo stays out of the release folder" 1 's/^config\/custom_user_dir_name.debug=.*\n//; s/^(config\/custom_user_dir_name.demo=.*)$/$1\nconfig\/custom_user_dir_name.debug="Fake-Debug"/'
check "...naming the debug export" yes "$(said "a debug export of this demo uses the release demo folder 'Fake-Demo'")"
demo_dir_case "a multi-part .playtest.demo key passes" 0 's/custom_user_dir_name.demo=/custom_user_dir_name.playtest.demo=/'
demo_dir_case "spaces around the = are read as Redot reads them" 0 's/^config\/custom_user_dir_name.demo=/config\/custom_user_dir_name.demo = /'

# A fat Mach-O file with one slice per arch:floor[:platform], the floor
# (major.minor[.patch]) in an LC_BUILD_VERSION command for the platform
# (default 1, macOS). A floor of "none" leaves the command out; no slices
# makes a fat header with a count of 0.
make_macho() { # file, arch:floor...
  python3 - "$@" <<'PY'
import struct, sys
cpus = {"x86_64": 0x01000007, "arm64": 0x0100000C}
images = []
for spec in sys.argv[2:]:
    arch, floor, *rest = spec.split(":")
    platform = int(rest[0]) if rest else 1
    cmds = b""
    if floor != "none":
        parts = [int(x) for x in floor.split(".")] + [0]
        cmds = struct.pack("<IIIIII", 0x32, 24, platform, (parts[0] << 16) | (parts[1] << 8) | parts[2], 0, 0)
    images.append((cpus[arch], struct.pack("<IiiIIIII", 0xFEEDFACF, cpus[arch], 0, 6, 1 if cmds else 0, len(cmds), 0, 0) + cmds))
out = struct.pack(">II", 0xCAFEBABE, len(images))
offset = 8 + 20 * len(images)
body = b""
for cpu, image in images:
    out += struct.pack(">iiIII", cpu, 0, offset + len(body), len(image), 0)
    body += image
open(sys.argv[1], "wb").write(out + body)
PY
}

# A project with a macOS library folder and a universal macOS Steam preset.
# The slices are those of the release library; libsteam_api.dylib is always
# at the SDK's floors.
make_mac_project() { # dir, release library slices...
  local d="$1"; shift
  make_project "$d"
  mkdir -p "$d/addons/godotsteam/macos"
  make_macho "$d/addons/godotsteam/macos/libgodotsteam.macos.template_release.universal.dylib" "$@"
  make_macho "$d/addons/godotsteam/macos/libsteam_api.dylib" x86_64:10.15 arm64:11.0
  (cd "$d/addons/godotsteam/macos" && hash_files *.dylib >SHA256SUMS)
  perl -0pi -e 's/(\[libraries\]\n)/$1macos.release = "res:\/\/addons\/godotsteam\/macos\/libgodotsteam.macos.template_release.universal.dylib"\n/; s/(\[dependencies\]\n)/$1macos = { "res:\/\/addons\/godotsteam\/macos\/libsteam_api.dylib": "Contents\/Frameworks" }\n/' "$d/addons/godotsteam/godotsteam.gdextension"
  cat >>"$d/export_presets.cfg" <<'END'

[preset.2]

name="macOS (Steam)"
platform="macOS"
custom_features="steam"
include_filter="addons/godotsteam/*.txt"
exclude_filter="tests/*"

[preset.2.options]

binary_format/architecture="universal"
END
}

if python3 -c '' >/dev/null 2>&1; then
  make_mac_project "$tmp/mac" x86_64:10.15 arm64:11.0
  check "a macOS library at the SDK's floors passes a release check" 0 "$(says "$tmp/mac" --release)"
  make_mac_project "$tmp/mac15" x86_64:15.0 arm64:15.0
  check "a macOS library built for macOS 15 fails" 1 "$(says "$tmp/mac15")"
  check "...naming the slice and the floor" yes "$(said "the x86_64 slice needs macOS 15.0, newer than 10.15")"
  check "...and the arm64 slice" yes "$(said "the arm64 slice needs macOS 15.0, newer than 11.0")"
  make_mac_project "$tmp/macnone" x86_64:10.15 arm64:none
  check "a slice with no floor passes a plain check" 0 "$(says "$tmp/macnone")"
  check "...and fails a release check" 1 "$(says "$tmp/macnone" --release)"
  check "...naming the slice" yes "$(said "its arm64 slice names no macOS floor")"
  make_mac_project "$tmp/macjunk" x86_64:10.15
  printf 'not mach-o\n' >"$tmp/macjunk/addons/godotsteam/macos/libsteam_api.dylib"
  (cd "$tmp/macjunk/addons/godotsteam/macos" && hash_files *.dylib >SHA256SUMS)
  check "a .dylib that is not Mach-O fails a release check" 1 "$(says "$tmp/macjunk" --release)"
  check "...saying why" yes "$(said "libsteam_api.dylib: not a Mach-O file")"

  # An export packs only the [dependencies] line whose dotted parts are all
  # among its tags; a universal macOS build has no x86_64 or arm64 tag.
  for dep in macos.universal macos.release macos.pc; do
    edit "s/^macos[a-z0-9_.]* = \\{/$dep = {/" "$tmp/mac/addons/godotsteam/godotsteam.gdextension"
    check "a $dep dependency passes a universal macOS preset" 0 "$(says "$tmp/mac" --release)"
    check "...with the key in place" yes "$(grep -q "^$dep = {" "$tmp/mac/addons/godotsteam/godotsteam.gdextension" && echo yes || echo no)"
  done
  for dep in macos.x86_64 macos.arm64 macos.debug; do
    edit "s/^macos[a-z0-9_.]* = \\{/$dep = {/" "$tmp/mac/addons/godotsteam/godotsteam.gdextension"
    check "a $dep dependency fails a universal macOS preset" 1 "$(says "$tmp/mac" --release)"
    check "...with the key in place" yes "$(grep -q "^$dep = {" "$tmp/mac/addons/godotsteam/godotsteam.gdextension" && echo yes || echo no)"
    check "...as a release blocker" yes "$(said "preset \"macOS (Steam)\": no [dependencies] key in godotsteam.gdextension matches its export")"
  done
  edit "s/^macos[a-z0-9_.]* = \\{/macos = {/; s/^macos.release = /macos.release.x86_64 = /" "$tmp/mac/addons/godotsteam/godotsteam.gdextension"
  check "a macos.release.x86_64 library fails a universal macOS preset" 1 "$(says "$tmp/mac" --release)"
  check "...as having no release library" yes "$(said "lists no macos release library")"
  edit "s/^macos.release.x86_64 = /macos.release = /" "$tmp/mac/addons/godotsteam/godotsteam.gdextension"
  edit 's/^(macos = \{)/macos.release = { "res:\/\/addons\/godotsteam\/macos\/libgodotsteam.macos.template_release.universal.dylib": "Contents\/Frameworks" }\n$1/' "$tmp/mac/addons/godotsteam/godotsteam.gdextension"
  check "a first matching dependency line without the Steam API library fails" 1 "$(says "$tmp/mac" --release)"
  check "...naming the line" yes "$(said "the [dependencies] line its export packs, macos.release, does not name the Steam API library")"

  make_mac_project "$tmp/macpatch" x86_64:10.15.4 arm64:11.0
  check "an x86_64 floor of 10.15.4 fails" 1 "$(says "$tmp/macpatch")"
  check "...naming the patch level" yes "$(said "the x86_64 slice needs macOS 10.15.4")"
  make_mac_project "$tmp/maccat" x86_64:13.1:6 arm64:11.0
  check "a Catalyst floor is not read as a macOS floor" 1 "$(says "$tmp/maccat" --release)"
  check "...the slice has no macOS floor" yes "$(said "its x86_64 slice names no macOS floor")"
  make_mac_project "$tmp/macboth" x86_64:none arm64:none
  check "two slices with no floor fail a release check" 1 "$(says "$tmp/macboth" --release)"
  check "...naming the x86_64 slice" yes "$(said "its x86_64 slice names no macOS floor")"
  check "...and the arm64 slice" yes "$(said "its arm64 slice names no macOS floor")"
  make_mac_project "$tmp/maczero"
  check "a fat file with no slices fails a release check" 1 "$(says "$tmp/maczero" --release)"
  check "...saying no slice was found" yes "$(said "libgodotsteam.macos.template_release.universal.dylib: no slice found")"
  check "...with a project-relative path" no "$(said "$tmp/maczero")"
  perl -0pi -e 's/\n\[preset\.2\].*//s' "$tmp/maczero/export_presets.cfg"
  check "...but passes a release check with no macOS preset" 0 "$(says "$tmp/maczero" --release)"
else
  echo "  skip  the macOS cases (no python3)"
fi
make_project "$tmp/deps"
edit 's/^linux.x86_64 = /linux.64 = /' "$tmp/deps/addons/godotsteam/godotsteam.gdextension"
check "a linux.64 dependency fails a release check" 1 "$(says "$tmp/deps" --release)"
check "...naming the preset" yes "$(said "preset \"Linux (Steam)\": no [dependencies] key")"
edit 's/^linux.64 = /linux = /' "$tmp/deps/addons/godotsteam/godotsteam.gdextension"
check "a plain linux dependency passes" 0 "$(says "$tmp/deps" --release)"
perl -0pi -e 's/^linux = \{ ("[^"]*": "") \}/linux = {\n$1\n}/m' "$tmp/deps/addons/godotsteam/godotsteam.gdextension"
check "a dependency dictionary over several lines passes" 0 "$(says "$tmp/deps" --release)"
check "...with the split in place" yes "$(grep -qx 'linux = {' "$tmp/deps/addons/godotsteam/godotsteam.gdextension" && echo yes || echo no)"
edit 's/^linux.release.x86_64 = /linux.x86_64 = /' "$tmp/deps/addons/godotsteam/godotsteam.gdextension"
check "a library key with no release part fails a release check" 1 "$(says "$tmp/deps" --release)"
check "...as having no release library" yes "$(said "lists no linux release library")"

# --- the project's tool scripts
make_project "$tmp/tools"
mkdir -p "$tmp/tools/tools/steam"
tool="$tmp/tools/tools/boot.sh"
# Lines that clear the variables, a comment that writes one, and names that
# only hold a variable's name.
cat >"$tool" <<'END'
#!/usr/bin/env bash
# SteamAppId=480 opens the gate; this script never sets it.
unset SteamAppId SteamGameId
(cd "$dir" && unset SteamAppId SteamGameId && HOME="$dir" "$1" --headless)
unset -v APPDATA SteamAppId
	# SteamGameId=480 in a comment line that starts after a tab.
MySteamAppId=1 SteamAppIdentity=2 export HOME=/tmp
env -u SteamAppId --unset=SteamGameId "$1" --headless
END
check "a tool that only clears the launch variables passes" 0 "$(says "$tmp/tools")"
tool_line() { # line, name
  cp "$tool" "$tmp/tools/tools/set.sh"
  printf '%s\n' "$1" >>"$tmp/tools/tools/set.sh"
  check "$2 fails" 1 "$(says "$tmp/tools")"
  check "...naming the script and the line" yes "$(said "tools/set.sh:9: names a Steam launch variable")"
  check "...with one finding" yes "$(said_line "1 finding(s)")"
  rm "$tmp/tools/tools/set.sh"
}
tool_line 'export SteamAppId=$app' "a tool that exports SteamAppId"
tool_line '	SteamGameId=480 "$game" --headless' "a SteamGameId prefix on a command"
tool_line 'STEAMAPPID=480 "$game" --headless' "another letter case"
tool_line 'args+=(-e "SteamAppId=$SteamAppId")' "a container option that passes the value in"
tool_line 'args+=(-e SteamAppId)' "a container option that passes the name in"
tool_line 'podman run --env=SteamGameId image' "the long container option"
tool_line 'podman run -eSteamAppId image' "the short option with no space"
tool_line 'args+=("-eSteamAppId=480")' "the short option inside quotes"
tool_line 'export HOME SteamAppId' "an export of the caller's value"
tool_line 'if [ -n "$x" ]; then export SteamGameId; fi' "an export before a semicolon"
tool_line 'declare -x SteamAppId' "a declare that exports"
tool_line 'printf -v SteamAppId %s 480' "a printf into the variable"
tool_line 'read -r SteamGameId <appid.txt' "a read into the variable"
tool_line ': "${SteamAppId:=480}"' "a default that assigns"
tool_line 'echo "SteamAppId=480" >steam.env' "a message that writes the variable"
tool_line 'unset HOME; export SteamAppId=1' "a set after a clear of another name"
tool_line 'unset SteamAppId && SteamAppId=480 "$1"' "a set after its own clear"
tool_line 'if [ -n "${SteamGameId:-}" ]; then exit 1; fi' "a read of the variable"
check "a script with no finding passes again" 0 "$(says "$tmp/tools")"
tool_file() { # file name, content, 0 or 1, name
  printf '%b' "$2" >"$tmp/tools/tools/$1"
  check "$4" "$3" "$(says "$tmp/tools")"
  rm "$tmp/tools/tools/$1"
}
tool_file run.gd 'extends SceneTree\nfunc _init() -> void:\n\tOS.set_environment("SteamAppId", "480")\n' 1 "a GDScript tool that sets the variable fails"
check "...naming the script and the line" yes "$(said "tools/run.gd:3: names a Steam launch variable")"
tool_file run.gd "func f() -> void:\n\tOS.set_environment(&'SteamGameId', '1')\n" 1 "...in another string form"
tool_file run.gd 'func f() -> void:\n\tOS.unset_environment("SteamAppId")\n\tOS.unset_environment("SteamGameId")\n' 0 "a GDScript tool that clears the variables passes"
tool_file run.py 'import os\nos.environ["SteamAppId"] = "480"\n' 1 "a Python tool that sets the variable fails"
tool_file run.py 'import os\nos.environ.pop("SteamAppId", None)\ndel os.environ["SteamGameId"]\n' 0 "a Python tool that clears the variables passes"
tool_file run.py 'import os\nunset = os.environ["SteamAppId"]\n' 1 "the shell clear form does not count in Python"
tool_file set.bash 'export SteamAppId=1\n' 1 "a .bash script is read"
tool_file set.command 'export SteamAppId=1\n' 1 "a .command script is read"
tool_file notes.txt 'export SteamAppId=1\n' 0 "a text file is not a script"
tool_file bom.sh '\0357\0273\0277# SteamAppId=1 in a first comment line after a BOM\n' 0 "a comment after a byte order mark is a comment"
tool_file crlf.sh 'echo one\r\nexport SteamAppId=1\r\n' 1 "a script with CRLF line ends is read"
check "...with its line" yes "$(said "tools/crlf.sh:2: names")"
tool_file end.sh 'echo one\nexport SteamAppId=1' 1 "a last line with no line end is read"
printf ':\nexport SteamAppId=1\n:\n:\n:\n:\n:\n:\n:\nexport SteamGameId=1\n' >"$tmp/tools/tools/order.sh"
check "the findings of a script come in line order" "2 10" "$(says "$tmp/tools" >/dev/null; grep -o 'order.sh:[0-9]*' "$tmp/out" | cut -d: -f2 | tr '\n' ' ' | sed 's/ $//')"
rm "$tmp/tools/tools/order.sh"
printf 'export SteamAppId=1\n' >"$tmp/tools/tools/my$(printf '\t')tool.sh"
check "a script with a tab in its name is read" 1 "$(says "$tmp/tools")"
check "...under its name" yes "$(said "tools/my$(printf '\t')tool.sh:1: names")"
rm "$tmp/tools/tools/my$(printf '\t')tool.sh"
# A script that awk cannot open ends the run, so the check must not pass.
# Root, and a host with no file modes, can read the file: no case there.
printf ':\n' >"$tmp/tools/tools/locked.sh"
chmod 000 "$tmp/tools/tools/locked.sh"
if [ -r "$tmp/tools/tools/locked.sh" ]; then
  echo "  skip  the unreadable script case (this user can read a mode 000 file)"
else
  check "a tool script that cannot be read fails the check" 1 "$(says "$tmp/tools")"
  check "...and says so" yes "$(said "tools: a tool script could not be read")"
fi
rm -f "$tmp/tools/tools/locked.sh"
mkdir "$tmp/tools/tools/.old" "$tmp/linked"
printf 'export SteamAppId=1\n' >"$tmp/tools/tools/.old/set.sh"
check "a folder whose name starts with a dot is not read" 0 "$(says "$tmp/tools")"
rm -r "$tmp/tools/tools/.old"
printf 'export SteamAppId=1\n' >"$tmp/linked/set.sh"
# Git Bash with no Developer Mode makes a copy for ln -s: no link case there.
ln -s "$tmp/linked" "$tmp/tools/tools/more"
if [ -L "$tmp/tools/tools/more" ]; then
  check "a linked folder is read" 1 "$(says "$tmp/tools")"
  check "...under its name in tools" yes "$(said "tools/more/set.sh:1: names")"
  ln -s "$tmp/linked/set.sh" "$tmp/tools/tools/link.sh"
  rm "$tmp/tools/tools/more"
  check "a linked script is read" 1 "$(says "$tmp/tools")"
else
  echo "  skip  the linked folder and script cases (ln -s makes no link here)"
fi
rm -rf "$tmp/tools/tools/more" "$tmp/tools/tools/link.sh"

wine="$tmp/tools/tools/steam/wine.sh"
wine_script() { printf '%b' "$1" >"$wine"; }
wine_fails() { # name
  check "$1 fails" 1 "$(says "$tmp/tools")"
  check "...naming the script" yes "$(said "tools/steam/wine.sh: runs Wine and does not clear SteamAppId and SteamGameId in every letter case")"
}
clear_app='[Ss][Tt][Ee][Aa][Mm][Aa][Pp][Pp][Ii][Dd]'
clear_game='[Ss][Tt][Ee][Aa][Mm][Gg][Aa][Mm][Ee][Ii][Dd]'
loop() { printf 'while IFS= read -r name; do\n\tcase $name in\n\t%s) unset "$name" ;;\n\tesac\ndone < <(compgen -v)\n' "$1"; }
wine_script '#!/usr/bin/env bash\nunset SteamAppId SteamGameId\nexport WINEPREFIX=$prefix\n"$wine" "$@"\n'
wine_fails "a Wine runner that clears only the exact names"
{ loop "$clear_app | $clear_game"; printf 'export WINEPREFIX=$prefix\n"$wine" "$@"\n'; } >"$wine"
check "a Wine runner with the case patterns passes" 0 "$(says "$tmp/tools")"
{ loop "$clear_app"; printf 'export WINEPREFIX=$prefix\n"$wine" "$@"\n'; } >"$wine"
wine_fails "a Wine runner with the SteamAppId pattern only"
{ loop "$clear_game"; printf 'export WINEPREFIX=$prefix\n"$wine" "$@"\n'; } >"$wine"
wine_fails "a Wine runner with the SteamGameId pattern only"
{ printf '# %s | %s\n' "$clear_app" "$clear_game"; printf 'export WINEPREFIX=$prefix\n"$wine" "$@"\n'; } >"$wine"
wine_fails "a Wine runner with the patterns in a comment"
wine_script 'wine game.exe --headless\n'
wine_fails "a script that starts wine with no prefix"
wine_script 'if true; then\n\texec wine64 game.exe\nfi\n'
wine_fails "a script that starts wine64 through exec"
for start in 'timeout 60 wine game.exe' 'WINEDEBUG=-all wine game.exe' 'if ! wine game.exe; then exit 1; fi' 'cd "$dir" && wine game.exe' '(wine64 game.exe)' 'xvfb-run -a wine game.exe'; do
  printf '%s\n' "$start" >"$wine"
  wine_fails "a script with: $start"
done
wine_script ': "${WINEPREFIX:=$HOME/.wine}"\nexport WINEPREFIX\n"$w" game.exe\n'
wine_fails "a script that gives WINEPREFIX a default"
wine_script 'command -v wine >/dev/null || die "install wine first"\nbrew install wine\necho "(wine is not here)"\n'
check "a script that only looks for wine passes" 0 "$(says "$tmp/tools")"
wine_script 'WINEPREFIX=$prefix\n/usr/bin/env -i PATH="$PATH" wine "$@"\n'
check "a Wine runner with env -i by its full path passes" 0 "$(says "$tmp/tools")"
wine_script 'WINEPREFIX=$prefix\nenv -i WINEPREFIX="$WINEPREFIX" PATH="$PATH" wine "$@"\n'
check "a Wine runner with an empty environment passes" 0 "$(says "$tmp/tools")"
wine_script 'WINEPREFIX=$prefix\ntimeout 60 env -u FOO - PATH="$PATH" wine "$@"\n'
check "...in the env - form, after another option" 0 "$(says "$tmp/tools")"
wine_script 'WINEPREFIX=$prefix\nenv --ignore-environment PATH="$PATH" wine "$@"\n'
check "...in the long form" 0 "$(says "$tmp/tools")"
wine_script 'WINEPREFIX=$prefix\necho "use env -i to clear"\nwine "$@"\n'
wine_fails "a message about env -i"
wine_script 'WINEPREFIX=$prefix\nenv -u FOO wine "$@"\n'
wine_fails "an env call that clears one other name"
wine_script 'WINEPREFIX=$prefix\nmyenv -i wine "$@"\n'
wine_fails "another command whose name ends in env"
wine_script '#!/usr/bin/env bash\n# WINEPREFIX=x in a comment starts no Wine.\necho "$WINEPREFIX"\necho "set WINEPREFIX=<dir> first" >&2\nMYWINEPREFIX=1\nmywine game.exe\n'
check "a script that only reads WINEPREFIX passes" 0 "$(says "$tmp/tools")"
# Each script answers for itself: the clear of one script does not cover
# another, and a script before the last one is judged too.
loop "$clear_app | $clear_game" >"$tmp/tools/tools/a-clear.sh"
wine_script 'export WINEPREFIX=$prefix\n"$wine" "$@"\n'
wine_fails "a Wine runner whose clear is in another script"
rm "$tmp/tools/tools/a-clear.sh"
mv "$wine" "$tmp/tools/tools/a-wine.sh"
{ loop "$clear_app | $clear_game"; printf 'export WINEPREFIX=$prefix\n"$wine" "$@"\n'; } >"$wine"
check "a Wine runner that sorts before another runner fails" 1 "$(says "$tmp/tools")"
check "...naming the script" yes "$(said "tools/a-wine.sh: runs Wine")"
check "...and not the runner after it, which clears" yes "$(said_line "1 finding(s)")"
cp "$wine" "$tmp/tools/tools/a-wine.sh"
printf 'sums=$(dirname "$0")/skills.sha256\n' >"$wine"
check "a script after a Wine runner is not a Wine runner" 0 "$(says "$tmp/tools")"
rm "$tmp/tools/tools/a-wine.sh"
rm "$wine"

build="$tmp/tools/tools/steam/skills.sh"
sums_file="$tmp/tools/tools/steam/skills.sha256"
sum="$(printf '%064d' 0 | tr 0 a)"
printf '#!/usr/bin/env bash\nsteam_check=$skills/redot-steam/scripts/check-steam.sh\nbash "$steam_check" . --release\n' >"$build"
check "a build script that runs the check with no pin fails" 1 "$(says "$tmp/tools")"
check "...naming the script and the line" yes "$(said "tools/steam/skills.sh:2: runs check-steam.sh from the skills folder with no pin")"
pin_all() { # sum, mark before each path
  echo "# sums of the checks"
  echo "$1  ${2:-}redot-steam/scripts/check-steam.sh"
  echo "$1  ${2:-}redot-steam/scripts/macho_minos.py"
  for f in "$templates"/addons/steam_bridge/*.gd; do echo "$1  ${2:-}redot-steam/templates/addons/steam_bridge/$(basename "$f")"; done
}
pin_all "$sum" >"$sums_file"
check "a sums file that no script reads fails" 1 "$(says "$tmp/tools")"
check "...as no pin" yes "$(said "with no pin")"
printf 'sums=$(dirname "$0")/skills.sha256\n' >>"$build"
check "a pinned build script passes" 0 "$(says "$tmp/tools")"
mv "$sums_file" "$tmp/kept.sha256"
check "a script that reads a sums file that is not there fails" 1 "$(says "$tmp/tools")"
check "...as no pin" yes "$(said "with no pin")"
mv "$tmp/kept.sha256" "$sums_file"
pin_all "$sum" "*" >"$sums_file"
check "...with the binary mark of sha256sum" 0 "$(says "$tmp/tools")"
pin_all "$sum" "./" >"$sums_file"
check "...with a ./ before each path" 0 "$(says "$tmp/tools")"
pin_all "$sum" | perl -pe 's/\n/\r\n/' >"$sums_file"
check "...in a CRLF checkout" 0 "$(says "$tmp/tools")"
pin_all "$(echo "$sum" | tr a A)" >"$sums_file"
check "...with the sums in capital letters" 0 "$(says "$tmp/tools")"
pin_all "$sum" >"$sums_file"
mkdir "$tmp/tools/tools/fixtures"
: >"$tmp/tools/tools/fixtures/skills.sha256"
check "a second sums file fails" 1 "$(says "$tmp/tools")"
check "...naming both" yes "$(said "tools: more than one skills.sha256 (tools/fixtures/skills.sha256, tools/steam/skills.sha256)")"
rm -r "$tmp/tools/tools/fixtures"
pin_all 0 >"$sums_file"
check "a sums file with no sums fails" 1 "$(says "$tmp/tools")"
check "...for each file" yes "$(said_line "5 finding(s)")"
pin_all "${sum%a}G" >"$sums_file"
check "a sum that is not hex pins nothing" 1 "$(says "$tmp/tools")"
pin_all "$sum" | grep -v '/steam_backend.gd' >"$sums_file"
check "a sums file that leaves out a template fails" 1 "$(says "$tmp/tools")"
check "...naming the file" yes "$(said "tools/steam/skills.sha256: does not pin redot-steam/templates/addons/steam_bridge/steam_backend.gd, which the Steam check loads")"
check "...and only the file it leaves out" yes "$(said_line "1 finding(s)")"
pin_all "$sum" | grep -v 'check-steam.sh' >"$sums_file"
check "a sums file that leaves out the check itself fails" yes "$(says "$tmp/tools" >/dev/null; said "does not pin redot-steam/scripts/check-steam.sh")"
pin_all "$sum" | grep -v 'macho_minos.py' >"$sums_file"
check "a sums file that leaves out the helper fails" yes "$(says "$tmp/tools" >/dev/null; said "does not pin redot-steam/scripts/macho_minos.py")"
pin_all "$sum" | sed 's/^\(.*macho_minos.py\)$/# \1/' >"$sums_file"
check "a commented-out line pins nothing" yes "$(says "$tmp/tools" >/dev/null; said "does not pin redot-steam/scripts/macho_minos.py")"
pin_all "$sum" | sed 's/^\(.*macho_minos.py\)$/#\1/' >"$sums_file"
check "...with no space after the #" yes "$(says "$tmp/tools" >/dev/null; said "does not pin redot-steam/scripts/macho_minos.py")"
pin_all "$sum" | sed 's/macho_minos.py$/macho_minos.py.bak/' >"$sums_file"
check "a longer name pins nothing" yes "$(says "$tmp/tools" >/dev/null; said "does not pin redot-steam/scripts/macho_minos.py")"
# The sums file and the script that reads it can be in other tools folders.
pin_all "$sum" >"$tmp/tools/tools/skills.sha256"
rm "$sums_file"
printf '#!/usr/bin/env bash\nrs=$skills/redot-steam/scripts\nbash "$rs/check-steam.sh" .\n' >"$build"
check "a check path built from a variable needs a pin" 1 "$(says "$tmp/tools")"
printf 'shasum -a 256 -c "$(dirname "$0")/skills.sha256"\n' >"$tmp/tools/tools/pins.sh"
check "a pin that another tool script compares passes" 0 "$(says "$tmp/tools")"
rm "$tmp/tools/tools/pins.sh" "$tmp/tools/tools/skills.sha256"
printf '#!/usr/bin/env bash\n# bash game-studio/skills/redot-steam/scripts/check-steam.sh . is the direct run.\necho "run bash game-studio/skills/redot-steam/scripts/check-steam.sh . yourself"\n' >"$build"
check "a comment or a message that names the check needs no pin" 0 "$(says "$tmp/tools")"
make_project "$tmp/notools"
check "a project with no tools folder passes" 0 "$(says "$tmp/notools")"
check "...with no message" yes "$(said_line "Steam layer OK")"
# One owner for the list of files the check loads: a load by any other
# line would leave a file out of what a game pins.
check "the check loads its files through loaded_files only" 4 "$(grep -cE '"\$scripts/|"\$templates"/addons' "$script" | tr -d ' ')"

make_project "$tmp/export"
mkdir -p "$tmp/build/Fake Game"
touch "$tmp/build/Fake Game/fake.x86_64"
check "a clean export passes" 0 "$(says "$tmp/export" --export "$tmp/build")"
printf '480\n' >"$tmp/build/Fake Game/steam_appid.txt"
check "an export with steam_appid.txt fails" 1 "$(says "$tmp/export" --export "$tmp/build")"
check "...and names the file with its spaces" yes "$(said "Fake Game/steam_appid.txt")"
check "a missing export folder is a usage error" 2 "$(says "$tmp/export" --export "$tmp/none")"

finish "redot-steam"
