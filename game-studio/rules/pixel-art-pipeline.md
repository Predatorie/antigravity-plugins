---
trigger: model_decision
description: Apply when creating, animating, lighting, or auditing 2D pixel-art arenas, characters, props, vehicles, VFX, or normal maps in any game project.
---

## Standard 2D Pixel-Art Asset & Lighting Pipeline

Use this pipeline by default for all 2D pixel-art games unless the project's `AGENTS.md` or `docs/ai-assets.md` states another workflow. Full scripts and MonoGame shader templates live in the `pixel-art-pipeline` skill (`/pixel-art-pipeline new`).

1. **One Style Anchor on Every Call:** Generate `docs/art/style-anchor.png` first from `docs/theme.md` and `docs/art-bible.md`. Pass it as a reference on every arena, character, prop, vehicle, and VFX generation call.
2. **Arenas via LDtk Surface Plans + Pixel-Grid Snap:** Export flat `1:1` layout plates from `.ldtk` IntGrid/Entity layers (`tools/ldtk_surface_plan.py`), overpaint with Nano Banana 3, then snap onto the logical pixel grid and shared biome palette (`tools/snap_palette.py`, `<= 192` colors, `exactBlockRatio == 1.0`, terrain luminance/saturation held below character contrast).
3. **Articulated Characters via Nano Banana Master + PixelLab PixMiniMax + Aseprite Outline:** Never generate multi-frame humanoid walk cycles as single still-image AI sheets (causes leg-swap errors and shading boil). Generate one master sprite anchored to `style-anchor.png`, animate with PixelLab `animate_image_pixminimax` (`first_frame_url == last_frame_url` for seamless loops, `no_background=True`), verify alternating left/right leg strides, stamp a uniform 1-px exterior outline in Aseprite (`tools/aseprite_import_strip.lua`), and map walk frames linearly to ground travel distance (`0.00 px` foot sliding).
4. **Props, Vehicles & VFX via Single-Call Magenta Strips:** Repeat one approved sprite `4`–`10` times on `#FF00FF` (`tools/make_prop_strip_canvas.py`), describe each cell in one sentence in one Nano Banana edit call, then slice (border-only chroma-key flood-fill), palette-snap, outline in Aseprite, and generate normals via `tools/process_prop_strip.py`. Visually inspect every sliced strip before committing.
5. **Pixel-Aligned 2D Normal Maps & Real-Time Lighting:** Pair arenas (`image-generator` normal pass refined by `tools/generate_normals.py --refine-ai`) and sprite/prop sheets (`tools/generate_normals.py --all-sprites`) with OpenGL tangent-space `*_n.png` normal maps (`+R` right, `+G` up, `+B` viewer, `#8080FF` neutral), verified by `tools/validate_normals.py --all`. Render with deferred 2D lighting (`shaders/world_lit2d.fx` + `WorldLightPool` + `WorldLightingRenderer` on MonoGame via `build/GameShaders.targets`, no `.mgcb` required) while keeping gameplay HUD overlays and callouts unlit.
6. **Tooling Portability:** Never hardcode machine-local binary paths in project scripts; resolve Aseprite via `ASEPRITE` env var or `PATH`, and `mgfxc` via `~/.dotnet/tools/mgfxc` or `PATH`.
