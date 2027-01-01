# Antigravity Plugins

Cross-platform Antigravity plugin monorepo synced via GitHub across **Linux**, **macOS**, and **Windows**.

## Included Plugins

### 1. `game-studio` (Keep On)
Core game and application development workflow with zero symlinks:
* `/new-project` + all dependencies (`spec-interview`, `aaa-game-director` [including `mechanics-hooks.md` engagement & Steam-safe return-session hooks], `combat-balance`, `localize`, `game-audio`, `pixel-art-pipeline`, `redot-steam`, `humanize`). Prompts for target platforms (defaulting to Windows and Linux), enforces shipping-root separation (`assets/` vs `docs/`), and scaffolds hardened starter `architecture.md`, `error-handling.md`, and `logging.md` docs (lockfiles, acyclic Core DAG, symlink containment, silent audio startup fallback, and tamper-locked profile reset UI).
* `/code-review`, `/security-review` (with cross-platform `security-cadence.sh` for the every-10th-PR security audit cadence and game-repo `references/review-rules.md`), `/architect-analysis` (file:line-cited, adversarially audited `architecture.md` generator for `.NET`/`C++` and `Godot`/`Redot` codebases with `scripts/check_citations.py`), `/hand-animations` (on-demand sparse-cached `kevintngo/handcraft` MIT 64-clip 3D hand retargeter for Three.js, Redot/Godot 3D, and Unreal Engine 5 with zero repo bloat), and `/be-ambitious` (4-question expert-bar prompt deepener).
* `pixel-art-pipeline` bundles cross-platform Python/Aseprite tools (`snap_palette.py`, `ldtk_surface_plan.py`, `offset_mask.py`, `generate_normals.py`, `validate_normals.py`, `make_prop_strip_canvas.py`, `slice_sprites.py`, `process_prop_strip.py`, `build_mannequin_library.py`, `extract_nb3_strip.py`, `stabilize_strip.py`, `assemble_sheet.py`, `process_character_strip.py`, `aseprite_import_strip.lua`) plus `references/nb3-recipes.md` (two-keyframe action in-betweens, color-anchored OpenGL normals, seamless roll-and-mask tiles & Dual-Grid autotiles, silhouette-locked palette swaps, 9-slice UI/HUD/parallax) for `/pixel-art-pipeline arena`, `character` (2-Bone IK mannequin stamping + Gait Physics QC), `pixellab` (90-degree side-profile mid-stride `F0` + 2-seed pinned-loop `animate_image_pixminimax` + gait curation), `strip`, `normals`, and `check`, plus hardened MonoGame DesktopGL deferred 2D normal-map lighting templates (`world_lit2d.fx`, `GameShaders.targets` using repo-local `.config/dotnet-tools.json` + shell-metacharacter guards, `WorldLightPool.cs`, `WorldLightingRenderer.cs`).
* `game-build-isolation.md` and `game-audio` templates enforce compile-time Demo gating + `PEReader` binary metadata checks, variant-isolated `PackAudio` builds, MSBuild `<Exec>` shell-metacharacter validation, `audio.gapk` SHA-256 manifest verification, and HKDF-SHA256 key separation between saves and data manifests.
* `store-pages.md` covers Steam store page HTML copy, unobstructed capsule/trailer cover composition (clear of Steam's centered Play overlay), deterministic frame-aligned localized `1920x1080` screenshots staged by slot (`by_slot/00_base_english/`, `01_<shot>/`, ... with Steamworks language suffixes), Demo vs. Full store isolation, `{STEAM_APP_IMAGE}` preservation in localization JSONs, and EULA rules.
* Writes `AGENTS.md`, `doc/notebook-brief.md` (Gemini Notebook), `doc/flow-brief.md` (Google Flow), and offers a **Style Anchor** stage using Antigravity's built-in `image-generator` (Nano Banana).
* Always-on universal guardrails (`global-directives`, `engineering-standards`, `no-secrets-in-git`, `reveal-user-files`, `writing` [merged terse + ASD-STE100], `definition-of-done`), on-demand `model_decision` and `glob` rules (`aaa-screen-quality-bar`, `in-game-text`, `named-values`, `code-comments`, `pixel-art-pipeline`, `game-build-isolation`, `visual-references`, `asset-sources`, `background-jobs`, `remote-data`, `redot-steam`, `redot-itch`, `store-pages`), self-contained studio `references/` (`ui-design-direction`, `game-visual-direction`, `dotnet-game-builds`, `controller-support`, `game-pause`, `3d-optimization`, `game-checks`, `dotnet-game-audio`, `redot-steam-guide`), and the `scout` and `code-reviewer` subagents.

### 2. `opengame` (Disabled by Default — Toggle On for Browser Games)
36 OpenGame browser-game and game-jam skills (deploy, capture, audio, lighting, look, performance, verification, trailers, montages). Ships with `"disabled": true` in `plugin.json`; toggle on in **Skills & Customizations** (or `config.json`) when working on browser games.

### 3. `design-craft` (Disabled by Default — Toggle On for Web & UI Polish)
10 curated frontend art direction, anti-AI-slop review, UI design engineering, mobile/browser polish, and motion choreography skills (for websites and browser-game UI). Ships with `"disabled": true` in `plugin.json`; toggle on in **Skills & Customizations** (or `config.json`) when needed:
* `design-taste-frontend` ([Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill))
* `unslop` ([heydamir/unslop](https://github.com/heydamir/unslop))
* `motion-design` ([LottieFiles/motion-design-skill](https://github.com/LottieFiles/motion-design-skill))
* `emil-design-eng`, `animate`, `choreograph`, `review-animations`, `mobile-native`, `fix-layout-shift`, `learn-taste` ([emilkowalski/skills](https://github.com/emilkowalski/skills))

### 4. `neon-orchestrator-hydrogen-workers` (Keep On)
Planner-orchestrator routing rule: keeps Gemini 4 Neon as planner/coordinator and pins parallel `/swarm` workers to Hydrogen (or `flash` for subagents).

### 5. `opengame-gui` (Keep On)
Connects Antigravity to the [OpenGame Game UI Database](https://opengame.io/gui) (`15,000+` `1920x1080` game UI screens and 6-second gameplay clips across `1,500+` complete sets, free with no API key):
* Bundles a cross-platform remote Streamable HTTP MCP server (`https://gui.opengame.io/mcp`) exposing `search_screens`, `search_sets`, `get_set`, `get_screen`, `get_gameplay_video`, `get_my_library`, and `list_types` — works identically across **macOS**, **Linux**, and **Windows** on `git pull`.
* Includes the `/opengame-gui` skill for MCP visual reference inspection, `opengame gui` CLI downloads (`npm install -g @opengamehq/cli@latest`, `>= 0.13.32`), public REST API fallbacks, and visual-reference/license guardrails.
* Independent from the default-off browser-only `opengame` plugin so it stays available for desktop MonoGame, Redot, Godot, Unreal, and Unity projects too (also referenced by `/aaa-game-director` Step 2).

---

## Setup on Any Machine

Clone this repo into `~/.gemini/config/synced-plugins` and run the platform setup script once. It registers the absolute repo path in `~/.gemini/config/plugins.json` without symlinks or clobbering machine-local settings.

### Linux & macOS — Fresh Install
```bash
git clone https://github.com/Predatorie/antigravity-plugins.git ~/.gemini/config/synced-plugins
chmod +x ~/.gemini/config/synced-plugins/setup.sh
~/.gemini/config/synced-plugins/setup.sh
```

### Linux & macOS — Update Existing Machine & Remove Old Duplicates
```bash
git -C ~/.gemini/config/synced-plugins pull
~/.gemini/config/synced-plugins/setup.sh
# Remove legacy local copies if present so each rule, skill, and agent has one owner:
rm -rf ~/.gemini/config/plugins/claude-workflow \
       ~/.gemini/config/plugins/game-studio \
       ~/.gemini/config/plugins/opengame \
       ~/.agents/skills/opengame-* \
       ~/.gemini/config/rules/pixel-art-asset-workflow.md \
       ~/.gemini/config/rules/engineering-standards.md \
       ~/.gemini/config/rules/aaa-screen-quality-bar.md \
       ~/.gemini/config/rules/no-secrets-in-git.md \
       ~/.gemini/config/skills/code-review \
       ~/.gemini/config/skills/security-review \
       ~/.gemini/config/agents/code-reviewer \
       ~/.gemini/config/agents/code-reviewer.md
```

### Windows (PowerShell) — Fresh Install
```powershell
git clone https://github.com/Predatorie/antigravity-plugins.git "$env:USERPROFILE\.gemini\config\synced-plugins"
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.gemini\config\synced-plugins\setup.ps1"
```

### Windows (PowerShell) — Update Existing Machine & Remove Old Duplicates
```powershell
git -C "$env:USERPROFILE\.gemini\config\synced-plugins" pull
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.gemini\config\synced-plugins\setup.ps1"
# Remove legacy local copies if present so each rule, skill, and agent has one owner:
Remove-Item -Recurse -Force -ErrorAction SilentlyContinue `
  "$env:USERPROFILE\.gemini\config\plugins\claude-workflow", `
  "$env:USERPROFILE\.gemini\config\plugins\game-studio", `
  "$env:USERPROFILE\.gemini\config\plugins\opengame", `
  "$env:USERPROFILE\.gemini\config\rules\pixel-art-asset-workflow.md", `
  "$env:USERPROFILE\.gemini\config\rules\engineering-standards.md", `
  "$env:USERPROFILE\.gemini\config\rules\aaa-screen-quality-bar.md", `
  "$env:USERPROFILE\.gemini\config\rules\no-secrets-in-git.md", `
  "$env:USERPROFILE\.gemini\config\skills\code-review", `
  "$env:USERPROFILE\.gemini\config\skills\security-review", `
  "$env:USERPROFILE\.gemini\config\agents\code-reviewer", `
  "$env:USERPROFILE\.gemini\config\agents\code-reviewer.md"
Get-ChildItem "$env:USERPROFILE\.agents\skills\opengame-*" -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force
```

---

## Machine-Local Plugins (Not Synced in Git)

Install or configure these separately on each machine because they use Marketplace accounts or OS-specific binary paths:

### 1. Gemini API plugin
Install from the Antigravity Marketplace (`antigravity-plugins-official/plugin/gemini-api`) for scripted Nano Banana 3 batches.

### 2. Redot Engine Native MCP Server (`redot-mcp`)
Redot 26.3+ ships with a built-in native MCP server (`--mcp-server`). No third-party Node wrapper is needed. It exposes 5 tools over stdio: `scene_action`, `resource_action`, `code_intel`, `project_config`, and `game_control`.

Create a machine-local plugin at `~/.gemini/config/plugins/redot-mcp/` (toggle it on or off in **Skills & Customizations** when switching between Redot and non-Redot projects).

#### Linux / macOS
Replace `REDOT_BIN` with the full path to your local Redot 26.3+ executable (for example `/Applications/Redot.app/Contents/MacOS/Redot` on macOS or `~/RedotProjects/engines/redot-26.3/redot.linuxbsd.editor.x86_64` on Linux):

```bash
REDOT_BIN="/Applications/Redot.app/Contents/MacOS/Redot"
mkdir -p ~/.gemini/config/plugins/redot-mcp

cat <<'EOF' > ~/.gemini/config/plugins/redot-mcp/plugin.json
{
  "name": "redot-mcp",
  "displayName": "Redot Engine MCP (Local)",
  "version": "1.0.0",
  "description": "Connects Antigravity to the local Redot 26.3+ native MCP server (--mcp-server) for scene editing, GDScript inspection, and project operations.",
  "suggestedPrompts": [
    "Inspect the scene tree and nodes of my current Redot project",
    "Add a node or wire a signal in a .tscn scene using the Redot MCP server",
    "Run a headless check on my Redot project using Redot MCP tools"
  ]
}
EOF

cat <<EOF > ~/.gemini/config/plugins/redot-mcp/mcp_config.json
{
  "mcpServers": {
    "redot-mcp": {
      "command": "${REDOT_BIN}",
      "args": ["--mcp-server"]
    }
  }
}
EOF
```

#### Windows (PowerShell)
Replace `$RedotBin` with the full path to your local Redot 26.3+ `.exe` (use forward slashes or escaped backslashes in JSON):

```powershell
$RedotBin = "C:\Redot\Redot_v26.3-stable_win64.exe"
$PluginDir = "$env:USERPROFILE\.gemini\config\plugins\redot-mcp"
New-Item -ItemType Directory -Force -Path $PluginDir | Out-Null

@'
{
  "name": "redot-mcp",
  "displayName": "Redot Engine MCP (Local)",
  "version": "1.0.0",
  "description": "Connects Antigravity to the local Redot 26.3+ native MCP server (--mcp-server) for scene editing, GDScript inspection, and project operations.",
  "suggestedPrompts": [
    "Inspect the scene tree and nodes of my current Redot project",
    "Add a node or wire a signal in a .tscn scene using the Redot MCP server",
    "Run a headless check on my Redot project using Redot MCP tools"
  ]
}
'@ | Set-Content -Encoding UTF8 "$PluginDir\plugin.json"

@{
  mcpServers = @{
    "redot-mcp" = @{
      command = $RedotBin
      args = @("--mcp-server")
    }
  }
} | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 "$PluginDir\mcp_config.json"
```

Antigravity picks up `redot-mcp` automatically on the next turn. Remove any legacy third-party Godot MCP plugin if one is still present.

## Licenses & Attribution

See [THIRD_PARTY_LICENSES.md](./THIRD_PARTY_LICENSES.md) for upstream credits and licenses.
