---
name: opengame-gui
description: Search, visually inspect, display in-app, and download game UI reference screens, complete UI sets, and gameplay clips from the OpenGame Game UI Database (opengame.io/gui) using the opengame-gui MCP server, the opengame gui CLI, or the public JSON API. Always displays every selected screen directly inside Antigravity in a visual carousel/gallery Markdown artifact. Use when designing or reviewing any game UI screen (title screen, main menu, HUD, inventory, map, shop, loadout, skill tree, dialogue, settings, pause, results) in any engine (MonoGame, Redot, Godot, Three.js, Unreal, Unity, GameMaker), or when the user mentions OpenGame Game UI, OpenGame GUI, opengame.io/gui, gui.opengame.io, or opengame gui.
---

# OpenGame Game UI (GUI)

Use the OpenGame Game UI Database (`https://opengame.io/gui`) to pull concrete game UI layout, hierarchy, and art-direction references before designing or refactoring any game screen.

All `15,000+` screens are `1920x1080` WebP images organized into `1,500+` complete single-style sets (`5` to `15` screens per set), each with a 6-second `1920x1080` gameplay clip. No account or API key is required for search, inspection, or downloads.

## 1. Prefer the `opengame-gui` MCP Server

This plugin connects the remote Streamable HTTP MCP server at `https://gui.opengame.io/mcp` (tools appear under the `opengame-gui_opengame-gui` server namespace in Antigravity):

| Tool | Use for |
| --- | --- |
| `list_types` | Discover valid `category`, `type`, `style`, `genre`, `platform`, `era`, and `view` filter values with counts. |
| `search_screens` | Find specific screens (for example `type: ["hud", "inventory"]`, `style: ["pixel-art"]`, `genre: ["rpg"]`, `query: "zelda"`). |
| `search_sets` | Find complete single-style UI sets (`5-15` screens + gameplay clip) when planning a whole game's UI kit. |
| `get_set` | List every screen in one set (`set` slug, for example `harbor-dash`) plus its `video` addresses. |
| `get_screen` | Retrieve one screen's metadata and inspect its `960px` image directly (`include_image: true`, the default) before making layout recommendations. |
| `get_gameplay_video` | Get the `1080p`, `720p`, `480p` preview, and poster URLs for a set's 6-second gameplay clip. |
| `get_my_library` | Read sets and screens the user saved on `opengame.io/gui` (requires a read-scoped OpenGame token in the server's `Authorization: Bearer <token>` header). |

### MCP workflow (Always Show Images In-App)

Whenever the user asks to pull, browse, or compare OpenGame GUI references, **always display the actual images inside Antigravity** so the user never has to leave the app to inspect them:

1. Call `search_screens` (for specific screen types) or `search_sets` (for distinct game UI sets, then `get_set` to pick the best representative screen per set) with the requested filters.
2. If a filter comes back in `not_understood`, re-run using the returned `did_you_mean` value (or call `list_types` first).
3. Call `get_screen` (`include_image: true`, the default) for **every** screen you are presenting so each image is downloaded locally and visually inspected.
4. Copy the downloaded `.webp` files from the tool output paths into `<Artifact Directory Path>/opengame_gui_refs/` with clean numbered filenames (e.g., `01-<set-slug>.webp`). Only embed files located inside `<Artifact Directory Path>`, using forward slashes in embedded paths on Windows.
5. Create a `UserFacing: true` (`RequestFeedback: false`) Markdown artifact in `<Artifact Directory Path>` (for example `<Artifact Directory Path>/opengame_gui_references.md`) containing:
   - A `carousel` block at the top with all selected screens (`![caption](/absolute/path)`), and
   - A numbered gallery below showing every screen embedded at its absolute path alongside its title, set slug, inspiration, `page` URL, and `1920px` `image` URL.
6. Point the user directly to the Markdown artifact in a brief reply without re-summarizing every entry.

## 2. CLI Downloads (`opengame gui`)

When the user wants local reference files (for mood boards, `doc/design/`, or offline review), use `@opengamehq/cli` (`>= 0.13.32`):

```bash
# List every filter value and count
opengame gui types --json

# Search screens or complete sets
opengame gui search inventory --style pixel-art --limit 10
opengame gui sets zelda --has-video

# Inspect one set
opengame gui set harbor-dash --json

# Download screens (.webp) and optional 6s gameplay clip (.mp4)
opengame gui get harbor-dash --out ./ui-reference --size 960
opengame gui get harbor-dash --out ./ui-reference --video
opengame gui get mossmarket-seasons title-screen --out ./ui-reference --size 1920

# Read your saved library on opengame.io/gui (requires opengame login)
opengame gui library --json
```

`opengame gui get` never overwrites existing files. Keep downloaded reference packs in docs/reference folders (never inside shipping runtime `assets/` directories).

## 3. Public REST API Fallback

If neither the MCP server nor the CLI is available in the current environment, query `https://gui.opengame.io` directly (read-only JSON, no key, `300 req/min`):

- `GET /v1/types` — all categories, screen types, styles, genres, platforms, eras, and views.
- `GET /v1/search?q=zelda&type=hud,inventory&style=pixel-art&limit=24&offset=0` — screens.
- `GET /v1/sets?style=pixel-art&era=1990s` — complete sets.
- `GET /v1/sets/{set}` and `GET /v1/sets/{set}/{screen}` — one set or one screen.
- `GET /v1/videos` — sets with gameplay clips.
- `GET /v1/library` — user's saved library (`Authorization: Bearer <token>`).
- `GET /catalogue.json` — full database snapshot (`~0.7 MB` compressed).

## 4. Reference & License Guardrails

- **Direction only, never literal copying:** Follow `visual-references.md` and `aaa-screen-quality-bar.md`. Extract layout proportions, contrast hierarchy, typography scale, spacing rhythm, and focal framing. Never copy literal game titles, labels, icons, or raw reference images into a shipping game.
- **License terms:** Screens (AI-generated with Nano Banana 2) and gameplay clips (AI-generated with Veo 3.1 Fast) are free for reference, mood boards, prompts, slides, videos, and shipped products, except reselling or repackaging the raw pictures/clips themselves (`https://github.com/opengamehq/game-ui-database/blob/main/LICENSE.md`).
- **Keep tokens out of git:** Never commit an OpenGame personal token into `synced-plugins` or any project repo. Use `opengame login` for CLI library access, or keep any `Authorization` header strictly in machine-local `~/.gemini/config/mcp_config.json` (`%USERPROFILE%\.gemini\config\mcp_config.json` on Windows).
