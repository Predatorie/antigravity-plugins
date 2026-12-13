#!/usr/bin/env python3
"""Ground-Safe Pixel Strip Stabilizer and Gait Physics QC Auditor.

Adapted from nb3-pixel-character-craft (MIT):
  https://github.com/cayden970207/nb3-pixel-character-craft

Measures honest gait physics and pixel stability on horizontal pixel-art strips:
  - floatingFootAlert (checks F4->F5 and F8->F1 heel strikes stay grounded)
  - neckShearSpanPx (detects robotic detached head/torso drift)
  - bobSpanPx, hatTipWobblePx, headWidthJitterPx, torsoCxWobblePx, headPixelBoilPct
  - minFootSpanPx / maxFootSpanPx (catches long robes merging legs)

Stabilization aligns frames horizontally via 2D integer template matching on the
35%-72% face+upper-torso core band (immune to oversized hats and swinging feet).
Optional --lock-head is intended only for 32x32/48x48 oversized hats; leave OFF
on studio_64/heroic_128 for natural living-spine motion.
"""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ARCH_HEAD_RATIO = {
    32: 0.50,
    48: 0.52,
    64: 0.36,
    128: 0.30,
}

BOIL_RGB_THRESHOLD = 16
CORE_BAND_TOP_FRAC = 0.35
CORE_BAND_BOT_FRAC = 0.72
ALPHA_MISMATCH_WEIGHT = 140.0
SHIFT_TIEBREAK_PENALTY = 0.15
EXIT_CODE_QC_FAILED = 2


def measure_strip_qc(arr: np.ndarray, cell: int, neck_rel: float | None = None) -> dict:
    """Run pixel-level stability and gait physics audit on a horizontal RGBA strip."""
    if neck_rel is None:
        neck_rel = ARCH_HEAD_RATIO.get(cell, 0.40)
    n = arr.shape[1] // cell
    frames = [arr[:, i * cell:(i + 1) * cell] for i in range(n)]

    non_empty_frames: list[np.ndarray] = []
    y0s, y1s, hs = [], [], []
    tip_xs, head_ws, torso_cxs, head_cxs, foot_spans = [], [], [], [], []
    clips, empties = 0, 0

    for fr in frames:
        a = fr[..., 3] > 0
        ys, xs = np.where(a)
        if len(ys) == 0:
            empties += 1
            continue
        non_empty_frames.append(fr)
        y0, y1, x0, x1 = int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())
        h = y1 - y0 + 1
        y0s.append(y0)
        y1s.append(y1)
        hs.append(h)
        if y0 == 0 or y1 == cell - 1 or x0 == 0 or x1 == cell - 1:
            clips += 1
        tip_row = np.where(a[y0, :])[0]
        tip_xs.append(float(np.median(tip_row)))
        head_h = max(4, int(round(h * neck_rel)))
        row_ws = [int(a[y, :].sum()) for y in range(y0, min(cell, y0 + head_h))]
        head_ws.append(max(row_ws) if row_ws else 0)
        _, hxs = np.where(a[y0:min(cell, y0 + max(4, int(round(h * min(0.32, neck_rel))))), :])
        head_cxs.append(float(np.median(hxs)) if len(hxs) else float(np.median(xs)))
        ty0 = min(cell - 1, y0 + int(round(h * 0.42)))
        ty1 = min(cell, y0 + int(round(h * 0.72)))
        _, txs = np.where(a[ty0:ty1, :])
        torso_cxs.append(float(np.median(txs)) if len(txs) else float(np.median(xs)))
        foot_rows = a[max(y0, y1 - 3):y1 + 1, :]
        fxs = np.where(foot_rows.any(axis=0))[0]
        foot_spans.append(int(fxs.max() - fxs.min() + 1) if len(fxs) else 0)

    boil_pcts = []
    if len(non_empty_frames) >= 2:
        ref = non_empty_frames[0]
        ref_y0 = y0s[0]
        ref_h = hs[0]
        band_h = max(4, int(round(ref_h * neck_rel)))
        ref_patch = ref[ref_y0:min(cell, ref_y0 + band_h), :]
        for idx in range(1, len(non_empty_frames)):
            fy0 = y0s[idx]
            cur_patch = non_empty_frames[idx][fy0:min(cell, fy0 + band_h), :]
            mh = min(ref_patch.shape[0], cur_patch.shape[0])
            rp = ref_patch[:mh]
            cp = cur_patch[:mh]
            union = (rp[..., 3] > 0) | (cp[..., 3] > 0)
            if np.any(union):
                diff_a = (rp[..., 3] > 0) != (cp[..., 3] > 0)
                diff_rgb = np.abs(rp[..., :3].astype(np.int16) - cp[..., :3].astype(np.int16)).mean(axis=-1) > BOIL_RGB_THRESHOLD
                changed = (diff_a | diff_rgb) & union
                boil_pcts.append(float(changed.sum() / union.sum() * 100.0))

    f4_to_f5 = int(y1s[4] - y1s[3]) if len(y1s) == 8 else None
    f8_to_f1 = int(y1s[0] - y1s[7]) if len(y1s) == 8 else None
    floating_foot = bool(len(y1s) == 8 and (f4_to_f5 < 0 or f8_to_f1 < 0))
    bob_span = int(max(y0s) - min(y0s)) if len(y0s) >= 2 else 0
    bh_diffs = [t - h for t, h in zip(torso_cxs, head_cxs)]
    neck_shear = round(float(max(bh_diffs) - min(bh_diffs)), 2) if len(bh_diffs) >= 2 else 0.0

    return {
        "frames": n,
        "emptyFrames": empties,
        "clipFrames": clips,
        "minH": min(hs) if hs else 0,
        "maxH": max(hs) if hs else 0,
        "bobSpanPx": bob_span,
        "y0PerFrame": y0s,
        "y1PerFrame": y1s,
        "footPlantF4toF5Px": f4_to_f5,
        "footPlantF8toF1Px": f8_to_f1,
        "floatingFootAlert": floating_foot,
        "neckShearSpanPx": neck_shear,
        "minFootSpanPx": min(foot_spans) if foot_spans else 0,
        "maxFootSpanPx": max(foot_spans) if foot_spans else 0,
        "hatTipWobblePx": round(max(tip_xs) - min(tip_xs), 2) if len(tip_xs) >= 2 else 0.0,
        "headWidthJitterPx": int(max(head_ws) - min(head_ws)) if len(head_ws) >= 2 else 0,
        "torsoCxWobblePx": round(max(torso_cxs) - min(torso_cxs), 2) if len(torso_cxs) >= 2 else 0.0,
        "headPixelBoilPct": round(float(np.mean(boil_pcts)), 2) if boil_pcts else 0.0,
    }


def shift_frame(fr: np.ndarray, dx: int, dy: int) -> np.ndarray:
    """Integer-pixel shift with transparent fill (zero interpolation blur)."""
    h, w = fr.shape[:2]
    out = np.zeros_like(fr)
    src_y0 = max(0, -dy)
    src_y1 = min(h, h - dy)
    src_x0 = max(0, -dx)
    src_x1 = min(w, w - dx)
    dst_y0 = max(0, dy)
    dst_y1 = dst_y0 + (src_y1 - src_y0)
    dst_x0 = max(0, dx)
    dst_x1 = dst_x0 + (src_x1 - src_x0)
    if src_y1 > src_y0 and src_x1 > src_x0:
        out[dst_y0:dst_y1, dst_x0:dst_x1] = fr[src_y0:src_y1, src_x0:src_x1]
    return out


def find_core_dx(ref: np.ndarray, cur: np.ndarray, y0_ref: int, y0_cur: int, h_ref: int, max_shift: int = 2) -> int:
    """Find optimal integer dx aligning cur's face+upper-torso core band to ref."""
    h, _ = ref.shape[:2]
    band_start = int(round(h_ref * CORE_BAND_TOP_FRAC))
    band_end = int(round(h_ref * CORE_BAND_BOT_FRAC))
    ry0 = max(0, y0_ref + band_start)
    ry1 = min(h, y0_ref + band_end)
    cy0 = max(0, y0_cur + band_start)
    cy1 = min(h, y0_cur + band_end)
    bh = min(ry1 - ry0, cy1 - cy0)
    if bh < 4:
        return 0
    r_band = ref[ry0:ry0 + bh, :]
    c_band = cur[cy0:cy0 + bh, :]

    best_dx = 0
    best_cost = 1e18
    for dx in range(-max_shift, max_shift + 1):
        shifted = shift_frame(c_band, dx, 0)
        ra = r_band[..., 3] > 0
        ca = shifted[..., 3] > 0
        union = ra | ca
        if not np.any(union):
            continue
        alpha_pen = np.logical_xor(ra, ca).sum() * ALPHA_MISMATCH_WEIGHT
        inter = ra & ca
        rgb_diff = 0.0
        if np.any(inter):
            rgb_diff = float(np.abs(r_band[inter, :3].astype(np.float32) - shifted[inter, :3].astype(np.float32)).mean(axis=-1).sum())
        cost = (alpha_pen + rgb_diff) / max(1, union.sum()) + abs(dx) * SHIFT_TIEBREAK_PENALTY
        if cost < best_cost:
            best_cost = cost
            best_dx = dx
    return best_dx


def auto_detect_neck_y(
    frames: list[np.ndarray],
    y0s: list[int],
    h_ref: int,
    default_ratio: float = 0.38,
    ref_frame: int = 0,
) -> int:
    """Detect chin/collar seam row on the reference frame via local silhouette width pinch."""
    ref = frames[ref_frame]
    h, _ = ref.shape[:2]
    y0 = y0s[ref_frame]
    lo_frac = max(0.24, default_ratio - 0.10)
    hi_frac = min(0.58, default_ratio + 0.08)
    search_lo = max(y0 + 4, y0 + int(round(h_ref * lo_frac)))
    search_hi = min(h - 4, y0 + int(round(h_ref * hi_frac)))
    a0 = ref[..., 3] > 0

    best_y = max(0, min(h - 1, y0 + int(round(h_ref * default_ratio))))
    best_score = 1e18
    target_y = y0 + h_ref * default_ratio

    for y in range(search_lo, search_hi + 1):
        w_cur = int(a0[y, :].sum())
        w_above = float(np.mean([a0[yy, :].sum() for yy in range(max(y0, y - 3), y)])) if y > y0 else w_cur
        w_below = float(np.mean([a0[yy, :].sum() for yy in range(y + 1, min(h, y + 4))])) if y + 1 < h else w_cur
        pinch = w_cur - 0.5 * (w_above + w_below)
        score = pinch + abs(y - target_y) * 0.45
        if score < best_score:
            best_score = score
            best_y = y
    return best_y


def stabilize_strip_array(
    arr: np.ndarray,
    cell: int,
    lock_head: bool = False,
    neck_y_override: int | None = None,
    head_ratio: float | None = None,
    ref_frame: int = 0,
    symmetric_bob: bool = False,
) -> tuple[np.ndarray, dict]:
    """Core ground-safe horizontal stabilizer and optional head lock on an RGBA strip array."""
    h, w = arr.shape[:2]
    if cell <= 0 or h != cell or w % cell != 0:
        raise ValueError(f"Expected horizontal strip with height={cell} and width divisible by {cell}, got {w}x{h}")
    n = w // cell
    if n < 2:
        raise ValueError(f"Expected multi-frame horizontal strip, got {w}x{h}")
    if not (0 <= ref_frame < n):
        raise ValueError(f"ref_frame {ref_frame} out of range [0, {n - 1}]")
    if neck_y_override is not None and not (0 <= neck_y_override < cell):
        raise ValueError(f"neck_y {neck_y_override} out of range [0, {cell - 1}]")
    if head_ratio is None:
        head_ratio = ARCH_HEAD_RATIO.get(cell, 0.40)

    before_qc = measure_strip_qc(arr, cell, neck_rel=head_ratio)
    frames = [arr[:, i * cell:(i + 1) * cell].copy() for i in range(n)]

    y0s, hs = [], []
    for fr in frames:
        ys = np.where(fr[..., 3] > 0)[0]
        if len(ys):
            y0s.append(int(ys.min()))
            hs.append(int(ys.max() - ys.min() + 1))
        else:
            y0s.append(0)
            hs.append(0)

    ref = frames[ref_frame]
    y0_ref = y0s[ref_frame]
    h_ref = hs[ref_frame]
    if h_ref == 0:
        out_arr = arr.copy()
        return out_arr, {
            "cell": cell,
            "frames": n,
            "lockHead": lock_head,
            "symmetricBob": symmetric_bob,
            "neckY": None,
            "appliedDxPerFrame": [0] * n,
            "bobYPerFrame": [0] * n,
            "beforeQC": before_qc,
            "afterQC": before_qc,
        }

    applied_dxs = []
    aligned = []
    for i, fr in enumerate(frames):
        if i == ref_frame or hs[i] == 0:
            applied_dxs.append(0)
            aligned.append(fr.copy())
            continue
        dx = find_core_dx(ref, fr, y0_ref, y0s[i], h_ref, max_shift=2)
        applied_dxs.append(dx)
        aligned.append(shift_frame(fr, dx, 0))

    bobs = [y0s[i] - y0_ref if hs[i] > 0 else 0 for i in range(n)]
    if symmetric_bob and n == 8:
        sym_bobs = bobs[:4] + bobs[:4]
        for i in range(4, 8):
            dy_adj = sym_bobs[i] - bobs[i]
            if dy_adj != 0 and hs[i] > 0:
                aligned[i] = shift_frame(aligned[i], 0, dy_adj)
                bobs[i] = sym_bobs[i]

    neck_y = None
    if lock_head:
        neck_y = neck_y_override if neck_y_override is not None else auto_detect_neck_y(
            aligned, [y0_ref + b for b in bobs], h_ref, default_ratio=head_ratio, ref_frame=ref_frame
        )
        head_tmpl = np.zeros_like(ref)
        head_tmpl[:neck_y + 1, :] = aligned[ref_frame][:neck_y + 1, :]

        for i in range(n):
            if i == ref_frame or hs[i] == 0:
                continue
            bob = bobs[i]
            cur = aligned[i].copy()
            clear_end = max(0, min(cell, neck_y + bob))
            cur[:clear_end, :] = (0, 0, 0, 0)
            shifted_head = shift_frame(head_tmpl, 0, bob)
            hm = shifted_head[..., 3] > 0
            cur[hm] = shifted_head[hm]
            aligned[i] = cur

    out_arr = np.concatenate(aligned, axis=1)
    after_qc = measure_strip_qc(out_arr, cell, neck_rel=head_ratio)
    meta = {
        "cell": cell,
        "frames": n,
        "lockHead": lock_head,
        "symmetricBob": symmetric_bob,
        "neckY": neck_y,
        "appliedDxPerFrame": applied_dxs,
        "bobYPerFrame": bobs,
        "beforeQC": before_qc,
        "afterQC": after_qc,
    }
    return out_arr, meta


def stabilize_strip(
    in_path: str,
    out_path: str,
    lock_head: bool = False,
    neck_y_override: int | None = None,
    head_ratio: float | None = None,
    ref_frame: int = 0,
    symmetric_bob: bool = False,
) -> dict:
    with Image.open(in_path) as raw_im:
        arr = np.array(raw_im.convert("RGBA"))
    cell = arr.shape[0]
    out_arr, meta = stabilize_strip_array(
        arr,
        cell=cell,
        lock_head=lock_head,
        neck_y_override=neck_y_override,
        head_ratio=head_ratio,
        ref_frame=ref_frame,
        symmetric_bob=symmetric_bob,
    )
    out_im = Image.fromarray(out_arr, "RGBA")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    out_im.save(out_path)
    return {"input": in_path, "output": out_path, **meta}


def run_selftest() -> None:
    cell = 32
    base = np.zeros((cell, cell, 4), dtype=np.uint8)
    base[5:15, 11:21] = (180, 140, 110, 255)   # head
    base[15:23, 12:20] = (90, 130, 190, 255)   # torso
    base[23:28, 13:19] = (60, 60, 70, 255)     # legs

    # 1. Inject +1px horizontal drift on odd frames to prove core-band alignment corrects it
    frames = [shift_frame(base, 1 if i % 2 else 0, 0) for i in range(8)]
    strip_arr = np.concatenate(frames, axis=1)

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        in_p = tmp / "in.png"
        out_p = tmp / "out.png"
        Image.fromarray(strip_arr, "RGBA").save(in_p)

        rep = stabilize_strip(str(in_p), str(out_p), lock_head=False)
        assert rep["beforeQC"]["torsoCxWobblePx"] == 1.0
        assert rep["afterQC"]["torsoCxWobblePx"] == 0.0, f"Wobble not removed: {rep['afterQC']}"
        assert rep["afterQC"]["floatingFootAlert"] is False

        # 2. Verify non-zero ref_frame with --lock-head honors ref_frame cleanly
        out_ref2 = tmp / "out_ref2.png"
        rep_ref2 = stabilize_strip(str(in_p), str(out_ref2), lock_head=True, ref_frame=2)
        assert rep_ref2["neckY"] is not None and 0 <= rep_ref2["neckY"] < cell
        assert rep_ref2["afterQC"]["torsoCxWobblePx"] == 0.0

        # 3. Verify empty frame 0 does not corrupt headPixelBoilPct for remaining identical frames
        frames_empty0 = [np.zeros_like(base)] + [base.copy() for _ in range(7)]
        qc_empty0 = measure_strip_qc(np.concatenate(frames_empty0, axis=1), cell)
        assert qc_empty0["emptyFrames"] == 1
        assert qc_empty0["headPixelBoilPct"] == 0.0, f"Empty frame corrupted boil: {qc_empty0}"

    print("SELFTEST PASS: stabilize_strip.py")


def main() -> None:
    ap = argparse.ArgumentParser(description="Ground-safe stabilizer and gait physics QC for pixel sprite strips.")
    ap.add_argument("--input", help="Input multi-frame horizontal sprite strip PNG")
    ap.add_argument("--output", help="Output stabilized sprite strip PNG")
    ap.add_argument("--lock-head", action="store_true", help="Optional rigid head+hat lock (32x32/48x48 tall hats only)")
    ap.add_argument("--neck-y", type=int, default=None, help="Optional explicit chin/collar seam row Y")
    ap.add_argument("--head-ratio", type=float, default=None, help="Expected head+hat height fraction")
    ap.add_argument("--ref-frame", type=int, default=0, help="0-based reference frame index (default: 0)")
    ap.add_argument("--sym-bob", action="store_true", help="Force symmetric F1..F4 == F5..F8 head-top Y (off by default)")
    ap.add_argument("--selftest", action="store_true", help="Run built-in verification self-test")
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        return

    if not args.input or not args.output:
        ap.error("--input and --output are required unless --selftest is set")

    rep = stabilize_strip(
        in_path=args.input,
        out_path=args.output,
        lock_head=args.lock_head,
        neck_y_override=args.neck_y,
        head_ratio=args.head_ratio,
        ref_frame=args.ref_frame,
        symmetric_bob=args.sym_bob,
    )
    print(json.dumps(rep, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
