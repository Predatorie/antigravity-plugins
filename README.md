# Antigravity Plugins

Cross-platform Antigravity plugin monorepo synced via GitHub across **Linux**, **macOS**, and **Windows**.

## Included Plugins

### 1. `design-craft`
Curated frontend art direction, anti-AI-slop review, UI design engineering, mobile/browser polish, and motion choreography skills—useful for both websites and browser-playable game jam builds:

* `design-taste-frontend` ([Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill))
* `unslop` ([heydamir/unslop](https://github.com/heydamir/unslop))
* `motion-design` ([LottieFiles/motion-design-skill](https://github.com/LottieFiles/motion-design-skill))
* `emil-design-eng`, `animate`, `choreograph`, `review-animations`, `mobile-native`, `fix-layout-shift`, `learn-taste` ([emilkowalski/skills](https://github.com/emilkowalski/skills))

### 2. `neon-orchestrator-hydrogen-workers`
Global delegation and model-routing rules for planner-orchestrator execution with parallel worker dispatch.

---

## Setup on Any Machine

Clone this repo into `~/.gemini/config/synced-plugins` and run the platform setup script once. It safely registers the absolute repo path in `~/.gemini/config/plugins.json` without symlinks or clobbering machine-local Antigravity settings.

### Linux & macOS
```bash
git clone https://github.com/Predatorie/antigravity-plugins.git ~/.gemini/config/synced-plugins
chmod +x ~/.gemini/config/synced-plugins/setup.sh
~/.gemini/config/synced-plugins/setup.sh
```

### Windows (PowerShell)
```powershell
git clone https://github.com/Predatorie/antigravity-plugins.git "$env:USERPROFILE\.gemini\config\synced-plugins"
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.gemini\config\synced-plugins\setup.ps1"
```

---

## Keeping Machines in Sync

```bash
# Linux / macOS
git -C ~/.gemini/config/synced-plugins pull

# Windows (PowerShell)
git -C "$env:USERPROFILE\.gemini\config\synced-plugins" pull
```

Antigravity automatically picks up updated skills and any new plugin folders added to this repository on the next turn.

## Licenses & Attribution

See [THIRD_PARTY_LICENSES.md](./THIRD_PARTY_LICENSES.md) for upstream credits and licenses.
