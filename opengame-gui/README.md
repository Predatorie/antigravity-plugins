# OpenGame Game UI (`opengame-gui`)

Antigravity plugin for the [OpenGame Game UI Database](https://opengame.io/gui) (`15,000+` `1920x1080` WebP screens across `1,500+` complete sets, each set paired with a 6-second gameplay clip).

## Included

- **Remote MCP server (`mcp_config.json`)**: Connects over Streamable HTTP to `https://gui.opengame.io/mcp` with no API key required. Exposes `search_screens`, `search_sets`, `get_set`, `get_screen`, `get_gameplay_video`, `get_my_library`, and `list_types` under Antigravity's `opengame-gui_opengame-gui` server namespace.
- **Skill (`skills/opengame-gui/SKILL.md`)**: Guides the agent to fetch screens via MCP (`get_screen`) and display every selected image directly inside Antigravity in a visual carousel/gallery Markdown artifact, plus `opengame gui` CLI downloads, REST API fallbacks, visual-reference rules, and saved-library access.

## Optional CLI (`@opengamehq/cli` >= `0.13.32`)

Install or upgrade the OpenGame CLI to download reference sets and clips from the terminal:

```bash
npm install -g @opengamehq/cli@latest
opengame gui types --json
```

## Optional Saved Library Access

Browsing, searching, and downloading require no account or token. To read favorites saved on [opengame.io/gui](https://opengame.io/gui):

- **CLI**: Run `opengame login`, then `opengame gui library`.
- **MCP (`get_my_library`)**: Create a read-scoped token at `https://opengame.io/settings/tokens` and configure it only in your machine-local `~/.gemini/config/mcp_config.json` (on Windows `%USERPROFILE%\.gemini\config\mcp_config.json`) (never edit `synced-plugins/opengame-gui/mcp_config.json` or commit tokens into this synced repository).
