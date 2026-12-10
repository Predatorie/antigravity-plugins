# Handoff - mick - 2026-12-10
Sync the upgraded `pixel-art-pipeline` skill, rule, scripts, and MonoGame lighting templates (`#5`) plus Redot 26.3+ native MCP (`redot-mcp`) across macOS, Windows, and Linux.

## Resume here
**Next step (AGENT ACTION ON MAC / WINDOWS FIRST):**
1. Check `~/.gemini/config/synced-plugins` (macOS/Linux) or `%USERPROFILE%\.gemini\config\synced-plugins` (Windows). If missing, prompt Mick to clone and run `setup.sh` / `setup.ps1`; if present, pull `origin/main` so `game-studio` picks up `pixel-art-pipeline` (`SKILL.md`, `rules/pixel-art-pipeline.md`, 8 scripts, and 5 MonoGame lighting templates).
2. Delete any legacy machine-local `~/.gemini/config/rules/pixel-art-asset-workflow.md` so the synced `game-studio/rules/pixel-art-pipeline.md` is the single owner.
3. Verify Python `pillow` + `numpy` and `dotnet-mgfxc` (`mgfxc`) are installed for 2D pixel-art projects (`pixel-art-pipeline` scripts + MonoGame `GameShaders.targets`).
4. Check whether `~/.gemini/config/plugins/redot-mcp/mcp_config.json` exists. If missing, locate Mick's local Redot 26.3+ binary (or ask him for its path) and wire up the machine-local `redot-mcp` plugin using `--mcp-server` (commands below). Remove any legacy third-party Godot MCP plugin if present.
5. Confirm the **Gemini API** Marketplace plugin (`antigravity-plugins-official/plugin/gemini-api`) is installed on this machine.

**Branch:** `main`
**Upstream:** in sync with `origin/main` (`25a36b2`, PR `#5`)

## Working state (to reproduce my machine)
Working tree clean on Linux after shipping the 3-phase pixel-art asset and deferred 2D normal-map lighting pipeline in *Send In the Clowns* (`PR #23`), packaging it into `game-studio/skills/pixel-art-pipeline/` and `game-studio/rules/pixel-art-pipeline.md` (`PR #5`), and removing the legacy local `pixel-art-asset-workflow.md` rule.

### Linux / macOS (Terminal)
```bash
# 1. Sync shared plugins (or git clone if fresh machine)
git -C ~/.gemini/config/synced-plugins pull
~/.gemini/config/synced-plugins/setup.sh

# 2. Remove stale local pixel-art rule so synced game-studio rule is the sole owner
rm -f ~/.gemini/config/rules/pixel-art-asset-workflow.md

# 3. Verify pixel-art-pipeline prerequisites (Python + MonoGame shader compiler)
python3 -m pip install --upgrade pillow numpy
dotnet tool install -g dotnet-mgfxc || dotnet tool update -g dotnet-mgfxc

# 4. Optional: wire local Redot 26.3+ native MCP (adjust REDOT_BIN if installed elsewhere)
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

### Windows (PowerShell)
```powershell
# 1. Sync shared plugins (or git clone if fresh machine)
git -C "$env:USERPROFILE\.gemini\config\synced-plugins" pull
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.gemini\config\synced-plugins\setup.ps1"

# 2. Remove stale local pixel-art rule so synced game-studio rule is the sole owner
Remove-Item -Force -ErrorAction SilentlyContinue "$env:USERPROFILE\.gemini\config\rules\pixel-art-asset-workflow.md"

# 3. Verify pixel-art-pipeline prerequisites (Python + MonoGame shader compiler)
python -m pip install --upgrade pillow numpy
dotnet tool install -g dotnet-mgfxc

# 4. Optional: wire local Redot 26.3+ native MCP (adjust $RedotBin to your Redot 26.3+ .exe path)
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

## What I did this session
- Packaged the upgraded 2D pixel-art pipeline into `game-studio/skills/pixel-art-pipeline/` (`SKILL.md`, 8 portable Python/Lua scripts, and 5 MonoGame deferred 2D normal-map lighting templates) and merged via PR `#5` (`25a36b2`).
- Added synced `model_decision` rule `game-studio/rules/pixel-art-pipeline.md` and removed the obsolete local `~/.gemini/config/rules/pixel-art-asset-workflow.md` on Linux.
- Updated `game-studio/skills/new-project/SKILL.md`, `new-project/templates/common/ai-assets.md`, and `README.md` so new 2D pixel-art games scaffold the workflow and offer `/pixel-art-pipeline new`.
- Verified all 6 Python script self-tests pass from `/tmp` with zero hardcoded machine paths.

## Open threads
- **macOS & Windows:** Pull `synced-plugins`, remove any legacy `pixel-art-asset-workflow.md`, and verify `pillow`, `numpy`, and `dotnet-mgfxc` are installed.
- **macOS & Windows:** Wire up the local `redot-mcp` plugin pointing at each machine's Redot 26.3+ binary and remove any legacy third-party Godot MCP wrapper.
- **Windows:** Run initial `git clone` + `setup.ps1` if not yet bootstrapped, and install the Gemini API Marketplace plugin.

## Decisions & rationale
- **One synced owner for pixel-art workflow (`game-studio`):** Moving the pipeline from machine-local rules into `game-studio/skills/pixel-art-pipeline/` + `game-studio/rules/pixel-art-pipeline.md` removes hardcoded Linux paths and keeps scripts, shader templates, and rules identical across Linux, macOS, and Windows.
- **Portable tool discovery:** `process_prop_strip.py` resolves Aseprite via `ASEPRITE` env var, `PATH`, or standard OS install paths, and `GameShaders.targets` uses `~/.winemonogame` only on non-Windows hosts where it exists.
- **Keep `redot-mcp` machine-local (not committed to Git):** Binary paths differ across Linux, macOS, and Windows, and keeping it in `~/.gemini/config/plugins/redot-mcp/` lets Mick toggle it on or off per workflow without touching `synced-plugins/`.

## Memory additions this session
None this session.

## Files & pointers
- Touched: `README.md`, `doc/handoffs/mick.md`, `game-studio/rules/pixel-art-pipeline.md`, `game-studio/skills/pixel-art-pipeline/**`, `game-studio/skills/new-project/**`
- Local Linux plugin (not tracked in Git): `~/.gemini/config/plugins/redot-mcp/{plugin.json,mcp_config.json}`
- Start at: `doc/handoffs/mick.md` and `game-studio/skills/pixel-art-pipeline/SKILL.md`

---
_Updated on 2026-12-10._
