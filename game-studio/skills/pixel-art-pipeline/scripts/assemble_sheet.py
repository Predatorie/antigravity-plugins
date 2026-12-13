#!/usr/bin/env python3
"""Multi-Direction Character Sprite Sheet Assembler, Auto-Mirror & Gait Physics QC.

Adapted from nb3-pixel-character-craft (MIT):
  https://github.com/cayden970207/nb3-pixel-character-craft

Stitches extracted 8-frame (2x4 single-shot) or 4-frame (h0+h1) canonical
direction strips into a game-ready sprite sheet with horizontal auto-mirroring:
  - iso8     (8 dirs x 8 frames): S, SE, E, NE, N canonical; NW/W/SW mirrored
  - topdown4 (4 dirs x 8 frames): S, E, N canonical; W mirrored from E
  - action2  (2 dirs x 4 frames): SE canonical; SW mirrored
  - action4  (4 dirs x 4 frames): SE, NE canonical; SW/NW mirrored

Exits with code 2 when Gait Physics QC fails (clipping, empty frames, excessive
horizontal wobble, or floating foot heel strikes).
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_mannequin_library import ARCHETYPES
from stabilize_strip import ARCH_HEAD_RATIO, EXIT_CODE_QC_FAILED, measure_strip_qc, stabilize_strip_array

ARCH_CELL = {name: int(cfg["cell"]) for name, cfg in ARCHETYPES.items()}

MAX_WOBBLE_PASS_PX = 2.0

PERSPECTIVE_SPECS = {
    "iso8": {
        "frames": 8,
        "halves": ("h0", "h1"),
        "rows": [
            ("S",  "S",  False),
            ("SE", "SE", False),
            ("E",  "E",  False),
            ("NE", "NE", False),
            ("N",  "N",  False),
            ("NW", "NE", True),
            ("W",  "E",  True),
            ("SW", "SE", True),
        ],
    },
    "topdown4": {
        "frames": 8,
        "halves": ("h0", "h1"),
        "rows": [
            ("S", "S", False),
            ("E", "E", False),
            ("N", "N", False),
            ("W", "E", True),
        ],
    },
    "action2": {
        "frames": 4,
        "halves": (None,),
        "rows": [
            ("SE", "SE", False),
            ("SW", "SE", True),
        ],
    },
    "action4": {
        "frames": 4,
        "halves": (None,),
        "rows": [
            ("SE", "SE", False),
            ("SW", "SE", True),
            ("NE", "NE", False),
            ("NW", "NE", True),
        ],
    },
}


def flip_strip_cells_h(strip_im: Image.Image, cell: int) -> Image.Image:
    """Horizontally mirror each cell in place while preserving frame order F1..FN."""
    n_frames = strip_im.width // cell
    out = Image.new("RGBA", strip_im.size, (0, 0, 0, 0))
    for i in range(n_frames):
        fr = strip_im.crop((i * cell, 0, (i + 1) * cell, cell))
        out.paste(fr.transpose(Image.FLIP_LEFT_RIGHT), (i * cell, 0))
    return out


def resolve_strip_path(input_dir: str, prefix: str, dir_code: str, half: str | None, pattern: str | None = None) -> str:
    """Resolve matching strip PNG using a custom pattern or standard naming."""
    if pattern:
        rel = pattern.format(prefix=prefix, dir=dir_code, half=half or "")
        return rel if os.path.isabs(rel) else os.path.join(input_dir, rel)

    candidates = []
    if half:
        if prefix:
            candidates.extend([
                f"{prefix}_{dir_code}_{half}.png",
                f"{prefix}_{dir_code.lower()}_{half}.png",
                f"{prefix}-{dir_code}-{half}.png",
            ])
        candidates.extend([f"{dir_code}_{half}.png", f"{dir_code.lower()}_{half}.png"])
    else:
        if prefix:
            candidates.extend([
                f"{prefix}_{dir_code}.png",
                f"{prefix}_{dir_code.lower()}.png",
            ])
            if dir_code == "SE":
                candidates.append(f"{prefix}.png")
        candidates.extend([f"{dir_code}.png", f"{dir_code.lower()}.png"])

    for name in candidates:
        p = os.path.join(input_dir, name)
        if os.path.exists(p):
            return p
    return os.path.join(input_dir, candidates[0])


def stabilize_row_image(
    row_im: Image.Image,
    cell: int,
    lock_head: bool = False,
    head_ratio: float | None = None,
    neck_y_override: int | None = None,
) -> Image.Image:
    """Run ground-safe core-band horizontal alignment and optional head lock on one row."""
    arr = np.array(row_im.convert("RGBA"))
    if arr.shape[1] // cell < 2:
        return row_im
    out_arr, _ = stabilize_strip_array(
        arr,
        cell=cell,
        lock_head=lock_head,
        neck_y_override=neck_y_override,
        head_ratio=head_ratio,
        ref_frame=0,
        symmetric_bob=False,
    )
    return Image.fromarray(out_arr, "RGBA")


def qc_row(row_im: Image.Image, cell: int, dir_code: str, head_ratio: float | None = None) -> dict:
    arr = np.array(row_im.convert("RGBA"))
    m = measure_strip_qc(arr, cell, neck_rel=head_ratio)
    m["dir"] = dir_code
    m["headCxWobblePx"] = m["torsoCxWobblePx"]
    return m


def assemble_sheet(
    perspective: str,
    archetype: str,
    input_dir: str,
    prefix: str,
    output_path: str,
    pattern: str | None = None,
    emit_meta: bool = False,
    stabilize: bool = False,
    lock_head: bool = False,
    head_ratio: float | None = None,
    neck_y: int | None = None,
) -> dict:
    spec = PERSPECTIVE_SPECS[perspective]
    cell = ARCH_CELL[archetype]
    if head_ratio is None:
        head_ratio = ARCH_HEAD_RATIO.get(cell, 0.40)
    n_frames = spec["frames"]
    n_rows = len(spec["rows"])

    canonical_rows: dict[str, Image.Image] = {}
    needed_sources: list[str] = []
    for _, src_dir, _ in spec["rows"]:
        if src_dir not in needed_sources:
            needed_sources.append(src_dir)

    missing = []
    for src_dir in needed_sources:
        row_im = Image.new("RGBA", (cell * n_frames, cell), (0, 0, 0, 0))
        if spec["halves"] == ("h0", "h1"):
            full_candidates = [
                resolve_strip_path(input_dir, prefix, src_dir, "2x4", pattern),
                resolve_strip_path(input_dir, prefix, src_dir, None, pattern),
            ]
            full_hit = None
            for cand in dict.fromkeys(full_candidates):
                if cand and os.path.exists(cand):
                    with Image.open(cand) as tmp:
                        if tmp.size == (cell * 8, cell):
                            full_hit = cand
                            break
            if full_hit:
                with Image.open(full_hit) as im_full:
                    row_im.paste(im_full.convert("RGBA"), (0, 0))
            else:
                p0 = resolve_strip_path(input_dir, prefix, src_dir, "h0", pattern)
                p1 = resolve_strip_path(input_dir, prefix, src_dir, "h1", pattern)
                if not os.path.exists(p0):
                    missing.append(p0)
                    continue
                if not os.path.exists(p1):
                    missing.append(p1)
                    continue
                with Image.open(p0) as im0_raw, Image.open(p1) as im1_raw:
                    im0 = im0_raw.convert("RGBA")
                    im1 = im1_raw.convert("RGBA")
                expected = (cell * 4, cell)
                if im0.size != expected:
                    raise ValueError(f"Expected {expected} for {p0}, got {im0.size}")
                if im1.size != expected:
                    raise ValueError(f"Expected {expected} for {p1}, got {im1.size}")
                row_im.paste(im0, (0, 0))
                row_im.paste(im1, (cell * 4, 0))
        else:
            p0 = resolve_strip_path(input_dir, prefix, src_dir, None, pattern)
            if not os.path.exists(p0):
                missing.append(p0)
                continue
            with Image.open(p0) as im0_raw:
                im0 = im0_raw.convert("RGBA")
            expected = (cell * 4, cell)
            if im0.size != expected:
                raise ValueError(f"Expected {expected} for {p0}, got {im0.size}")
            row_im.paste(im0, (0, 0))
        if stabilize or lock_head:
            row_im = stabilize_row_image(row_im, cell, lock_head=lock_head, head_ratio=head_ratio, neck_y_override=neck_y)
        canonical_rows[src_dir] = row_im

    if missing:
        raise FileNotFoundError("Missing canonical strip(s):\n  " + "\n  ".join(missing))

    sheet = Image.new("RGBA", (cell * n_frames, cell * n_rows), (0, 0, 0, 0))
    row_reports = []
    for r_idx, (dir_code, src_dir, do_flip) in enumerate(spec["rows"]):
        row_im = canonical_rows[src_dir]
        if do_flip:
            row_im = flip_strip_cells_h(row_im, cell)
        sheet.paste(row_im, (0, r_idx * cell))
        row_reports.append(qc_row(row_im, cell, dir_code, head_ratio=head_ratio))

    out_dir = os.path.dirname(os.path.abspath(output_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    sheet.save(output_path)

    total_clips = sum(r["clipFrames"] for r in row_reports)
    total_empty = sum(r["emptyFrames"] for r in row_reports)
    max_wobble = max((r["torsoCxWobblePx"] for r in row_reports), default=0.0)
    max_hat_wobble = max((r["hatTipWobblePx"] for r in row_reports), default=0.0)
    max_boil = max((r["headPixelBoilPct"] for r in row_reports), default=0.0)
    max_neck_shear = max((r["neckShearSpanPx"] for r in row_reports), default=0.0)
    max_bob = max((r["bobSpanPx"] for r in row_reports), default=0)
    floating_rows = [r["dir"] for r in row_reports if r.get("floatingFootAlert")]
    passed = (total_clips == 0 and total_empty == 0 and max_wobble <= MAX_WOBBLE_PASS_PX and len(floating_rows) == 0)

    hints = []
    if floating_rows:
        hints.append(f"FLOATING_FOOT alert on {floating_rows}: heel strike moved UP instead of DOWN. Avoid --sym-bob or use 1-shot 2x4 ref2 cards.")
    if lock_head and cell >= 64:
        hints.append("Note: --lock-head on studio_64/heroic_128 can create a rigid head feel; prefer natural 1-shot 2x4 extraction without --lock-head.")
    elif not lock_head and cell <= 48 and (max_hat_wobble >= 1.0 or max_boil >= 14.0):
        hints.append("Oversized hat/head pixel boiling on 32x32/48x48 detected; optional --lock-head can stabilize tall hats.")
    hint = " | ".join(hints) if hints else None

    report = {
        "output": output_path,
        "perspective": perspective,
        "archetype": archetype,
        "cellSize": [cell, cell],
        "sheetSize": [sheet.width, sheet.height],
        "cols": n_frames,
        "rows": [r[0] for r in spec["rows"]],
        "canonicalDirsUsed": needed_sources,
        "autoMirroredDirs": [r[0] for r in spec["rows"] if r[2]],
        "stabilized": bool(stabilize or lock_head),
        "lockHead": bool(lock_head),
        "qc": {
            "pass": passed,
            "totalClipFrames": total_clips,
            "totalEmptyFrames": total_empty,
            "floatingFootRows": floating_rows,
            "maxBobSpanPx": max_bob,
            "maxNeckShearPx": max_neck_shear,
            "maxHeadCxWobblePx": max_wobble,
            "maxHatTipWobblePx": max_hat_wobble,
            "maxHeadPixelBoilPct": max_boil,
            "hint": hint,
            "perRow": row_reports,
        },
    }

    if emit_meta:
        meta_path = os.path.splitext(output_path)[0] + ".meta.json"
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        report["metaFile"] = meta_path

    return report


def run_selftest() -> None:
    import build_mannequin_library as bml
    import extract_nb3_strip as ext

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        man_root = tmp / "man"
        strips = tmp / "strips"
        strips.mkdir()
        bml.build_library(man_root, ["chibi_32"], ["topdown4"], ["walk"], quiet=True)

        cards = man_root / "chibi_32" / "topdown4" / "cards"
        for d in ("S", "E", "N"):
            ext.extract_8_frames_2x4(
                str(cards / f"ref2_walk_{d}_2x4.png"),
                "chibi_32",
                str(strips / f"hero_{d}_2x4.png"),
            )

        out_sheet = tmp / "hero_walk_4dir.png"
        rep = assemble_sheet("topdown4", "chibi_32", str(strips), "hero", str(out_sheet), emit_meta=True)
        assert rep["qc"]["pass"], f"Expected QC pass, got {rep['qc']}"
        assert rep["sheetSize"] == [256, 128]
        assert rep["autoMirroredDirs"] == ["W"]
        assert Path(rep["metaFile"]).exists()

        # Verify custom --pattern works for 8-frame 2x4 strips
        out_pat = tmp / "hero_walk_pattern.png"
        rep_pat = assemble_sheet(
            "topdown4", "chibi_32", str(strips), "hero", str(out_pat),
            pattern="{prefix}_{dir}_2x4.png", stabilize=True,
        )
        assert rep_pat["qc"]["pass"] and rep_pat["sheetSize"] == [256, 128]

    print("SELFTEST PASS: assemble_sheet.py")


def main() -> None:
    ap = argparse.ArgumentParser(description="Assemble extracted character strips into a mirrored sprite sheet with Gait Physics QC.")
    ap.add_argument("--perspective", choices=list(PERSPECTIVE_SPECS.keys()), help="Sheet layout perspective")
    ap.add_argument("--archetype", choices=list(ARCH_CELL.keys()), help="Body archetype")
    ap.add_argument("--input-dir", help="Directory containing extracted strip PNGs")
    ap.add_argument("--prefix", default="", help="Filename prefix (e.g. hero)")
    ap.add_argument("--pattern", default=None, help="Optional custom format string with {prefix}, {dir}, {half}")
    ap.add_argument("--output", help="Output assembled sprite sheet PNG path")
    ap.add_argument("--emit-meta", action="store_true", help="Emit sidecar .meta.json")
    ap.add_argument("--stabilize", action="store_true", help="Run 2D core-band horizontal alignment")
    ap.add_argument("--lock-head", action="store_true", help="Optional rigid head+hat lock (32x32/48x48 tall hats only)")
    ap.add_argument("--head-ratio", type=float, default=None, help="Head+hat height fraction")
    ap.add_argument("--neck-y", type=int, default=None, help="Optional explicit chin/collar seam Y row")
    ap.add_argument("--selftest", action="store_true", help="Run built-in verification self-test")
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        return

    if not args.perspective or not args.archetype or not args.input_dir or not args.output:
        ap.error("--perspective, --archetype, --input-dir, and --output are required unless --selftest is set")

    rep = assemble_sheet(
        perspective=args.perspective,
        archetype=args.archetype,
        input_dir=args.input_dir,
        prefix=args.prefix,
        output_path=args.output,
        pattern=args.pattern,
        emit_meta=args.emit_meta,
        stabilize=args.stabilize,
        lock_head=args.lock_head,
        head_ratio=args.head_ratio,
        neck_y=args.neck_y,
    )
    print(json.dumps(rep, indent=2, ensure_ascii=False))
    if not rep["qc"]["pass"]:
        sys.exit(EXIT_CODE_QC_FAILED)


if __name__ == "__main__":
    main()
