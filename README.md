# Antigravity Plugins

Cross-platform Antigravity plugin monorepo synced via GitHub across **Linux**, **macOS**, and **Windows**.

## Included Plugins

### 1. `game-studio` (Keep On)
Core game development workflow with zero symlinks:
* `/new-project` + all dependencies (`spec-interview`, `aaa-game-director`, `combat-balance`, `localize`, `game-audio`, `redot-steam`, `humanize`).
* Writes `AGENTS.md`, `doc/notebook-brief.md` (Gemini Notebook), `doc/flow-brief.md` (Google Flow), and offers a **Style Anchor** stage using Antigravity's built-in `image-generator` (Nano Banana).
* Lean `always_on` rules (`global-directives`, `terse`, `writing`, `definition-of-done`), `model_decision` and `glob` rules for niche tasks, and the `scout` subagent.

### 2. `opengame` (Toggle On for Browser Games)
36 OpenGame browser-game and game-jam skills (deploy, capture, audio, lighting, look, performance, verification, trailers, montages). Toggle off in **Skills & Customizations** when working on desktop games.

### 3. `design-craft` (Toggle On for Web & UI Polish)
10 curated frontend art direction, anti-AI-slop review, UI design engineering, mobile/browser polish, and motion choreography skills (useful for `angliallc.com` and browser-game UI):
* `design-taste-frontend` ([Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill))
* `unslop` ([heydamir/unslop](https://github.com/heydamir/unslop))
* `motion-design` ([LottieFiles/motion-design-skill](https://github.com/LottieFiles/motion-design-skill))
* `emil-design-eng`, `animate`, `choreograph`, `review-animations`, `mobile-native`, `fix-layout-shift`, `learn-taste` ([emilkowalski/skills](https://github.com/emilkowalski/skills))

### 4. `neon-orchestrator-hydrogen-workers` (Keep On)
Planner-orchestrator routing rule: keeps Gemini 4 Neon as planner/coordinator and pins parallel `/swarm` workers to Hydrogen (or `flash` for subagents).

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
# Remove legacy local copies if present so each plugin has one owner:
rm -rf ~/.gemini/config/plugins/claude-workflow \
       ~/.gemini/config/plugins/game-studio \
       ~/.gemini/config/plugins/opengame \
       ~/.agents/skills/opengame-*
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
# Remove legacy local copies if present:
Remove-Item -Recurse -Force -ErrorAction SilentlyContinue `
  "$env:USERPROFILE\.gemini\config\plugins\claude-workflow", `
  "$env:USERPROFILE\.gemini\config\plugins\game-studio", `
  "$env:USERPROFILE\.gemini\config\plugins\opengame"
Get-ChildItem "$env:USERPROFILE\.agents\skills\opengame-*" -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force
```

---

## Machine-Local Plugins (Not Synced in Git)

Install or configure these separately per machine because they use Marketplace accounts or OS-specific binary paths:
* **Gemini API plugin:** Install from the Antigravity Marketplace (`antigravity-plugins-official/plugin/gemini-api`) for scripted Nano Banana batches.
* **Godot MCP server:** Configure in `~/.gemini/config/plugins/<local-plugin>/mcp_config.json` with that machine's `node` and `Godot` binary paths.

## Licenses & Attribution

See [THIRD_PARTY_LICENSES.md](./THIRD_PARTY_LICENSES.md) for upstream credits and licenses.
