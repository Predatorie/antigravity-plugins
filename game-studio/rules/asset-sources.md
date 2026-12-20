---
trigger: model_decision
description: Apply when sourcing art, sound, music, fonts, or icons for a project.
---

## Asset Sources

When a project needs art, sound, music, fonts, or icons, check these sources in order:
- **Project `doc/resources.md` or `docs/resources.md`:** Check first for this machine's local paid-asset drive and itch.io app purchases folder. If a configured external drive is not mounted, say so and ask the user to mount it.
- **Craftpix.net:** The user has a membership and downloads packs manually; ask for the specific pack you need.
- **https://www.svgrepo.com/:** Good source of open SVG icons. Check each icon's license on its page before using it.

Copy only the files a project actually uses into its repo, and record each source and its license in the project's credits/copyright doc. Adding a paid asset or a new art source is always the user's decision.
