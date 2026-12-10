#!/usr/bin/env python3
"""Build a magenta (#FF00FF) multi-frame prop/VFX editing canvas for single-call Nano Banana strips.

Implements Starglade Technique 5 ("Repeat the prop, describe each frame"):
Pastes one approved sprite N times into a uniform grid on pure chroma magenta (#FF00FF)
with crisp cell dividers and subtle frame numbers so an image-edit call animates every
frame in lockstep while keeping exact scale and identity.
"""

from __future__ import annotations

import argparse
import math
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

MAGENTA_RGB = (255, 0, 255)
GUIDE_RGB = (180, 0, 180)


def build_strip_canvas(
    src_path: Path,
    out_path: Path,
    frames: int,
    cols: int | None = None,
    cell_scale: int = 3,
    pad_px: int = 24,
    draw_guides: bool = True,
) -> tuple[int, int, int, int]:
    """Return (cols, rows, out_w, out_h)."""
    im = Image.open(src_path).convert("RGBA")
    sw, sh = im.size
    if cols is None:
        cols = math.ceil(math.sqrt(frames))
        if frames == 6:
            cols = 3
        elif frames == 8:
            cols = 4
        elif frames == 4:
            cols = 2
    rows = math.ceil(frames / cols)

    scaled_w = sw * cell_scale
    scaled_h = sh * cell_scale
    cell_w = scaled_w + (pad_px * 2)
    cell_h = scaled_h + (pad_px * 2)

    out_w = cell_w * cols
    out_h = cell_h * rows
    canvas = Image.new("RGB", (out_w, out_h), MAGENTA_RGB)
    draw = ImageDraw.Draw(canvas)

    sprite_scaled = im.resize((scaled_w, scaled_h), Image.Resampling.NEAREST)

    for idx in range(frames):
        c = idx % cols
        r = idx // cols
        x0 = c * cell_w
        y0 = r * cell_h
        canvas.paste(sprite_scaled, (x0 + pad_px, y0 + pad_px), sprite_scaled)
        if draw_guides:
            draw.rectangle([x0, y0, x0 + cell_w - 1, y0 + cell_h - 1], outline=GUIDE_RGB, width=1)
            draw.text((x0 + 6, y0 + 4), str(idx + 1), fill=(255, 255, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, "PNG")
    return cols, rows, out_w, out_h


def run_selftest() -> None:
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        src = tmp / "prop.png"
        out = tmp / "canvas.png"
        arr = np.zeros((32, 32, 4), dtype=np.uint8)
        arr[8:24, 8:24] = (200, 140, 60, 255)
        Image.fromarray(arr, mode="RGBA").save(src)

        cols, rows, w, h = build_strip_canvas(src, out, frames=6, cell_scale=2, pad_px=8)
        assert (cols, rows) == (3, 2), f"Unexpected grid: {(cols, rows)}"
        res = np.array(Image.open(out))
        assert res.shape == (h, w, 3)
        # Background inside padding should be pure magenta
        assert tuple(res[2, 20]) == MAGENTA_RGB, f"Expected magenta bg, got {res[2, 20]}"

    print("MAKE_PROP_STRIP_CANVAS_SELFTEST_OK")


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a magenta multi-frame editing canvas from one prop sprite.")
    parser.add_argument("--input", type=Path, help="Approved source sprite PNG.")
    parser.add_argument("--output", type=Path, help="Output magenta grid PNG.")
    parser.add_argument("--frames", type=int, default=6, help="Total frame count (default 6).")
    parser.add_argument("--cols", type=int, default=None, help="Optional column count.")
    parser.add_argument("--cell-scale", type=int, default=3, help="Nearest-neighbor upscale factor per cell.")
    parser.add_argument("--pad", type=int, default=24, help="Padding pixels around each scaled sprite.")
    parser.add_argument("--no-guides", action="store_true", help="Omit grid lines and frame numbers.")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        run_selftest()
        return

    if not (args.input and args.output):
        parser.error("--input and --output are required unless --selftest is set.")

    cols, rows, w, h = build_strip_canvas(
        args.input,
        args.output,
        frames=args.frames,
        cols=args.cols,
        cell_scale=args.cell_scale,
        pad_px=args.pad,
        draw_guides=not args.no_guides,
    )
    print(f"Wrote {args.output} ({w}x{h}, grid {cols}x{rows}, {args.frames} frames)")


if __name__ == "__main__":
    main()
