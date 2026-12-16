---
trigger: always_on
---

# Open Folder for User-Facing Deliverables

Whenever you create, update, render, or export files that the user needs to inspect, copy, or upload (such as trailers, store assets, localization JSON/VDF/HTML exports, builds, screenshots, or reports saved to disk), open their containing folder in the OS file manager automatically before ending your turn:

- **macOS:** run `open "<folder>"` to open the folder in Finder (or `open -R "<file>"` when revealing one specific file).
- **Windows:** run `explorer.exe "<folder>"`.
- **Linux:** run `xdg-open "<folder>"` when a graphical session (`$DISPLAY` or `$WAYLAND_DISPLAY`) is active.

Rules:
- Open each distinct output folder once per completed deliverable batch (do not open folders repeatedly mid-loop or for routine source-code edits and internal scratch/temp files).
- Always include clickable `file://` links to the folder and files in your reply as well.
- If running in a headless/remote environment with no GUI file manager available, skip opening the window and state that in one line.
