# Handoff - mick - 2027-01-01
Sync the new `opengame-gui` plugin (OpenGame Game UI Database remote MCP server + `/opengame-gui` skill + `@opengamehq/cli` `gui` CLI) and `/aaa-game-director` UI reference hook from **macOS** to **Linux** and **Windows**, on top of the `2026-12-20` streamlined pure-Antigravity audit cleanup (`opengame` and `design-craft` disabled by default, 8 migrated `game-studio/` refs/scripts, leaner always-on guardrails).

macOS is already configured and verified for `opengame-gui` (`@opengamehq/cli` `0.13.32`, live `opengame gui types --json`, live Streamable HTTP MCP probe at `https://gui.opengame.io/mcp`, live Antigravity `GetAllPlugins` showing `opengame-gui` enabled with MCP server `opengame-gui_opengame-gui`, and live `call_mcp_tool` `list_types` returning 1,574 sets / 15,112 screens).

## Resume here
**Next step (AGENT ACTION ON LINUX AND WINDOWS):**
1. Pull `~/.gemini/config/synced-plugins` (Linux) or `%USERPROFILE%\.gemini\config\synced-plugins` (Windows) and re-run `setup.sh` / `setup.ps1` (or clone if fresh).
2. Install or upgrade `@opengamehq/cli` globally (`>= 0.13.32`) so `opengame gui` commands (`search`, `sets`, `set`, `types`, `videos`, `get`, `library`) are available in the terminal.
3. Verify `opengame gui types --json` and the remote Streamable HTTP MCP endpoint (`https://gui.opengame.io/mcp`).
4. Open a fresh Antigravity session (or refresh MCP servers / restart Antigravity once if the desktop UI cache has not picked up the new `opengame-gui` plugin directory yet) and verify `opengame-gui` is enabled and its tools load.
5. Optional: run `opengame login` if you want `opengame gui library` to read favorites saved on `https://opengame.io/gui`. (Never edit `synced-plugins/opengame-gui/mcp_config.json` or commit personal OpenGame tokens into `synced-plugins`.)
6. On machines that have not yet finished the `2026-12-20` audit cleanup: remove legacy local rule/skill/agent duplicates, run the `game-studio` verification block below, audit `~/.gemini/config/config.json` (`userSettings.globalPermissionGrants.allow`), and verify `opengame` and `design-craft` default to off unless actively toggled on.

### Linux (bash)
```bash
# 1. Sync shared plugins (or git clone if fresh machine)
git -C ~/.gemini/config/synced-plugins pull
~/.gemini/config/synced-plugins/setup.sh

# 2. Install or upgrade OpenGame CLI (>= 0.13.32) for `opengame gui`
npm install -g @opengamehq/cli@latest
opengame --version
opengame gui types --json | head -n 30

# 3. Probe the remote Streamable HTTP MCP server (no API key required)
curl -sS -X POST "https://gui.opengame.io/mcp" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"verify","version":"1.0"}}}' | head -c 400
echo ""

# 4. Optional: sign in only if you want `opengame gui library` for saved favorites
# opengame login
# opengame gui library --json
```

### Windows (PowerShell)
PowerShell does not expand `~` for external executables, so pass `$env:USERPROFILE`.

```powershell
# 1. Sync shared plugins (or git clone if fresh machine)
git -C "$env:USERPROFILE\.gemini\config\synced-plugins" pull
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.gemini\config\synced-plugins\setup.ps1"

# 2. Install or upgrade OpenGame CLI (>= 0.13.32) for `opengame gui`
npm install -g @opengamehq/cli@latest
opengame --version
opengame gui types --json | Select-Object -First 30

# 3. Probe the remote Streamable HTTP MCP server (no API key required; handles JSON and SSE on PS 5.1 and 7+)
$body = '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"verify","version":"1.0"}}}'
$resp = Invoke-WebRequest -UseBasicParsing -Method Post -Uri "https://gui.opengame.io/mcp" `
  -Headers @{ Accept = "application/json, text/event-stream" } `
  -ContentType "application/json" `
  -Body $body
$resp.Content.Substring(0, [Math]::Min(400, $resp.Content.Length))

# 4. Optional: sign in only if you want `opengame gui library` for saved favorites
# opengame login
# opengame gui library --json
```

If Windows has not yet run the `2026-12-20` `game-studio` verification block, run it too. Note that `security-cadence.sh`, `audio-guard.sh`, and `redot-steam.test.sh` require Git Bash (`C:\Program Files\Git\bin\bash.exe`; do not invoke `Git\usr\bin\bash.exe` directly from Windows):

```powershell
# Remove stale local duplicates so synced game-studio is the sole owner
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

# Verify security-cadence.sh and its regression suite via Git Bash (keep LF line endings via .gitattributes)
$Cadence = "$env:USERPROFILE\.gemini\config\synced-plugins\game-studio\skills\security-review\scripts\security-cadence.sh"
$CadenceTest = "$env:USERPROFILE\.gemini\config\synced-plugins\game-studio\skills\security-review\scripts\test-security-cadence.sh"
& 'C:\Program Files\Git\bin\bash.exe' $CadenceTest
# Expect: ALL 14 SECURITY-CADENCE TESTS PASSED
Push-Location "$env:USERPROFILE\.gemini\config\synced-plugins"
& 'C:\Program Files\Git\bin\bash.exe' $Cadence --check
Pop-Location
# Expect: OK: ... or DUE: ... (exit 0)

# Verify pixel-art-pipeline scripts, citation checker, audio-guard, redot-steam tests, and game-audio template harness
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

### Verify in a Fresh Antigravity Session (Linux & Windows)
Confirm:
- `opengame-gui` appears enabled in **Skills & Customizations** with MCP server `opengame-gui_opengame-gui` (`https://gui.opengame.io/mcp`) and skill `/opengame-gui`.
- In **Additional Options (...) > MCP Servers**, `opengame-gui_opengame-gui` lists its 7 tools (`search_screens`, `search_sets`, `get_set`, `get_screen`, `get_gameplay_video`, `get_my_library`, `list_types`). If the desktop UI cache has not picked up the newly pulled plugin directory yet, click refresh or restart Antigravity once.
- `game-studio` rules (`engineering-standards.md`, `game-build-isolation.md`, `pixel-art-pipeline.md`, `aaa-screen-quality-bar.md`, `store-pages.md`, `no-secrets-in-git.md`) load from `synced-plugins/game-studio/rules/` with no local duplicates, and `opengame` + `design-craft` default to off unless toggled on.

## What I did this session
- **Postmortem-Backed Game Verification Checks (`davidnorman.dev/game-checks`, CC BY 4.0) (`2027-01-01`):**
  - Added `game-studio/references/game-checks.md` (with CC BY 4.0 attribution in `THIRD_PARTY_LICENSES.md`) splitting the 50 empirical checks across 4 lifecycle stages with zero `always_on` bloat: Day-1 scope/assumption probes (`039`, `015`, `018`, `041`/`044`, `043`) in `spec-interview/SKILL.md` & `new-project/SKILL.md`, 10 technical/tooling invariants (`019`–`026`, `047`, `050`) in all 5 `new-project/templates/*/testing.md` files, first-playable design/playtest/UX checks in `aaa-game-director/{SKILL.md,pass.md}`, and 6 empirical marketing checks (`009`–`014`) in `store-pages.md`. Syncs automatically on `git pull`.
- **Steam-Safe Return-Session & Meta-Loop Hooks in `/new-project` (`2027-01-01`):**
  - Extended `game-studio/skills/aaa-game-director/mechanics-hooks.md` with Section 6 (6 paid-Steam-safe retention hooks: Almost-There goal framing, Fail-Forward meta carryover, Silhouette Compendium, Segmented Progress Map, Visible Pity Floor, Friends `±1` Leaderboards, plus genre-gated guardrails for between-run ripening, optional daily/weekly seeds, and returning-player recaps).
  - Wired retention/meta-loop prompts into `new-project/SKILL.md` (Step 2 `/spec-interview` brief & Step 4 Design Framework brief), `spec-interview/SKILL.md`, and `aaa-game-director/framework.md` Section 1 (`Meta loop`). Syncs automatically on `git pull`.
- **3D Asset & Runtime Optimization Reference (`2027-01-01`):**
  - Added original `game-studio/references/3d-optimization.md` (triangle/decimation budgets, quad retopology, LOD chains/impostors, Normal+AO+curvature baking, texture atlasing, GPU instancing, occlusion/portals, hero-vs-NPC bone budgets paired with `/hand-animations`, KTX2+Meshopt compression, and p99 profile-first gates with UE5 Nanite caveats) and wired pointers into `aaa-game-director/{SKILL.md,framework.md}`, `hand-animations/SKILL.md`, and `/new-project` 3D templates (`godot-gdscript`, `godot-csharp`, `unreal`). Zero always-on bloat on 2D projects; syncs automatically on `git pull`.
- **Original Studio Mechanics & Engagement Hooks (`2026-12-31`):**
  - Added original `game-studio/skills/aaa-game-director/mechanics-hooks.md` (20 categorized engagement hooks with failure-mode checks, balance/juice cross-links, and the 4-step *audit first -> pick 1–3 -> check anti-patterns -> propose* workflow) and wired it into `aaa-game-director/{SKILL.md,framework.md}` and `spec-interview/SKILL.md`. Syncs automatically on `git pull` on Linux, macOS, and Windows (no extra CLI or setup step needed).
- **OpenGame Game UI (`opengame-gui`) Cross-Platform Plugin (`2026-12-21`):**
  - Created standalone synced plugin `opengame-gui/` (`plugin.json`, `mcp_config.json`, `README.md`, `skills/opengame-gui/SKILL.md`) connecting Antigravity over Streamable HTTP to `https://gui.opengame.io/mcp` (free, no API key required, 7 tools: `search_screens`, `search_sets`, `get_set`, `get_screen`, `get_gameplay_video`, `get_my_library`, `list_types`).
  - Documented the MCP visual-inspection workflow (`search_screens`/`search_sets` + `get_screen`), `opengame gui` CLI download commands (`search`, `sets`, `set`, `types`, `videos`, `get`, `library`), public REST API fallback (`https://gui.opengame.io/v1/*`), and `visual-references.md` + upstream license guardrails in `opengame-gui/skills/opengame-gui/SKILL.md`.
  - Added a lightweight optional hook in `game-studio/skills/aaa-game-director/SKILL.md` (Step 2) so UI specs automatically inspect 2-3 reference screens via `opengame-gui` when enabled.
  - Upgraded `@opengamehq/cli` on macOS from `0.13.2` to `0.13.32` and verified `opengame gui types --json`, live MCP `initialize` + `tools/call`, live Antigravity `GetAllPlugins` discovery, and live Antigravity MCP `list_types` tool invocation.
  - Updated `README.md`, `THIRD_PARTY_LICENSES.md`, and `doc/handoffs/mick.md` for Linux and Windows handoff.
- **Rule Audit Cleanup & Guardrail Separation (`2026-12-20`):**
  - Leaner `always_on` guardrails (6 rules in `game-studio` + `neon-orchestrator`), merged `terse.md` into `writing.md`, moved `aaa-screen-quality-bar.md` and `redot-itch.md` to `model_decision`, added `in-game-text.md`, migrated all 8 legacy reference docs/scripts into `game-studio/`, removed personal paths, fixed `/new-project` `AGENTS.md`, and set `"disabled": true` by default on `opengame` and `design-craft`.
- **Previous `2026-12-17` / `2026-12-19` syncs:** `store-pages.md` stored-artwork reuse, `hand-animations` pin & `check_citations.py` symlink hardening, sharp/crisp UI asset rule, uniform left-to-right panel flow + 16 px scrollbar gutter, UI padding/margin floors & localized font parity, NB3 pixel-art recipes & `offset_mask.py`, and `setup.ps1` PowerShell 5.1 fix.

## Open threads
- **Linux & Windows:** Pull `synced-plugins`, run `setup.sh` / `setup.ps1`, upgrade `@opengamehq/cli` to `>= 0.13.32`, and verify `opengame gui types --json` + `https://gui.opengame.io/mcp` + fresh Antigravity session.
- **All platforms (optional):** Run `opengame login` if you want `opengame gui library` to access saved favorites on `opengame.io/gui`.
- **macOS & Windows (if not yet done from `2026-12-20`):** Audit `~/.gemini/config/config.json` (`userSettings.globalPermissionGrants.allow`), confirm `opengame` and `design-craft` default to off unless toggled on, wire local `redot-mcp` if working on Redot projects, and prefer repo-local `.config/dotnet-tools.json` (`dotnet tool restore`) for MonoGame HLSL shaders.

## Decisions & rationale
- **Standalone `opengame-gui` plugin instead of bundling inside `opengame` or `game-studio`:** `opengame` ships disabled by default (`"disabled": true`) for browser-game work only, whereas OpenGame Game UI references apply to every game engine (MonoGame, Redot, Godot, Three.js, Unreal, Unity). A dedicated plugin keeps it **Keep On** across desktop and browser projects and independently toggleable without affecting `game-studio`.
- **Zero secrets in git:** Remote browsing/search/MCP needs no key. Personal saved-library access (`opengame gui library` / `get_my_library`) stays strictly machine-local via `opengame login` or `~/.gemini/config/mcp_config.json` (`%USERPROFILE%\.gemini\config\mcp_config.json` on Windows).
- **Pure Antigravity, zero symlinks, zero Claude/Codex coupling:** All synced rules, skills, scripts, subagents, and remote MCP configs live directly in `synced-plugins/` (registered dynamically via `setup.sh` / `setup.ps1` in `plugins.json`) and store security cadence markers solely under `<git-common-dir>/agy-review/security/`.
- **Single owner per rule:** `game-build-isolation.md`, `engineering-standards.md`, `pixel-art-pipeline.md`, and `visual-references.md` hold the studio defaults so both existing and newly scaffolded projects inherit them automatically on `git pull`.

## Files & pointers
- Touched in this update (`2027-01-01` — game-checks): `game-studio/references/game-checks.md`, `game-studio/skills/spec-interview/SKILL.md`, `game-studio/skills/new-project/{SKILL.md,templates/*/testing.md}`, `game-studio/skills/aaa-game-director/{SKILL.md,pass.md}`, `game-studio/rules/store-pages.md`, `THIRD_PARTY_LICENSES.md`, `README.md`, `doc/handoffs/mick.md`
- Touched in earlier `2027-01-01` update (retention hooks): `game-studio/skills/aaa-game-director/{mechanics-hooks.md,framework.md}`, `game-studio/skills/spec-interview/SKILL.md`, `game-studio/skills/new-project/SKILL.md`, `README.md`, `doc/handoffs/mick.md`
- Touched in earlier `2027-01-01` update (3D optimization): `game-studio/references/3d-optimization.md`, `game-studio/skills/aaa-game-director/{SKILL.md,framework.md}`, `game-studio/skills/hand-animations/SKILL.md`, `game-studio/skills/new-project/templates/{godot-gdscript,godot-csharp,unreal}/architecture.md`, `README.md`, `doc/handoffs/mick.md`
- Touched in the `2026-12-31` update: `game-studio/skills/aaa-game-director/{mechanics-hooks.md,SKILL.md,framework.md}`, `game-studio/skills/spec-interview/SKILL.md`, `README.md`, `doc/handoffs/mick.md`
- Touched in the `2026-12-21` update: `opengame-gui/{plugin.json,mcp_config.json,README.md,skills/opengame-gui/SKILL.md}`, `game-studio/skills/aaa-game-director/SKILL.md`, `README.md`, `THIRD_PARTY_LICENSES.md`, `doc/handoffs/mick.md`
- Touched in the `2026-12-20` update: `README.md`, `doc/handoffs/mick.md`, `opengame/plugin.json`, `design-craft/{plugin.json,skills/design-taste-frontend/references/gate.md}`, `game-studio/{plugin.json,agents/code-reviewer.md,rules/*,references/*,scripts/pad_scan.py,skills/**}`
- Start at: `doc/handoffs/mick.md`, `README.md`, and `opengame-gui/README.md`

---
_Updated on 2027-01-01._
