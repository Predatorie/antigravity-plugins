#!/usr/bin/env python3
"""Per-Slot Sub-Pixel Lossless Virtual-Grid Pixel Extractor for NB3 Strips.

Adapted from nb3-pixel-character-craft (MIT):
  https://github.com/cayden970207/nb3-pixel-character-craft

Extracts 1-pixel-exact transparent sprites from Nano Banana 3 outputs stamped
against #FF00FF 2-Bone IK mannequin pose cards:
  - 4:3 single-shot 2x4 (8 frames in 1 call): chibi_32, cozy_48, studio_64
  - 16:9 split 1x4 (4 frames per half): chibi_32, cozy_48, studio_64, heroic_128

Method:
  1. Per-slot 10x10 sub-pixel phase search minimizing intra-cell color variance.
  2. 3x3 inner-core median sampling per virtual pixel block (rejects JPEG edge blur).
  3. Border-seeded #FF00FF flood-fill + interior strong-magenta holes + 1px fringe strip.
  4. Connected-component pruning of detached neighbor-frame slivers (<12% edge fragments).
  5. Direct grid-anchored placement preserving living spine bob and grounded foot y1.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_mannequin_library import ARCHETYPES

ARCH_GRID = {
    name: {
        "cell": int(cfg["cell"]),
        "foot_y": int(round(cfg["foot_y"])),
        "grid": cfg["nb3_grid"],
        "centers": list(cfg["nb3_centers"]),
        "base_y": int(cfg["nb3_base_y"]),
    }
    for name, cfg in ARCHETYPES.items()
}

ARCH_GRID_2X4 = {
    name: {
        "cell": int(cfg["cell"]),
        "foot_y": int(round(cfg["foot_y"])),
        "grid": cfg["nb3_grid_2x4"],
        "centers": list(cfg["nb3_centers_2x4"]),
        "row_base_y": list(cfg["nb3_row_base_y_2x4"]),
        "x_bounds": [cfg["nb3_grid_2x4"][0] * i // 4 for i in range(5)],
        "y_bounds": [0, cfg["nb3_grid_2x4"][1] // 2, cfg["nb3_grid_2x4"][1]],
    }
    for name, cfg in ARCHETYPES.items()
    if "nb3_grid_2x4" in cfg
}

PHASE_SHIFTS = (-0.45, -0.35, -0.25, -0.15, -0.05, 0.05, 0.15, 0.25, 0.35, 0.45)
LEAK_MAD_THRESHOLD = 18.0
ASPECT_2X4_CUTOFF = 1.50


def is_magenta_bg(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Detect #FF00FF chroma-key background and adjacent pink-purple fringes."""
    r = rgb[..., 0].astype(np.int16)
    g = rgb[..., 1].astype(np.int16)
    b = rgb[..., 2].astype(np.int16)
    strong = (r > 155) & (b > 145) & (g < np.minimum(r, b) - 48)
    soft = (r > 135) & (b > 125) & (g < np.minimum(r, b) - 30) & (np.abs(r - b) < 75)
    return strong, soft


def find_best_grid_offset(arr: np.ndarray, gw: int, gh: int) -> tuple[tuple[float, float], float]:
    """Search 10x10 sub-pixel phase offsets minimizing intra-cell variance."""
    h, w = arr.shape[:2]
    sx = w / float(gw)
    sy = h / float(gh)
    best_score = 1e18
    best_off = (0.0, 0.0)
    for dy_frac in PHASE_SHIFTS:
        for dx_frac in PHASE_SHIFTS:
            ox = dx_frac * sx
            oy = dy_frac * sy
            xs1 = np.clip(np.round((np.arange(gw) + 0.35) * sx + ox).astype(int), 0, w - 1)
            xs2 = np.clip(np.round((np.arange(gw) + 0.65) * sx + ox).astype(int), 0, w - 1)
            ys1 = np.clip(np.round((np.arange(gh) + 0.35) * sy + oy).astype(int), 0, h - 1)
            ys2 = np.clip(np.round((np.arange(gh) + 0.65) * sy + oy).astype(int), 0, h - 1)
            a = arr[np.ix_(ys1, xs1)].astype(np.float32)
            b = arr[np.ix_(ys2, xs2)].astype(np.float32)
            c = arr[np.ix_(ys1, xs2)].astype(np.float32)
            d = arr[np.ix_(ys2, xs1)].astype(np.float32)
            score = float((np.abs(a - b) + np.abs(c - d)).mean())
            if score < best_score:
                best_score = score
                best_off = (ox, oy)
    return best_off, best_score


def sample_virtual_grid(img_path: str, gw: int, gh: int) -> tuple[np.ndarray, float, float]:
    """Downsample a 16:9 NB3 image onto exact (gw, gh) virtual pixel blocks."""
    with Image.open(img_path) as raw_im:
        arr = np.array(raw_im.convert("RGB"))
    h, w = arr.shape[:2]
    sx = w / float(gw)
    sy = h / float(gh)
    (ox, oy), var_score = find_best_grid_offset(arr, gw, gh)

    fracs = (0.36, 0.50, 0.64)
    samples = []
    for fy in fracs:
        ys = np.clip(np.round((np.arange(gh) + fy) * sy + oy).astype(int), 0, h - 1)
        for fx in fracs:
            xs = np.clip(np.round((np.arange(gw) + fx) * sx + ox).astype(int), 0, w - 1)
            samples.append(arr[np.ix_(ys, xs)])
    stack = np.stack(samples, axis=0)
    grid_rgb = np.median(stack, axis=0).astype(np.uint8)

    mad = np.abs(stack.astype(np.int16) - grid_rgb[None].astype(np.int16)).mean(axis=-1)
    strong_bg, _ = is_magenta_bg(grid_rgb)
    fg = ~strong_bg
    leak_pct = float((mad.mean(axis=0)[fg] > LEAK_MAD_THRESHOLD).mean() * 100.0) if np.any(fg) else 0.0
    return grid_rgb, leak_pct, var_score


def remove_magenta_and_defringe(grid_rgb: np.ndarray) -> np.ndarray:
    """Flood-fill magenta removal from borders + interior holes + 1px fringe cleanup."""
    gh, gw = grid_rgb.shape[:2]
    strong, soft = is_magenta_bg(grid_rgb)
    bg = np.zeros((gh, gw), dtype=bool)
    queue: list[tuple[int, int]] = []
    for x in range(gw):
        for y in (0, gh - 1):
            if strong[y, x] or soft[y, x]:
                bg[y, x] = True
                queue.append((y, x))
    for y in range(gh):
        for x in (0, gw - 1):
            if not bg[y, x] and (strong[y, x] or soft[y, x]):
                bg[y, x] = True
                queue.append((y, x))
    head = 0
    while head < len(queue):
        cy, cx = queue[head]
        head += 1
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < gh and 0 <= nx < gw and not bg[ny, nx]:
                if strong[ny, nx] or soft[ny, nx]:
                    bg[ny, nx] = True
                    queue.append((ny, nx))

    bg |= strong

    bg_dil = (
        np.roll(bg, 1, 0) | np.roll(bg, -1, 0) | np.roll(bg, 1, 1) | np.roll(bg, -1, 1)
    )
    edge = (~bg) & bg_dil
    r = grid_rgb[..., 0].astype(np.int16)
    g = grid_rgb[..., 1].astype(np.int16)
    b = grid_rgb[..., 2].astype(np.int16)
    fringe = edge & (r > 105) & (b > 95) & (g < np.minimum(r, b) - 22) & (np.abs(r - b) < 75)
    bg |= fringe

    fg = ~bg
    nb = (
        np.roll(fg, 1, 0).astype(int) + np.roll(fg, -1, 0).astype(int)
        + np.roll(fg, 1, 1).astype(int) + np.roll(fg, -1, 1).astype(int)
    )
    fg = fg & (nb >= 1)

    rgba = np.zeros((gh, gw, 4), dtype=np.uint8)
    rgba[..., :3] = grid_rgb
    rgba[..., 3] = np.where(fg, 255, 0)
    return rgba


def prune_edge_slivers(slot: np.ndarray, check_tb: bool = False, min_edge_area: int = 45, drop_specks: bool = False) -> None:
    """Remove detached neighbor-frame slivers touching cut seams."""
    fg = slot[..., 3] > 0
    sh, sw = fg.shape
    visited = np.zeros((sh, sw), dtype=bool)
    comps: list[tuple[int, bool, list[tuple[int, int]]]] = []
    for y in range(sh):
        for x in range(sw):
            if fg[y, x] and not visited[y, x]:
                q = [(y, x)]
                visited[y, x] = True
                pts: list[tuple[int, int]] = []
                touches = False
                qi = 0
                while qi < len(q):
                    cy, cx = q[qi]
                    qi += 1
                    pts.append((cy, cx))
                    if cx == 0 or cx == sw - 1 or (check_tb and (cy == 0 or cy == sh - 1)):
                        touches = True
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if dy == 0 and dx == 0:
                                continue
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < sh and 0 <= nx < sw and fg[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = True
                                q.append((ny, nx))
                comps.append((len(pts), touches, pts))
    if not comps:
        return
    max_area = max(c[0] for c in comps)
    for area, touches, pts in comps:
        if (touches and area < max(min_edge_area, int(max_area * 0.12))) or (drop_specks and area <= 2):
            for py, px in pts:
                slot[py, px] = (0, 0, 0, 0)


def extract_4_frames(img_path: str, archetype: str, out_strip_path: str | None = None) -> dict:
    cfg = ARCH_GRID[archetype]
    cell = cfg["cell"]
    foot_y = cfg["foot_y"]
    gw, gh = cfg["grid"]
    centers = cfg["centers"]
    base_y = cfg["base_y"]

    grid_rgb, leak_pct, var_score = sample_virtual_grid(img_path, gw, gh)
    rgba = remove_magenta_and_defringe(grid_rgb)

    bounds = [0] + [(centers[i] + centers[i + 1]) // 2 for i in range(3)] + [gw]
    strip = Image.new("RGBA", (cell * 4, cell), (0, 0, 0, 0))
    frame_stats = []

    for i in range(4):
        x0, x1 = bounds[i], bounds[i + 1]
        slot = rgba[:, x0:x1].copy()
        prune_edge_slivers(slot, check_tb=False, min_edge_area=45, drop_specks=False)
        ys, xs = np.where(slot[..., 3] > 0)
        if len(ys) == 0:
            frame_stats.append({"frame": i + 1, "h": 0, "w": 0})
            continue
        y_min, y_max = int(ys.min()), int(ys.max())
        x_min, x_max = int(xs.min()), int(xs.max())
        crop = slot[y_min:y_max + 1, x_min:x_max + 1]
        fh, fw = crop.shape[:2]

        dy_shift = foot_y - base_y
        ty = y_min + dy_shift

        core_y0 = max(0, int(round(fh * 0.38)))
        core_y1 = min(fh, max(core_y0 + 4, int(round(fh * 0.70))))
        _, core_xs = np.where(crop[core_y0:core_y1, :, 3] > 0)
        head_cx_local = float(np.median(core_xs)) if len(core_xs) else fw / 2.0
        tx = int(round(cell / 2.0 - head_cx_local))

        ty = max(1, min(cell - 1 - fh, ty))
        tx = max(1, min(cell - 1 - fw, tx))
        strip.paste(Image.fromarray(crop, "RGBA"), (i * cell + tx, ty))
        frame_stats.append({"frame": i + 1, "h": fh, "w": fw, "tx": tx, "ty": ty})

    if out_strip_path:
        os.makedirs(os.path.dirname(os.path.abspath(out_strip_path)), exist_ok=True)
        strip.save(out_strip_path)

    return {
        "archetype": archetype,
        "layout": "1x4",
        "grid": [gw, gh],
        "leak_pct": round(leak_pct, 2),
        "var_score": round(var_score, 2),
        "frames": frame_stats,
        "out": out_strip_path,
    }


def sample_slot_virtual_grid(arr: np.ndarray, sx: float, sy: float, vx0: int, vx1: int, vy0: int, vy1: int) -> tuple[np.ndarray, float, float]:
    """Per-slot sub-pixel phase search + 3x3 inner-core median for 2x4 cards."""
    h, w = arr.shape[:2]
    best_sc = 1e18
    best_off = (0.0, 0.0)
    for dy_f in PHASE_SHIFTS:
        oy = dy_f * sy
        ys1 = np.clip(np.round((np.arange(vy0, vy1) + 0.38) * sy + oy).astype(int), 0, h - 1)
        ys2 = np.clip(np.round((np.arange(vy0, vy1) + 0.62) * sy + oy).astype(int), 0, h - 1)
        for dx_f in PHASE_SHIFTS:
            ox = dx_f * sx
            xs1 = np.clip(np.round((np.arange(vx0, vx1) + 0.38) * sx + ox).astype(int), 0, w - 1)
            xs2 = np.clip(np.round((np.arange(vx0, vx1) + 0.62) * sx + ox).astype(int), 0, w - 1)
            a = arr[np.ix_(ys1, xs1)].astype(np.float32)
            b = arr[np.ix_(ys2, xs2)].astype(np.float32)
            c = arr[np.ix_(ys1, xs2)].astype(np.float32)
            d = arr[np.ix_(ys2, xs1)].astype(np.float32)
            sc = float((np.abs(a - b) + np.abs(c - d)).mean())
            if sc < best_sc:
                best_sc = sc
                best_off = (ox, oy)
    ox, oy = best_off
    samples = []
    for fy in (0.40, 0.50, 0.60):
        ys = np.clip(np.round((np.arange(vy0, vy1) + fy) * sy + oy).astype(int), 0, h - 1)
        for fx in (0.40, 0.50, 0.60):
            xs = np.clip(np.round((np.arange(vx0, vx1) + fx) * sx + ox).astype(int), 0, w - 1)
            samples.append(arr[np.ix_(ys, xs)])
    stack = np.stack(samples, axis=0)
    rgb = np.median(stack, axis=0).astype(np.uint8)
    mad = np.abs(stack.astype(np.int16) - rgb[None].astype(np.int16)).mean(axis=-1)
    strong_bg, _ = is_magenta_bg(rgb)
    fg = ~strong_bg
    leak = float((mad.mean(axis=0)[fg] > LEAK_MAD_THRESHOLD).mean() * 100.0) if np.any(fg) else 0.0
    return rgb, leak, best_sc


def extract_8_frames_2x4(img_path: str, archetype: str, out_strip_path: str | None = None) -> dict:
    """Extract a single-shot 4:3 2x4 NB3 sheet directly into a clean 8-frame strip."""
    if archetype not in ARCH_GRID_2X4:
        raise ValueError(f"2x4 single-shot layout supports {list(ARCH_GRID_2X4.keys())}; use 1x4 (h0+h1) for {archetype}.")
    cfg = ARCH_GRID_2X4[archetype]
    cell = cfg["cell"]
    foot_y = cfg["foot_y"]
    gw, gh = cfg["grid"]
    centers = cfg["centers"]
    row_base_y = cfg["row_base_y"]
    x_bounds = cfg["x_bounds"]
    y_bounds = cfg["y_bounds"]

    with Image.open(img_path) as raw_im:
        arr = np.array(raw_im.convert("RGB"))
    h, w = arr.shape[:2]
    sx, sy = w / float(gw), h / float(gh)

    strip = Image.new("RGBA", (cell * 8, cell), (0, 0, 0, 0))
    frame_stats = []
    leaks, vars_ = [], []

    for f in range(8):
        r, c = f // 4, f % 4
        vx0, vx1 = x_bounds[c], x_bounds[c + 1]
        vy0, vy1 = y_bounds[r], y_bounds[r + 1]
        srgb, lk, vs = sample_slot_virtual_grid(arr, sx, sy, vx0, vx1, vy0, vy1)
        leaks.append(lk)
        vars_.append(vs)

        slot = remove_magenta_and_defringe(srgb)
        fg = slot[..., 3] > 0
        bg = ~fg
        bg_dil = np.roll(bg, 1, 0) | np.roll(bg, -1, 0) | np.roll(bg, 1, 1) | np.roll(bg, -1, 1)
        edge = fg & bg_dil
        sr = slot[..., 0].astype(np.int16)
        sg = slot[..., 1].astype(np.int16)
        sb = slot[..., 2].astype(np.int16)
        pink_speck = edge & (sr > 95) & (sb > 95) & (sg < np.minimum(sr, sb) - 26) & (np.abs(sr - sb) < 65)
        slot[pink_speck, 3] = 0

        prune_edge_slivers(slot, check_tb=True, min_edge_area=40, drop_specks=True)

        ys, xs = np.where(slot[..., 3] > 0)
        if len(ys) == 0:
            frame_stats.append({"frame": f + 1, "h": 0, "w": 0})
            continue
        y_min, y_max = int(ys.min()), int(ys.max())
        x_min, x_max = int(xs.min()), int(xs.max())
        crop = slot[y_min:y_max + 1, x_min:x_max + 1]
        fh, fw = crop.shape[:2]

        tx = (vx0 + x_min) - centers[c] + (cell // 2)
        ty = (vy0 + y_min) - row_base_y[r] + foot_y
        tx = max(0, min(cell - fw, tx))
        ty = max(0, min(cell - fh, ty))
        strip.paste(Image.fromarray(crop, "RGBA"), (f * cell + tx, ty))
        frame_stats.append({
            "frame": f + 1,
            "h": fh,
            "w": fw,
            "tx": tx,
            "ty": ty,
            "y0": ty,
            "y1": min(cell - 1, ty + fh - 1),
            "clipped": bool(fh > cell or fw > cell),
        })

    if out_strip_path:
        os.makedirs(os.path.dirname(os.path.abspath(out_strip_path)), exist_ok=True)
        strip.save(out_strip_path)

    return {
        "archetype": archetype,
        "layout": "2x4",
        "grid": [gw, gh],
        "leak_pct": round(float(np.mean(leaks)), 2) if leaks else 0.0,
        "var_score": round(float(np.mean(vars_)), 2) if vars_ else 0.0,
        "frames": frame_stats,
        "out": out_strip_path,
    }


def detect_layout(img_path: str, archetype: str) -> str:
    with Image.open(img_path) as im:
        aspect = im.width / float(max(1, im.height))
    if aspect < ASPECT_2X4_CUTOFF and archetype in ARCH_GRID_2X4:
        return "2x4"
    return "1x4"


def run_selftest() -> None:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import build_mannequin_library as bml

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        man_root = tmp / "man"
        bml.build_library(man_root, ["chibi_32"], ["topdown4"], ["walk"], quiet=True)

        # Test 2x4 extraction on JPEG-recompressed card (simulates NB3 JPEG output)
        card_2x4 = man_root / "chibi_32" / "topdown4" / "cards" / "ref2_walk_S_2x4.png"
        jpg_2x4 = tmp / "nb3_2x4.jpg"
        with Image.open(card_2x4) as card_im:
            card_im.convert("RGB").save(jpg_2x4, quality=92)
        out_2x4 = tmp / "strip_2x4.png"
        assert detect_layout(str(jpg_2x4), "chibi_32") == "2x4"
        res2 = extract_8_frames_2x4(str(jpg_2x4), "chibi_32", str(out_2x4))
        assert len(res2["frames"]) == 8 and all(f["h"] > 10 for f in res2["frames"])
        assert res2["leak_pct"] < 2.0, f"High 2x4 leak: {res2['leak_pct']}"
        with Image.open(out_2x4) as st:
            assert st.size == (32 * 8, 32)
            assert st.getpixel((0, 0))[3] == 0

        # Test 1x4 extraction
        card_h0 = man_root / "chibi_32" / "topdown4" / "cards" / "ref2_walk_S_h0.png"
        out_h0 = tmp / "strip_h0.png"
        assert detect_layout(str(card_h0), "chibi_32") == "1x4"
        res1 = extract_4_frames(str(card_h0), "chibi_32", str(out_h0))
        assert len(res1["frames"]) == 4 and all(f["h"] > 10 for f in res1["frames"])
        with Image.open(out_h0) as st1:
            assert st1.size == (32 * 4, 32)

    print("SELFTEST PASS: extract_nb3_strip.py")


def main() -> None:
    ap = argparse.ArgumentParser(description="Lossless virtual-grid extractor for NB3 2x4 and 1x4 mannequin-stamped sheets.")
    ap.add_argument("--input", help="Raw NB3 image path (4:3 2x4 8-frame OR 16:9 1x4 4-frame)")
    ap.add_argument("--archetype", choices=list(ARCH_GRID.keys()), help="Body archetype")
    ap.add_argument("--layout", default="auto", choices=["auto", "1x4", "2x4"], help="Card layout (default: auto)")
    ap.add_argument("--output", help="Output transparent sprite strip PNG")
    ap.add_argument("--selftest", action="store_true", help="Run built-in verification self-test")
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        return

    if not args.input or not args.archetype or not args.output:
        ap.error("--input, --archetype, and --output are required unless --selftest is set")

    layout = detect_layout(args.input, args.archetype) if args.layout == "auto" else args.layout
    if layout == "2x4":
        res = extract_8_frames_2x4(args.input, args.archetype, args.output)
    else:
        res = extract_4_frames(args.input, args.archetype, args.output)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
