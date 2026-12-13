#!/usr/bin/env python3
"""Procedural Clean-Room 2-Bone IK Pixel-Art Mannequin Generator.

Adapted from nb3-pixel-character-craft (MIT code / CC0-1.0 mannequin art):
  https://github.com/cayden970207/nb3-pixel-character-craft

Generates 4-tone left/right limb-coded greyscale pixel mannequins and #FF00FF
Nano Banana 3 (NB3) reference pose cards (single-shot 4:3 2x4 cards for
chibi_32/cozy_48/studio_64 and split 16:9 1x4 h0/h1 cards for all 4 archetypes):
  - chibi_32   : 32x32 cell (~23-24px tall, ~1.8 heads)
  - cozy_48    : 48x48 cell (~33-35px tall, ~2.2 heads)
  - studio_64  : 64x64 cell (~56-58px tall, ~2.7 heads)
  - heroic_128 : 128x128 cell (~84-88px tall, ~3.7 heads)

Perspectives:
  - iso8     : 2:1 Isometric 8-direction (S, SE, E, NE, N canonical; NW/W/SW mirror)
  - topdown4 : 3/4 Top-Down 4-direction (S, E, N canonical; W mirrors E)

Cross-platform (Linux, macOS, Windows); requires only Pillow and NumPy.
"""

from __future__ import annotations

import argparse
import json
import math
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

# Unified 4-tone neutral greyscale limb-coding palette
COL_OUTLINE = (18, 18, 22, 255)      # #121216 Pitch Charcoal (1px closed outline + creases + eyes)
COL_LEFT    = (94, 98, 107, 255)     # #5E626B Deep Slate (character's LEFT arm & leg)
COL_MID     = (156, 160, 166, 255)   # #9C9FA6 Mid Grey (head & waist/pelvis belt)
COL_RIGHT   = (216, 220, 227, 255)   # #D8DCE3 Bright Silver (character's RIGHT arm & leg + upper chest)
MAGENTA_BG  = (255, 0, 255, 255)

PID_NONE  = 0
PID_HEAD  = 1
PID_CHEST = 2
PID_WAIST = 3
PID_R_ARM = 4
PID_L_ARM = 5
PID_R_LEG = 6
PID_L_LEG = 7
PID_NECK  = 8

CYCLE_FRAMES = 8
CARD_16X9_SIZE = (2560, 1440)
CARD_2X4_TARGET_W = 2160
CARD_2X4_MIN_SCALE = 8
ALPHA_SOLID_THRESHOLD = 180

PERSPECTIVES = {
    "iso8": {
        "label": "Isometric 8-Direction (2:1)",
        "pitch_sin": 0.4472,  # 2:1 isometric (26.565 deg)
        "dirs": [
            (0, "S",  0.0),
            (1, "SE", 45.0),
            (2, "E",  90.0),
            (3, "NE", 135.0),
            (4, "N",  180.0),
            (5, "NW", 225.0),
            (6, "W",  270.0),
            (7, "SW", 315.0),
        ],
        "canonical_count": 5,  # S, SE, E, NE, N (NW/W/SW mirror cleanly)
    },
    "topdown4": {
        "label": "Top-Down 4-Direction (3/4 RPG)",
        "pitch_sin": 0.50,
        "dirs": [
            (0, "S", 0.0),    # Down
            (2, "E", 90.0),   # Right
            (4, "N", 180.0),  # Up
            (6, "W", 270.0),  # Left
        ],
        "canonical_count": 3,  # S, E, N (W mirrors E cleanly)
    },
}

ARCHETYPES = {
    "chibi_32": {
        "en_name": "Chibi Cute (32x32)",
        "cell": 32,
        "foot_y": 27.0,
        "target_h": "22-24px",
        "ratio": "~1.8 heads",
        "games": "Pokemon GBA/DS, Zelda: Minish Cap, 16-bit JRPG",
        "nb3_grid": (96, 54),
        "nb3_centers": [13, 36, 59, 82],
        "nb3_base_y": 46,
        "nb3_grid_2x4": (104, 78),
        "nb3_centers_2x4": [14, 39, 64, 89],
        "nb3_row_base_y_2x4": [35, 73],
        "head_rx": 5.3, "head_ry": 4.9, "head_rz": 4.9,
        "head_y": 19.0, "neck_r": 0.0,
        "chest_rx": 3.7, "chest_ry": 2.9, "chest_rz": 3.1, "chest_y": 11.9,
        "waist_rx": 3.6, "waist_ry": 1.9, "waist_rz": 3.0, "waist_y": 9.1,
        "hip_y": 7.2, "hip_x": 1.95,
        "sh_y": 12.8, "sh_x": 3.9,
        "upper_arm": 2.8, "fore_arm": 2.6, "arm_ra": 1.55, "arm_rb": 1.4, "hand_r": 1.5,
        "leg_ra": 1.8, "leg_rb": 1.6, "foot_r": 1.6, "toe_len": 1.2, "ankle_y0": 1.65,
        "walk_stride": 3.5, "walk_lift": 2.1, "walk_bob": 0.8, "walk_arm_amp": 28.0,
        "run_stride": 4.7, "run_lift": 3.2, "run_bob": 1.25, "run_lean": 12.0, "run_arm_amp": 38.0,
        "idle_stagger": 0.85, "idle_bob": 0.6,
        "crease_dz": 3.6,
        "eye_h": 2, "eye_w": 1,
        "eye_rel": {0: [(-2, 1), (2, 1)], 1: [(1, 1), (3, 0)], 2: [(3, 0)], 6: [(-3, 0)], 7: [(-1, 1), (-3, 0)]},
    },
    "cozy_48": {
        "en_name": "Cozy Indie RPG (48x48)",
        "cell": 48,
        "foot_y": 40.5,
        "target_h": "33-35px",
        "ratio": "~2.2 heads",
        "games": "Stardew Valley, Eastward, Moonlighter",
        "nb3_grid": (128, 72),
        "nb3_centers": [17, 48, 79, 110],
        "nb3_base_y": 58,
        "nb3_grid_2x4": (140, 105),
        "nb3_centers_2x4": [18, 53, 88, 123],
        "nb3_row_base_y_2x4": [48, 100],
        "head_rx": 6.8, "head_ry": 6.4, "head_rz": 6.3,
        "head_y": 27.6, "neck_r": 0.0,
        "chest_rx": 5.0, "chest_ry": 3.9, "chest_rz": 4.1, "chest_y": 17.8,
        "waist_rx": 4.8, "waist_ry": 2.6, "waist_rz": 4.0, "waist_y": 13.7,
        "hip_y": 10.7, "hip_x": 2.65,
        "sh_y": 19.2, "sh_x": 5.2,
        "upper_arm": 4.0, "fore_arm": 3.6, "arm_ra": 2.15, "arm_rb": 1.85, "hand_r": 1.95,
        "leg_ra": 2.55, "leg_rb": 2.2, "foot_r": 2.1, "toe_len": 1.75, "ankle_y0": 2.0,
        "walk_stride": 4.8, "walk_lift": 3.0, "walk_bob": 0.95, "walk_arm_amp": 30.0,
        "run_stride": 6.5, "run_lift": 4.5, "run_bob": 1.55, "run_lean": 13.0, "run_arm_amp": 40.0,
        "idle_stagger": 1.25, "idle_bob": 0.8,
        "crease_dz": 2.7,
        "eye_h": 2, "eye_w": 1,
        "eye_rel": {0: [(-2, 1), (2, 1)], 1: [(1, 1), (4, 0)], 2: [(4, 0)], 6: [(-4, 0)], 7: [(-1, 1), (-4, 0)]},
    },
    "studio_64": {
        "en_name": "Studio Iso/RPG (64x64)",
        "cell": 64,
        "foot_y": 57.9,
        "target_h": "56-59px",
        "ratio": "~2.7 heads",
        "games": "Witchbrook, Sea of Stars, Chrono Trigger",
        "nb3_grid": (160, 90),
        "nb3_centers": [20, 60, 100, 140],
        "nb3_base_y": 75,
        "nb3_grid_2x4": (180, 135),
        "nb3_centers_2x4": [23, 68, 113, 158],
        "nb3_row_base_y_2x4": [60, 127],
        "head_rx": 9.25, "head_ry": 8.95, "head_rz": 8.85,
        "head_y": 50.1, "neck_r": 0.0,
        "chest_rx": 7.45, "chest_ry": 6.7, "chest_rz": 6.15, "chest_y": 33.8,
        "waist_rx": 7.1, "waist_ry": 4.4, "waist_rz": 5.95, "waist_y": 26.1,
        "hip_y": 20.8, "hip_x": 4.05,
        "sh_y": 36.4, "sh_x": 7.7,
        "upper_arm": 7.45, "fore_arm": 6.9, "arm_ra": 3.35, "arm_rb": 2.75, "hand_r": 2.9,
        "leg_ra": 3.9, "leg_rb": 3.3, "ankle_r": 2.7, "foot_r": 3.05, "toe_len": 3.1, "ankle_y0": 3.1,
        "walk_stride": 8.4, "walk_lift": 3.8, "walk_bob": 1.0, "walk_arm_amp": 18.5,
        "walk_foot_x_scale": 0.74,
        "front_stride_scale": 0.78, "front_lift_scale": 0.80,
        "run_stride": 10.0, "run_lift": 5.4, "run_bob": 1.05, "run_lean": 13.5, "run_arm_amp": 36.0,
        "idle_stagger": 2.1, "idle_bob": 1.05,
        "crease_dz": 2.5,
        "eye_h": 3, "eye_w": 2,
        "eye_rel": {0: [(-3, 1), (2, 1)], 1: [(1, 1), (5, 0)], 2: [(5, 0)], 6: [(-6, 0)], 7: [(-2, 1), (-6, 0)]},
    },
    "heroic_128": {
        "en_name": "Tall Heroic HD (128x128)",
        "cell": 128,
        "foot_y": 110.0,
        "target_h": "84-88px",
        "ratio": "~3.7 heads",
        "games": "Fire Emblem, Octopath HD, Castlevania",
        "nb3_grid": (256, 144),
        "nb3_centers": [33, 96, 160, 223],
        "nb3_base_y": 127,
        "head_rx": 9.8, "head_ry": 11.0, "head_rz": 9.6,
        "head_y": 78.5, "neck_r": 3.8, "neck_style": "collar",
        "chest_rx": 8.3, "chest_ry": 9.8, "chest_rz": 6.0, "chest_y": 57.5,
        "waist_rx": 6.6, "waist_ry": 5.4, "waist_rz": 5.3, "waist_y": 44.5,
        "hip_y": 38.5, "hip_x": 4.7,
        "sh_y": 62.5, "sh_x": 9.6,
        "upper_arm": 13.0, "fore_arm": 12.2, "arm_ra": 3.15, "arm_rb": 2.55, "hand_r": 2.75,
        "arm_out_mult": 1.35,
        "leg_ra": 4.25, "leg_rb": 3.25, "ankle_r": 2.55, "foot_r": 3.05, "toe_len": 4.4, "ankle_y0": 3.4,
        "stance_x": 0.4, "walk_foot_x_scale": 0.72,
        "walk_stride": 11.4, "walk_lift": 4.8, "walk_bob": 1.4, "walk_arm_amp": 19.0,
        "front_stride_scale": 0.68, "front_lift_scale": 0.72,
        "run_stride": 16.4, "run_lift": 9.4, "run_bob": 3.0, "run_lean": 15.5, "run_arm_amp": 42.0,
        "idle_stagger": 2.2, "idle_bob": 1.3,
        "crease_dz": 2.6,
        "eye_h": 3, "eye_w": 2,
        "eye_rel": {0: [(-4, 1), (2, 1)], 1: [(1, 1), (5, 0)], 2: [(6, 0)], 6: [(-7, 0)], 7: [(-2, 1), (-6, 0)]},
    },
}

# Richard Williams 8-frame symmetric walk gait table:
# 0=Contact, 1=Down, 2=Passing, 3=Up, 4=Toe-Off, 5=Swing-Lift, 6=Swing-Pass, 7=Swing-Reach
WALK_FWD_TABLE   = [+0.96, +0.44, -0.08, -0.66, -0.96, -0.54, +0.08, +0.66]
WALK_LIFT_TABLE  = [ 0.00,  0.00,  0.00,  0.04,  0.14,  0.64,  0.88,  0.34]
WALK_PITCH_TABLE = [+12.0,   0.0,   0.0, -18.0, -26.0, -16.0,  -6.0,  +6.0]
WALK_BOB_TABLE   = [-0.15, -1.00, +0.12, +0.95, -0.15, -1.00, +0.12, +0.95]


def local_to_world(lx: float, ly: float, lz: float, yaw_rad: float) -> tuple[float, float, float]:
    sy, cy = math.sin(yaw_rad), math.cos(yaw_rad)
    return lz * sy + lx * cy, ly, lz * cy - lx * sy


def rot_x_local(px: float, py: float, pz: float, cx: float, cy: float, cz: float, deg: float) -> tuple[float, float, float]:
    r = math.radians(deg)
    dy, dz = py - cy, pz - cz
    return px, cy + dy * math.cos(r) - dz * math.sin(r), cz + dy * math.sin(r) + dz * math.cos(r)


def rot_y_local(px: float, py: float, pz: float, cx: float, cy: float, cz: float, deg: float) -> tuple[float, float, float]:
    r = math.radians(deg)
    dx, dz = px - cx, pz - cz
    return cx + dx * math.cos(r) - dz * math.sin(r), py, cz + dx * math.sin(r) + dz * math.cos(r)


class PixelZCanvas:
    def __init__(self, cell: int, foot_y: float, pitch_sin: float) -> None:
        self.w = cell
        self.h = cell
        self.cx = cell * 0.5
        self.foot_y = foot_y
        self.psin = pitch_sin
        self.pcos = math.sqrt(1.0 - pitch_sin * pitch_sin)
        self.zbuf = np.full((cell, cell), -1e9, dtype=np.float32)
        self.pbuf = np.zeros((cell, cell), dtype=np.uint8)
        self.cbuf = np.zeros((cell, cell, 4), dtype=np.uint8)

    def project(self, wx: float, wy: float, wz: float) -> tuple[float, float, float]:
        sx = self.cx + wx
        sy = self.foot_y - wy * self.pcos + wz * self.psin
        depth = wz * self.pcos + wy * self.psin
        return sx, sy, depth

    def draw_ellipsoid(
        self,
        p0: tuple[float, float, float],
        rx: float,
        ry: float,
        rz: float,
        yaw_rad: float,
        pid: int,
        col: tuple[int, int, int, int],
        z_bias: float = 0.0,
    ) -> None:
        wx0, wy0, wz0 = local_to_world(p0[0], p0[1], p0[2], yaw_rad)
        sx0, sy0, d0 = self.project(wx0, wy0, wz0)
        rmax = max(rx, ry, rz) + 2.0
        x0 = max(1, int(math.floor(sx0 - rmax)))
        x1 = min(self.w - 2, int(math.ceil(sx0 + rmax)))
        y0 = max(1, int(math.floor(sy0 - rmax)))
        y1 = min(self.h - 2, int(math.ceil(sy0 + rmax)))
        if x0 > x1 or y0 > y1:
            return

        sy_w, cy_w = math.sin(yaw_rad), math.cos(yaw_rad)
        vx_l = -self.pcos * sy_w
        vy_l = self.psin
        vz_l = self.pcos * cy_w
        inv_rx2, inv_ry2, inv_rz2 = 1.0 / (rx * rx), 1.0 / (ry * ry), 1.0 / (rz * rz)
        a_coef = vx_l * vx_l * inv_rx2 + vy_l * vy_l * inv_ry2 + vz_l * vz_l * inv_rz2

        xs = (np.arange(x0, x1 + 1, dtype=np.float32) + 0.5) - sx0
        ys = (np.arange(y0, y1 + 1, dtype=np.float32) + 0.5) - sy0
        dx_s, dy_s = np.meshgrid(xs, ys)
        dwx = dx_s
        dwy = -dy_s * self.pcos
        dwz = dy_s * self.psin
        ox = dwx * cy_w - dwz * sy_w
        oy = dwy
        oz = dwx * sy_w + dwz * cy_w
        b_coef = 2.0 * (ox * vx_l * inv_rx2 + oy * vy_l * inv_ry2 + oz * vz_l * inv_rz2)
        c_coef = ox * ox * inv_rx2 + oy * oy * inv_ry2 + oz * oz * inv_rz2 - 1.0
        disc = b_coef * b_coef - 4.0 * a_coef * c_coef
        hit = disc >= 0.0
        if not np.any(hit):
            return
        t_hit = np.zeros_like(disc)
        t_hit[hit] = (-b_coef[hit] + np.sqrt(disc[hit])) / (2.0 * a_coef)
        z_hit = d0 + t_hit + z_bias
        sub_z = self.zbuf[y0:y1 + 1, x0:x1 + 1]
        upd = hit & (z_hit > sub_z)
        if np.any(upd):
            sub_z[upd] = z_hit[upd]
            self.pbuf[y0:y1 + 1, x0:x1 + 1][upd] = pid
            self.cbuf[y0:y1 + 1, x0:x1 + 1][upd] = col

    def draw_capsule(
        self,
        pa: tuple[float, float, float],
        pb: tuple[float, float, float],
        ra: float,
        rb: float,
        yaw_rad: float,
        pid: int,
        col: tuple[int, int, int, int],
        z_bias: float = 0.0,
        steps: int = 14,
    ) -> None:
        for i in range(steps + 1):
            u = i / float(steps)
            px = pa[0] + (pb[0] - pa[0]) * u
            py = pa[1] + (pb[1] - pa[1]) * u
            pz = pa[2] + (pb[2] - pa[2]) * u
            r = ra + (rb - ra) * u
            self.draw_ellipsoid((px, py, pz), r, r, r, yaw_rad, pid, col, z_bias=z_bias)

    def finalize_pixel_art(
        self,
        dir_code_num: int,
        head_c: tuple[float, float, float],
        yaw_rad: float,
        cfg: dict,
    ) -> Image.Image:
        mask = self.pbuf > 0
        nb = (
            np.roll(mask, 1, 0).astype(int)
            + np.roll(mask, -1, 0).astype(int)
            + np.roll(mask, 1, 1).astype(int)
            + np.roll(mask, -1, 1).astype(int)
        )
        spur = mask & (nb <= 1)
        self.pbuf[spur] = 0
        self.cbuf[spur] = 0
        self.zbuf[spur] = -1e9
        mask = self.pbuf > 0

        out = self.cbuf.copy()

        dil4 = (
            np.roll(mask, 1, 0) | np.roll(mask, -1, 0)
            | np.roll(mask, 1, 1) | np.roll(mask, -1, 1)
        )
        outer_ring = dil4 & (~mask)

        crease = np.zeros((self.h, self.w), dtype=bool)
        dz_thr = cfg["crease_dz"]
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            p_nb = np.roll(np.roll(self.pbuf, dy, axis=0), dx, axis=1)
            z_nb = np.roll(np.roll(self.zbuf, dy, axis=0), dx, axis=1)
            diff_part = mask & (p_nb > 0) & (p_nb != self.pbuf)
            chest_waist = (
                ((self.pbuf == PID_CHEST) & (p_nb == PID_WAIST))
                | ((self.pbuf == PID_WAIST) & (p_nb == PID_CHEST))
                | ((self.pbuf == PID_NECK) & (p_nb == PID_CHEST))
                | ((self.pbuf == PID_CHEST) & (p_nb == PID_NECK))
            )
            head_chin = (self.pbuf != PID_HEAD) & (p_nb == PID_HEAD) & (dy == -1) & (z_nb > self.zbuf + 1.0)
            limb_sep = diff_part & (~chest_waist) & (z_nb > self.zbuf + dz_thr)
            crease |= (head_chin | limb_sep)

        dark_union = outer_ring | crease
        c_nb = np.zeros((self.h, self.w), dtype=int)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0:
                    continue
                c_nb += np.roll(np.roll(dark_union, dy, axis=0), dx, axis=1).astype(int)
        crease = crease & (c_nb >= 1)

        out[crease] = COL_OUTLINE
        out[outer_ring] = COL_OUTLINE

        eye_rel = cfg["eye_rel"].get(dir_code_num)
        if eye_rel:
            hwx, hwy, hwz = local_to_world(head_c[0], head_c[1], head_c[2], yaw_rad)
            hsx, hsy, _ = self.project(hwx, hwy, hwz)
            hcx = int(round(hsx - 0.5))
            hcy = int(round(hsy - 0.5))
            ew, eh = cfg["eye_w"], cfg["eye_h"]
            for dx_e, dy_e in eye_rel:
                ix, iy = hcx + dx_e, hcy + dy_e
                if 2 <= ix < self.w - ew - 1 and 2 <= iy < self.h - eh - 1:
                    region = self.pbuf[iy:iy + eh, ix:ix + ew]
                    if np.all(region == PID_HEAD):
                        out[iy:iy + eh, ix:ix + ew] = COL_OUTLINE

        return Image.fromarray(out, "RGBA")


def solve_2bone_ik_yz(
    hip: tuple[float, float, float],
    ankle: tuple[float, float, float],
    l1: float,
    l2: float,
) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    """Analytic 2-bone IK in sagittal (Y, Z) plane with forward (+Z) knee bend."""
    dy = ankle[1] - hip[1]
    dz = ankle[2] - hip[2]
    d = math.hypot(dy, dz)
    max_d = (l1 + l2) * 0.996
    min_d = abs(l1 - l2) + 0.5
    if d > max_d and d > 1e-5:
        scale = max_d / d
        dy *= scale
        dz *= scale
        ankle = (ankle[0], hip[1] + dy, hip[2] + dz)
        d = max_d
    elif d < min_d:
        d = min_d
    cos_a = max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d)))
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
    uy, uz = dy / d, dz / d
    py, pz = uz, -uy
    if pz < 0.0:
        py, pz = -py, -pz
    ky = hip[1] + l1 * (uy * cos_a + py * sin_a)
    kz = hip[2] + l1 * (uz * cos_a + pz * sin_a)
    kx = 0.5 * (hip[0] + ankle[0])
    return (kx, ky, kz), ankle


def build_frame(
    cfg: dict,
    pitch_sin: float,
    kind: str,
    f_idx: int,
    dir_code_num: int,
    yaw_deg: float,
) -> Image.Image:
    yaw_rad = math.radians(yaw_deg)
    ang = 2.0 * math.pi * (f_idx / float(CYCLE_FRAMES))

    hip_y_base = cfg["hip_y"]
    waist_y_base = cfg["waist_y"]
    chest_y_base = cfg["chest_y"]
    sh_y_base = cfg["sh_y"]
    head_y_base = cfg["head_y"]
    hip_x = cfg["hip_x"]
    sh_x = cfg["sh_x"]
    upper_arm = cfg["upper_arm"]
    fore_arm = cfg["fore_arm"]

    bob = 0.0
    hip_sway = 0.0
    lean_deg = 0.0
    twist_deg = 0.0
    l_leg_fwd = r_leg_fwd = 0.0
    l_foot_lift = r_foot_lift = 0.0
    l_toe_pitch = r_toe_pitch = 0.0
    l_arm_swing = r_arm_swing = 0.0
    l_elbow_bend = r_elbow_bend = 16.0
    arm_out = 0.45 * (cfg["cell"] / 64.0)
    use_inline_foot = False

    if kind == "idle":
        breath = 0.5 - 0.5 * math.cos(ang)
        bob = cfg["idle_bob"] * breath
        l_arm_swing = -5.0 + 3.0 * breath
        r_arm_swing = 5.0 - 3.0 * breath
        l_elbow_bend = 16.0 + 4.0 * breath
        r_elbow_bend = 16.0 + 4.0 * breath
        l_leg_fwd = cfg["idle_stagger"]
        r_leg_fwd = -cfg["idle_stagger"]

    elif kind == "walk":
        use_inline_foot = True
        pr = f_idx % CYCLE_FRAMES
        pl = (f_idx + 4) % CYCLE_FRAMES
        s_r = math.cos(ang)
        bob = cfg["walk_bob"] * WALK_BOB_TABLE[pr]
        hip_sway = -0.55 * (cfg["cell"] / 64.0) * math.sin(ang)
        lean_deg = 3.5 + 1.2 * math.cos(2.0 * ang)
        twist_deg = 10.5 * s_r
        fs = cfg.get("front_stride_scale", 0.88)
        fl = cfg.get("front_lift_scale", 0.92)
        stride = cfg["walk_stride"] * (fs if dir_code_num in (0, 4) else 1.0)
        lift_amp = cfg["walk_lift"] * (fl if dir_code_num in (0, 4) else 1.0)
        r_leg_fwd = stride * WALK_FWD_TABLE[pr]
        l_leg_fwd = stride * WALK_FWD_TABLE[pl]
        r_foot_lift = lift_amp * WALK_LIFT_TABLE[pr]
        l_foot_lift = lift_amp * WALK_LIFT_TABLE[pl]
        r_toe_pitch = WALK_PITCH_TABLE[pr]
        l_toe_pitch = WALK_PITCH_TABLE[pl]
        arm_amp = cfg["walk_arm_amp"]
        r_arm_swing = -arm_amp * math.cos(ang)
        l_arm_swing = -arm_amp * math.cos(ang + math.pi)
        ang_lag = ang - (2.0 * math.pi * 0.75 / float(CYCLE_FRAMES))
        r_fwd_lag = max(0.0, -math.cos(ang_lag))
        l_fwd_lag = max(0.0, math.cos(ang_lag))
        r_elbow_bend = 8.0 + 16.0 * r_fwd_lag
        l_elbow_bend = 8.0 + 16.0 * l_fwd_lag
        arm_out = 0.55 * (cfg["cell"] / 64.0) * cfg.get("arm_out_mult", 1.0)

    elif kind == "run":
        use_inline_foot = True
        s_r = math.cos(ang)
        s_l = math.cos(ang + math.pi)
        bob = 0.35 * (cfg["cell"] / 64.0) - cfg["run_bob"] * math.sin(2.0 * ang)
        lean_deg = cfg["run_lean"] + 2.5 * math.cos(2.0 * ang)
        twist_deg = 16.0 * s_r
        fs_r = min(0.84, cfg.get("front_stride_scale", 0.84) + 0.08)
        fl_r = min(0.95, cfg.get("front_lift_scale", 0.95) + 0.08)
        stride = cfg["run_stride"] * (fs_r if dir_code_num in (0, 4) else 1.0)
        lift_amp = cfg["run_lift"] * (fl_r if dir_code_num in (0, 4) else 1.0)
        r_leg_fwd, l_leg_fwd = stride * s_r, stride * s_l
        r_sw, l_sw = max(0.0, -math.sin(ang)), max(0.0, math.sin(ang))
        air_boost = max(0.0, -math.sin(2.0 * ang)) * (lift_amp * 0.22)
        r_foot_lift = lift_amp * (r_sw ** 0.78) + air_boost
        l_foot_lift = lift_amp * (l_sw ** 0.78) + air_boost
        r_foot_lift = max(r_foot_lift, max(0.0, -s_r) * (lift_amp * 0.52) + air_boost)
        l_foot_lift = max(l_foot_lift, max(0.0, -s_l) * (lift_amp * 0.52) + air_boost)
        r_toe_pitch = -22.0 * r_sw + 10.0 * max(0.0, s_r)
        l_toe_pitch = -22.0 * l_sw + 10.0 * max(0.0, s_l)
        arm_amp = cfg["run_arm_amp"]
        r_arm_swing, l_arm_swing = -arm_amp * s_r, -arm_amp * s_l
        r_elbow_bend = 62.0 + 14.0 * max(0.0, -s_r)
        l_elbow_bend = 62.0 + 14.0 * max(0.0, -s_l)
        arm_out = 0.85 * (cfg["cell"] / 64.0) * cfg.get("arm_out_mult", 1.0)

    hip_y = hip_y_base + bob
    piv = (hip_sway, hip_y, 0.0)

    def xform_torso(pt: tuple[float, float, float], apply_twist: bool = True) -> tuple[float, float, float]:
        p = rot_y_local(pt[0], pt[1], pt[2], piv[0], piv[1], piv[2], twist_deg) if apply_twist else pt
        return rot_x_local(p[0], p[1], p[2], piv[0], piv[1], piv[2], lean_deg)

    head_c = rot_x_local(hip_sway * 0.65, head_y_base + bob, 0.0, piv[0], piv[1], piv[2], lean_deg * 0.45)
    waist_c = xform_torso((hip_sway, waist_y_base + bob, 0.0), apply_twist=False)
    chest_c = xform_torso((hip_sway, chest_y_base + bob, 0.0), apply_twist=False)

    l_rest = max(4.0, hip_y_base - cfg["ankle_y0"])
    l1_thigh = l_rest * 0.535
    l2_shin = l_rest * 0.495

    def build_leg(side_sign: float, leg_fwd: float, foot_lift: float, toe_pitch_deg: float):
        hip = rot_y_local(hip_sway + side_sign * hip_x, hip_y, 0.0, hip_sway, hip_y, 0.0, -twist_deg * 0.45)
        if use_inline_foot:
            foot_x = side_sign * (hip_x * cfg.get("walk_foot_x_scale", 0.78))
        else:
            sx_off = cfg.get("stance_x", 0.3 * (cfg["cell"] / 64.0))
            foot_x = side_sign * (hip_x + sx_off)
        ankle_raw = (foot_x, cfg["ankle_y0"] + foot_lift, leg_fwd)
        knee, ankle = solve_2bone_ik_yz(hip, ankle_raw, l1_thigh, l2_shin)
        tp = math.radians(toe_pitch_deg)
        toe = (
            ankle[0],
            max(cfg["ankle_y0"] - 0.35, ankle[1] - 0.35 + cfg["toe_len"] * math.sin(tp)),
            ankle[2] + cfg["toe_len"] * math.cos(tp),
        )
        return hip, knee, ankle, toe

    r_hip, r_knee, r_ankle, r_toe = build_leg(-1.0, r_leg_fwd, r_foot_lift, r_toe_pitch)
    l_hip, l_knee, l_ankle, l_toe = build_leg(+1.0, l_leg_fwd, l_foot_lift, l_toe_pitch)

    def build_arm(side_sign: float, swing_deg: float, elbow_deg: float):
        sh = xform_torso((hip_sway + side_sign * sh_x, sh_y_base + bob, 0.0), apply_twist=True)
        r1 = math.radians(swing_deg + lean_deg * 0.30)
        el = (sh[0] + side_sign * arm_out, sh[1] - upper_arm * math.cos(r1), sh[2] + upper_arm * math.sin(r1))
        r2 = r1 + math.radians(elbow_deg)
        hand = (el[0] - side_sign * 0.25 * (cfg["cell"] / 64.0), el[1] - fore_arm * math.cos(r2), el[2] + fore_arm * math.sin(r2))
        return sh, el, hand

    r_sh, r_el, r_hand = build_arm(-1.0, r_arm_swing, r_elbow_bend)
    l_sh, l_el, l_hand = build_arm(+1.0, l_arm_swing, l_elbow_bend)

    cv = PixelZCanvas(cfg["cell"], cfg["foot_y"], pitch_sin)

    cv.draw_ellipsoid(chest_c, cfg["chest_rx"], cfg["chest_ry"], cfg["chest_rz"], yaw_rad, PID_CHEST, COL_RIGHT)
    cv.draw_ellipsoid(waist_c, cfg["waist_rx"], cfg["waist_ry"], cfg["waist_rz"], yaw_rad, PID_WAIST, COL_MID, z_bias=0.06)

    if cfg["neck_r"] > 0.0:
        trap_c = xform_torso((0.0, sh_y_base + 2.2 + bob, 0.0), apply_twist=False)
        cv.draw_ellipsoid(trap_c, cfg["chest_rx"] * 0.88, 3.6, cfg["chest_rz"] * 0.85, yaw_rad, PID_CHEST, COL_RIGHT, z_bias=0.04)
        neck_y = head_y_base - cfg["head_ry"] + 0.4 + bob
        neck_c = xform_torso((0.0, neck_y, 0.0), apply_twist=False)
        cv.draw_ellipsoid(neck_c, cfg["neck_r"], 3.4, cfg["neck_r"], yaw_rad, PID_NECK, COL_RIGHT, z_bias=0.08)

    cv.draw_ellipsoid(head_c, cfg["head_rx"], cfg["head_ry"], cfg["head_rz"], yaw_rad, PID_HEAD, COL_MID, z_bias=0.45)

    ankle_r = cfg.get("ankle_r", cfg["foot_r"])
    cv.draw_capsule(r_hip, r_knee, cfg["leg_ra"], cfg["leg_rb"], yaw_rad, PID_R_LEG, COL_RIGHT)
    cv.draw_capsule(r_knee, r_ankle, cfg["leg_rb"], ankle_r, yaw_rad, PID_R_LEG, COL_RIGHT)
    cv.draw_capsule(r_ankle, r_toe, cfg["foot_r"], cfg["foot_r"] * 0.88, yaw_rad, PID_R_LEG, COL_RIGHT)

    cv.draw_capsule(l_hip, l_knee, cfg["leg_ra"], cfg["leg_rb"], yaw_rad, PID_L_LEG, COL_LEFT)
    cv.draw_capsule(l_knee, l_ankle, cfg["leg_rb"], ankle_r, yaw_rad, PID_L_LEG, COL_LEFT)
    cv.draw_capsule(l_ankle, l_toe, cfg["foot_r"], cfg["foot_r"] * 0.88, yaw_rad, PID_L_LEG, COL_LEFT)

    cv.draw_capsule(r_sh, r_el, cfg["arm_ra"], cfg["arm_rb"], yaw_rad, PID_R_ARM, COL_RIGHT, z_bias=0.18)
    cv.draw_capsule(r_el, r_hand, cfg["arm_rb"], cfg["hand_r"], yaw_rad, PID_R_ARM, COL_RIGHT, z_bias=0.22)

    cv.draw_capsule(l_sh, l_el, cfg["arm_ra"], cfg["arm_rb"], yaw_rad, PID_L_ARM, COL_LEFT, z_bias=0.18)
    cv.draw_capsule(l_el, l_hand, cfg["arm_rb"], cfg["hand_r"], yaw_rad, PID_L_ARM, COL_LEFT, z_bias=0.22)

    return cv.finalize_pixel_art(dir_code_num, head_c, yaw_rad, cfg)


def export_nb3_cards(sheet: Image.Image, cfg: dict, persp_id: str, kind: str, out_card_dir: Path) -> list[str]:
    out_card_dir.mkdir(parents=True, exist_ok=True)
    pdef = PERSPECTIVES[persp_id]
    cell = cfg["cell"]
    gw, gh = cfg["nb3_grid"]
    centers = cfg["nb3_centers"]
    base_y = cfg["nb3_base_y"]
    foot_cell = int(round(cfg["foot_y"]))
    dy_shift = base_y - foot_cell
    written: list[str] = []

    for row_idx in range(pdef["canonical_count"]):
        _, dcode, _ = pdef["dirs"][row_idx]
        for h_idx in (0, 1):
            canvas = Image.new("RGBA", (gw, gh), MAGENTA_BG)
            for k in range(4):
                f = h_idx * 4 + k
                c = sheet.crop((f * cell, row_idx * cell, (f + 1) * cell, (row_idx + 1) * cell))
                arr = np.array(c)
                ys, xs = np.where(arr[:, :, 3] >= ALPHA_SOLID_THRESHOLD)
                if len(ys) == 0:
                    continue
                cr = arr[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
                fh, fw = cr.shape[:2]
                ty = max(2, min(gh - 2 - fh, int(ys.min()) + dy_shift))
                tx = max(1, min(gw - 1 - fw, int(round(centers[k] - fw / 2.0))))
                canvas.alpha_composite(Image.fromarray(cr, "RGBA"), (tx, ty))
            up = canvas.convert("RGB").resize(CARD_16X9_SIZE, Image.NEAREST)
            out_p = out_card_dir / f"ref2_{kind}_{dcode}_h{h_idx}.png"
            up.save(out_p)
            written.append(str(out_p))

        if "nb3_grid_2x4" in cfg:
            gw2, gh2 = cfg["nb3_grid_2x4"]
            cx2 = cfg["nb3_centers_2x4"]
            rby2 = cfg["nb3_row_base_y_2x4"]
            canvas2 = Image.new("RGBA", (gw2, gh2), MAGENTA_BG)
            for f in range(CYCLE_FRAMES):
                r_f, c_f = f // 4, f % 4
                c = sheet.crop((f * cell, row_idx * cell, (f + 1) * cell, (row_idx + 1) * cell))
                arr = np.array(c)
                ys, xs = np.where(arr[:, :, 3] >= ALPHA_SOLID_THRESHOLD)
                if len(ys) == 0:
                    continue
                cr = arr[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
                fh, fw = cr.shape[:2]
                tx = max(1, min(gw2 - 1 - fw, int(cx2[c_f] - cell // 2 + int(xs.min()))))
                ty = max(1, min(gh2 - 1 - fh, int(rby2[r_f] - foot_cell + int(ys.min()))))
                canvas2.alpha_composite(Image.fromarray(cr, "RGBA"), (tx, ty))
            scale2 = max(CARD_2X4_MIN_SCALE, int(round(CARD_2X4_TARGET_W / gw2)))
            up2 = canvas2.convert("RGB").resize((gw2 * scale2, gh2 * scale2), Image.NEAREST)
            out_p2 = out_card_dir / f"ref2_{kind}_{dcode}_2x4.png"
            up2.save(out_p2)
            written.append(str(out_p2))

    return written


def build_library(
    out_root: Path,
    archetypes: list[str],
    perspectives: list[str],
    cycles: list[str],
    quiet: bool = False,
) -> dict:
    out_root.mkdir(parents=True, exist_ok=True)
    manifest: dict = {"perspectives": {}, "archetypes": {}, "generated": []}

    for pid in perspectives:
        pdef = PERSPECTIVES[pid]
        manifest["perspectives"][pid] = {
            "label": pdef["label"],
            "dirs": [{"code": dc, "dirNum": dn, "yaw": yw} for dn, dc, yw in pdef["dirs"]],
            "canonicalCount": pdef["canonical_count"],
        }

    for aid in archetypes:
        cfg = ARCHETYPES[aid]
        cell = cfg["cell"]
        manifest["archetypes"][aid] = {
            "id": aid,
            "enName": cfg["en_name"],
            "cell": cell,
            "footY": int(round(cfg["foot_y"])),
            "targetH": cfg["target_h"],
            "ratio": cfg["ratio"],
            "games": cfg["games"],
            "nb3Grid": list(cfg["nb3_grid"]),
            "nb3Grid2x4": list(cfg["nb3_grid_2x4"]) if "nb3_grid_2x4" in cfg else None,
        }

        for pid in perspectives:
            pdef = PERSPECTIVES[pid]
            out_dir = out_root / aid / pid
            card_dir = out_dir / "cards"
            out_dir.mkdir(parents=True, exist_ok=True)
            n_rows = len(pdef["dirs"])

            for kind in cycles:
                sh = Image.new("RGBA", (cell * CYCLE_FRAMES, cell * n_rows), (0, 0, 0, 0))
                for r_i, (dnum, _, yaw) in enumerate(pdef["dirs"]):
                    for f_i in range(CYCLE_FRAMES):
                        im = build_frame(cfg, pdef["pitch_sin"], kind, f_i, dnum, yaw)
                        sh.paste(im, (f_i * cell, r_i * cell))
                sheet_path = out_dir / f"{kind}.png"
                sh.save(sheet_path)
                cards = export_nb3_cards(sh, cfg, pid, kind, card_dir)
                manifest["generated"].append({
                    "archetype": aid,
                    "perspective": pid,
                    "cycle": kind,
                    "sheet": str(sheet_path),
                    "cards": len(cards),
                })
                if not quiet:
                    print(f"[OK] {aid:10s} / {pid:8s} / {kind:4s} -> {cell * CYCLE_FRAMES}x{cell * n_rows} ({len(cards)} cards)")

    catalog_path = out_root / "MANNEQUIN_CATALOG.json"
    with catalog_path.open("w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    return manifest


def run_selftest() -> None:
    with tempfile.TemporaryDirectory() as tmp_dir:
        out_root = Path(tmp_dir) / "mannequins"
        manifest = build_library(
            out_root=out_root,
            archetypes=["chibi_32"],
            perspectives=["topdown4"],
            cycles=["walk"],
            quiet=True,
        )
        assert len(manifest["generated"]) == 1
        sheet_p = out_root / "chibi_32" / "topdown4" / "walk.png"
        card_2x4 = out_root / "chibi_32" / "topdown4" / "cards" / "ref2_walk_S_2x4.png"
        card_h0 = out_root / "chibi_32" / "topdown4" / "cards" / "ref2_walk_S_h0.png"
        assert sheet_p.exists() and card_2x4.exists() and card_h0.exists()

        with Image.open(sheet_p) as sh:
            assert sh.size == (32 * 8, 32 * 4), f"Unexpected sheet size: {sh.size}"
            arr = np.array(sh)
            # Confirm both right-side (COL_RIGHT) and left-side (COL_LEFT) limb tones rendered
            has_right = np.any(np.all(arr == COL_RIGHT, axis=-1))
            has_left = np.any(np.all(arr == COL_LEFT, axis=-1))
            assert has_right and has_left, "Missing 4-tone left/right limb coding"

        with Image.open(card_2x4) as c2:
            assert c2.width > 1500 and c2.height > 1000, f"Unexpected 2x4 card size: {c2.size}"
            top_left = c2.getpixel((0, 0))
            assert top_left == (255, 0, 255), f"Expected #FF00FF bg, got {top_left}"

    print("SELFTEST PASS: build_mannequin_library.py")


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate procedural CC0 2-Bone IK pixel-art mannequins and NB3 #FF00FF pose cards.")
    ap.add_argument("--out-dir", default="docs/art/mannequins", help="Output directory inside the game project (default: docs/art/mannequins)")
    ap.add_argument("--archetype", choices=["all", *ARCHETYPES.keys()], default="studio_64", help="Body archetype to build (default: studio_64)")
    ap.add_argument("--perspective", choices=["all", *PERSPECTIVES.keys()], default="topdown4", help="Camera perspective (default: topdown4)")
    ap.add_argument("--cycle", choices=["all", "idle", "walk", "run"], default="walk", help="Locomotion cycle (default: walk)")
    ap.add_argument("--selftest", action="store_true", help="Run built-in verification self-test in a temp directory")
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        return

    archs = list(ARCHETYPES.keys()) if args.archetype == "all" else [args.archetype]
    persps = list(PERSPECTIVES.keys()) if args.perspective == "all" else [args.perspective]
    cycles = ["idle", "walk", "run"] if args.cycle == "all" else [args.cycle]
    build_library(Path(args.out_dir), archs, persps, cycles)


if __name__ == "__main__":
    main()
