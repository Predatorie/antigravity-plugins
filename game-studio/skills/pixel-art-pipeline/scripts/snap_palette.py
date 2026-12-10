#!/usr/bin/env python3
"""Snap high-resolution art onto a crisp pixel grid and quantize to a shared Act palette.

Supports:
- Spatial medoid block snapping (preserves crisp mortar lines and edges without blur)
- Vectorized OKLab perceptual color matching (no scipy required)
- Optional gentle Bayer 2x2 dithering (default 0.0 for clean Starglade-style pixel cells)
- Palette extraction, auditing, and built-in --selftest
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

OUTLINE_HEX = "#1B1521"
OUTLINE_RGB = (0x1B, 0x15, 0x21)

BAYER_2X2 = np.array([[0.0, 2.0], [3.0, 1.0]], dtype=np.float32) / 4.0 - 0.5


def hex_to_rgb(code: str) -> tuple[int, int, int]:
    cleaned = code.strip().lstrip("#")
    if len(cleaned) != 6:
        raise ValueError(f"Expected 6-digit hex color, got: {code!r}")
    return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


def srgb_to_oklab(rgb_u8: np.ndarray) -> np.ndarray:
    """Convert uint8 sRGB array (..., 3) to float32 OKLab (..., 3)."""
    srgb = rgb_u8.astype(np.float32) / 255.0
    linear = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)

    r = linear[..., 0]
    g = linear[..., 1]
    b = linear[..., 2]

    l_cone = np.cbrt(np.maximum(0.0, 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b))
    m_cone = np.cbrt(np.maximum(0.0, 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b))
    s_cone = np.cbrt(np.maximum(0.0, 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b))

    l_val = 0.2104542553 * l_cone + 0.7936177850 * m_cone - 0.0040720468 * s_cone
    a_val = 1.9779984951 * l_cone - 2.4285922050 * m_cone + 0.4505937099 * s_cone
    b_val = 0.0259040371 * l_cone + 0.7827717662 * m_cone - 0.8086757660 * s_cone
    return np.stack((l_val, a_val, b_val), axis=-1)


def load_palette(palette_path: Path, subset: str = "all") -> np.ndarray:
    """Load unique RGB entries from an Act palette JSON as uint8 (N, 3)."""
    data = json.loads(palette_path.read_text(encoding="utf-8"))
    if subset == "terrain":
        raw_codes = list(data.get("terrainColors", []))
    elif subset == "characters":
        raw_codes = list(data.get("characterAndVfxColors", []))
    else:
        raw_codes = list(data.get("terrainColors", [])) + list(data.get("characterAndVfxColors", []))
        if not raw_codes:
            raw_codes = list(data.get("colors", []))

    seen: set[tuple[int, int, int]] = set()
    unique: list[tuple[int, int, int]] = []
    for code in raw_codes:
        rgb = hex_to_rgb(code)
        if rgb not in seen:
            seen.add(rgb)
            unique.append(rgb)
    if not unique:
        raise ValueError(f"Palette {palette_path} ({subset}) contains no colors.")
    return np.array(unique, dtype=np.uint8)


def snap_to_grid(arr: np.ndarray, grid_w: int, grid_h: int) -> np.ndarray:
    """Snap an HxWxC uint8 image onto grid_w x grid_h using per-cell spatial medoid.

    For each cell, picks the actual source pixel closest to the cell median so
    crisp edges and mortar lines never smear into muddy averages.
    """
    src_h, src_w, channels = arr.shape
    if src_w == grid_w and src_h == grid_h:
        return arr.copy()

    # Exact integer downscale fast path (e.g. 1280x720 -> 640x360 is exact 2x2)
    if src_w % grid_w == 0 and src_h % grid_h == 0:
        bx = src_w // grid_w
        by = src_h // grid_h
        blocks = arr.reshape(grid_h, by, grid_w, bx, channels).transpose(0, 2, 1, 3, 4)
        flat = blocks.reshape(grid_h, grid_w, by * bx, channels)
        if channels == 4:
            alpha = flat[..., 3]
            opaque_mask = alpha >= 128
            out = np.zeros((grid_h, grid_w, 4), dtype=np.uint8)
            rgb = flat[..., :3].astype(np.float32)
            # Cell is opaque if at least half its samples are opaque
            keep = opaque_mask.sum(axis=-1) >= ((by * bx) + 1) // 2
            med = np.median(rgb, axis=2, keepdims=True)
            dist = np.sum((rgb - med) ** 2, axis=-1)
            dist = np.where(opaque_mask, dist, 1e12)
            idx = np.argmin(dist, axis=-1)
            gy_idx, gx_idx = np.indices((grid_h, grid_w))
            chosen = flat[gy_idx, gx_idx, idx, :3]
            out[keep, :3] = chosen[keep]
            out[keep, 3] = 255
            return out

        rgb = flat.astype(np.float32)
        med = np.median(rgb, axis=2, keepdims=True)
        dist = np.sum((rgb - med) ** 2, axis=-1)
        idx = np.argmin(dist, axis=-1)
        gy_idx, gx_idx = np.indices((grid_h, grid_w))
        return flat[gy_idx, gx_idx, idx]

    # Non-integer source (e.g., 2720x1530 -> 640x360): sample cell windows
    out = np.zeros((grid_h, grid_w, channels), dtype=np.uint8)
    xs = np.linspace(0, src_w, grid_w + 1).astype(np.int32)
    ys = np.linspace(0, src_h, grid_h + 1).astype(np.int32)
    for gy in range(grid_h):
        y0, y1 = int(ys[gy]), max(int(ys[gy]) + 1, int(ys[gy + 1]))
        for gx in range(grid_w):
            x0, x1 = int(xs[gx]), max(int(xs[gx]) + 1, int(xs[gx + 1]))
            cell = arr[y0:y1, x0:x1].reshape(-1, channels)
            if channels == 4:
                opaque = cell[cell[:, 3] >= 128]
                if len(opaque) * 2 < len(cell):
                    continue
                rgb = opaque[:, :3].astype(np.float32)
                med = np.median(rgb, axis=0)
                best = int(np.argmin(np.sum((rgb - med) ** 2, axis=1)))
                out[gy, gx, :3] = opaque[best, :3]
                out[gy, gx, 3] = 255
            else:
                rgb = cell.astype(np.float32)
                med = np.median(rgb, axis=0)
                best = int(np.argmin(np.sum((rgb - med) ** 2, axis=1)))
                out[gy, gx] = cell[best]
    return out


def quantize_to_palette(
    arr: np.ndarray,
    palette_rgb: np.ndarray,
    dither_strength: float = 0.0,
    preserve_outline: bool = True,
) -> np.ndarray:
    """Map every opaque pixel to its nearest OKLab palette entry."""
    h, w, channels = arr.shape
    rgb = arr[..., :3].copy()

    if dither_strength > 0.0:
        bayer = np.tile(BAYER_2X2, ((h + 1) // 2, (w + 1) // 2))[:h, :w]
        jitter = (bayer[..., None] * (dither_strength * 255.0)).astype(np.float32)
        rgb = np.clip(rgb.astype(np.float32) + jitter, 0.0, 255.0).astype(np.uint8)

    pal_lab = srgb_to_oklab(palette_rgb)  # (P, 3)
    img_lab = srgb_to_oklab(rgb).reshape(-1, 3)  # (N, 3)

    # Chunked distance computation keeps peak RAM low even on 4K inputs
    n_px = img_lab.shape[0]
    best_idx = np.empty(n_px, dtype=np.int32)
    chunk = 65536
    # Weight L slightly higher (1.35) so pixel value ramps stay faithful to art-bible luminance bands
    weights = np.array([1.35, 1.0, 1.0], dtype=np.float32)
    pal_w = pal_lab * weights
    pal_norm = np.sum(pal_w * pal_w, axis=1)  # (P,)

    for start in range(0, n_px, chunk):
        end = min(n_px, start + chunk)
        sub = img_lab[start:end] * weights
        # ||a - b||^2 = ||a||^2 + ||b||^2 - 2 a.b
        dots = sub @ pal_w.T
        dists = pal_norm[None, :] - 2.0 * dots
        best_idx[start:end] = np.argmin(dists, axis=1)

    mapped_rgb = palette_rgb[best_idx].reshape(h, w, 3)

    if preserve_outline:
        is_outline = (
            (arr[..., 0] == OUTLINE_RGB[0])
            & (arr[..., 1] == OUTLINE_RGB[1])
            & (arr[..., 2] == OUTLINE_RGB[2])
        )
        mapped_rgb[is_outline] = OUTLINE_RGB

    if channels == 4:
        alpha = np.where(arr[..., 3] >= 128, 255, 0).astype(np.uint8)
        out = np.zeros((h, w, 4), dtype=np.uint8)
        opaque = alpha == 255
        out[opaque, :3] = mapped_rgb[opaque]
        out[opaque, 3] = 255
        return out
    return mapped_rgb


def upscale_nearest(arr: np.ndarray, scale: int) -> np.ndarray:
    if scale <= 1:
        return arr
    return np.repeat(np.repeat(arr, scale, axis=0), scale, axis=1)


def audit_image(path: Path, block_size: int = 2) -> dict[str, Any]:
    im = Image.open(path)
    arr = np.array(im)
    has_alpha = arr.ndim == 3 and arr.shape[2] == 4
    rgb = arr[..., :3]
    if has_alpha:
        mask = arr[..., 3] >= 128
        active_rgb = rgb[mask]
    else:
        active_rgb = rgb.reshape(-1, 3)

    packed = (
        (active_rgb[:, 0].astype(np.uint32) << 16)
        | (active_rgb[:, 1].astype(np.uint32) << 8)
        | active_rgb[:, 2].astype(np.uint32)
    )
    unique_colors = int(np.unique(packed).size)

    # Check exact block_size x block_size pixel-grid alignment
    h, w = arr.shape[:2]
    block_ratio = 0.0
    if block_size > 1 and h % block_size == 0 and w % block_size == 0:
        blocks = arr.reshape(h // block_size, block_size, w // block_size, block_size, -1)
        ref = blocks[:, 0:1, :, 0:1, :]
        same = np.all(blocks == ref, axis=(1, 3, 4))
        block_ratio = float(np.mean(same))

    # Perceived luminance (Rec.709) and HSV saturation on active pixels
    rf = active_rgb[:, 0].astype(np.float32) / 255.0
    gf = active_rgb[:, 1].astype(np.float32) / 255.0
    bf = active_rgb[:, 2].astype(np.float32) / 255.0
    lum = 0.2126 * rf + 0.7152 * gf + 0.0722 * bf
    cmax = np.maximum(np.maximum(rf, gf), bf)
    cmin = np.minimum(np.minimum(rf, gf), bf)
    sat = np.where(cmax > 1e-6, (cmax - cmin) / np.maximum(cmax, 1e-6), 0.0)

    return {
        "path": str(path),
        "width": w,
        "height": h,
        "mode": im.mode,
        "uniqueColors": unique_colors,
        "blockSize": block_size,
        "exactBlockRatio": round(block_ratio, 4),
        "luminanceP10": round(float(np.percentile(lum, 10)), 3),
        "luminanceMedian": round(float(np.median(lum)), 3),
        "luminanceP90": round(float(np.percentile(lum, 90)), 3),
        "saturationMedian": round(float(np.median(sat)), 3),
        "saturationP90": round(float(np.percentile(sat, 90)), 3),
    }


def extract_palette_from_image(
    src_path: Path,
    count: int,
    anchor_hexes: list[str],
    max_saturation: float | None = None,
) -> list[str]:
    """Extract a clean median-cut palette from src_path merged with required anchor swatches."""
    im = Image.open(src_path).convert("RGB")
    quant_count = max(1, count - len(anchor_hexes))
    q = im.quantize(colors=quant_count, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    raw_pal = q.getpalette()[: quant_count * 3]

    colors: list[tuple[int, int, int]] = []
    seen: set[tuple[int, int, int]] = set()

    for code in anchor_hexes:
        rgb = hex_to_rgb(code)
        if rgb not in seen:
            seen.add(rgb)
            colors.append(rgb)

    for i in range(0, len(raw_pal), 3):
        r, g, b = raw_pal[i], raw_pal[i + 1], raw_pal[i + 2]
        if max_saturation is not None:
            rf, gf, bf = r / 255.0, g / 255.0, b / 255.0
            cmax = max(rf, gf, bf)
            cmin = min(rf, gf, bf)
            sat = (cmax - cmin) / cmax if cmax > 1e-6 else 0.0
            if sat > max_saturation:
                gray = 0.2126 * rf + 0.7152 * gf + 0.0722 * bf
                blend = max_saturation / sat
                r = int(round(np.clip((gray + (rf - gray) * blend) * 255.0, 0, 255)))
                g = int(round(np.clip((gray + (gf - gray) * blend) * 255.0, 0, 255)))
                b = int(round(np.clip((gray + (bf - gray) * blend) * 255.0, 0, 255)))
        rgb = (r, g, b)
        if rgb not in seen:
            seen.add(rgb)
            colors.append(rgb)

    colors.sort(key=lambda c: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2])
    return [rgb_to_hex(c) for c in colors]


def process_image(
    src_path: Path,
    out_path: Path,
    palette_path: Path,
    grid_w: int,
    grid_h: int,
    scale: int,
    subset: str,
    dither: float,
    keep_size: bool,
) -> dict[str, Any]:
    im = Image.open(src_path)
    has_alpha = im.mode in ("RGBA", "LA") or ("transparency" in im.info)
    arr = np.array(im.convert("RGBA" if has_alpha else "RGB"))
    palette = load_palette(palette_path, subset=subset)

    if keep_size:
        snapped = arr
        final_scale = 1
    else:
        snapped = snap_to_grid(arr, grid_w, grid_h)
        final_scale = scale

    quantized = quantize_to_palette(snapped, palette, dither_strength=dither, preserve_outline=True)
    result = upscale_nearest(quantized, final_scale)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(result, mode="RGBA" if has_alpha else "RGB").save(out_path, "PNG", optimize=True)
    return audit_image(out_path, block_size=max(1, final_scale))


def run_selftest() -> None:
    """Verify grid snapping, OKLab quantization, alpha preservation, and idempotency."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        pal_path = tmp / "test_pal.json"
        pal_path.write_text(
            json.dumps(
                {
                    "terrainColors": ["#2B2436", "#5C5346", "#6E7378", "#8C744A", "#F2C14E"],
                    "characterAndVfxColors": ["#1B1521", "#D9383A", "#F7F1E3"],
                }
            ),
            encoding="utf-8",
        )

        # 1. Synthetic noisy 64x36 RGB image -> snap to 32x18 -> upscale 2x back to 64x36
        rng = np.random.default_rng(42)
        noisy = rng.integers(30, 220, size=(36, 64, 3), dtype=np.uint8)
        src_rgb = tmp / "noisy.png"
        out_rgb = tmp / "snapped.png"
        Image.fromarray(noisy, mode="RGB").save(src_rgb)

        report = process_image(src_rgb, out_rgb, pal_path, 32, 18, 2, "terrain", 0.0, False)
        assert report["width"] == 64 and report["height"] == 36, f"Bad dims: {report}"
        assert report["uniqueColors"] <= 5, f"Color count exceeded palette: {report}"
        assert report["exactBlockRatio"] == 1.0, f"Expected 100% 2x2 blocks, got {report}"

        # 2. Idempotency: re-snapping an already snapped image produces byte-identical pixels
        out_rgb2 = tmp / "snapped2.png"
        process_image(out_rgb, out_rgb2, pal_path, 32, 18, 2, "terrain", 0.0, False)
        a1 = np.array(Image.open(out_rgb))
        a2 = np.array(Image.open(out_rgb2))
        assert np.array_equal(a1, a2), "Re-snapping was not idempotent!"

        # 3. RGBA alpha & outline preservation test
        sprite = np.zeros((16, 16, 4), dtype=np.uint8)
        sprite[2:14, 2:14] = (0x1B, 0x15, 0x21, 255)
        sprite[3:13, 3:13] = (210, 50, 55, 255)  # Close to #D9383A
        src_rgba = tmp / "sprite.png"
        out_rgba = tmp / "sprite_out.png"
        Image.fromarray(sprite, mode="RGBA").save(src_rgba)

        process_image(src_rgba, out_rgba, pal_path, 16, 16, 1, "all", 0.0, True)
        res = np.array(Image.open(out_rgba))
        assert res[0, 0, 3] == 0, "Transparent corner became opaque!"
        assert tuple(res[2, 2]) == (0x1B, 0x15, 0x21, 255), f"Outline shifted: {res[2, 2]}"
        assert tuple(res[5, 5]) == (0xD9, 0x38, 0x3A, 255), f"Crimson did not match: {res[5, 5]}"

    print("SNAP_PALETTE_SELFTEST_OK")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pixel-grid snap and shared Act palette quantizer.")
    parser.add_argument("--input", type=Path, help="Source PNG path.")
    parser.add_argument("--output", type=Path, help="Output PNG path.")
    parser.add_argument("--palette", type=Path, help="Act palette JSON path.")
    parser.add_argument("--grid-w", type=int, default=640, help="Logical pixel-grid width (default 640).")
    parser.add_argument("--grid-h", type=int, default=360, help="Logical pixel-grid height (default 360).")
    parser.add_argument("--scale", type=int, default=2, help="Integer nearest-neighbor output scale (default 2).")
    parser.add_argument("--subset", choices=("all", "terrain", "characters"), default="all")
    parser.add_argument("--dither", type=float, default=0.0, help="Optional Bayer 2x2 dither strength (0.0-0.15).")
    parser.add_argument("--keep-size", action="store_true", help="Quantize at native size without grid resizing.")
    parser.add_argument("--audit", type=Path, help="Audit a PNG's color count, block alignment, and luminance.")
    parser.add_argument("--block-size", type=int, default=2, help="Block size for --audit check.")
    parser.add_argument("--selftest", action="store_true", help="Run built-in unit tests.")
    args = parser.parse_args()

    if args.selftest:
        run_selftest()
        return

    if args.audit:
        report = audit_image(args.audit, block_size=args.block_size)
        print(json.dumps(report, indent=2))
        return

    if not (args.input and args.output and args.palette):
        parser.error("--input, --output, and --palette are required unless --selftest or --audit is set.")

    report = process_image(
        args.input,
        args.output,
        args.palette,
        args.grid_w,
        args.grid_h,
        args.scale,
        args.subset,
        args.dither,
        args.keep_size,
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
