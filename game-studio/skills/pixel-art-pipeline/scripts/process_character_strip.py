#!/usr/bin/env python3
"""End-to-end processor for 2-Bone IK mannequin-stamped NB3 character animations.

Chains the clean-room nb3-pixel-character-craft extraction & gait QC tools
directly into the studio pixel-art finish pipeline:
  1. Extract raw NB3 2x4 (8-frame) or 1x4 (h0+h1) strip (extract_nb3_strip.py)
     OR assemble + auto-mirror multi-direction strips (assemble_sheet.py)
  2. Audit Gait Physics QC (floatingFootAlert, clipping, wobble, neck shear)
  3. Quantize onto shared Act/game palette (snap_palette.py --keep-size)
  4. Optional Aseprite CLI 1-px exterior outline (per row for multi-row sheets)
  5. Optional pixel-aligned 2D normal map + validation (generate_normals.py + validate_normals.py)

Cross-platform (Linux, macOS, Windows); never hardcodes machine-local paths.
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

import numpy as np
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from assemble_sheet import ARCH_CELL, MAX_WOBBLE_PASS_PX, PERSPECTIVE_SPECS, assemble_sheet
from extract_nb3_strip import detect_layout, extract_4_frames, extract_8_frames_2x4
from stabilize_strip import EXIT_CODE_QC_FAILED, measure_strip_qc, stabilize_strip


def find_aseprite_binary() -> str | None:
    env_bin = os.environ.get("ASEPRITE")
    if env_bin and Path(env_bin).is_file():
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
        if candidate.is_file():
            return str(candidate)
    return None


def resolve_sibling_script(name: str) -> Path:
    sibling = SCRIPT_DIR / name
    if not sibling.is_file():
        raise FileNotFoundError(f"Required sibling script missing next to {SCRIPT_DIR}: {name}")
    return sibling


def apply_aseprite_outline(
    snapped_png: Path,
    out_png: Path,
    cell: int,
    tag: str,
    fps: int,
    aseprite_bin: str,
    ase_lua: Path,
    tmp: Path,
) -> None:
    """Run Aseprite 1-px outline pass; splits multi-row sheets by row so row layout is preserved."""
    row_inputs: list[Path] = []
    with Image.open(snapped_png) as im:
        width, height = im.size
        n_rows = height // cell
        if height % cell != 0 or n_rows < 1 or width % cell != 0 or width < cell:
            raise ValueError(f"Expected sheet divisible by {cell}x{cell}, got {width}x{height}")
        if n_rows > 1:
            rgba = im.convert("RGBA")
            for r in range(n_rows):
                row_in = tmp / f"row_{r}_in.png"
                rgba.crop((0, r * cell, width, (r + 1) * cell)).save(row_in)
                row_inputs.append(row_in)

    duration = round(1.0 / max(1, fps), 3)
    if n_rows == 1:
        ase_out = out_png.with_suffix(".aseprite")
        subprocess.check_call([
            aseprite_bin,
            "-b",
            "--script-param", f"src={snapped_png}",
            "--script-param", f"ase={ase_out}",
            "--script-param", f"out={out_png}",
            "--script-param", f"tag={tag}",
            "--script-param", f"cell_w={cell}",
            "--script-param", f"cell_h={cell}",
            "--script-param", f"duration={duration}",
            "--script", str(ase_lua),
        ])
        return

    # Multi-row sheet: outline each horizontal direction strip independently, then restitch.
    stitched = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    for r, row_in in enumerate(row_inputs):
        row_out = tmp / f"row_{r}_out.png"
        row_ase = tmp / f"row_{r}.aseprite"
        subprocess.check_call([
            aseprite_bin,
            "-b",
            "--script-param", f"src={row_in}",
            "--script-param", f"ase={row_ase}",
            "--script-param", f"out={row_out}",
            "--script-param", f"tag={tag}_r{r}",
            "--script-param", f"cell_w={cell}",
            "--script-param", f"cell_h={cell}",
            "--script-param", f"duration={duration}",
            "--script", str(ase_lua),
        ])
        with Image.open(row_out) as outlined_row:
            stitched.paste(outlined_row.convert("RGBA"), (0, r * cell))
    stitched.save(out_png)


def finish_sheet(
    raw_sheet: Path,
    out_png: Path,
    cell: int,
    palette: Path | None,
    tag: str,
    fps: int,
    use_aseprite: bool,
    make_normal: bool,
    tmp: Path,
) -> Path | None:
    """Apply palette snap, optional Aseprite 1-px outline, and optional 2D normal map."""
    py = sys.executable or "python3"
    snap_script = resolve_sibling_script("snap_palette.py")
    ase_lua = resolve_sibling_script("aseprite_import_strip.lua")
    gen_norm = resolve_sibling_script("generate_normals.py")
    val_norm = resolve_sibling_script("validate_normals.py")

    snapped = tmp / "snapped.png"
    if palette is not None:
        if not palette.is_file():
            raise FileNotFoundError(f"Palette file not found: {palette}")
        if not snap_script.is_file():
            raise FileNotFoundError(f"Required sibling script not found: {snap_script}")
        subprocess.check_call([
            py,
            str(snap_script),
            "--input", str(raw_sheet),
            "--output", str(snapped),
            "--palette", str(palette),
            "--subset", "all",
            "--keep-size",
        ])
    else:
        snapped.write_bytes(raw_sheet.read_bytes())

    out_png.parent.mkdir(parents=True, exist_ok=True)
    aseprite_bin = find_aseprite_binary() if use_aseprite else None
    if use_aseprite and aseprite_bin and ase_lua.is_file():
        apply_aseprite_outline(snapped, out_png, cell, tag, fps, aseprite_bin, ase_lua, tmp)
    else:
        if use_aseprite:
            if not aseprite_bin:
                print("NOTE: Aseprite CLI not found on PATH or ASEPRITE env var; writing PNG without .aseprite outline pass.")
            else:
                print(f"NOTE: Aseprite outline script not found at {ase_lua}; writing PNG without .aseprite outline pass.")
        out_png.write_bytes(snapped.read_bytes())

    if make_normal:
        if not gen_norm.is_file() or not val_norm.is_file():
            raise FileNotFoundError(
                f"Required normal-map scripts missing ({gen_norm}, {val_norm}); pass --no-normal to skip."
            )
        norm_out = out_png.with_name(f"{out_png.stem}_n.png")
        subprocess.check_call([
            py,
            str(gen_norm),
            "--sprite", str(out_png),
            "--output", str(norm_out),
            "--cell", str(cell),
        ])
        subprocess.check_call([
            py,
            str(val_norm),
            "--diffuse", str(out_png),
            "--normal", str(norm_out),
        ])
        return norm_out
    return None


def process_single(
    raw_input: Path,
    out_png: Path,
    archetype: str,
    layout: str,
    palette: Path | None,
    tag: str,
    fps: int,
    stabilize: bool,
    lock_head: bool,
    use_aseprite: bool,
    make_normal: bool,
) -> dict:
    cell = ARCH_CELL[archetype]
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        extracted = tmp / "extracted.png"
        chosen = detect_layout(str(raw_input), archetype) if layout == "auto" else layout
        if chosen == "2x4":
            ext_rep = extract_8_frames_2x4(str(raw_input), archetype, str(extracted))
        else:
            ext_rep = extract_4_frames(str(raw_input), archetype, str(extracted))

        working = extracted
        if stabilize or lock_head:
            stab_path = tmp / "stabilized.png"
            stabilize_strip(str(extracted), str(stab_path), lock_head=lock_head)
            working = stab_path

        with Image.open(working) as im:
            qc = measure_strip_qc(np.array(im.convert("RGBA")), cell)
        passed = (
            qc["clipFrames"] == 0
            and qc["emptyFrames"] == 0
            and qc["torsoCxWobblePx"] <= MAX_WOBBLE_PASS_PX
            and not qc["floatingFootAlert"]
        )
        norm_out = finish_sheet(working, out_png, cell, palette, tag, fps, use_aseprite, make_normal, tmp)
        return {
            "mode": "single",
            "output": str(out_png),
            "normal": str(norm_out) if norm_out else None,
            "extract": ext_rep,
            "qc": {**qc, "pass": passed},
        }


def process_multidir(
    input_dir: Path,
    out_png: Path,
    perspective: str,
    archetype: str,
    prefix: str,
    palette: Path | None,
    tag: str,
    fps: int,
    stabilize: bool,
    lock_head: bool,
    use_aseprite: bool,
    make_normal: bool,
) -> dict:
    cell = ARCH_CELL[archetype]
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        assembled = tmp / "assembled.png"
        rep = assemble_sheet(
            perspective=perspective,
            archetype=archetype,
            input_dir=str(input_dir),
            prefix=prefix,
            output_path=str(assembled),
            emit_meta=False,
            stabilize=stabilize,
            lock_head=lock_head,
        )
        norm_out = finish_sheet(assembled, out_png, cell, palette, tag, fps, use_aseprite, make_normal, tmp)
        rep["output"] = str(out_png)
        rep["normal"] = str(norm_out) if norm_out else None
        meta_path = out_png.with_suffix(".meta.json")
        meta_path.write_text(json.dumps(rep, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        rep["metaFile"] = str(meta_path)
        return rep


def run_selftest() -> None:
    import build_mannequin_library as bml

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        man_root = tmp / "man"
        bml.build_library(man_root, ["chibi_32"], ["topdown4"], ["walk"], quiet=True)
        cards = man_root / "chibi_32" / "topdown4" / "cards"

        # 1. Single-direction pilot test
        pilot_out = tmp / "out" / "hero_S.png"
        r1 = process_single(
            raw_input=cards / "ref2_walk_S_2x4.png",
            out_png=pilot_out,
            archetype="chibi_32",
            layout="auto",
            palette=None,
            tag="walk",
            fps=10,
            stabilize=False,
            lock_head=False,
            use_aseprite=False,
            make_normal=False,
        )
        assert r1["qc"]["pass"] and pilot_out.exists(), f"Pilot failed: {r1}"

        # 2. Multi-direction assemble + finish test
        strips = tmp / "strips"
        strips.mkdir()
        for d in ("S", "E", "N"):
            extract_8_frames_2x4(
                str(cards / f"ref2_walk_{d}_2x4.png"),
                "chibi_32",
                str(strips / f"hero_{d}_2x4.png"),
            )
        sheet_out = tmp / "out" / "hero_walk_4dir.png"
        has_norm_tools = (
            resolve_sibling_script("generate_normals.py").exists()
            and resolve_sibling_script("validate_normals.py").exists()
        )
        r2 = process_multidir(
            input_dir=strips,
            out_png=sheet_out,
            perspective="topdown4",
            archetype="chibi_32",
            prefix="hero",
            palette=None,
            tag="walk",
            fps=10,
            stabilize=False,
            lock_head=False,
            use_aseprite=False,
            make_normal=has_norm_tools,
        )
        assert r2["qc"]["pass"] and sheet_out.exists() and Path(r2["metaFile"]).exists()
        if has_norm_tools:
            assert r2["normal"] and Path(r2["normal"]).exists(), f"Expected *_n.png normal map: {r2}"
            with Image.open(r2["normal"]) as nim:
                assert nim.size == (256, 128)
        with Image.open(sheet_out) as im:
            assert im.size == (256, 128)

        # 3. Verify missing --palette fails closed instead of silently skipping
        missing_raised = False
        try:
            process_single(
                raw_input=cards / "ref2_walk_S_2x4.png",
                out_png=tmp / "out" / "missing_pal.png",
                archetype="chibi_32",
                layout="auto",
                palette=tmp / "does_not_exist.json",
                tag="walk",
                fps=10,
                stabilize=False,
                lock_head=False,
                use_aseprite=False,
                make_normal=False,
            )
        except FileNotFoundError:
            missing_raised = True
        assert missing_raised, "Missing --palette should raise FileNotFoundError"

    print("SELFTEST PASS: process_character_strip.py")


def main() -> None:
    ap = argparse.ArgumentParser(description="End-to-end processor for mannequin-stamped NB3 pixel character animations.")
    ap.add_argument("--input", type=Path, default=None, help="Raw NB3 single-direction sheet (pilot mode)")
    ap.add_argument("--input-dir", type=Path, default=None, help="Directory of extracted strips (multi-direction mode)")
    ap.add_argument("--perspective", choices=list(PERSPECTIVE_SPECS.keys()), default=None, help="Required with --input-dir")
    ap.add_argument("--prefix", default="", help="Strip filename prefix for --input-dir")
    ap.add_argument("--archetype", choices=list(ARCH_CELL.keys()), default=None, help="Body archetype")
    ap.add_argument("--layout", default="auto", choices=["auto", "1x4", "2x4"], help="Card layout for --input")
    ap.add_argument("--output", type=Path, default=None, help="Final output PNG path")
    ap.add_argument("--palette", type=Path, default=None, help="Optional shared Act/game palette JSON")
    ap.add_argument("--tag", default="walk", help="Aseprite animation tag name (default: walk)")
    ap.add_argument("--fps", type=int, default=10, help="Animation FPS (default: 10)")
    ap.add_argument("--stabilize", action="store_true", help="Run core-band horizontal alignment")
    ap.add_argument("--lock-head", action="store_true", help="Rigid head lock (32x32/48x48 oversized hats only)")
    ap.add_argument("--no-aseprite", action="store_true", help="Skip Aseprite CLI 1-px outline pass")
    ap.add_argument("--no-normal", action="store_true", help="Skip 2D normal-map generation and validation")
    ap.add_argument("--selftest", action="store_true", help="Run built-in verification self-test")
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        return

    if not args.archetype or not args.output:
        ap.error("--archetype and --output are required unless --selftest is set")

    if bool(args.input) == bool(args.input_dir):
        ap.error("Pass exactly one of --input (single direction) or --input-dir (multi-direction assembly)")

    if args.input:
        rep = process_single(
            raw_input=args.input,
            out_png=args.output,
            archetype=args.archetype,
            layout=args.layout,
            palette=args.palette,
            tag=args.tag,
            fps=args.fps,
            stabilize=args.stabilize,
            lock_head=args.lock_head,
            use_aseprite=not args.no_aseprite,
            make_normal=not args.no_normal,
        )
    else:
        if not args.perspective:
            ap.error("--perspective is required when using --input-dir")
        rep = process_multidir(
            input_dir=args.input_dir,
            out_png=args.output,
            perspective=args.perspective,
            archetype=args.archetype,
            prefix=args.prefix,
            palette=args.palette,
            tag=args.tag,
            fps=args.fps,
            stabilize=args.stabilize,
            lock_head=args.lock_head,
            use_aseprite=not args.no_aseprite,
            make_normal=not args.no_normal,
        )

    print(json.dumps(rep, indent=2, ensure_ascii=False))
    if not rep["qc"]["pass"]:
        sys.exit(EXIT_CODE_QC_FAILED)


if __name__ == "__main__":
    main()
