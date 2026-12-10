---
name: pixel-art-pipeline
description: >-
  Sets up and drives the studio pixel-art asset and 2D normal-map lighting
  pipeline across Linux, macOS, and Windows: one master style anchor,
  pixel-grid snapping onto shared palettes, 1:1 LDtk surface-plan arenas,
  Nano Banana + PixelLab PixMiniMax character animations, single-call magenta
  prop/vehicle/VFX strips with Aseprite 1-px outlines, and pixel-aligned
  tangent-space normal maps with deferred MonoGame HLSL lighting. Use for
  /pixel-art-pipeline new (install tools and MonoGame lighting templates),
  /pixel-art-pipeline arena, /pixel-art-pipeline strip,
  /pixel-art-pipeline normals, /pixel-art-pipeline check, or whenever creating,
  animating, lighting, or auditing 2D pixel-art game assets.
---

# pixel-art-pipeline

This skill owns the cross-platform pixel-art asset and real-time 2D lighting pipeline bundled in `game-studio`.

`scripts/` and `templates/` live next to this `SKILL.md`. Resolve their absolute paths from this skill's directory.

## Pipeline Overview

```
docs/art/style-anchor.png  (one style key on every image call)
         |
         +--> [LDtk IntGrid] -> ldtk_surface_plan.py -> Nano Banana -> snap_palette.py
         |                                                                 |
         +--> [Character Master] -> PixelLab animate_image_pixminimax -----+--> Aseprite CLI 1-px outline
         |                                                                 |
         +--> [Prop / Vehicle / VFX] -> make_prop_strip_canvas.py -> Nano Banana -> process_prop_strip.py
                                                                           |
                                                                           v
                   [Nano Banana / generate_normals.py] -> validate_normals.py -> *_n.png
                                                                           |
                                                                           v
                       [mgfxc -> world_lit2d.mgfx] + [WorldLightPool] -> Lit 2D World
```

## Copy Map (`/pixel-art-pipeline new`)

Copy the scripts into `tools/` (any engine) and, for MonoGame projects, copy the deferred 2D lighting templates with `PixelArtTemplate` replaced by `<Root>` (the game's root namespace):

| Skill source | Game target | Engine |
| --- | --- | --- |
| `scripts/snap_palette.py` | `tools/snap_palette.py` | Any |
| `scripts/ldtk_surface_plan.py` | `tools/ldtk_surface_plan.py` | Any |
| `scripts/generate_normals.py` | `tools/generate_normals.py` | Any |
| `scripts/validate_normals.py` | `tools/validate_normals.py` | Any |
| `scripts/make_prop_strip_canvas.py` | `tools/make_prop_strip_canvas.py` | Any |
| `scripts/slice_sprites.py` | `tools/slice_sprites.py` | Any |
| `scripts/process_prop_strip.py` | `tools/process_prop_strip.py` | Any |
| `scripts/aseprite_import_strip.lua` | `tools/aseprite_import_strip.lua` | Any |
| `templates/monogame/shaders/world_lit2d.fx` | `shaders/world_lit2d.fx` | MonoGame |
| `templates/monogame/build/GameShaders.targets` | `build/GameShaders.targets` | MonoGame |
| `templates/monogame/src/Core/Presentation/WorldLightPool.cs` | `<core>/Presentation/WorldLightPool.cs` | MonoGame |
| `templates/monogame/src/Game/Fx/WorldLightingRenderer.cs` | `<game>/Fx/WorldLightingRenderer.cs` | MonoGame |
| `templates/monogame/tests/Tests/WorldLightPoolTests.cs` | `<tests>/WorldLightPoolTests.cs` | MonoGame |

### Prerequisites (Any Machine)

- Python 3.10+ with `pillow` and `numpy` (`pip install pillow numpy`).
- Optional Aseprite CLI on `PATH` or via `ASEPRITE=/path/to/aseprite` (standard macOS/Windows/Steam paths are auto-detected).
- For MonoGame HLSL compilation without `.mgcb`: `dotnet tool install -g dotnet-mgfxc` (on Linux, also configure `~/.winemonogame`).

## Modes

### `/pixel-art-pipeline new`

1. Copy every `scripts/*` file into `tools/` (skip existing files unless updating).
2. For a MonoGame project, copy every `templates/monogame/*` file according to the copy map, replacing `PixelArtTemplate` with `<Root>`, and add `<Import Project="..\..\build\GameShaders.targets" />` at the bottom of the game `.csproj`.
3. Pass the world `RenderTarget2D` to the scene manager so scenes composite directly back to the world target without `GetRenderTargets()` allocations.
4. Run all Python self-tests and `dotnet build && dotnet test --no-build`.

### `/pixel-art-pipeline arena` (LDtk Surface Plan + Pixel-Snap Palette)

1. Export a `1:1` flat layout plate from LDtk:
   `python3 tools/ldtk_surface_plan.py data/arenas/<arena>.ldtk --output docs/art/guides/<arena>_surface_plan.png --verify`
2. Paint the arena with `image-generator` (Nano Banana 3), passing both `docs/art/style-anchor.png` and `<arena>_surface_plan.png` so walls, hazards, and zones align pixel-for-pixel with colliders. Archive the high-res master under `docs/art/masters/<arena>_raw.png`.
3. Snap to the logical pixel grid (e.g. `640x360` scaled `2x` to `1280x720`) and quantize to a shared Act/biome palette (`<= 192` colors) enforcing `docs/art-bible.md` terrain saturation and value bands:
   `python3 tools/snap_palette.py --input docs/art/masters/<arena>_raw.png --output assets/art/<arena>_bg.png --palette data/palettes/<act>.json --subset terrain --grid-w 640 --grid-h 360 --scale 2`
4. Verify `exactBlockRatio == 1.0`, `uniqueColors <= 192`, and inspect in-game captures.

### `/pixel-art-pipeline strip` (Single-Call Magenta Props, Vehicles & VFX)

Use this for non-humanoid props, vehicles, wheeled objects, and combat VFX (keep PixelLab `animate_image_pixminimax` for articulated humanoid character walks/attacks):

1. Build a `#FF00FF` magenta multi-frame canvas from an approved single sprite:
   `python3 tools/make_prop_strip_canvas.py --input assets/sprites/<prop>.png --output docs/art/guides/strips/<prop>_canvas.png --frames <N> --cols <C>`
2. Edit in one `image-generator` call anchored to `docs/art/style-anchor.png` with one explicit sentence per cell (`1..N`) on solid `#FF00FF` (no drop shadows, no borders, no soft alpha fade into magenta).
3. Slice, palette-snap, stamp the 1-px exterior outline in Aseprite, and build the paired normal map in one command:
   `python3 tools/process_prop_strip.py <generated.jpg> assets/sprites/<prop>.png --cols <C> --rows <R> --frames <N> --cell-w <W> --cell-h <H> --palette data/palettes/<act>.json --tag <tag> --fps <fps>`
   (For VFX sheets under `assets/fx/`, add `--align center --no-normal --fx-meta`.)
4. Visually inspect the sliced PNG to verify zero chroma-key leaks (especially on pink/purple subjects) and `100%` exterior outline coverage.

### `/pixel-art-pipeline normals` (2D Normal Maps)

Convention: **OpenGL tangent space** (`+R` right, `+G` up, `+B` viewer; neutral flat `#8080FF`).

- **Hero backdrops / arenas:** Generate a 3D-aware tangent-space normal map with `image-generator` anchored to `<arena>_bg.png`, save raw to `docs/art/masters/`, then refine and grid-snap:
  `python3 tools/generate_normals.py --refine-ai docs/art/masters/<arena>_bg_n_ai.png --diffuse assets/art/<arena>_bg.png --output assets/art/<arena>_bg_n.png`
- **Multi-frame sprites, crates, props & vehicles:** Generate zero-jitter volume + luminance-bevel normals:
  `python3 tools/generate_normals.py --all-sprites`
- **Validate every normal map:** `python3 tools/validate_normals.py --all`

### `/pixel-art-pipeline check`

Run all verification checks before committing:
- `python3 tools/snap_palette.py --selftest`
- `python3 tools/ldtk_surface_plan.py --selftest`
- `python3 tools/generate_normals.py --selftest`
- `python3 tools/validate_normals.py --selftest && python3 tools/validate_normals.py --all`
- `python3 tools/make_prop_strip_canvas.py --selftest`
- `python3 tools/slice_sprites.py --selftest`
- Confirm `exactBlockRatio == 1.0` on snapped backdrops, zero semi-transparent pixels on pixel-art sprites, and inspect real captured screenshots before sign-off.
