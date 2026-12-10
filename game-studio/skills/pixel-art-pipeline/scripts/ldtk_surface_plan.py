#!/usr/bin/env python3
"""Render an LDtk arena (.ldtk) IntGrid + Entities layout into a flat color-coded surface plan.

Used as a 1:1 geometric overpaint plate for Nano Banana arena generation (Starglade Technique 3)
so painted walls, rain puddles, stone causeways, deploy aprons, and crates align exactly with
simulation colliders.
"""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

DEFAULT_GROUND_HEX = "#5C5346"
DEFAULT_GROUND_NAME = "MudCourtyard"

ENTITY_PALETTE: dict[str, tuple[str, str]] = {
    "ClownDeployZone": ("#F2C14E", "Stage-left clown auto-deploy apron"),
    "RomanWaveSpawn": ("#D9383A", "Stage-right historical enemy spawn gate"),
    "DestructibleCrate": ("#8C6239", "Destructible wooden prop crate footprint"),
}


def hex_to_rgb(code: str) -> tuple[int, int, int]:
    cleaned = code.strip().lstrip("#")
    return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))


def render_surface_plan(
    ldtk_path: Path,
    out_png: Path,
    level_id: str | None = None,
    scale: int = 1,
    include_entity_outlines: bool = True,
) -> dict[str, Any]:
    doc = json.loads(ldtk_path.read_text(encoding="utf-8"))
    levels = doc.get("levels", [])
    if not levels:
        raise ValueError(f"No levels found in {ldtk_path}")

    level = next((lv for lv in levels if lv.get("identifier") == level_id), levels[0]) if level_id else levels[0]
    width = int(level["pxWid"])
    height = int(level["pxHei"])

    # Collect IntGrid definitions from defs.layers
    intgrid_colors: dict[int, tuple[str, str]] = {0: (DEFAULT_GROUND_NAME, DEFAULT_GROUND_HEX)}
    for layer_def in doc.get("defs", {}).get("layers", []):
        if layer_def.get("__type") == "IntGrid":
            for val_def in layer_def.get("intGridValues", []):
                val = int(val_def["value"])
                ident = str(val_def.get("identifier", f"Surface_{val}"))
                color = str(val_def.get("color", DEFAULT_GROUND_HEX)).upper()
                intgrid_colors[val] = (ident, color)

    canvas = np.zeros((height, width, 3), dtype=np.uint8)
    canvas[:, :] = hex_to_rgb(DEFAULT_GROUND_HEX)

    entity_boxes: list[dict[str, Any]] = []
    terrain_csv: list[int] = []
    grid_size = int(doc.get("defaultGridSize", 20))
    c_wid = max(1, width // grid_size)

    for layer in level.get("layerInstances", []):
        ltype = layer.get("__type")
        if ltype == "IntGrid":
            grid_size = int(layer.get("__gridSize", grid_size))
            c_wid = int(layer.get("__cWid", c_wid))
            terrain_csv = [int(v) for v in layer.get("intGridCsv", [])]
            for idx, val in enumerate(terrain_csv):
                if val == 0 or val not in intgrid_colors:
                    continue
                cx = idx % c_wid
                cy = idx // c_wid
                x0 = cx * grid_size
                y0 = cy * grid_size
                x1 = min(width, x0 + grid_size)
                y1 = min(height, y0 + grid_size)
                canvas[y0:y1, x0:x1] = hex_to_rgb(intgrid_colors[val][1])
        elif ltype == "Entities":
            for ent in layer.get("entityInstances", []):
                ident = str(ent.get("__identifier", "Entity"))
                px = ent.get("px", [0, 0])
                ew = int(ent.get("width", grid_size))
                eh = int(ent.get("height", grid_size))
                entity_boxes.append({"identifier": ident, "x": int(px[0]), "y": int(px[1]), "w": ew, "h": eh})

    img = Image.fromarray(canvas, mode="RGB")
    if include_entity_outlines and entity_boxes:
        draw = ImageDraw.Draw(img)
        for box in entity_boxes:
            ident = box["identifier"]
            color_hex = ENTITY_PALETTE.get(ident, ("#4ECDC4", ident))[0]
            x0, y0 = box["x"], box["y"]
            x1, y1 = min(width - 1, x0 + box["w"] - 1), min(height - 1, y0 + box["h"] - 1)
            draw.rectangle([x0, y0, x1, y1], outline=hex_to_rgb(color_hex), width=1)

    if scale > 1:
        img = img.resize((width * scale, height * scale), Image.Resampling.NEAREST)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png, "PNG", optimize=True)

    legend = {
        "sourceLdtk": str(ldtk_path),
        "levelIdentifier": level["identifier"],
        "logicalSize": [width, height],
        "outputSize": [width * scale, height * scale],
        "gridSize": grid_size,
        "surfaces": [
            {"value": val, "identifier": ident, "hex": hex_code}
            for val, (ident, hex_code) in sorted(intgrid_colors.items())
        ],
        "entities": entity_boxes,
    }
    legend_path = out_png.with_suffix(".plan.json")
    legend_path.write_text(json.dumps(legend, indent=2), encoding="utf-8")
    return legend


def verify_surface_plan(plan_png: Path, ldtk_path: Path, level_id: str | None = None) -> dict[str, Any]:
    """Verify every IntGrid cell center in plan_png matches the LDtk IntGrid surface color 1:1."""
    doc = json.loads(ldtk_path.read_text(encoding="utf-8"))
    levels = doc.get("levels", [])
    level = next((lv for lv in levels if lv.get("identifier") == level_id), levels[0]) if level_id else levels[0]
    width = int(level["pxWid"])
    height = int(level["pxHei"])

    intgrid_colors: dict[int, tuple[int, int, int]] = {0: hex_to_rgb(DEFAULT_GROUND_HEX)}
    for layer_def in doc.get("defs", {}).get("layers", []):
        if layer_def.get("__type") == "IntGrid":
            for val_def in layer_def.get("intGridValues", []):
                intgrid_colors[int(val_def["value"])] = hex_to_rgb(str(val_def["color"]))

    arr = np.array(Image.open(plan_png).convert("RGB"))
    if arr.shape[1] % width != 0 or arr.shape[0] % height != 0:
        raise AssertionError(f"Plan PNG size {arr.shape[1]}x{arr.shape[0]} is not a clean multiple of {width}x{height}.")
    scale = arr.shape[1] // width

    checked = 0
    mismatches = 0
    for layer in level.get("layerInstances", []):
        if layer.get("__type") != "IntGrid":
            continue
        gs = int(layer["__gridSize"])
        c_wid = int(layer["__cWid"])
        for idx, val in enumerate(layer.get("intGridCsv", [])):
            cx = idx % c_wid
            cy = idx // c_wid
            # Sample cell center (unaffected by 1-px entity borders on cell edges)
            px = (cx * gs + gs // 2) * scale
            py = (cy * gs + gs // 2) * scale
            if py >= arr.shape[0] or px >= arr.shape[1]:
                continue
            expected = intgrid_colors.get(int(val), hex_to_rgb(DEFAULT_GROUND_HEX))
            actual = tuple(int(c) for c in arr[py, px])
            checked += 1
            if actual != expected:
                mismatches += 1

    if mismatches > 0:
        raise AssertionError(f"Surface plan verification failed: {mismatches}/{checked} cells mismatched.")
    return {"verifiedCells": checked, "mismatches": mismatches, "scale": scale}


def run_selftest() -> None:
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        sample_ldtk = tmp / "sample_arena.ldtk"
        cols, rows, gs = 16, 9, 20
        csv = [0] * (cols * rows)
        for c in range(cols):
            csv[c] = 1
            csv[(rows - 1) * cols + c] = 1
        for r in range(2, 6):
            csv[r * cols + 4] = 2
            csv[r * cols + 5] = 2
        doc = {
            "defaultGridSize": gs,
            "defs": {
                "layers": [
                    {
                        "__type": "IntGrid",
                        "identifier": "Terrain",
                        "gridSize": gs,
                        "intGridValues": [
                            {"value": 1, "identifier": "Wall", "color": "#4A3C2E"},
                            {"value": 2, "identifier": "RainPuddle", "color": "#4A6678"},
                        ],
                    }
                ]
            },
            "levels": [
                {
                    "identifier": "Test_Arena",
                    "pxWid": cols * gs,
                    "pxHei": rows * gs,
                    "layerInstances": [
                        {
                            "__type": "IntGrid",
                            "__identifier": "Terrain",
                            "__gridSize": gs,
                            "__cWid": cols,
                            "intGridCsv": csv,
                        },
                        {
                            "__type": "Entities",
                            "__identifier": "Spawns",
                            "entityInstances": [
                                {"__identifier": "ClownDeployZone", "px": [20, 40], "width": 40, "height": 80}
                            ],
                        },
                    ],
                }
            ],
        }
        sample_ldtk.write_text(json.dumps(doc), encoding="utf-8")

        out_png = tmp / "plan.png"
        legend = render_surface_plan(sample_ldtk, out_png, scale=1, include_entity_outlines=True)
        assert legend["logicalSize"] == [cols * gs, rows * gs], f"Unexpected logical size: {legend}"
        check = verify_surface_plan(out_png, sample_ldtk)
        assert check["verifiedCells"] == cols * rows, f"Expected {cols * rows} cells, got {check}"
        assert check["mismatches"] == 0, f"Mismatches: {check}"

    print(f"LDTK_SURFACE_PLAN_SELFTEST_OK ({check['verifiedCells']} cells verified 1:1)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Render LDtk arena IntGrid + Entities into a surface-plan PNG.")
    parser.add_argument("ldtk", nargs="?", type=Path, help="Input .ldtk JSON path.")
    parser.add_argument("--output", type=Path, help="Output surface-plan PNG path.")
    parser.add_argument("--level", default=None, help="Optional level identifier.")
    parser.add_argument("--scale", type=int, default=1, help="Integer output scale (1=640x360, 2=1280x720).")
    parser.add_argument("--no-entities", action="store_true", help="Omit 1-px entity guide outlines.")
    parser.add_argument("--verify", action="store_true", help="Verify generated PNG against LDtk IntGrid.")
    parser.add_argument("--selftest", action="store_true", help="Run built-in verification test.")
    args = parser.parse_args()

    if args.selftest:
        run_selftest()
        return

    if not args.ldtk:
        parser.error("Provide an .ldtk path or --selftest.")

    out_png = args.output or args.ldtk.with_suffix(".surface_plan.png")
    legend = render_surface_plan(
        args.ldtk,
        out_png,
        level_id=args.level,
        scale=args.scale,
        include_entity_outlines=not args.no_entities,
    )
    print(f"Wrote {out_png} ({legend['outputSize'][0]}x{legend['outputSize'][1]}, {len(legend['surfaces'])} surfaces)")
    if args.verify:
        result = verify_surface_plan(out_png, args.ldtk, level_id=args.level)
        print(f"VERIFIED: {result}")


if __name__ == "__main__":
    main()
