---
name: pixel-art-pipeline
description: >-
  Sets up and drives the studio pixel-art asset and 2D normal-map lighting
  pipeline across Linux, macOS, and Windows: one master style anchor,
  pixel-grid snapping onto shared palettes, 1:1 LDtk surface-plan arenas,
  2-Bone IK mannequin-stamped Nano Banana 3 humanoid character animations
  with Gait Physics QC (plus PixelLab PixMiniMax fallback), single-call
  magenta prop/vehicle/VFX strips with Aseprite 1-px outlines, and
  pixel-aligned tangent-space normal maps with deferred MonoGame HLSL
  lighting. Use for /pixel-art-pipeline new (install tools and MonoGame
  lighting templates), /pixel-art-pipeline arena,
  /pixel-art-pipeline character, /pixel-art-pipeline pixellab,
  /pixel-art-pipeline strip, /pixel-art-pipeline normals,
  /pixel-art-pipeline check, or whenever creating, animating, lighting,
  or auditing 2D pixel-art game assets.
---

# pixel-art-pipeline

This skill owns the cross-platform pixel-art asset and real-time 2D lighting pipeline bundled in `game-studio`.

`scripts/`, `references/`, and `templates/` live next to this `SKILL.md`. Resolve their absolute paths from this skill's directory.

## Pipeline Overview

```
docs/art/style-anchor.png  (one style key on every image call)
         |
         +--> [LDtk IntGrid] -> ldtk_surface_plan.py -> Nano Banana -> snap_palette.py
         |                                                                 |
         +--> [Humanoid Character] -> build_mannequin_library.py (2-Bone IK #FF00FF 2x4)
         |         -> Nano Banana 3 -> extract_nb3_strip.py -> assemble_sheet.py (Gait QC)
         |         -> process_character_strip.py (palette snap + Aseprite 1-px outline)
         |                                                                 |
         +--> [Side-Profile Walk / Non-Humanoid / Custom Motion] (Auto PixelLab PixMiniMax)
         |         -> NB3 F0/ref1 -> PixelLab animate_image_pixminimax (2-seed pinned loop for walks)
         |         -> curate slice -> snap_palette.py + Aseprite 1-px outline |
         |                                                                 |
         +--> [Prop / Vehicle / VFX] -> make_prop_strip_canvas.py -> Nano Banana -> process_prop_strip.py
                                                                           |
                                                                           v
                   [Nano Banana / generate_normals.py] -> validate_normals.py -> *_n.png
                                                                           |
                                                                           v
                       [mgfxc -> world_lit2d.mgfx] + [WorldLightPool] -> Lit 2D World
```

## Automatic Asset Router

Pick the route automatically from the requested asset type without asking the user which generator to use:

| Requested Asset | Route Automatically | Generator | Mandatory Studio Finish |
| --- | --- | --- | --- |
| Arenas, maps, level backdrops | `/pixel-art-pipeline arena` | LDtk `1:1` plate + Nano Banana 3 (or `offset_mask.py` / `4x4` Dual-Grid in `references/nb3-recipes.md` for seamless tilesets) | `snap_palette.py` + `generate_normals.py --refine-ai` + `validate_normals.py` |
| Humanoid characters (`topdown4`/`iso8` idle, walk, run at `32`–`128 px`) | `/pixel-art-pipeline character` | 2-Bone IK mannequin cards + Nano Banana 3 | `process_character_strip.py` (extract, Gait QC, auto-mirror, palette snap, Aseprite 1-px outline, normals) |
| Props, vehicles, wheeled objects, VFX, simple one-shot weapon/prop attacks, palette swaps, 9-slice UI / HUD / parallax | `/pixel-art-pipeline strip` + `references/nb3-recipes.md` | `#FF00FF` strip canvas or two-keyframe A->B in-betweens (`4:1 2K`) + Nano Banana 3 | `process_prop_strip.py` for strips (slice, palette snap, Aseprite 1-px outline, normals); `snap_palette.py` for UI/HUD/parallax (keep UI/HUD unlit) |
| True 90-degree side-profile walks/gallops (side-view humanoids, cavalry, mounts), quadrupeds, non-humanoid creatures, complex multi-limb combat/attack motions | `/pixel-art-pipeline pixellab` | NB3 `F0`/`ref1` (90-deg mid-stride for side walks) + PixelLab `animate_image_pixminimax` (2-seed pinned loop for walks; unpinned for one-shot attacks) | Curate winning `0..N-1` vs `1..N` slice -> `snap_palette.py --keep-size` + Aseprite 1-px outline + `generate_normals.py` + `validate_normals.py` |

## Copy Map (`/pixel-art-pipeline new`)

Copy the scripts into `tools/` (any engine) and, for MonoGame projects, copy the deferred 2D lighting templates with `PixelArtTemplate` replaced by `<Root>` (the game's root namespace):

| Skill source | Game target | Engine |
| --- | --- | --- |
| `scripts/snap_palette.py` | `tools/snap_palette.py` | Any |
| `scripts/ldtk_surface_plan.py` | `tools/ldtk_surface_plan.py` | Any |
| `scripts/offset_mask.py` | `tools/offset_mask.py` | Any |
| `scripts/generate_normals.py` | `tools/generate_normals.py` | Any |
| `scripts/validate_normals.py` | `tools/validate_normals.py` | Any |
| `scripts/make_prop_strip_canvas.py` | `tools/make_prop_strip_canvas.py` | Any |
| `scripts/slice_sprites.py` | `tools/slice_sprites.py` | Any |
| `scripts/process_prop_strip.py` | `tools/process_prop_strip.py` | Any |
| `scripts/build_mannequin_library.py` | `tools/build_mannequin_library.py` | Any |
| `scripts/extract_nb3_strip.py` | `tools/extract_nb3_strip.py` | Any |
| `scripts/stabilize_strip.py` | `tools/stabilize_strip.py` | Any |
| `scripts/assemble_sheet.py` | `tools/assemble_sheet.py` | Any |
| `scripts/process_character_strip.py` | `tools/process_character_strip.py` | Any |
| `scripts/aseprite_import_strip.lua` | `tools/aseprite_import_strip.lua` | Any |
| `templates/monogame/shaders/world_lit2d.fx` | `shaders/world_lit2d.fx` | MonoGame |
| `templates/monogame/build/GameShaders.targets` | `build/GameShaders.targets` | MonoGame |
| `templates/monogame/src/Core/Presentation/WorldLightPool.cs` | `<core>/Presentation/WorldLightPool.cs` | MonoGame |
| `templates/monogame/src/Game/Fx/WorldLightingRenderer.cs` | `<game>/Fx/WorldLightingRenderer.cs` | MonoGame |
| `templates/monogame/tests/Tests/WorldLightPoolTests.cs` | `<tests>/WorldLightPoolTests.cs` | MonoGame |

### Prerequisites (Any Machine)

- Python 3.10+ with `pillow` and `numpy` pinned in `tools/requirements-dev.txt` (`pip install -r tools/requirements-dev.txt`).
- Optional Aseprite CLI on `PATH` or via `ASEPRITE=/path/to/aseprite` (standard macOS/Windows/Steam paths are auto-detected).
- For MonoGame HLSL compilation without `.mgcb`: pin `dotnet-mgfxc` in repo-local `.config/dotnet-tools.json` (`dotnet new tool-manifest && dotnet tool install dotnet-mgfxc`); `build/GameShaders.targets` runs `dotnet tool restore` + `dotnet tool run mgfxc --` with cross-platform `EnvironmentVariables` (on Linux, also configure `~/.winemonogame`).

## Modes

### `/pixel-art-pipeline new`

1. Copy every `scripts/*` file into `tools/` (skip existing files unless updating).
2. For a MonoGame project, copy every `templates/monogame/*` file according to the copy map, replacing `PixelArtTemplate` with `<Root>`, and add `<Import Project="..\..\build\GameShaders.targets" />` at the bottom of the game `.csproj`.
3. Pass the world `RenderTarget2D` to the scene manager so scenes composite directly back to the world target without `GetRenderTargets()` allocations.
4. Run all Python self-tests and `dotnet build && dotnet test --no-build`.

### `/pixel-art-pipeline arena` (LDtk Surface Plan + Pixel-Snap Palette + Seamless Tiles)

1. Export a `1:1` flat layout plate from LDtk:
   `python3 tools/ldtk_surface_plan.py data/arenas/<arena>.ldtk --output docs/art/guides/<arena>_surface_plan.png --verify`
2. Paint the arena with `image-generator` (Nano Banana 3), passing both `docs/art/style-anchor.png` and `<arena>_surface_plan.png` so walls, hazards, and zones align pixel-for-pixel with colliders. Archive the high-res master under `docs/art/masters/<arena>_raw.png`.
3. Snap to the logical pixel grid (e.g. `640x360` scaled `2x` to `1280x720`) and quantize to a shared Act/biome palette (`<= 192` colors) enforcing `docs/art-bible.md` terrain saturation and value bands:
   `python3 tools/snap_palette.py --input docs/art/masters/<arena>_raw.png --output assets/art/<arena>_bg.png --palette data/palettes/<act>.json --subset terrain --grid-w 640 --grid-h 360 --scale 2`
4. Verify `exactBlockRatio == 1.0`, `uniqueColors <= 192`, and inspect in-game captures.
5. **Scrolling/tiled maps:** Use `tools/offset_mask.py` (half-tile roll + lossless RGB `14%` cross seam mask) and the `4x4` Dual-Grid autotile recipe in [references/nb3-recipes.md](./references/nb3-recipes.md).

### `/pixel-art-pipeline character` (2-Bone IK Mannequins + NB3 + Gait Physics QC)

Use this as the default path for humanoid `topdown4` and `iso8` idle, walk, and run animations (`32x32` `chibi_32`, `48x48` `cozy_48`, `64x64` `studio_64`, `128x128` `heroic_128`). Read [references/character-prompts.md](./references/character-prompts.md) for the exact resolution-aware face budgets, `BACK VIEW ONLY` rules, and long-robe slit prompts. (Use `references/nb3-recipes.md` for simple two-keyframe one-shot attacks, or `/pixel-art-pipeline pixellab` for true 90-degree side-profile walks/gallops, non-humanoids, and complex multi-limb combat/attack cycles.)

1. **Generate the procedural CC0 4-tone 2-Bone IK mannequin cards on demand** (Bright Silver = right limbs, Deep Slate = left limbs, Mid Grey = head/waist, on `#FF00FF`):
   `python3 tools/build_mannequin_library.py --out-dir docs/art/mannequins --archetype studio_64 --perspective topdown4 --cycle walk`
2. **Lock `ref1` (Character Master):** Generate one character reference on `#FF00FF` anchored to `docs/art/style-anchor.png` (`1:1 1K`, Template 1 in `references/character-prompts.md`) and verify with the user before animating.
3. **Pilot Gate (1 canonical direction first — `S` for `topdown4`, `SE` for `iso8`):**
   - For `chibi_32`, `cozy_48`, and `studio_64`, pass `Image 1 = ref1` and `Image 2 = docs/art/mannequins/<arch>/<persp>/cards/ref2_<cycle>_<DIR>_2x4.png` to `image-generator` (**`4:3 2K`**, Template 2 — all 8 alternating-stride frames in 1 call).
   - For `heroic_128`, use the split `16:9 2K` `_h0.png` and `_h1.png` cards (Template 3) to stay above the `10x` virtual-pixel block law.
   - Extract, audit Gait Physics QC, palette-snap, outline in Aseprite, and generate normals in one pilot check:
     `python3 tools/process_character_strip.py --input docs/art/raw/<char>_<DIR>_2x4.jpg --archetype studio_64 --tag <cycle> --palette data/palettes/<act>.json --output assets/sprites/<char>_<cycle>_<DIR>.png`
   - Visually inspect the extracted strip (`floatingFootAlert == false`, crisp alternating strides, zero mixels) before batching remaining directions.
4. **Batch Remaining Canonical Directions & Auto-Mirror Assemble:**
   - Generate remaining canonical directions (`E`, `N` for `topdown4` = 2 more calls; `S`, `E`, `NE`, `N` for `iso8` = 4 more calls; always include `BACK VIEW ONLY - ZERO eyes` on `N`/`NE`).
   - Extract each raw sheet to `docs/art/strips/<char>_<DIR>_2x4.png` (or `<char>_<DIR>_h0.png` and `<char>_<DIR>_h1.png` for `heroic_128`) with `tools/extract_nb3_strip.py`.
   - Assemble, auto-mirror (`W <- E`, `NW <- NE`, `SW <- SE`), verify Gait Physics QC, palette-snap, outline in Aseprite, and generate paired `*_n.png` normal map in one command:
     `python3 tools/process_character_strip.py --input-dir docs/art/strips --perspective topdown4 --archetype studio_64 --prefix <char> --palette data/palettes/<act>.json --output assets/sprites/<char>_walk.png`
   - Keep `--lock-head` OFF on `studio_64` / `heroic_128` for natural living-spine motion; reserve `--lock-head` for oversized hats on `chibi_32` / `cozy_48`.

### `/pixel-art-pipeline pixellab` (90-Degree Side-Profile & Non-Humanoid PixMiniMax -> Studio Finish)

Trigger this route automatically for true 90-degree side-profile walks/gallops (side-view humanoids, cavalry, mounts), quadrupeds, non-humanoid creatures, or complex multi-limb combat/attack cycles.

1. **Check PixelLab MCP availability & balance:** Call `get_balance` on the `pixellab` MCP server. If `pixellab` is disabled or has insufficient credits, stop and report the block to the user rather than generating unguided multi-frame freehand AI sheets.
2. **Lock `F0` / `ref1` on the studio style:** Generate the first-frame sprite with `image-generator` anchored to `docs/art/style-anchor.png` on solid `#FF00FF`.
   - For **looping 90-degree side-profile walks/gallops** (side-view humanoids, cavalry, mounts): pose `F0` in a strict 90-degree side profile mid-stride (or mid-gallop) with unobstructed, contrasting front/back legs (never a 3/4 front-standing pose, which causes hopping/skipping walks).
   - For **top-down non-humanoids or bespoke attacks**: pose `ref1` in the game's matching perspective (`low top-down`, `high top-down`, or `side`).
   - Downscale/snap to the target cell size (max `256x256` for `animate_image_pixminimax`) with crisp opaque alpha and baseline anchor, and save to `docs/art/raw/<asset>_f0.png`.
3. **Upload & Animate via `animate_image_pixminimax`:**
   - Call `get_upload_url`, upload `<asset>_f0.png` to obtain `upload:<id>` (always prefer `first_frame_url="upload:<id>"` over inline `first_frame_base64`, which can truncate).
   - Set `frame_count` (`N`: `4` for idle, `8` for walk/trot/gallop, multiples of `4`), `direction`, matching `view` (`side`, `low top-down`, or `high top-down`), `description` (motion only, e.g. `"side-profile marching walk cycle, alternating left and right legs"` or `"horse galloping smoothly in a loop"`), and `no_background=true`.
   - For **looping walks/gallops/idles**: launch **2 distinct seeds** with `last_frame_url="upload:<id>"` pinned to `F0`, wait via `wait_for_jobs`, fetch all `N + 1` frames (`0..N`) with `get_image(job_id)`, and evaluate both `0..N-1` and `1..N` slices across both seeds (checking alternating-leg step symmetry, floor contact stability, and loop seam) to pick the cleanest winner.
   - For **one-shot combat/attack cycles**: leave `last_frame_url` unpinned so the motion finishes in its impact or recovery pose.
   - Mirror symmetric directions horizontally cell-by-cell (`W <- E`, `NW <- NE`, `SW <- SE`) rather than paying for redundant mirror generations.
4. **Mandatory Studio Finish Chain (matches every Nano Banana asset):**
   - Stitch the selected loop frames (`N` equal-size RGBA cells) into a horizontal strip `docs/art/strips/<asset>_<cycle>_raw.png`.
   - Palette-snap onto the shared Act/game palette:
     `python3 tools/snap_palette.py --input docs/art/strips/<asset>_<cycle>_raw.png --output docs/art/strips/<asset>_<cycle>_snapped.png --palette data/palettes/<act>.json --subset all --keep-size`
   - Run the Aseprite CLI 1-px exterior outline pass via `tools/aseprite_import_strip.lua` (writing `assets/sprites/<asset>_<cycle>.png` and `.aseprite`), or copy the snapped PNG if Aseprite CLI is not installed.
   - Generate and validate the paired tangent-space normal map:
     `python3 tools/generate_normals.py --sprite assets/sprites/<asset>_<cycle>.png --cell <cell_w> && python3 tools/validate_normals.py --diffuse assets/sprites/<asset>_<cycle>.png --normal assets/sprites/<asset>_<cycle>_n.png`
   - Visually inspect the finished strip for alternating limb cycles, zero stray specks, crisp 1-px exterior outline, and clean loop wrap before committing.

### `/pixel-art-pipeline strip` (Single-Call Magenta Props, Vehicles, VFX & NB3 Recipes)

Use this for non-humanoid props, vehicles, wheeled objects, combat VFX, simple two-keyframe one-shot attacks, silhouette-locked palette swaps, 9-slice UI panels, 3-layer HUD bars, and 5-layer parallax layers (see [references/nb3-recipes.md](./references/nb3-recipes.md) for prompts and optional `gemini-api` CLI flags):

1. Build a `#FF00FF` magenta multi-frame canvas from an approved single sprite:
   `python3 tools/make_prop_strip_canvas.py --input assets/sprites/<prop>.png --output docs/art/guides/strips/<prop>_canvas.png --frames <N> --cols <C>`
2. Edit in one `image-generator` call anchored to `docs/art/style-anchor.png` with one explicit sentence per cell (`1..N`) on solid `#FF00FF` (no drop shadows, no borders, no soft alpha fade into magenta).
3. Slice, palette-snap, stamp the 1-px exterior outline in Aseprite, and build the paired normal map in one command:
   `python3 tools/process_prop_strip.py <generated.jpg> assets/sprites/<prop>.png --cols <C> --rows <R> --frames <N> --cell-w <W> --cell-h <H> --palette data/palettes/<act>.json --tag <tag> --fps <fps>`
   (For VFX sheets under `assets/fx/`, add `--align center --no-normal --fx-meta`.)
4. Visually inspect the sliced PNG to verify zero chroma-key leaks (especially on pink/purple subjects) and `100%` exterior outline coverage.

### `/pixel-art-pipeline normals` (2D Normal Maps)

Convention: **OpenGL tangent space** (`+R` right, `+G` up, `+B` viewer; neutral flat `#8080FF`).

- **Hero backdrops / arenas:** Generate a 3D-aware tangent-space normal map with `image-generator` anchored to `<arena>_bg.png` using the color-anchored OpenGL prompt in [references/nb3-recipes.md](./references/nb3-recipes.md) (`+X` warm pink, `-X` cool cyan, `+Y` mint green, `-Y` violet, `#8080FF` `+Z`), save raw to `docs/art/masters/`, then refine and grid-snap:
  `python3 tools/generate_normals.py --refine-ai docs/art/masters/<arena>_bg_n_ai.png --diffuse assets/art/<arena>_bg.png --output assets/art/<arena>_bg_n.png`
- **Multi-frame sprites, crates, props & vehicles:** Generate zero-jitter volume + luminance-bevel normals:
  `python3 tools/generate_normals.py --all-sprites`
- **Validate every normal map:** `python3 tools/validate_normals.py --all`

### `/pixel-art-pipeline check`

Run all verification checks before committing:
- `python3 tools/snap_palette.py --selftest`
- `python3 tools/ldtk_surface_plan.py --selftest`
- `python3 tools/offset_mask.py --selftest`
- `python3 tools/generate_normals.py --selftest`
- `python3 tools/validate_normals.py --selftest && python3 tools/validate_normals.py --all`
- `python3 tools/make_prop_strip_canvas.py --selftest`
- `python3 tools/slice_sprites.py --selftest`
- `python3 tools/build_mannequin_library.py --selftest`
- `python3 tools/extract_nb3_strip.py --selftest`
- `python3 tools/stabilize_strip.py --selftest`
- `python3 tools/assemble_sheet.py --selftest`
- `python3 tools/process_character_strip.py --selftest`
- Confirm `exactBlockRatio == 1.0` on snapped backdrops, `floatingFootAlert == false` and zero mixel leaks on character sheets, zero semi-transparent pixels on pixel-art sprites, and inspect real captured screenshots before sign-off.
