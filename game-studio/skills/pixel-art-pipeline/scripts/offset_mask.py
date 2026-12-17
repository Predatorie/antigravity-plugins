#!/usr/bin/env python3
"""Roll a tile by half its dimensions and emit a lossless RGB seam-inpaint mask.

Used to make generated 2D pixel-art tiles wrap seamlessly across both axes:
  1. Roll the raw tile by (height // 2, width // 2) so the outer borders meet in
     the center, and write a matching RGB PNG mask with a centered white cross
     (default 14% width/height = 7% half-band on each side of the seam).
  2. Inpaint only the masked cross seam (with gemini-api image --mask or an
     image editor), preserving exact input resolution.
  3. Optionally run --unroll to roll the healed tile back to its original phase.

Cross-platform (Linux, macOS, Windows); requires only Pillow and NumPy.
"""

from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

DEFAULT_SEAM_RATIO = 0.14
MIN_SEAM_RATIO = 0.02
MAX_SEAM_RATIO = 0.50
MASK_KEEP_VALUE = 0
MASK_EDIT_VALUE = 255
RGB_CHANNELS = 3
MIN_TILE_DIM = 8
MIN_HALF_BAND_PX = 1
PNG_FORMAT = "PNG"
RGB_MODE = "RGB"
RGBA_MODE = "RGBA"


def _check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _validate_seam_ratio(seam_ratio: float) -> None:
    if not (MIN_SEAM_RATIO <= seam_ratio <= MAX_SEAM_RATIO):
        raise ValueError(
            f"seam_ratio must be between {MIN_SEAM_RATIO} and {MAX_SEAM_RATIO}, got {seam_ratio}"
        )


def _load_tile(src_path: Path) -> tuple[np.ndarray, str]:
    if not src_path.is_file():
        raise FileNotFoundError(f"Input tile not found: {src_path}")
    with Image.open(src_path) as raw:
        mode = RGBA_MODE if ("A" in raw.getbands() or "transparency" in raw.info) else RGB_MODE
        arr = np.array(raw.convert(mode))
    return arr, mode


def build_seam_mask(height: int, width: int, seam_ratio: float = DEFAULT_SEAM_RATIO) -> np.ndarray:
    """Return an (H, W, 3) uint8 RGB mask (no alpha) with a white central seam cross."""
    _validate_seam_ratio(seam_ratio)
    if height < MIN_TILE_DIM or width < MIN_TILE_DIM:
        raise ValueError(f"Tile dimensions must be at least {MIN_TILE_DIM}x{MIN_TILE_DIM}, got {width}x{height}")

    mask = np.full((height, width, RGB_CHANNELS), MASK_KEEP_VALUE, dtype=np.uint8)
    half_h = max(MIN_HALF_BAND_PX, int(round(height * (seam_ratio / 2.0))))
    half_w = max(MIN_HALF_BAND_PX, int(round(width * (seam_ratio / 2.0))))

    cy = height // 2
    cx = width // 2
    y0 = max(0, cy - half_h)
    y1 = min(height, cy + half_h)
    x0 = max(0, cx - half_w)
    x1 = min(width, cx + half_w)

    mask[y0:y1, :, :] = MASK_EDIT_VALUE
    mask[:, x0:x1, :] = MASK_EDIT_VALUE
    return mask


def roll_tile_and_mask(
    src_path: Path,
    rolled_out: Path,
    mask_out: Path,
    seam_ratio: float = DEFAULT_SEAM_RATIO,
) -> tuple[int, int]:
    """Roll an input image by (H//2, W//2) and save both rolled PNG and RGB seam mask."""
    if rolled_out.resolve() == mask_out.resolve():
        raise ValueError(f"--rolled-out and --mask-out must be distinct paths, got {rolled_out}")

    arr, mode = _load_tile(src_path)
    height, width = arr.shape[:2]
    mask = build_seam_mask(height, width, seam_ratio=seam_ratio)
    rolled = np.roll(arr, shift=(height // 2, width // 2), axis=(0, 1))

    rolled_out.parent.mkdir(parents=True, exist_ok=True)
    mask_out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rolled, mode=mode).save(rolled_out, PNG_FORMAT)
    Image.fromarray(mask, mode=RGB_MODE).save(mask_out, PNG_FORMAT)
    return width, height


def unroll_tile(src_path: Path, out_path: Path) -> tuple[int, int]:
    """Roll a seam-healed tile back by -(H//2, W//2) to restore original alignment."""
    arr, mode = _load_tile(src_path)
    height, width = arr.shape[:2]
    unrolled = np.roll(arr, shift=(-(height // 2), -(width // 2)), axis=(0, 1))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(unrolled, mode=mode).save(out_path, PNG_FORMAT)
    return width, height


def run_selftest() -> None:
    white_px = np.array([MASK_EDIT_VALUE] * RGB_CHANNELS, dtype=np.uint8)
    black_px = np.array([MASK_KEEP_VALUE] * RGB_CHANNELS, dtype=np.uint8)

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        src = tmp / "tile.png"
        rolled = tmp / "tile_rolled.png"
        mask = tmp / "tile_mask.png"
        restored = tmp / "tile_restored.png"

        # 1. Build asymmetric 64x48 RGB tile and verify roll + mask + exact band bounds + unroll
        tile = np.zeros((48, 64, RGB_CHANNELS), dtype=np.uint8)
        tile[:24, :32] = (200, 40, 40)
        tile[:24, 32:] = (40, 200, 40)
        tile[24:, :32] = (40, 40, 200)
        tile[24:, 32:] = (220, 200, 40)
        Image.fromarray(tile, mode=RGB_MODE).save(src, PNG_FORMAT)

        w, h = roll_tile_and_mask(src, rolled, mask, seam_ratio=DEFAULT_SEAM_RATIO)
        _check((w, h) == (64, 48), f"Expected 64x48, got {w}x{h}")

        with Image.open(rolled) as rim:
            r_arr = np.array(rim)
            _check(rim.mode == RGB_MODE, f"Expected RGB rolled output, got {rim.mode}")
        _check(np.array_equal(r_arr[24:, 32:], tile[:24, :32]), "Half-tile roll mismatch")

        with Image.open(mask) as mim:
            _check(mim.mode == RGB_MODE, f"Mask must be lossless RGB (no alpha), got {mim.mode}")
            m_arr = np.array(mim)
        # half_h = round(48 * 0.07) = 3 -> y0 = 21, y1 = 27; half_w = round(64 * 0.07) = 4 -> x0 = 28, x1 = 36
        _check(np.array_equal(m_arr[24, 32], white_px), "Center of cross mask must be white (255,255,255)")
        _check(np.array_equal(m_arr[0, 0], black_px), "Corner of cross mask must be black (0,0,0)")
        _check(np.array_equal(m_arr[21, 0], white_px) and np.array_equal(m_arr[20, 0], black_px), "Y seam boundary mismatch")
        _check(np.array_equal(m_arr[0, 28], white_px) and np.array_equal(m_arr[0, 27], black_px), "X seam boundary mismatch")

        unroll_tile(rolled, restored)
        with Image.open(restored) as uim:
            _check(np.array_equal(np.array(uim), tile), "Unroll did not restore original tile exactly")

        # 2. Verify RGBA input preserves RGBA on rolled output while mask stays strictly RGB
        rgba_src = tmp / "rgba_tile.png"
        rgba_rolled = tmp / "rgba_rolled.png"
        rgba_mask = tmp / "rgba_mask.png"
        rgba_arr = np.full((32, 32, 4), (100, 150, 200, 128), dtype=np.uint8)
        Image.fromarray(rgba_arr, mode=RGBA_MODE).save(rgba_src, PNG_FORMAT)
        roll_tile_and_mask(rgba_src, rgba_rolled, rgba_mask)
        with Image.open(rgba_rolled) as rrim, Image.open(rgba_mask) as rmim:
            _check(rrim.mode == RGBA_MODE, f"RGBA tile should roll as RGBA, got {rrim.mode}")
            _check(rmim.mode == RGB_MODE, f"Mask for RGBA tile must still be RGB, got {rmim.mode}")

        # 3. Verify invalid seam ratio and undersized tiles fail closed
        for fn, label in (
            (lambda: build_seam_mask(32, 32, seam_ratio=0.90), "out-of-range seam_ratio"),
            (lambda: build_seam_mask(4, 32), "undersized tile"),
            (lambda: roll_tile_and_mask(src, rolled, rolled), "equal rolled_out and mask_out"),
        ):
            raised = False
            try:
                fn()
            except ValueError:
                raised = True
            _check(raised, f"Expected ValueError for {label}")

        # 4. Verify odd dimensions round-trip cleanly (33x25)
        odd_src = tmp / "odd.png"
        odd_rolled = tmp / "odd_rolled.png"
        odd_mask = tmp / "odd_mask.png"
        odd_restored = tmp / "odd_restored.png"
        odd = np.arange(25 * 33 * RGB_CHANNELS, dtype=np.uint8).reshape((25, 33, RGB_CHANNELS))
        Image.fromarray(odd, mode=RGB_MODE).save(odd_src, PNG_FORMAT)
        roll_tile_and_mask(odd_src, odd_rolled, odd_mask)
        unroll_tile(odd_rolled, odd_restored)
        with Image.open(odd_restored) as ouim:
            _check(np.array_equal(np.array(ouim), odd), "Odd-dimension unroll round-trip failed")

    print("OFFSET_MASK_SELFTEST_OK")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Roll a 2D tile by half its dimensions and emit a lossless RGB seam-inpaint mask."
    )
    parser.add_argument("--input", type=Path, help="Input tile PNG path.")
    parser.add_argument("--rolled-out", type=Path, help="Output half-rolled tile PNG path.")
    parser.add_argument("--mask-out", type=Path, help="Output lossless RGB seam mask PNG path.")
    parser.add_argument(
        "--seam-ratio",
        type=float,
        default=DEFAULT_SEAM_RATIO,
        help=f"Total seam cross width as fraction of tile size (default: {DEFAULT_SEAM_RATIO}).",
    )
    parser.add_argument("--unroll", action="store_true", help="Roll a seam-healed tile back to original phase.")
    parser.add_argument("--output", type=Path, help="Output path when using --unroll.")
    parser.add_argument("--selftest", action="store_true", help="Run built-in verification self-test.")
    args = parser.parse_args()

    if args.selftest:
        run_selftest()
        return

    if args.unroll:
        if not args.input or not args.output:
            parser.error("--unroll requires --input and --output.")
        w, h = unroll_tile(args.input, args.output)
        print(f"Unrolled {w}x{h} tile -> {args.output}")
        return

    if args.output is not None:
        parser.error("--output is only valid with --unroll; use --rolled-out and --mask-out.")

    if not args.input:
        parser.error("Provide --input (or --selftest).")

    rolled_out = args.rolled_out or args.input.with_name(f"{args.input.stem}_rolled.png")
    mask_out = args.mask_out or args.input.with_name(f"{args.input.stem}_mask.png")
    w, h = roll_tile_and_mask(args.input, rolled_out, mask_out, seam_ratio=args.seam_ratio)
    print(f"Rolled {w}x{h} tile -> {rolled_out} (mask: {mask_out})")


if __name__ == "__main__":
    main()
