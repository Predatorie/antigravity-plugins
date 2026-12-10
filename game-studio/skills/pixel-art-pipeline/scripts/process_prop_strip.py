#!/usr/bin/env python3
"""End-to-end processor for Technique-5 magenta-grid prop, vehicle, and VFX strips.

Pipeline:
1. Slice CxR magenta grid -> horizontal RGBA strip (slice_sprites.py --bg-mode magenta)
2. Quantize colors onto shared Act/game palette (snap_palette.py --keep-size)
3. Stamp uniform 1-px outline + export .aseprite/.png/.json via Aseprite CLI (optional)
4. Generate & validate matching pixel-aligned normal map (*_n.png)
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent


def find_aseprite_binary() -> str | None:
    env_bin = os.environ.get("ASEPRITE")
    if env_bin and Path(env_bin).exists():
        return env_bin

    on_path = shutil.which("aseprite")
    if on_path:
        return on_path

    candidates = [
        Path("/Applications/Aseprite.app/Contents/MacOS/aseprite"),
        Path(os.path.expanduser("~/Applications/Aseprite.app/Contents/MacOS/aseprite")),
        Path("C:/Program Files/Aseprite/Aseprite.exe"),
        Path("C:/Program Files (x86)/Steam/steamapps/common/Aseprite/Aseprite.exe"),
        Path(os.path.expanduser("~/.local/share/Steam/steamapps/common/Aseprite/aseprite")),
    ]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    return None


def resolve_sibling_script(name: str) -> Path:
    local_tools = Path("tools") / name
    if local_tools.exists():
        return local_tools
    return SCRIPT_DIR / name


def process_strip(
    src: Path,
    out_png: Path,
    cols: int,
    rows: int,
    frames: int,
    cell_w: int,
    cell_h: int,
    palette: Path | None,
    tag: str,
    fps: int,
    align: str,
    use_aseprite: bool,
    make_normal: bool,
    fx_meta: bool,
    anchor_x: int | None,
    anchor_y: int | None,
) -> None:
    py = sys.executable or "python3"
    slice_script = resolve_sibling_script("slice_sprites.py")
    snap_script = resolve_sibling_script("snap_palette.py")
    ase_lua = resolve_sibling_script("aseprite_import_strip.lua")
    gen_norm = resolve_sibling_script("generate_normals.py")
    val_norm = resolve_sibling_script("validate_normals.py")

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        sliced = tmp / "sliced.png"
        snapped = tmp / "snapped.png"

        # 1. Slice magenta grid
        subprocess.check_call(
            [
                py,
                str(slice_script),
                str(src),
                str(sliced),
                "--cell-w",
                str(cell_w),
                "--cell-h",
                str(cell_h),
                "--sprite",
                out_png.stem,
                "--action",
                tag,
                "--fps",
                str(fps),
                "--expect-frames",
                str(frames),
                "--bg-mode",
                "magenta",
                "--grid-cols",
                str(cols),
                "--grid-rows",
                str(rows),
                "--align",
                align,
                "--max-height-jitter",
                "-1",
            ]
        )

        # 2. Optional shared-palette snap
        if palette and palette.exists():
            subprocess.check_call(
                [
                    py,
                    str(snap_script),
                    "--input",
                    str(sliced),
                    "--output",
                    str(snapped),
                    "--palette",
                    str(palette),
                    "--subset",
                    "all",
                    "--keep-size",
                ]
            )
        else:
            snapped.write_bytes(sliced.read_bytes())

        out_png.parent.mkdir(parents=True, exist_ok=True)
        # 3. Aseprite CLI 1-px outline + .aseprite + .png + .json
        aseprite_bin = find_aseprite_binary() if use_aseprite else None
        if aseprite_bin and ase_lua.exists():
            ase_out = out_png.with_suffix(".aseprite")
            duration = round(1.0 / max(1, fps), 3)
            subprocess.check_call(
                [
                    aseprite_bin,
                    "-b",
                    "--script-param",
                    f"src={snapped}",
                    "--script-param",
                    f"ase={ase_out}",
                    "--script-param",
                    f"out={out_png}",
                    "--script-param",
                    f"tag={tag}",
                    "--script-param",
                    f"cell_w={cell_w}",
                    "--script-param",
                    f"cell_h={cell_h}",
                    "--script-param",
                    f"duration={duration}",
                    "--script",
                    str(ase_lua),
                ]
            )
        else:
            if use_aseprite:
                print("NOTE: Aseprite CLI not found on PATH or ASEPRITE env var; writing snapped PNG without .aseprite outline pass.")
            out_png.write_bytes(snapped.read_bytes())

        if fx_meta:
            ax = anchor_x if anchor_x is not None else cell_w // 2
            ay = anchor_y if anchor_y is not None else cell_h // 2
            meta = {
                "frameWidth": cell_w,
                "frameHeight": cell_h,
                "frames": frames,
                "fps": fps,
                "anchorX": ax,
                "anchorY": ay,
                "sheetWidth": cell_w * frames,
                "sheetHeight": cell_h,
            }
            out_png.with_suffix(".json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

        # 4. Generate + validate normal map
        if make_normal:
            norm_out = out_png.with_name(f"{out_png.stem}_n.png")
            subprocess.check_call(
                [
                    py,
                    str(gen_norm),
                    "--sprite",
                    str(out_png),
                    "--output",
                    str(norm_out),
                    "--cell",
                    str(cell_w),
                ]
            )
            subprocess.check_call(
                [
                    py,
                    str(val_norm),
                    "--diffuse",
                    str(out_png),
                    "--normal",
                    str(norm_out),
                ]
            )


def main() -> None:
    parser = argparse.ArgumentParser(description="Process a magenta-grid prop/vehicle/FX sheet into shipped assets.")
    parser.add_argument("src", type=Path)
    parser.add_argument("out_png", type=Path)
    parser.add_argument("--cols", type=int, required=True)
    parser.add_argument("--rows", type=int, required=True)
    parser.add_argument("--frames", type=int, required=True)
    parser.add_argument("--cell-w", type=int, required=True)
    parser.add_argument("--cell-h", type=int, required=True)
    parser.add_argument("--palette", type=Path, default=None, help="Optional shared Act/game palette JSON.")
    parser.add_argument("--tag", default="anim")
    parser.add_argument("--fps", type=int, default=10)
    parser.add_argument("--align", choices=("bottom", "center"), default="bottom")
    parser.add_argument("--no-aseprite", action="store_true")
    parser.add_argument("--no-normal", action="store_true")
    parser.add_argument("--fx-meta", action="store_true", help="Write FX metadata JSON schema.")
    parser.add_argument("--anchor-x", type=int, default=None)
    parser.add_argument("--anchor-y", type=int, default=None)
    args = parser.parse_args()

    process_strip(
        args.src,
        args.out_png,
        args.cols,
        args.rows,
        args.frames,
        args.cell_w,
        args.cell_h,
        args.palette,
        args.tag,
        args.fps,
        args.align,
        use_aseprite=not args.no_aseprite,
        make_normal=not args.no_normal,
        fx_meta=args.fx_meta,
        anchor_x=args.anchor_x,
        anchor_y=args.anchor_y,
    )


if __name__ == "__main__":
    main()
