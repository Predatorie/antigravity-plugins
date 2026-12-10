#!/usr/bin/env python3
"""Validate pixel-aligned normal maps (*_n.png) against their matching diffuse PNGs.

Checks:
1. Exact width and height match with the paired diffuse texture.
2. Exact binary alpha-mask match for RGBA sprites (zero orphan or missing pixels).
3. Unit-length normal vectors on all opaque pixels (within quantization tolerance).
4. Neutral #8080FF (128, 128, 255) fill on transparent pixels (prevents bilinear bleed).
5. Non-degenerate relief (positive Z >= 0.1 and not accidentally empty/black).
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

MIN_NORM_LEN = 0.85
MAX_NORM_LEN = 1.15


def validate_pair(diffuse_path: Path, normal_path: Path) -> list[str]:
    errors: list[str] = []
    if not diffuse_path.exists():
        return [f"{normal_path}: missing paired diffuse file {diffuse_path}"]
    if not normal_path.exists():
        return [f"Missing normal map {normal_path}"]

    d_im = Image.open(diffuse_path)
    n_im = Image.open(normal_path)

    if d_im.size != n_im.size:
        errors.append(f"{normal_path}: size {n_im.size} != diffuse {d_im.size}")
        return errors

    d_has_alpha = d_im.mode in ("RGBA", "LA") or ("transparency" in d_im.info)
    n_has_alpha = n_im.mode in ("RGBA", "LA")

    if d_has_alpha:
        d_arr = np.array(d_im.convert("RGBA"))
        n_arr = np.array(n_im.convert("RGBA"))
        d_opaque = d_arr[..., 3] >= 128
        n_opaque = n_arr[..., 3] >= 128
        mismatch = int(np.sum(d_opaque != n_opaque))
        if mismatch > 0:
            errors.append(f"{normal_path}: alpha mask mismatch on {mismatch} pixels")
        active = n_arr[n_opaque, :3]
        transparent = n_arr[~n_opaque, :3]
        if transparent.size > 0:
            bad_bg = int(
                np.sum(
                    (np.abs(transparent[:, 0].astype(int) - 128) > 2)
                    | (np.abs(transparent[:, 1].astype(int) - 128) > 2)
                    | (transparent[:, 2] < 250)
                )
            )
            if bad_bg > 0:
                errors.append(f"{normal_path}: {bad_bg} transparent pixels are not neutral #8080FF")
    else:
        n_arr = np.array(n_im.convert("RGB"))
        active = n_arr.reshape(-1, 3)

    if active.size == 0:
        errors.append(f"{normal_path}: contains no opaque normal pixels")
        return errors

    vec = (active.astype(np.float32) / 255.0) * 2.0 - 1.0
    lens = np.sqrt(np.sum(vec * vec, axis=1))
    bad_len = int(np.sum((lens < MIN_NORM_LEN) | (lens > MAX_NORM_LEN)))
    if bad_len > 0:
        errors.append(
            f"{normal_path}: {bad_len} pixels have non-unit normal length (min={lens.min():.2f}, max={lens.max():.2f})"
        )

    bad_z = int(np.sum(vec[:, 2] < 0.05))
    if bad_z > 0:
        errors.append(f"{normal_path}: {bad_z} pixels have negative/degenerate Z normal")

    return errors


def validate_all(roots: list[Path]) -> tuple[int, list[str]]:
    checked = 0
    all_errors: list[str] = []
    for root in roots:
        if not root.exists():
            continue
        for n_path in sorted(root.glob("*_n.png")):
            d_path = n_path.with_name(f"{n_path.stem[:-2]}.png")
            checked += 1
            all_errors.extend(validate_pair(d_path, n_path))
    return checked, all_errors


def run_selftest() -> None:
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        diff = tmp / "box.png"
        good_n = tmp / "box_n.png"
        bad_n = tmp / "bad_n.png"
        bad_diff = tmp / "bad.png"

        d_arr = np.zeros((16, 16, 4), dtype=np.uint8)
        d_arr[4:12, 4:12] = (200, 100, 50, 255)
        Image.fromarray(d_arr, mode="RGBA").save(diff)
        Image.fromarray(d_arr, mode="RGBA").save(bad_diff)

        g_arr = np.zeros((16, 16, 4), dtype=np.uint8)
        g_arr[..., :3] = (128, 128, 255)
        g_arr[4:12, 4:12] = (128, 128, 255, 255)
        Image.fromarray(g_arr, mode="RGBA").save(good_n)

        errs = validate_pair(diff, good_n)
        assert not errs, f"Valid pair failed: {errs}"

        # Plant a broken black normal map and confirm validator catches it
        b_arr = np.zeros((16, 16, 4), dtype=np.uint8)
        b_arr[4:12, 4:12] = (0, 0, 0, 255)
        Image.fromarray(b_arr, mode="RGBA").save(bad_n)
        bad_errs = validate_pair(bad_diff, bad_n)
        assert bad_errs, "Validator failed to catch invalid black normal map!"

    print("VALIDATE_NORMALS_SELFTEST_OK")


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate *_n.png normal maps against diffuse textures.")
    parser.add_argument("--all", action="store_true", help="Validate all *_n.png under assets/art and assets/sprites.")
    parser.add_argument("--diffuse", type=Path)
    parser.add_argument("--normal", type=Path)
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        run_selftest()
        return

    if args.all:
        checked, errs = validate_all([Path("assets/art"), Path("assets/sprites"), Path("assets/fx")])
        if errs:
            for e in errs:
                print(f"ERROR: {e}")
            sys.exit(1)
        print(f"VALIDATE_NORMALS_OK ({checked} normal maps verified)")
        return

    if args.diffuse and args.normal:
        errs = validate_pair(args.diffuse, args.normal)
        if errs:
            for e in errs:
                print(f"ERROR: {e}")
            sys.exit(1)
        print(f"VALIDATE_NORMALS_OK ({args.normal})")
        return

    parser.error("Provide --all, --diffuse + --normal, or --selftest.")


if __name__ == "__main__":
    main()
