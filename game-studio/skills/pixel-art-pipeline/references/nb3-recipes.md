# Nano Banana 3 (NB3) Pixel-Art Recipes

Use these recipes alongside `docs/art/style-anchor.png` for pixel-art tasks outside standard LDtk arenas (`/pixel-art-pipeline arena`) and 2-Bone IK humanoid walk/run cycles (`/pixel-art-pipeline character`). Every recipe works with Antigravity's built-in `image-generator` by default and includes optional `gemini-api image` (`v0.7.0+`) CLI flags when installed for scripted batches.

Always run finished sprites through the Studio Finish chain: `tools/snap_palette.py`, Aseprite 1-px exterior outline (`tools/aseprite_import_strip.lua`), and `tools/generate_normals.py` + `tools/validate_normals.py`.

---

## 1. Two-Keyframe Combat & Action In-Betweens (Zero PixelLab Cost)

Use this for bespoke one-shot melee swings, casts, chest opens, lever pulls, or recoils before spending PixelLab credits:

1. **Keyframe A (Ready):** Lock the character/prop pose at `1:1 1K` on solid `#FF00FF` (or transparent via `gemini-api`), anchored to `docs/art/style-anchor.png`.
2. **Keyframe B (Impact / End):** Pass Keyframe A as input and generate the end pose at the exact same scale and foot baseline (`"same character, exact scale, identical foot baseline, zero camera shift"`).
3. **4 In-Betweens (`1x4`, `4:1 2K`):** Pass **both** Keyframe A (`Image 1`) and Keyframe B (`Image 2`) into one `4:1 2K` call:
   - Prompt: `"1x4 horizontal sprite strip of 4 evenly spaced intermediate frames transitioning smoothly from Image 1 to Image 2 (frame 1 anticipation, frame 2 motion start, frame 3 peak smear arc, frame 4 follow-through). Crisp uniform square pixel grid, no anti-aliasing, matching height and foot baseline, generous padding, no borders or labels, flat #FF00FF background."`
   - Combine Keyframe A + 4 extracted intermediates + Keyframe B for a crisp 6-frame action strip, then run `tools/process_prop_strip.py` (or `snap_palette.py` + Aseprite outline + `generate_normals.py`).

---

## 2. Color-Anchored OpenGL Normal Prompts & Multi-Map Packs

When generating AI normal maps for hero backdrops/arenas (before `tools/generate_normals.py --refine-ai`), explicitly anchor the OpenGL tangent-space (`+Y up`) slope colors so NB3 never guesses inverted green channels:

- **Color Anchor Block:**
  `"OpenGL tangent-space normal map (+Y up) on flat neutral #8080FF background matching the exact silhouette and pixel grid of Image 1: right-facing slopes (+X) warm pink, left-facing slopes (-X) cool cyan, upward-facing slopes (+Y) mint green, downward-facing slopes (-Y) violet, flat front faces (+Z) neutral #8080FF. Zero lighting, zero shadows, crisp uniform pixel blocks."`
- **Paired Emissive / Roughness Maps:** Pin the finalized diffuse sprite/tile and request an emissive mask (`"pure #000000 black everywhere except glowing runes/torches/eyes matching Image 1 pixel-for-pixel"`) or grayscale roughness map (`"black for wet puddles/metal sheen, mid-gray for dry stone, matching Image 1 pixel-for-pixel"`).
- **DirectX / Unreal Engine Conversion:** Invert only the green channel (`255 - G`) if exporting a normal map to DirectX (`-Y up`). MonoGame (`world_lit2d.fx`) and Redot/Godot use OpenGL (`+Y up`) natively.

---

## 3. Seamless Tile Roll-and-Mask & 16-Tile Dual-Grid Autotiles

Use this for scrolling/tiled maps where LDtk single-screen arenas do not apply:

### A. Wrap-Seamless Ground / Wall Tile (`tools/offset_mask.py`)
1. Generate a `1:1` full-bleed tile under `"strictly 90-degree orthographic top-down view, even diffuse overhead lighting, no cast shadows, no border or frame, crisp uniform square pixel grid"`, anchored to `docs/art/style-anchor.png`.
2. Roll the tile by `(H/2, W/2)` and generate its lossless RGB `14%` cross seam mask:
   `python3 tools/offset_mask.py --input docs/art/raw/<tile>.png --rolled-out docs/art/raw/<tile>_rolled.png --mask-out docs/art/raw/<tile>_mask.png`
3. Heal only the center cross seam (with `gemini-api image "Heal only the masked center cross seam so textures wrap seamlessly, matching the surrounding crisp uniform square pixel grid and even diffuse overhead lighting, no borders" -i docs/art/raw/<tile>_rolled.png --mask docs/art/raw/<tile>_mask.png --output-mime-type image/png --thinking-level minimal --out docs/art/raw/<tile>_healed.png` — omit `--image-size` and `--aspect-ratio` to lock exact input dimensions — or inpaint the masked cross in your editor).
4. Optionally restore original alignment (`python3 tools/offset_mask.py --unroll --input docs/art/raw/<tile>_healed.png --output docs/art/raw/<tile>_seamless.png`), snap onto the shared Act palette with `tools/snap_palette.py`, and generate paired normals.

### B. 16-Tile `4x4` Dual-Grid Autotile Sheet
- Create or attach a `4x4` color-coded Dual-Grid corner template (`16` combinations of terrain A vs terrain B meeting strictly at `50%` edge midpoints).
- Generate at `1:1 2K` (`512x512` cells) or `1:1 1K` (`256x256` cells) with `"4x4 grid of 16 seamless pixel-art transition tiles matching the exact terrain boundaries of Image 1, uniform brightness across every tile, no grid lines, no labels"`, then snap to the target tile grid with `tools/snap_palette.py`.

---

## 4. Silhouette-Locked Palette Swaps & Smooth-to-Pixel Demakes

- **Faction / Enemy Tier Palette Swaps:** Attach the approved base sprite (`Image 1`) and specify exact base + highlight hex ramps:
  `"Recolor Image 1 into <faction> colors (armor #2B2D3A / #5C6278, cloak #9E1B32 / #E03C52, trim #D4A238) without moving or redrawing any outline pixel or changing pose or proportions. Keep the pixel grid, silhouette, and transparency locked."`
- **Smooth-to-Pixel Demake:** Attach a clean concept/prop render and prompt `"Convert Image 1 into 16-bit pixel art with a crisp uniform square pixel grid, cluster shading, single-pixel dark outline, no anti-aliasing, and limited palette matching docs/art/style-anchor.png."` Then snap via `tools/snap_palette.py`.

---

## 5. Pixel-Art 9-Slice UI Frames, 3-Layer HUD Bars & 5-Layer Parallax

- **9-Slice UI Panels (for `docs/theme.md` UI kit):** Generate at `1:1 1K` with `"pixel-art 9-slice UI frame matching docs/art/style-anchor.png; confine all corner ornaments strictly inside the outer 22% corners, keep horizontal and vertical rails straight and ornament-free so they tile cleanly, leave the center empty with flat uniform #<HEX> fill, no center crest, no soft glow, crisp uniform pixel grid."`
- **3-Layer Aligned HUD Bar (`4:1`):** Request 3 identically aligned layers (`no re-centering`): `layer 1` empty trough/backing, `layer 2` full clippable fill bar, `layer 3` hollow foreground frame with transparent interior window.
- **5-Layer Aligned Parallax Backdrop (`16:9`):** Request 5 layers at identical canvas dimensions (`no re-centering or zooming`): `layer 1` opaque sky/horizon, `layers 2-5` transparent mid/foreground planes (`far silhouettes`, `midground architecture/trees`, `near ground`, `foreground framing`). Snap every layer onto the game's logical pixel grid and shared palette.

---

## 6. Optional `gemini-api` CLI (`v0.7.0+`) Flags

Antigravity's built-in `image-generator` covers interactive NB3 work without separate API billing. Install `gemini-api` (`gemini-api-cli` skill) only when you want scripted shell batches, native alpha output, or `--mask` inpainting:

- **Native RGBA without `#FF00FF` keying** (ideal for magenta/pink sprites): `--background transparent --output-mime-type image/png`
- **Lossless RGB before snapping** (zero JPEG bleed): `--output-mime-type image/png`
- **Exact integer pixel canvas** (omit `--aspect-ratio` when passing `WxH`): `--image-size 2560x1440` (`8x` of `320x180`, `4x` of `640x360`) or `--image-size 4096x1024` (`1x4` strip)
- **Thinking budget:** `--thinking-level minimal` for single sprites, palette swaps, and seam heals; `--thinking-level high` for swatch-locked palettes, 4x4 autotiles, and multi-layer packs
- **Multi-image single-call output:** `--out ./dir/layer.png` emits numbered aligned PNGs (`layer-1.png..layer-N.png`) in one call (3-layer HUD bar, 5-layer parallax, 4-map albedo+normal+specular+emissive)
- **Seam inpainting:** `-i tile_rolled.png --mask tile_mask.png` (keep `--image-size` and `--aspect-ratio` omitted to preserve exact tile dimensions)
