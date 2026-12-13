#!/usr/bin/env python3
"""Generate and refine pixel-aligned OpenGL tangent-space normal maps (*_n.png).

Convention: OpenGL tangent-space normal maps:
  R = 0.5 + 0.5 * nx   (+X right)
  G = 0.5 + 0.5 * ny   (+Y up, opposite screen-down)
  B = 0.5 + 0.5 * nz   (+Z out toward viewer)
  Neutral flat normal = (128, 128, 255) = #8080FF.

Modes:
  1. Sprite/prop volume normalizer (--sprite): combines per-frame silhouette pillow/cylinder
     curvature with luminance bevel relief, preserving exact alpha mask and crisp pixel edges.
  2. AI normal refiner (--refine-ai): snaps a Nano Banana normal map to exact 640x360 pixel
     blocks, blends subtle diffuse micro-relief, and unit-normalizes every normal vector.
  3. Batch mode (--all-sprites): generates *_n.png for all sprite sheets under assets/sprites/.
"""

from __future__ import annotations

import argparse
import json
import tempfile
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

NEUTRAL_RGB = (128, 128, 255)
OUTLINE_RGB = (0x1B, 0x15, 0x21)


def compute_luminance(rgb_u8: np.ndarray) -> np.ndarray:
    rf = rgb_u8[..., 0].astype(np.float32) / 255.0
    gf = rgb_u8[..., 1].astype(np.float32) / 255.0
    bf = rgb_u8[..., 2].astype(np.float32) / 255.0
    return 0.2126 * rf + 0.7152 * gf + 0.0722 * bf


def sobel_gradients(height: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Compute screen-space dH/dx (+right) and dH/dy (+down) via 3x3 Sobel."""
    p = np.pad(height, 1, mode="edge")
    gx = (
        (p[0:-2, 2:] + 2.0 * p[1:-1, 2:] + p[2:, 2:])
        - (p[0:-2, 0:-2] + 2.0 * p[1:-1, 0:-2] + p[2:, 0:-2])
    ) / 8.0
    gy = (
        (p[2:, 0:-2] + 2.0 * p[2:, 1:-1] + p[2:, 2:])
        - (p[0:-2, 0:-2] + 2.0 * p[0:-2, 1:-1] + p[0:-2, 2:])
    ) / 8.0
    return gx, gy


def silhouette_distance_field(mask: np.ndarray) -> np.ndarray:
    """Fast Chamfer distance transform inside opaque mask (no scipy needed)."""
    h, w = mask.shape
    dist = np.where(mask, 1e6, 0.0).astype(np.float32)

    # Forward pass
    for y in range(h):
        for x in range(w):
            if not mask[y, x]:
                continue
            d = dist[y, x]
            if y > 0:
                d = min(d, dist[y - 1, x] + 1.0)
                if x > 0:
                    d = min(d, dist[y - 1, x - 1] + 1.414)
                if x + 1 < w:
                    d = min(d, dist[y - 1, x + 1] + 1.414)
            if x > 0:
                d = min(d, dist[y, x - 1] + 1.0)
            dist[y, x] = d

    # Backward pass
    for y in range(h - 1, -1, -1):
        for x in range(w - 1, -1, -1):
            if not mask[y, x]:
                continue
            d = dist[y, x]
            if y + 1 < h:
                d = min(d, dist[y + 1, x] + 1.0)
                if x + 1 < w:
                    d = min(d, dist[y + 1, x + 1] + 1.414)
                if x > 0:
                    d = min(d, dist[y + 1, x - 1] + 1.414)
            if x + 1 < w:
                d = min(d, dist[y, x + 1] + 1.0)
            dist[y, x] = d

    return dist


def pack_normals(nx: np.ndarray, ny: np.ndarray, nz: np.ndarray) -> np.ndarray:
    """Unit-normalize (nx, ny, nz) and pack to uint8 RGB OpenGL normal map."""
    nz = np.maximum(nz, 0.15)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    length = np.maximum(length, 1e-6)
    nx = nx / length
    ny = ny / length
    nz = nz / length

    r = np.clip(np.round((nx * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)
    g = np.clip(np.round((ny * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)
    b = np.clip(np.round((nz * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)
    return np.stack((r, g, b), axis=-1)


def generate_sprite_frame_normal(
    frame_rgba: np.ndarray,
    bevel_strength: float = 1.6,
    volume_strength: float = 0.85,
) -> np.ndarray:
    """Build a crisp 3D-rounded + luminance-beveled normal map for a single RGBA sprite frame."""
    h, w, _ = frame_rgba.shape
    alpha = frame_rgba[..., 3]
    opaque = alpha >= 128

    if not np.any(opaque):
        out = np.zeros((h, w, 4), dtype=np.uint8)
        out[..., :3] = NEUTRAL_RGB
        return out

    # 1. Macro volume dome from normalized distance to silhouette edge
    dist = silhouette_distance_field(opaque)
    max_d = max(3.0, float(np.percentile(dist[opaque], 95)))
    # Smooth convex pillow profile: sqrt(1 - (1 - d/R)^2) capped smoothly
    norm_d = np.clip(dist / max_d, 0.0, 1.0)
    dome_h = np.sqrt(np.maximum(0.0, 1.0 - (1.0 - norm_d) ** 2))
    vol_gx, vol_gy = sobel_gradients(dome_h)

    # 2. Micro detail relief from interior luminance (exclude outline ink so outlines don't carve trenches)
    lum = compute_luminance(frame_rgba[..., :3])
    is_outline = (
        opaque
        & (frame_rgba[..., 0] == OUTLINE_RGB[0])
        & (frame_rgba[..., 1] == OUTLINE_RGB[1])
        & (frame_rgba[..., 2] == OUTLINE_RGB[2])
    )
    # Fill outline pixels with local neighborhood median luminance so bevels stay clean
    interior = opaque & (~is_outline)
    if np.any(interior):
        med_lum = float(np.median(lum[interior]))
    else:
        med_lum = 0.5
    clean_lum = np.where(interior, lum, med_lum)
    lum_gx, lum_gy = sobel_gradients(clean_lum)

    # In tangent space: surface slope (+dH/dx) tilts normal (-nx); screen-down (+dH/dy) tilts normal (+ny in +Y-up!)
    nx = -(vol_gx * volume_strength + lum_gx * bevel_strength)
    ny = (vol_gy * volume_strength + lum_gy * bevel_strength)
    nz = np.ones_like(nx, dtype=np.float32)

    # Keep outline ink slightly gentler so silhouette rim catches light cleanly without noise
    nx = np.where(is_outline, nx * 0.45, nx)
    ny = np.where(is_outline, ny * 0.45, ny)

    packed_rgb = pack_normals(nx, ny, nz)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = NEUTRAL_RGB
    out[opaque, :3] = packed_rgb[opaque]
    out[opaque, 3] = 255
    return out


def _infer_meta_cell_size(src_path: Path, width: int, height: int) -> tuple[int, int] | None:
    """Read sibling <stem>.meta.json cellSize ([cw, ch]) for multi-row character sheets."""
    meta_path = src_path.with_suffix(".meta.json")
    if not meta_path.is_file():
        return None
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    cell_size = meta.get("cellSize")
    if (
        isinstance(cell_size, list)
        and len(cell_size) == 2
        and all(isinstance(v, int) and v > 0 for v in cell_size)
    ):
        cw, ch = cell_size
        if width % cw == 0 and height % ch == 0:
            return cw, ch
    return None


def generate_sprite_sheet_normal(src_path: Path, out_path: Path, cell_px: int | None = None) -> None:
    with Image.open(src_path) as im:
        arr = np.array(im.convert("RGBA"))
    h, w, _ = arr.shape
    meta_cell = _infer_meta_cell_size(src_path, w, h) if cell_px is None else None
    if meta_cell is not None:
        frame_w, frame_h = meta_cell
    else:
        frame_w = cell_px if cell_px else h
        if frame_w <= 0 or w % frame_w != 0:
            frame_w = w
        frame_h = cell_px if (cell_px and cell_px > 0 and h % cell_px == 0) else h
    n_cols = w // frame_w
    n_rows = h // frame_h

    out = np.zeros_like(arr)
    for r in range(n_rows):
        y0 = r * frame_h
        y1 = y0 + frame_h
        for c in range(n_cols):
            x0 = c * frame_w
            x1 = x0 + frame_w
            out[y0:y1, x0:x1] = generate_sprite_frame_normal(arr[y0:y1, x0:x1])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out, mode="RGBA").save(out_path, "PNG", optimize=True)


def refine_ai_arena_normal(
    ai_normal_path: Path,
    diffuse_path: Path,
    out_path: Path,
    grid_w: int = 640,
    grid_h: int = 360,
    scale: int = 2,
    micro_detail: float = 0.35,
) -> None:
    """Snap a Nano Banana arena normal map to the pixel grid, blend micro-bevel relief, and unit-normalize."""
    with Image.open(ai_normal_path) as raw_ai:
        ai_im = raw_ai.convert("RGB").resize((grid_w, grid_h), Image.Resampling.BILINEAR)
        ai_arr = np.array(ai_im).astype(np.float32) / 255.0
    nx = ai_arr[..., 0] * 2.0 - 1.0
    ny = ai_arr[..., 1] * 2.0 - 1.0
    nz = np.maximum(ai_arr[..., 2] * 2.0 - 1.0, 0.25)

    if diffuse_path.exists() and micro_detail > 0.0:
        with Image.open(diffuse_path) as raw_diff:
            diff_im = raw_diff.convert("RGB").resize((grid_w, grid_h), Image.Resampling.NEAREST)
            lum = compute_luminance(np.array(diff_im))
        gx, gy = sobel_gradients(lum)
        nx = nx - gx * micro_detail
        ny = ny + gy * micro_detail

    packed = pack_normals(nx, ny, nz)
    if scale > 1:
        packed = np.repeat(np.repeat(packed, scale, axis=0), scale, axis=1)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(packed, mode="RGB").save(out_path, "PNG", optimize=True)


def generate_arena_normal_from_diffuse(
    diffuse_path: Path,
    out_path: Path,
    grid_w: int = 640,
    grid_h: int = 360,
    scale: int = 2,
    strength: float = 2.2,
) -> None:
    """Fallback procedural arena normal map from diffuse height gradients."""
    with Image.open(diffuse_path) as raw_diff:
        diff_im = raw_diff.convert("RGB").resize((grid_w, grid_h), Image.Resampling.NEAREST)
        lum = compute_luminance(np.array(diff_im))
    gx, gy = sobel_gradients(lum)
    nx = -gx * strength
    ny = gy * strength
    nz = np.ones_like(nx, dtype=np.float32)
    packed = pack_normals(nx, ny, nz)
    if scale > 1:
        packed = np.repeat(np.repeat(packed, scale, axis=0), scale, axis=1)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(packed, mode="RGB").save(out_path, "PNG", optimize=True)


def run_selftest() -> None:
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        # Create a 2-frame 32x16 test sprite with an outlined circle
        arr = np.zeros((16, 32, 4), dtype=np.uint8)
        yy, xx = np.ogrid[:16, :16]
        r2 = (xx - 8) ** 2 + (yy - 8) ** 2
        for f in range(2):
            sub = arr[:, f * 16 : (f + 1) * 16]
            sub[r2 <= 36] = (0x1B, 0x15, 0x21, 255)
            sub[r2 <= 25] = (220, 180, 90, 255)
        src = tmp / "test_sprite.png"
        out = tmp / "test_sprite_n.png"
        Image.fromarray(arr, mode="RGBA").save(src)

        generate_sprite_sheet_normal(src, out, cell_px=16)
        with Image.open(out) as out_im:
            res = np.array(out_im)
        assert res.shape == (16, 32, 4)
        # Alpha matches exactly
        assert np.array_equal(res[..., 3] > 0, arr[..., 3] > 0), "Alpha mismatch!"
        # Left edge of circle points left (R < 128); right edge points right (R > 128)
        assert res[8, 4, 0] < 120, f"Expected left-facing normal on left side, got R={res[8, 4, 0]}"
        assert res[8, 12, 0] > 136, f"Expected right-facing normal on right side, got R={res[8, 12, 0]}"
        # Top edge points up (+Y -> G > 128); bottom edge points down (G < 128)
        assert res[4, 8, 1] > 136, f"Expected up-facing normal on top edge, got G={res[4, 8, 1]}"
        assert res[12, 8, 1] < 120, f"Expected down-facing normal on bottom edge, got G={res[12, 8, 1]}"

        # Multi-row 2x2 grid (32x32) auto-detected via sidecar .meta.json when cell_px=None
        grid = np.vstack([arr, arr])
        grid_src = tmp / "test_grid.png"
        grid_meta = tmp / "test_grid.meta.json"
        grid_out = tmp / "test_grid_n.png"
        Image.fromarray(grid, mode="RGBA").save(grid_src)
        grid_meta.write_text(json.dumps({"cellSize": [16, 16]}), encoding="utf-8")
        generate_sprite_sheet_normal(grid_src, grid_out, cell_px=None)
        with Image.open(grid_out) as grid_im:
            grid_res = np.array(grid_im)
        assert grid_res.shape == (32, 32, 4)
        assert np.array_equal(grid_res[:16], grid_res[16:]), "Multi-row cells should produce identical domes"
    print("GENERATE_NORMALS_SELFTEST_OK")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate or refine pixel-aligned tangent-space normal maps.")
    parser.add_argument("--sprite", type=Path, help="Input RGBA sprite/strip PNG.")
    parser.add_argument("--refine-ai", type=Path, help="AI-generated normal map PNG to snap and normalize.")
    parser.add_argument("--diffuse", type=Path, help="Matching diffuse PNG (for --refine-ai or --arena-fallback).")
    parser.add_argument("--arena-fallback", action="store_true", help="Generate arena normal map from --diffuse.")
    parser.add_argument("--output", type=Path, help="Output *_n.png path.")
    parser.add_argument("--cell", type=int, default=None, help="Optional square cell size in px (defaults to sidecar .meta.json cellSize or image height).")
    parser.add_argument("--all-sprites", action="store_true", help="Generate *_n.png for all diffuse PNGs in assets/sprites/.")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        run_selftest()
        return

    if args.all_sprites:
        sprites_dir = Path("assets/sprites")
        count = 0
        for png in sorted(sprites_dir.glob("*.png")):
            if png.stem.endswith("_n"):
                continue
            out = png.with_name(f"{png.stem}_n.png")
            generate_sprite_sheet_normal(png, out, cell_px=args.cell)
            count += 1
        print(f"Generated {count} sprite normal maps in {sprites_dir}")
        return

    if args.refine_ai:
        if not (args.diffuse and args.output):
            parser.error("--refine-ai requires --diffuse and --output.")
        refine_ai_arena_normal(args.refine_ai, args.diffuse, args.output)
        print(f"Refined AI normal map -> {args.output}")
        return

    if args.arena_fallback:
        if not (args.diffuse and args.output):
            parser.error("--arena-fallback requires --diffuse and --output.")
        generate_arena_normal_from_diffuse(args.diffuse, args.output)
        print(f"Generated arena normal map -> {args.output}")
        return

    if args.sprite:
        out = args.output or args.sprite.with_name(f"{args.sprite.stem}_n.png")
        generate_sprite_sheet_normal(args.sprite, out, cell_px=args.cell)
        print(f"Generated sprite normal map -> {out}")
        return

    parser.error("Provide --sprite, --refine-ai, --arena-fallback, --all-sprites, or --selftest.")


if __name__ == "__main__":
    main()
