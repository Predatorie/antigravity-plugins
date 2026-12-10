#!/usr/bin/env python3
"""Slice a Nano Banana 1xN horizontal or CxR grid sprite sheet into a baseline-aligned RGBA strip + JSON atlas.

Supports:
- --bg-mode white (legacy flood-fill) and --bg-mode magenta (chroma-key flood-fill + spill suppression)
- Rectangular cells (--cell-w / --cell-h) alongside square --cell
- Exact grid slicing (--grid-cols / --grid-rows) for Technique-5 prop/VFX canvases
- Built-in --selftest verifying magenta chroma-key extraction with zero pink fringe
"""

from __future__ import annotations

import argparse
from collections import deque
import json
from pathlib import Path
import sys
import tempfile
import numpy as np
from PIL import Image


def remove_white_bg_floodfill(im: Image.Image, threshold: int = 232) -> Image.Image:
    rgba = im.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    bg = [[False] * w for _ in range(h)]
    q: deque[tuple[int, int]] = deque()

    def is_bg(r: int, g: int, b: int) -> bool:
        return r >= threshold and g >= threshold and b >= threshold

    for x in range(w):
        for y in (0, h - 1):
            if is_bg(*px[x, y][:3]) and not bg[y][x]:
                bg[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if is_bg(*px[x, y][:3]) and not bg[y][x]:
                bg[y][x] = True
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if 0 <= nx < w and 0 <= ny < h and not bg[ny][nx]:
                if is_bg(*px[nx, ny][:3]):
                    bg[ny][nx] = True
                    q.append((nx, ny))

    for y in range(h):
        for x in range(w):
            if bg[y][x]:
                px[x, y] = (0, 0, 0, 0)
    return rgba


def is_magenta_pixel(r: int, g: int, b: int) -> bool:
    """Detect chroma magenta (#FF00FF), darker magenta guides, and JPEG-compressed pink halo."""
    # Strong R & B relative to G covers #FF00FF, guide #B400B4, and pink fringe
    return (r >= 135 and b >= 135 and (r - g) >= 55 and (b - g) >= 55 and abs(r - b) <= 75)


def remove_magenta_bg_floodfill(im: Image.Image, strip_guide_numbers: bool = True) -> Image.Image:
    """Flood-fill remove magenta background from borders + interior magenta pockets, then suppress pink fringe."""
    rgba = im.convert("RGBA")
    arr = np.array(rgba, dtype=np.uint8)
    h, w, _ = arr.shape

    r = arr[..., 0].astype(np.int16)
    g = arr[..., 1].astype(np.int16)
    b = arr[..., 2].astype(np.int16)

    # Only treat near-pure chroma #FF00FF as interior pocket seeds (never hot-pink balloon/VFX paint)
    pure_magenta_pocket = (r >= 225) & (g <= 45) & (b >= 225) & (np.abs(r - b) <= 30)
    # Border-connected flood-fill tolerates JPEG edge compression around #FF00FF
    border_magenta = (r >= 170) & (b >= 170) & (g <= 95) & ((r - g) >= 85) & ((b - g) >= 85) & (np.abs(r - b) <= 65)

    # Flood-fill from image edges + pure #FF00FF enclosed pockets (e.g. inside wheel spokes)
    bg = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x_i in range(w):
        for y_i in (0, h - 1):
            if border_magenta[y_i, x_i] and not bg[y_i, x_i]:
                bg[y_i, x_i] = True
                q.append((x_i, y_i))
    for y_i in range(h):
        for x_i in (0, w - 1):
            if border_magenta[y_i, x_i] and not bg[y_i, x_i]:
                bg[y_i, x_i] = True
                q.append((x_i, y_i))
    ys, xs = np.where(pure_magenta_pocket)
    for y_i, x_i in zip(ys.tolist(), xs.tolist()):
        if not bg[y_i, x_i]:
            bg[y_i, x_i] = True
            q.append((x_i, y_i))

    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if 0 <= nx < w and 0 <= ny < h and not bg[ny, nx]:
                if border_magenta[ny, nx]:
                    bg[ny, nx] = True
                    q.append((nx, ny))

    # Optionally trim tiny white guide digits in the top-left 14% corner of a cell if isolated on bg
    if strip_guide_numbers:
        corner_h = max(12, int(h * 0.14))
        corner_w = max(12, int(w * 0.14))
        sub_r = r[:corner_h, :corner_w]
        sub_g = g[:corner_h, :corner_w]
        sub_b = b[:corner_h, :corner_w]
        white_text = (sub_r >= 220) & (sub_g >= 220) & (sub_b >= 220)
        # Only clear white corner pixels if surrounded mostly by background
        if np.mean(bg[:corner_h, :corner_w] | white_text) > 0.88:
            bg[:corner_h, :corner_w] |= white_text

    # 1-pass magenta fringe despill strictly on bright-magenta pixels touching background (never dark outlines!)
    arr[bg] = (0, 0, 0, 0)
    opaque = arr[..., 3] > 0
    padded = np.pad(opaque, 1, mode="constant", constant_values=False)
    touches_bg = (
        (~padded[0:-2, 1:-1])
        | (~padded[2:, 1:-1])
        | (~padded[1:-1, 0:-2])
        | (~padded[1:-1, 2:])
    )
    edge = opaque & touches_bg
    er = arr[..., 0].astype(np.int16)
    eg = arr[..., 1].astype(np.int16)
    eb = arr[..., 2].astype(np.int16)
    pink_fringe = edge & (er >= 165) & (eb >= 165) & (eg <= 105) & ((er - eg) >= 70) & ((eb - eg) >= 70)
    arr[pink_fringe] = (0, 0, 0, 0)

    return Image.fromarray(arr, mode="RGBA")


def pixel_diff_ratio(a: Image.Image, b: Image.Image) -> float:
    pa, pb = a.load(), b.load()
    w, h = a.size
    diff = 0
    active = 0
    for y in range(h):
        for x in range(w):
            ca, cb = pa[x, y], pb[x, y]
            if ca[3] > 0 or cb[3] > 0:
                active += 1
                if ca != cb:
                    diff += 1
    return diff / max(1, active)


def extract_grid_cells(
    src: Path,
    cols: int,
    rows: int,
    frames: int,
    bg_mode: str,
) -> list[Image.Image]:
    """Slice a uniform CxR grid image and strip background per cell cleanly."""
    im = Image.open(src).convert("RGBA")
    w, h = im.size
    cw = w / cols
    ch = h / rows
    cells: list[Image.Image] = []
    for i in range(frames):
        c = i % cols
        r = i // cols
        # Trim 2% outer margin on each cell to drop guide divider lines cleanly
        mx = max(2, int(round(cw * 0.025)))
        my = max(2, int(round(ch * 0.025)))
        x0 = int(round(c * cw)) + mx
        y0 = int(round(r * ch)) + my
        x1 = int(round((c + 1) * cw)) - mx
        y1 = int(round((r + 1) * ch)) - my
        crop = im.crop((x0, y0, max(x0 + 1, x1), max(y0 + 1, y1)))
        cleaned = remove_magenta_bg_floodfill(crop) if bg_mode == "magenta" else remove_white_bg_floodfill(crop)
        cells.append(cleaned)
    return cells


def slice_strip(
    src: Path,
    out_png: Path,
    cell_w: int,
    cell_h: int,
    sprite_id: str,
    action: str,
    fps: int,
    pad_bottom: int,
    expect_frames: int | None,
    max_height_jitter: int,
    bg_mode: str = "white",
    grid_cols: int | None = None,
    grid_rows: int | None = None,
    align_mode: str = "bottom",
) -> list[str]:
    raw_crops: list[Image.Image] = []

    if grid_cols and grid_rows:
        n_frames = expect_frames or (grid_cols * grid_rows)
        cells = extract_grid_cells(src, grid_cols, grid_rows, n_frames, bg_mode)
        for cell_im in cells:
            bbox = cell_im.getbbox()
            if bbox is None:
                raw_crops.append(Image.new("RGBA", (1, 1), (0, 0, 0, 0)))
            else:
                raw_crops.append(cell_im.crop(bbox))
    else:
        im_src = Image.open(src)
        im = remove_magenta_bg_floodfill(im_src) if bg_mode == "magenta" else remove_white_bg_floodfill(im_src)
        w, h = im.size
        px = im.load()

        col_nonempty = [any(px[x, y][3] > 0 for y in range(h)) for x in range(w)]
        spans: list[tuple[int, int]] = []
        in_span = False
        start = 0
        for x, val in enumerate(col_nonempty):
            if val and not in_span:
                in_span = True
                start = x
            elif not val and in_span:
                in_span = False
                if x - start > 16:
                    spans.append((start, x))
        if in_span and w - start > 16:
            spans.append((start, w))

        for x0, x1 in spans:
            bbox = im.crop((x0, 0, x1, h)).getbbox()
            if bbox is None:
                continue
            raw_crops.append(im.crop((x0 + bbox[0], bbox[1], x0 + bbox[2], bbox[3])))

    max_bw = max((c.width for c in raw_crops), default=1)
    max_bh = max((c.height for c in raw_crops), default=1)

    max_draw_w = cell_w - (pad_bottom * 2)
    max_draw_h = cell_h - (pad_bottom * 2)
    scale = min(max_draw_w / max(1, max_bw), max_draw_h / max(1, max_bh))

    strip = Image.new("RGBA", (cell_w * len(raw_crops), cell_h), (0, 0, 0, 0))
    frames_meta = []
    frame_imgs: list[Image.Image] = []
    heights: list[int] = []
    pivot = [cell_w // 2, cell_h // 2 if align_mode == "center" else cell_h - pad_bottom]

    for i, crop in enumerate(raw_crops):
        if crop.getbbox() is None:
            frame_img = Image.new("RGBA", (cell_w, cell_h), (0, 0, 0, 0))
            frame_imgs.append(frame_img)
            heights.append(0)
            frames_meta.append({"frame": i, "x": i * cell_w, "y": 0, "w": cell_w, "h": cell_h, "pivot": pivot})
            continue

        nw = max(1, round(crop.width * scale))
        nh = max(1, round(crop.height * scale))
        resized = crop.resize((nw, nh), Image.Resampling.NEAREST)
        rpx = resized.load()
        for ry in range(nh):
            for rx in range(nw):
                r, g, b, a = rpx[rx, ry]
                rpx[rx, ry] = (0, 0, 0, 0) if a < 128 else (r, g, b, 255)

        ox = (cell_w - nw) // 2
        oy = (cell_h - nh) // 2 if align_mode == "center" else (cell_h - pad_bottom) - nh
        frame_img = Image.new("RGBA", (cell_w, cell_h), (0, 0, 0, 0))
        frame_img.paste(resized, (ox, oy), resized)
        strip.paste(frame_img, (i * cell_w, 0), frame_img)
        frame_imgs.append(frame_img)
        heights.append(nh)
        frames_meta.append({"frame": i, "x": i * cell_w, "y": 0, "w": cell_w, "h": cell_h, "pivot": pivot})

    warnings: list[str] = []
    if expect_frames is not None and len(raw_crops) != expect_frames:
        warnings.append(f"Expected {expect_frames} frames, detected {len(raw_crops)}.")
    if heights and max_height_jitter >= 0:
        jitter = max(heights) - min(heights)
        if jitter > max_height_jitter:
            warnings.append(
                f"Height jitter {jitter}px exceeds {max_height_jitter}px limit (heights={heights}) — check for unwanted crouch/jump frames."
            )
    for i in range(len(frame_imgs)):
        nxt = (i + 1) % len(frame_imgs)
        if len(frame_imgs) > 1:
            diff = pixel_diff_ratio(frame_imgs[i], frame_imgs[nxt])
            if diff < 0.03:
                warnings.append(f"Frames {i} and {nxt} are nearly identical (diff={diff:.1%}) — possible frozen step.")

    out_png.parent.mkdir(parents=True, exist_ok=True)
    strip.save(out_png, "PNG")
    out_json = out_png.with_suffix(".json")
    out_json.write_text(
        json.dumps(
            {
                "sprite": sprite_id,
                "action": action,
                "cellSize": cell_w,
                "frameWidth": cell_w,
                "frameHeight": cell_h,
                "frames": len(frames_meta),
                "fps": fps,
                "anchorX": pivot[0],
                "anchorY": pivot[1],
                "sheetWidth": strip.width,
                "sheetHeight": strip.height,
                "frameRects": frames_meta,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Wrote {out_png} ({strip.size}, {len(raw_crops)} frames, heights={heights}) and {out_json}")
    for w_msg in warnings:
        print(f"QA_WARN: {w_msg}")
    return warnings


def run_selftest() -> None:
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        # Build a 2x2 magenta grid with 4 distinct gold shapes + pink fringe pixels
        canvas = np.zeros((160, 160, 3), dtype=np.uint8)
        canvas[:, :] = (255, 0, 255)
        for i in range(4):
            c = i % 2
            r = i // 2
            x0, y0 = c * 80 + 18, r * 80 + 18
            # Add simulated JPEG pink fringe border around gold block
            canvas[y0 - 1 : y0 + 41, x0 - 1 : x0 + 41] = (230, 80, 230)
            canvas[y0 : y0 + 40, x0 : x0 + 40] = (242, 193, 78)
            # Distinct animated dark accent bar per frame so each frame differs visibly
            bar_y = y0 + 4 + (i * 8)
            canvas[bar_y : bar_y + 8, x0 + 4 : x0 + 36] = (43, 36, 54)
        src = tmp / "magenta_grid.png"
        out = tmp / "out_strip.png"
        Image.fromarray(canvas, mode="RGB").save(src)

        warnings = slice_strip(
            src,
            out,
            cell_w=64,
            cell_h=64,
            sprite_id="test_prop",
            action="idle",
            fps=8,
            pad_bottom=4,
            expect_frames=4,
            max_height_jitter=8,
            bg_mode="magenta",
            grid_cols=2,
            grid_rows=2,
        )
        assert not warnings, f"Unexpected warnings: {warnings}"
        res = np.array(Image.open(out))
        assert res.shape == (64, 256, 4), f"Bad strip shape: {res.shape}"
        # Zero pink/magenta pixels remain in opaque output
        opaque = res[..., 3] > 0
        er = res[opaque, 0].astype(int)
        eg = res[opaque, 1].astype(int)
        eb = res[opaque, 2].astype(int)
        pink = ((er - eg) >= 35) & ((eb - eg) >= 35)
        assert not np.any(pink), "Magenta fringe leaked into output strip!"

    print("SLICE_SPRITES_SELFTEST_OK")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?", type=Path)
    parser.add_argument("output", nargs="?", type=Path)
    parser.add_argument("--cell", type=int, default=96)
    parser.add_argument("--cell-w", type=int, default=None)
    parser.add_argument("--cell-h", type=int, default=None)
    parser.add_argument("--sprite", default="unit")
    parser.add_argument("--action", default="walk")
    parser.add_argument("--fps", type=int, default=8)
    parser.add_argument("--pad-bottom", type=int, default=4)
    parser.add_argument("--expect-frames", type=int, default=None)
    parser.add_argument("--max-height-jitter", type=int, default=16)
    parser.add_argument("--bg-mode", choices=("white", "magenta"), default="white")
    parser.add_argument("--grid-cols", type=int, default=None)
    parser.add_argument("--grid-rows", type=int, default=None)
    parser.add_argument("--align", choices=("bottom", "center"), default="bottom")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any QA warning fires.")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        run_selftest()
        return

    if not (args.input and args.output):
        parser.error("Provide input and output paths, or --selftest.")

    cw = args.cell_w or args.cell
    ch = args.cell_h or args.cell
    warnings = slice_strip(
        args.input,
        args.output,
        cw,
        ch,
        args.sprite,
        args.action,
        args.fps,
        args.pad_bottom,
        args.expect_frames,
        args.max_height_jitter,
        bg_mode=args.bg_mode,
        grid_cols=args.grid_cols,
        grid_rows=args.grid_rows,
        align_mode=args.align,
    )
    if args.strict and warnings:
        sys.exit(1)


if __name__ == "__main__":
    main()
