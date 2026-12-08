# Handoff — mick — 2026-12-08
Wire up Redot 26.3+ native MCP (`redot-mcp`) on macOS & Windows and sync `antigravity-plugins`.

## Resume here
**Next step (AGENT ACTION ON MAC / WINDOWS FIRST):**
1. Check `~/.gemini/config/synced-plugins` (macOS/Linux) or `%USERPROFILE%\.gemini\config\synced-plugins` (Windows). If missing, prompt Mick to clone and run `setup.sh` / `setup.ps1`; if present, pull `origin/main` so `README.md` and plugins match Linux/Mac.
2. Check whether `~/.gemini/config/plugins/redot-mcp/mcp_config.json` exists. If missing, locate Mick's local Redot 26.3+ binary (or ask him for its path) and prompt him to wire up the machine-local `redot-mcp` plugin using the native `--mcp-server` flag (commands below). Remove any legacy third-party Godot MCP plugin if present.
3. Confirm the **Gemini API** Marketplace plugin (`antigravity-plugins-official/plugin/gemini-api`) is installed on this machine.

**Branch:** `main`
**Upstream:** in sync with `origin/main`

## Working state (to reproduce my machine)
Working tree clean on Linux after syncing `game-studio` and `opengame` from Mac, installing the Gemini API plugin, and wiring local `redot-mcp` against Redot 26.3 (`26.3.stable.official.85e520394`).

### macOS (Terminal)
```bash
# 1. Sync shared plugins (or git clone if fresh machine)
git -C ~/.gemini/config/synced-plugins pull
~/.gemini/config/synced-plugins/setup.sh

# 2. Wire local Redot 26.3+ native MCP (adjust REDOT_BIN if installed elsewhere)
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

# 2. Wire local Redot 26.3+ native MCP (adjust $RedotBin to your Redot 26.3+ .exe path)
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
- Pulled `game-studio` and `opengame` plugins plus Nano Banana 3 updates (`d9557ba`, `fa29337`) from Mac to Linux and verified all 4 synced plugins load with zero duplicates.
- Installed the **Gemini API** Marketplace plugin (`antigravity-plugins-official/plugin/gemini-api`) on Linux.
- Verified that Redot 26.3 (`redot.linuxbsd.editor.x86_64`) ships a native built-in MCP server (`--mcp-server`) exposing 5 tools over stdio: `scene_action`, `resource_action`, `code_intel`, `project_config`, and `game_control`.
- Created the machine-local `~/.gemini/config/plugins/redot-mcp/` plugin on Linux and verified live discovery via `GetAllPlugins`.
- Replaced the outdated `Godot MCP server` section in `README.md` with Redot 26.3+ native MCP setup steps for Linux, macOS, and Windows.

## Open threads
- **macOS & Windows:** Wire up the local `redot-mcp` plugin pointing at each machine's Redot 26.3+ binary and remove any legacy third-party Godot MCP wrapper.
- **Windows:** Run initial `git clone` + `setup.ps1` if not yet bootstrapped, and install the Gemini API Marketplace plugin.

## Decisions & rationale
- **Native Redot `--mcp-server` over third-party Godot MCP wrappers:** Verified directly via stdio JSON-RPC probe that Redot 26.3 includes a first-party MCP server with scene, resource, code intelligence, project config, and live game control tools — zero Node dependency required.
- **Keep `redot-mcp` machine-local (not committed to Git):** Binary paths differ across Linux, macOS, and Windows, and keeping it in `~/.gemini/config/plugins/redot-mcp/` lets Mick toggle it on or off per workflow without touching `synced-plugins/`.

## Memory additions this session
None this session.

## Files & pointers
- Touched: `README.md`, `doc/handoffs/mick.md`
- Local Linux plugin (not tracked in Git): `~/.gemini/config/plugins/redot-mcp/{plugin.json,mcp_config.json}`
- Start at: `README.md:70`

---
_Written by /handoff on 2026-12-08._
