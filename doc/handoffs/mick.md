# Handoff - mick - 2026-12-20
Sync the streamlined, pure-Antigravity `synced-plugins` audit cleanup across **macOS**, **Windows**, and **Linux**: leaner always-on universal guardrails, game-only rules moved to `model_decision`, `opengame` and `design-craft` disabled by default, all 8 missing legacy reference docs/scripts migrated into `game-studio/`, zero stale `~/.claude` or personal path leaks, and fixed `/new-project` `AGENTS.md` template.

## Resume here
**Next step (AGENT ACTION ON MAC / WINDOWS FIRST):**
1. Pull `~/.gemini/config/synced-plugins` (macOS/Linux) or `%USERPROFILE%\.gemini\config\synced-plugins` (Windows) and re-run `setup.sh` / `setup.ps1` (or clone if fresh).
2. Remove any legacy machine-local duplicates (`aaa-screen-quality-bar.md`, `no-secrets-in-git.md`, `engineering-standards.md`, `pixel-art-asset-workflow.md`, `game-build-isolation.md`, local `code-review`/`security-review`/`code-reviewer`) so `synced-plugins/game-studio/` is the single owner.
3. Run the verification block below (`test-security-cadence.sh`, `security-cadence.sh --check`, `pixel-art-pipeline` selftests, `check_citations.py --selftest`, and `dotnet test` on the `game-audio` template harness).
4. Audit `~/.gemini/config/config.json` (`userSettings.globalPermissionGrants.allow`) on macOS/Windows and prune any one-off `curl` commands, direct-to-`main` pushes, dead file paths, or broad `cat`/`echo`/`cp` grants.
5. Verify `opengame` and `design-craft` now default to off (`"disabled": true` in `plugin.json`; remove stale `enabled: true` overrides in `config.json` unless actively working on web/browser projects). If a local `redot-mcp` plugin exists and you are not working on Redot, set `"disabled": true` in its `plugin.json`.
6. In existing MonoGame repos, verify `.config/dotnet-tools.json` (`dotnet tool restore`) and `packages.lock.json` (`dotnet build -p:RestoreLockedMode=true`), and pull updated project `AGENTS.md` / `docs/` where synced.

### macOS (Terminal, stock bash 3.2)
```bash
# 1. Sync shared plugins (or git clone if fresh machine)
git -C ~/.gemini/config/synced-plugins pull
~/.gemini/config/synced-plugins/setup.sh

# 2. Remove stale local duplicates so synced game-studio is the sole owner
rm -rf ~/.gemini/config/rules/pixel-art-asset-workflow.md \
       ~/.gemini/config/rules/engineering-standards.md \
       ~/.gemini/config/rules/aaa-screen-quality-bar.md \
       ~/.gemini/config/rules/no-secrets-in-git.md \
       ~/.gemini/config/rules/game-build-isolation.md \
       ~/.gemini/config/skills/code-review \
       ~/.gemini/config/skills/security-review \
       ~/.gemini/config/agents/code-reviewer \
       ~/.gemini/config/agents/code-reviewer.md

# 3. Verify security-cadence.sh and its regression suite under stock macOS bash 3.2
chmod +x ~/.gemini/config/synced-plugins/game-studio/skills/security-review/scripts/security-cadence.sh \
         ~/.gemini/config/synced-plugins/game-studio/skills/security-review/scripts/test-security-cadence.sh
/bin/bash ~/.gemini/config/synced-plugins/game-studio/skills/security-review/scripts/test-security-cadence.sh
# Expect: ALL 14 SECURITY-CADENCE TESTS PASSED
(cd ~/.gemini/config/synced-plugins && /bin/bash game-studio/skills/security-review/scripts/security-cadence.sh --check)
# Expect: OK: ... or DUE: ... (exit 0)

# 4. Verify pixel-art-pipeline scripts, citation checker, and hardened game-audio template harness
python3 -m pip install --upgrade pillow numpy
for s in snap_palette.py ldtk_surface_plan.py offset_mask.py generate_normals.py validate_normals.py make_prop_strip_canvas.py slice_sprites.py build_mannequin_library.py extract_nb3_strip.py stabilize_strip.py assemble_sheet.py process_character_strip.py; do
  python3 ~/.gemini/config/synced-plugins/game-studio/skills/pixel-art-pipeline/scripts/$s --selftest
done
python3 ~/.gemini/config/synced-plugins/game-studio/skills/architect-analysis/scripts/check_citations.py --selftest
bash -n ~/.gemini/config/synced-plugins/game-studio/skills/game-audio/scripts/audio-guard.sh
REDOT_STEAM_TESTS=1 bash ~/.gemini/config/synced-plugins/game-studio/skills/redot-steam/tests/redot-steam.test.sh
TMP_AUDIO=$(mktemp -d)
cp -r ~/.gemini/config/synced-plugins/game-studio/skills/game-audio/templates/. "$TMP_AUDIO/"
dotnet restore "$TMP_AUDIO/tests/Tests/Tests.csproj" --source https://api.nuget.org/v3/index.json
dotnet test "$TMP_AUDIO/tests/Tests/Tests.csproj" --no-restore
rm -rf "$TMP_AUDIO"
```

### Windows (PowerShell)
`security-cadence.sh` requires Git Bash (`C:\Program Files\Git\bin\bash.exe`; do not invoke `Git\usr\bin\bash.exe` directly from Windows). PowerShell does not expand `~` for external executables, so pass `$env:USERPROFILE`.

```powershell
# 1. Sync shared plugins (or git clone if fresh machine)
git -C "$env:USERPROFILE\.gemini\config\synced-plugins" pull
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.gemini\config\synced-plugins\setup.ps1"

# 2. Remove stale local duplicates so synced game-studio is the sole owner
Remove-Item -Recurse -Force -ErrorAction SilentlyContinue `
  "$env:USERPROFILE\.gemini\config\rules\pixel-art-asset-workflow.md", `
  "$env:USERPROFILE\.gemini\config\rules\engineering-standards.md", `
  "$env:USERPROFILE\.gemini\config\rules\aaa-screen-quality-bar.md", `
  "$env:USERPROFILE\.gemini\config\rules\no-secrets-in-git.md", `
  "$env:USERPROFILE\.gemini\config\rules\game-build-isolation.md", `
  "$env:USERPROFILE\.gemini\config\skills\code-review", `
  "$env:USERPROFILE\.gemini\config\skills\security-review", `
  "$env:USERPROFILE\.gemini\config\agents\code-reviewer", `
  "$env:USERPROFILE\.gemini\config\agents\code-reviewer.md"

# 3. Verify security-cadence.sh and its regression suite via Git Bash (keep LF line endings via .gitattributes)
$Cadence = "$env:USERPROFILE\.gemini\config\synced-plugins\game-studio\skills\security-review\scripts\security-cadence.sh"
$CadenceTest = "$env:USERPROFILE\.gemini\config\synced-plugins\game-studio\skills\security-review\scripts\test-security-cadence.sh"
& 'C:\Program Files\Git\bin\bash.exe' $CadenceTest
# Expect: ALL 14 SECURITY-CADENCE TESTS PASSED
Push-Location "$env:USERPROFILE\.gemini\config\synced-plugins"
& 'C:\Program Files\Git\bin\bash.exe' $Cadence --check
Pop-Location
# Expect: OK: ... or DUE: ... (exit 0)

# 4. Verify pixel-art-pipeline scripts, citation checker, and hardened game-audio template harness
python -m pip install --upgrade pillow numpy
$PixelScripts = "$env:USERPROFILE\.gemini\config\synced-plugins\game-studio\skills\pixel-art-pipeline\scripts"
foreach ($s in "snap_palette.py","ldtk_surface_plan.py","offset_mask.py","generate_normals.py","validate_normals.py","make_prop_strip_canvas.py","slice_sprites.py","build_mannequin_library.py","extract_nb3_strip.py","stabilize_strip.py","assemble_sheet.py","process_character_strip.py") {
  python "$PixelScripts\$s" --selftest
}
python "$env:USERPROFILE\.gemini\config\synced-plugins\game-studio\skills\architect-analysis\scripts\check_citations.py" --selftest
& 'C:\Program Files\Git\bin\bash.exe' -n "$env:USERPROFILE\.gemini\config\synced-plugins\game-studio\skills\game-audio\scripts\audio-guard.sh"
$env:REDOT_STEAM_TESTS=1; & 'C:\Program Files\Git\bin\bash.exe' "$env:USERPROFILE\.gemini\config\synced-plugins\game-studio\skills\redot-steam\tests\redot-steam.test.sh"; Remove-Item Env:REDOT_STEAM_TESTS
$TmpAudio = Join-Path ([System.IO.Path]::GetTempPath()) ("game-audio-harness-" + [Guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Force -Path $TmpAudio | Out-Null
Copy-Item -Recurse "$env:USERPROFILE\.gemini\config\synced-plugins\game-studio\skills\game-audio\templates\*" $TmpAudio
dotnet restore "$TmpAudio\tests\Tests\Tests.csproj" --source https://api.nuget.org/v3/index.json
dotnet test "$TmpAudio\tests\Tests\Tests.csproj" --no-restore
Remove-Item -Recurse -Force $TmpAudio
```

### Verify in a Fresh Antigravity Session (All Platforms)
Confirm:
- `engineering-standards.md`, `game-build-isolation.md`, `pixel-art-pipeline.md`, `aaa-screen-quality-bar.md`, and `no-secrets-in-git.md` load from `synced-plugins/game-studio/rules/` with no local duplicates.
- `/new-project`, `/code-review`, `/security-review`, `/architect-analysis`, `/pixel-art-pipeline`, `/hand-animations`, and `/be-ambitious` appear in the `/` skill menu.
- `code-reviewer` appears in available subagents.

## What I did this session
- **Rule Audit Cleanup & Guardrail Separation (`2026-12-20`):**
  - **Leaner `always_on` guardrails (6 rules in `game-studio` + `neon-orchestrator`):** Merged `terse.md` into `writing.md`, deduplicated `global-directives.md` vs `engineering-standards.md`, moved MonoGame/game specifics out of `engineering-standards.md` into `game-build-isolation.md`, moved `aaa-screen-quality-bar.md` and `redot-itch.md` to `model_decision`, and added `in-game-text.md` (`model_decision`) as the single owner for in-game `/humanize`.
  - **Zero Claude/Codex coupling (all 8 missing files migrated):** Migrated `ui-design-direction.md`, `game-visual-direction.md`, `dotnet-game-builds.md`, `controller-support.md`, `dotnet-game-audio.md`, `audio-guard.sh`, `redot-steam-guide.md`, and `redot-steam.test.sh` (+ `lib.sh`) into `game-studio/` and rewrote all stale `~/.claude/...` and `CLAUDE.md` paths across skills and templates.
  - **Cleaned personal paths & cross-project leaks:** Removed hardcoded `/Volumes/BORG`, `/Users/mickgeorge`, `/run/media/mallen`, `/home/mallen`, `TaxonomyExe`, and `file:///home/mallen/RiderProjects/TheFogBelow/...` URIs from shared rules, templates, and research docs.
  - **Fixed `/new-project` template:** Removed duplicated `Definition of done` and aligned `/humanize` in `new-project/templates/AGENTS.md` to player-facing in-game text only.
  - **Default-off heavy optional plugins:** Added `"disabled": true` to `opengame/plugin.json` and `design-craft/plugin.json` so they load only when toggled on; updated `game-studio/plugin.json` description.
- **NB3 Pixel-Art Recipes & Seamless Tile Masking (`2026-12-17`):**
  - Added clean-room `game-studio/skills/pixel-art-pipeline/scripts/offset_mask.py` (with fail-closed `--selftest`) for half-tile rolling, lossless RGB `14%` cross seam masks, and `--unroll` restoration.
  - Added `game-studio/skills/pixel-art-pipeline/references/nb3-recipes.md` covering two-keyframe A->B `4:1 2K` attack/action in-betweens (zero PixelLab cost), color-anchored OpenGL normal prompts (`+X` pink, `-X` cyan, `+Y` mint green, `-Y` violet, `#8080FF` `+Z`) + emissive/roughness maps, seamless roll-and-mask tiles & `4x4` Dual-Grid autotiles, silhouette-locked palette swaps/demakes, 9-slice UI panels (`<= 22%` corners), 3-layer HUD bars, 5-layer aligned parallax, and optional `gemini-api` CLI (`v0.7.0+`) flags.
  - Updated `game-studio/skills/pixel-art-pipeline/SKILL.md`, `game-studio/rules/pixel-art-pipeline.md`, `README.md`, and the macOS/Windows `--selftest` verification loops above (now 12 pixel-art scripts).
  - **Optional `gemini-api` CLI note (macOS / Linux / Windows):** Built-in `image-generator` covers interactive NB3 work without separate API billing; install `gemini-api` (`v0.7.0+`, requires paid `GEMINI_API_KEY`) only if you want scripted shell batches, native `--background transparent`, multi-image `--out ./dir/layer.png`, or `--mask` seam inpainting (download a versioned release archive and verify its checksum from the `google-gemini/gemini-api-cli` Releases page on macOS, Linux, or Windows rather than piping an unpinned `main` script into `bash`).
- **3D Hand Animations Skill (`2026-12-17`):**
  - Added lean on-demand `/hand-animations` skill (`game-studio/skills/hand-animations/SKILL.md`, zero binary bloat) wrapping `kevintngo/handcraft` (MIT, 64 60 fps hand motions + `tools/retarget.mjs` GLB retargeter via a ~5.4 MiB cone-mode sparse download) with bone-masked layering steps for Three.js/OpenGame 3D, Redot/Godot 3D, and Unreal Engine 5.
- **Steam Store Asset & Localized Screenshot Workflow (`2026-12-16`):**
  - Expanded `game-studio/rules/store-pages.md` to cover unobstructed capsules and `1920x1080` gameplay trailer covers (clear of Steam's centered Play button overlay, readable at `232x130`), deterministic frame-for-frame aligned localized store screenshots (suppressing English-only overlays in English captures too), Steamworks filename suffixes staged **by screenshot slot** (`by_slot/00_base_english/`, `01_<shot>/`, ...) for fast batch drag-and-drop, mandatory side-by-side alignment QA sheets, Demo vs. Full store isolation, `{STEAM_APP_IMAGE}` preservation in localization JSONs, and standalone EULA guidance.
  - Added Rule 8 to `game-studio/rules/pixel-art-pipeline.md` for proportional mount/animal/chariot/artillery/vehicle scaling (with matching contact-shadow footprints) and per-frame foot grounding with clamped upward lift.
- **Steam & Release Build Isolation Hardening (existing and new projects):**
  - Updated `game-studio/rules/game-build-isolation.md` with compile-time `#if !DEMO` / `#if DEBUG` gating + `PEReader` IL/metadata checks, lowercase `-p:ShipVariant=demo` consistency, variant-isolated helper tool `ProjectReference`s, MSBuild `<Exec>` shell-metacharacter validation, `audio.gapk` SHA-256 manifest verification, HKDF-SHA256 save vs data-manifest key separation, and the rule never to push Steam depots without explicit user approval.
  - Updated `game-studio/rules/engineering-standards.md` with symlink/`ReparsePoint` rejection (including dangling symlinks and parent directories), single-open bounded readers, HKDF domain separation, MSBuild `<Exec>` guards, silent audio startup fallback, tamper-locked profile reset UI, invariant-culture log formatting, and path redaction in thrown exceptions.
  - Hardened `game-studio/skills/game-audio/templates/build/GameAudio.targets` and `tests/Tests/Tests.csproj` (stripping `ShipVariant` + publish properties from `PackAudio` references and validating paths before `<Exec>`).
  - Hardened `game-studio/skills/pixel-art-pipeline/templates/monogame/build/GameShaders.targets` to use repo-local `.config/dotnet-tools.json` (`dotnet tool restore` + `dotnet tool run mgfxc --`), cross-platform `<Exec EnvironmentVariables="...">`, and shell-metacharacter guards.
- **`/new-project` Skill & Starter Template Upgrades (new projects):**
  - Updated `game-studio/skills/new-project/SKILL.md` to ask for **Target platforms** (`(Recommended) Windows and Linux`, `Windows, Linux, and macOS`, or `Windows only` -> `{{PLATFORMS}}`) and to keep `<docroot>/art/style-anchor.png` docs-only while placing runtime copies under `assets/art/`.
  - Updated `game-studio/skills/new-project/templates/*/architecture.md` across all 5 stacks with `{{PLATFORMS}}`, and expanded `monogame/architecture.md` with `Directory.Build.props` + `packages.lock.json` + `<RollForward>Minor</RollForward>`, `.config/dotnet-tools.json`, `tools/requirements-dev.txt`, acyclic `Core` DAG, zero `Process.Start` / direct env reads in `Core`, and early monolith splitting.
  - Updated `game-studio/skills/new-project/templates/common/error-handling.md` and `logging.md` with symlink containment, bounded file readers, silent audio startup degradation, tamper-locked profile reset UI, invariant-culture log formatting, and exception path redaction.
- **90-Degree Side-Profile Pixel-Art Walk Pipeline:**
  - Updated `game-studio/rules/pixel-art-pipeline.md` and `game-studio/skills/pixel-art-pipeline/SKILL.md` to route true 90-degree side-profile walks/gallops (side-view humanoids, cavalry, mounts) through `90-degree mid-stride F0` -> 2-seed pinned-loop PixelLab `animate_image_pixminimax` -> multi-seed `0..N-1` vs `1..N` gait curation -> Studio Finish chain (while keeping top-down non-humanoids perspective-matched and one-shot attacks unpinned), and pinned `dotnet-mgfxc` to repo-local `.config/dotnet-tools.json`.
- **Previous 2026-12-15 / 2026-12-13 syncs still covered by the same verification block:** `/architect-analysis` + `check_citations.py`, `/pixel-art-pipeline character` (2-Bone IK + Gait QC), `/be-ambitious`, `/code-review`, `/security-review` (`security-cadence.sh`), and `aaa-screen-quality-bar.md` Rule 9 (Coach Marks).

## Open threads
- **macOS & Windows:** Pull `synced-plugins`, remove stale local rule/skill/agent duplicates, and run the platform verification block above.
- **macOS & Windows:** For projects using MonoGame HLSL shaders, prefer repo-local `.config/dotnet-tools.json` (`dotnet tool restore`) over machine-global `dotnet-mgfxc`.
- **macOS & Windows:** Wire local `redot-mcp` if working on Redot projects (see `README.md`).

## Decisions & rationale
- **Pure Antigravity, zero symlinks, zero Claude/Codex coupling:** All rules, skills, scripts, and subagents live directly in `synced-plugins/game-studio/` and store security cadence markers solely under `<git-common-dir>/agy-review/security/`.
- **Platform selection upfront in `/new-project`:** Asking target platforms (defaulting to Windows and Linux) keeps macOS optional without forcing dead macOS scripts, entitlements, or dylib paths into Windows+Linux projects.
- **Single owner per rule:** `game-build-isolation.md`, `engineering-standards.md`, and `pixel-art-pipeline.md` hold the studio defaults so both existing and newly scaffolded projects inherit them automatically on `git pull`.

## Files & pointers
- Touched in this update (`2026-12-20`): `README.md`, `doc/handoffs/mick.md`, `opengame/plugin.json`, `design-craft/{plugin.json,skills/design-taste-frontend/references/gate.md}`, `game-studio/{plugin.json,agents/code-reviewer.md,rules/*,references/*,scripts/pad_scan.py,skills/**}`
- Touched in the `2026-12-17` update: `README.md`, `doc/handoffs/mick.md`, `game-studio/rules/pixel-art-pipeline.md`, `game-studio/skills/pixel-art-pipeline/{SKILL.md,references/nb3-recipes.md,scripts/offset_mask.py}`, `game-studio/skills/hand-animations/SKILL.md`
- Touched in the `2026-12-16` update: `README.md`, `doc/handoffs/mick.md`, `game-studio/rules/{store-pages.md,pixel-art-pipeline.md}`
- Touched in the `2026-12-15` update: `game-studio/rules/{game-build-isolation.md,engineering-standards.md}`, `game-studio/skills/game-audio/templates/{build/GameAudio.targets,tests/Tests/Tests.csproj}`, `game-studio/skills/new-project/{SKILL.md,templates/*/architecture.md,templates/common/error-handling.md,templates/common/logging.md}`, `game-studio/skills/pixel-art-pipeline/{SKILL.md,templates/monogame/build/GameShaders.targets}`
- Start at: `doc/handoffs/mick.md` and `README.md`

---
_Updated on 2026-12-20._
