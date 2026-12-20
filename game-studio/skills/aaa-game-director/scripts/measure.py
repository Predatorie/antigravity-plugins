#!/usr/bin/env python3
"""Measured checks for an AAA pass (aaa-game-director, pass mode).

Usage:
  measure.py greyscale <capture.png> <sheet.png>
  measure.py contrast <capture.png> --fore X,Y,W,H [--back X,Y,W,H] [--min RATIO]
                      [--fore-color R,G,B]
  measure.py flashes <film> [--max-per-second N] [--timeout S]
  measure.py loudness <audio-or-film> [--target LUFS] [--tolerance LU] [--peak DBTP]
                      [--timeout S]

greyscale writes a sheet of the capture, its greyscale and a blurred greyscale side by
side, for the greyscale test of game-studio/references/game-visual-direction.md. It judges nothing.

contrast finds the glyph colour in the fore box (text, an icon, a sprite): the mean of
the GLYPH_SHARE of its pixels that differ most in luminance from the back box, so the
background showing between thin strokes does not dilute it. --fore-color R,G,B (the
rendered colour) overrides that. It compares the glyph with each block of the back box
(the scene behind it; pixels inside the fore box are left out) and reports the lowest
WCAG contrast ratio, so a busy background is judged at its worst spot, as XAG 102 asks.
A block counts at its pixels nearest the glyph, so fine specks behind the text count.
With no --back, the back is a ring BACK_RING_PX wide around the fore box.

flashes decodes the film with ffmpeg at a low size and counts flashes: a luminance change
of FLASH_LUMINANCE_STEP or more, with the darker side below FLASH_DARK_LIMIT, over
FLASH_AREA_SHARE of the frame (XAG 118) or FIELD_AREA_SHARE of any 10-degree field
(WCAG 2.3.1). Two opposite changes within one second make one flash. It fails when any
one-second window holds more than the limit. It reads change
between neighbouring frames only, so a fade slower than one step a frame is not a flash,
and it does not check the red flash rule.

loudness runs ffmpeg's ebur128 filter and checks the integrated loudness and the true
peak (Sony ASWG-R001: -24 +/-2, peak -1 dBTP).

flashes and loudness stop ffmpeg after --timeout seconds (FFMPEG_TIMEOUT_S by default)
and exit 2, so a hung decode cannot hold a gate.

Exit 0: the check passes (greyscale always). Exit 1: it fails, with a FAIL line.
Exit 2: bad arguments, a file that cannot be read, a missing tool, or a timeout.
"""

import argparse
import math
import re
import shutil
import subprocess
import sys

# WCAG relative luminance (sRGB). The 0.03928 knee and 12.92 / 2.4 curve are the
# formula's own constants.
SRGB_KNEE = 0.03928
SRGB_LINEAR_SCALE = 12.92
SRGB_OFFSET = 0.055
SRGB_GAMMA = 2.4
LUMA_R, LUMA_G, LUMA_B = 0.2126, 0.7152, 0.0722
CONTRAST_FLARE = 0.05
MAX_CHANNEL = 255.0

DEFAULT_MIN_CONTRAST = 4.5  # XAG 102, standard text and gameplay icons
BACK_BLOCK_PX = 8  # size of one background sample block
GLYPH_SHARE = 0.10  # share of fore pixels taken as the glyph
BACK_NOISE_SHARE = 0.10  # share of a back block's nearest pixels ignored as noise
BACK_RING_PX = BACK_BLOCK_PX  # default back: one block ring around the fore box

BLUR_RADIUS_PX = 6
SHEET_GAP_PX = 8

FLASH_LUMINANCE_STEP = 0.10  # XAG 118: a 10% change in luminance
FLASH_AREA_SHARE = 0.20  # XAG 118: about 20 percent of the screen or more
FLASH_DARK_LIMIT = 0.80  # XAG 118: the darker value is below 0.8
DEFAULT_MAX_FLASHES = 3  # WCAG 2.3.1: more than three in one second fails
FLASH_FRAME_W, FLASH_FRAME_H = 64, 36
# WCAG 2.3.1: 25% of any 10-degree field, which at 1024x768 is a 341x256 box.
FIELD_AREA_SHARE = 0.25
FIELD_W = round(FLASH_FRAME_W * 341 / 1024)
FIELD_H = round(FLASH_FRAME_H * 256 / 768)
FLASH_SAMPLE_FPS = 30

DEFAULT_TARGET_LUFS = -24.0
DEFAULT_TOLERANCE_LU = 2.0
DEFAULT_PEAK_DBTP = -1.0

# A 90 s 1080p60 cut decodes in well under a minute; this leaves room for long films
# and slow machines.
FFMPEG_TIMEOUT_S = 600.0
# A day; past it subprocess's own timer overflows (inf, 1e12) and crashes.
MAX_TIMEOUT_S = 24 * 60 * 60


class UsageError(Exception):
    pass


def channel_to_linear(c):
    c = c / MAX_CHANNEL
    if c <= SRGB_KNEE:
        return c / SRGB_LINEAR_SCALE
    return ((c + SRGB_OFFSET) / (1 + SRGB_OFFSET)) ** SRGB_GAMMA


def relative_luminance(rgb):
    r, g, b = (channel_to_linear(c) for c in rgb[:3])
    return LUMA_R * r + LUMA_G * g + LUMA_B * b


def contrast_ratio(l1, l2):
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + CONTRAST_FLARE) / (lo + CONTRAST_FLARE)


def need_pillow():
    try:
        from PIL import Image, ImageFilter, ImageOps  # noqa: F401
    except ImportError as err:
        raise UsageError("Pillow is not installed (pip install Pillow)") from err
    return Image, ImageFilter, ImageOps


def need_ffmpeg():
    exe = shutil.which("ffmpeg")
    if not exe:
        raise UsageError("ffmpeg is not on PATH")
    return exe


def run_ffmpeg(cmd, path, timeout):
    # run() kills ffmpeg (SIGKILL, or TerminateProcess on Windows) when the time is up;
    # ffmpeg starts no child process, so nothing outlives it.
    try:
        return subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL,
                              timeout=timeout)
    except subprocess.TimeoutExpired as err:
        raise UsageError(f"ffmpeg took over {timeout:g} s on {path}") from err


def positive_seconds(text):
    value = float(text)
    if not (math.isfinite(value) and 0 < value <= MAX_TIMEOUT_S):
        raise argparse.ArgumentTypeError(f"must be more than 0 s and at most {MAX_TIMEOUT_S} s: {text}")
    return value


def open_image(path):
    Image, _, _ = need_pillow()
    try:
        return Image.open(path).convert("RGB")
    except OSError as err:
        raise UsageError(f"cannot read {path}: {err}") from err


def parse_box(text, image, name):
    try:
        x, y, w, h = (int(v) for v in text.split(","))
    except ValueError as err:
        raise UsageError(f"--{name} must be X,Y,W,H in pixels") from err
    if w <= 0 or h <= 0 or x < 0 or y < 0 or x + w > image.width or y + h > image.height:
        raise UsageError(f"--{name} {text} is outside the {image.width}x{image.height} image")
    return x, y, w, h


def cmd_greyscale(args):
    Image, ImageFilter, ImageOps = need_pillow()
    src = open_image(args.capture)
    grey = ImageOps.grayscale(src).convert("RGB")
    blurred = grey.filter(ImageFilter.GaussianBlur(BLUR_RADIUS_PX))
    sheet = Image.new("RGB", (src.width * 3 + SHEET_GAP_PX * 2, src.height), "black")
    for i, part in enumerate((src, grey, blurred)):
        sheet.paste(part, (i * (src.width + SHEET_GAP_PX), 0))
    sheet.save(args.sheet)
    print(f"wrote {args.sheet}: capture | greyscale | blurred greyscale")
    return 0


def box_luminances(image, box, skip=None):
    """Linear luminance of each pixel of box, leaving out the pixels inside skip."""
    x, y, w, h = box
    raw = image.crop((x, y, x + w, y + h)).tobytes()
    out = []
    for n in range(w * h):
        px, py = x + n % w, y + n // w
        if skip and skip[0] <= px < skip[0] + skip[2] and skip[1] <= py < skip[1] + skip[3]:
            continue
        out.append(relative_luminance(raw[n * 3:n * 3 + 3]))
    return out


def glyph_luminance(fore_ls, back_ls):
    back_median = sorted(back_ls)[len(back_ls) // 2]
    near = sorted(fore_ls, key=lambda v: abs(v - back_median), reverse=True)
    take = max(1, int(len(near) * GLYPH_SHARE))
    return sum(near[:take]) / take


def block_worst(block_ls, fore_l):
    """The luminance a block shows behind the glyph at its worst: its pixels nearest the
    glyph, past the BACK_NOISE_SHARE nearest, so one stray pixel does not decide it but
    fine specks the colour of the text do."""
    near = sorted(block_ls, key=lambda v: abs(v - fore_l))
    return near[min(len(near) - 1, int(len(near) * BACK_NOISE_SHARE))]


def parse_color(text):
    try:
        rgb = tuple(int(v) for v in text.split(","))
    except ValueError as err:
        raise UsageError("--fore-color must be R,G,B") from err
    if len(rgb) != 3 or any(c < 0 or c > MAX_CHANNEL for c in rgb):
        raise UsageError("--fore-color must be three values from 0 to 255")
    return rgb


def tile(box):
    """Split a box into sample blocks of BACK_BLOCK_PX."""
    bx, by, bw, bh = box
    for y in range(by, by + bh, BACK_BLOCK_PX):
        for x in range(bx, bx + bw, BACK_BLOCK_PX):
            yield (x, y, min(BACK_BLOCK_PX, bx + bw - x), min(BACK_BLOCK_PX, by + bh - y))


def ring_blocks(image, fore):
    """Blocks of a ring BACK_RING_PX wide around the fore box: four strips, clipped."""
    x, y, w, h = fore
    x0, y0 = max(0, x - BACK_RING_PX), max(0, y - BACK_RING_PX)
    x1 = min(image.width, x + w + BACK_RING_PX)
    y1 = min(image.height, y + h + BACK_RING_PX)
    strips = [(x0, y0, x1 - x0, y - y0), (x0, y + h, x1 - x0, y1 - y - h),
              (x0, y, x - x0, h), (x + w, y, x1 - x - w, h)]
    for strip in strips:
        if strip[2] > 0 and strip[3] > 0:
            yield from tile(strip)


def cmd_contrast(args):
    image = open_image(args.capture)
    fore = parse_box(args.fore, image, "fore")
    if args.back:
        blocks = list(tile(parse_box(args.back, image, "back")))
    else:
        blocks = list(ring_blocks(image, fore))
    # A back box may hold the fore box; its pixels are the glyph, not the scene.
    sampled = [(b, ls) for b in blocks if (ls := box_luminances(image, b, skip=fore))]
    if not sampled:
        raise UsageError("no back pixels outside the fore box; give a --back beside it")
    if args.fore_color:
        fore_l = relative_luminance(parse_color(args.fore_color))
    else:
        fore_l = glyph_luminance(box_luminances(image, fore), [v for _, ls in sampled for v in ls])
    worst = None
    for block, ls in sampled:
        ratio = contrast_ratio(fore_l, block_worst(ls, fore_l))
        if worst is None or ratio < worst[0]:
            worst = (ratio, block)
    ratio, block = worst
    where = f"block at {block[0]},{block[1]}"
    if ratio < args.min:
        print(f"FAIL contrast {ratio:.2f}:1 < {args.min}:1 ({where})")
        return 1
    print(f"ok contrast {ratio:.2f}:1 >= {args.min}:1 (worst {where})")
    return 0


def luminance_frames(path, timeout):
    exe = need_ffmpeg()
    cmd = [exe, "-v", "error", "-i", path, "-vf",
           f"fps={FLASH_SAMPLE_FPS},scale={FLASH_FRAME_W}:{FLASH_FRAME_H}",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    done = run_ffmpeg(cmd, path, timeout)
    if done.returncode != 0:
        raise UsageError(f"ffmpeg could not decode {path}: {done.stderr.decode(errors='replace').strip()}")
    size = FLASH_FRAME_W * FLASH_FRAME_H * 3
    data = done.stdout
    lut = [channel_to_linear(v) for v in range(256)]
    frames = []
    for start in range(0, len(data) - size + 1, size):
        raw = data[start:start + size]
        frames.append([LUMA_R * lut[raw[i]] + LUMA_G * lut[raw[i + 1]] + LUMA_B * lut[raw[i + 2]]
                       for i in range(0, size, 3)])
    if len(frames) < 2:
        raise UsageError(f"{path} has fewer than 2 frames")
    return frames


def window_peak(mask):
    """Most set cells in any WCAG field-sized window of a FLASH_FRAME_W x FLASH_FRAME_H mask."""
    w, h = FLASH_FRAME_W, FLASH_FRAME_H
    integral = [[0] * (w + 1) for _ in range(h + 1)]
    for y in range(h):
        row = 0
        for x in range(w):
            row += mask[y * w + x]
            integral[y + 1][x + 1] = integral[y][x + 1] + row
    best = 0
    for y in range(h - FIELD_H + 1):
        for x in range(w - FIELD_W + 1):
            n = (integral[y + FIELD_H][x + FIELD_W] - integral[y][x + FIELD_W]
                 - integral[y + FIELD_H][x] + integral[y][x])
            best = max(best, n)
    return best


def flash_transitions(frames):
    """Frame indexes where an area brightens (+1) or darkens (-1) by a flash step: XAG
    118's share of the whole frame, or WCAG's share of any 10-degree field."""
    events = []
    pixels = len(frames[0])
    field_cells = FIELD_W * FIELD_H
    for i in range(1, len(frames)):
        up = [0] * pixels
        down = [0] * pixels
        for n, (a, b) in enumerate(zip(frames[i - 1], frames[i])):
            if abs(b - a) >= FLASH_LUMINANCE_STEP and min(a, b) < FLASH_DARK_LIMIT:
                if b > a:
                    up[n] = 1
                else:
                    down[n] = 1
        for mask, direction in ((up, 1), (down, -1)):
            if (sum(mask) / pixels >= FLASH_AREA_SHARE
                    or window_peak(mask) / field_cells >= FIELD_AREA_SHARE):
                events.append((i, direction))
                break
    return events


def cmd_flashes(args):
    events = flash_transitions(luminance_frames(args.film, args.timeout))
    # A flash is a pair of opposite transitions within one second, placed at the second
    # one; a transition with no partner that soon is a cut, not a flash.
    flashes = []
    pending = None
    for frame, direction in events:
        if pending and direction != pending[1] and frame - pending[0] < FLASH_SAMPLE_FPS:
            flashes.append(frame)
            pending = None
        else:
            pending = (frame, direction)
    worst = 0
    for i, start in enumerate(flashes):
        in_window = sum(1 for f in flashes[i:] if f - start < FLASH_SAMPLE_FPS)
        worst = max(worst, in_window)
    if worst > args.max_per_second:
        print(f"FAIL flashes: {worst} in one second > {args.max_per_second} ({len(flashes)} in the film)")
        return 1
    print(f"ok flashes: at most {worst} in one second ({len(flashes)} in the film)")
    return 0


def cmd_loudness(args):
    exe = need_ffmpeg()
    cmd = [exe, "-hide_banner", "-nostats", "-i", args.audio, "-vn", "-sn",
           "-af", "ebur128=peak=true", "-f", "null", "-"]
    done = run_ffmpeg(cmd, args.audio, args.timeout)
    log = done.stderr.decode(errors="replace")
    if done.returncode != 0:
        raise UsageError(f"ffmpeg could not read {args.audio}")
    summary = log[log.rfind("Summary:"):] if "Summary:" in log else ""
    integrated = re.search(r"I:\s+(-?[\d.]+|-inf)\s+LUFS", summary)
    peak = re.search(r"True peak:\s+Peak:\s+(-?[\d.]+|-inf)\s+dBFS", summary)
    if not integrated or not peak:
        raise UsageError("ebur128 printed no summary; is there an audio stream?")
    lufs = float(integrated.group(1))
    peak_db = float(peak.group(1))
    fails = []
    if abs(lufs - args.target) > args.tolerance:
        fails.append(f"integrated {lufs:.1f} LUFS is outside {args.target} +/-{args.tolerance}")
    if peak_db > args.peak:
        fails.append(f"true peak {peak_db:.1f} dBTP is above {args.peak}")
    for f in fails:
        print(f"FAIL loudness: {f}")
    if not fails:
        print(f"ok loudness: {lufs:.1f} LUFS, true peak {peak_db:.1f} dBTP")
    return 1 if fails else 0


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    g = sub.add_parser("greyscale")
    g.add_argument("capture")
    g.add_argument("sheet")
    c = sub.add_parser("contrast")
    c.add_argument("capture")
    c.add_argument("--fore", required=True)
    c.add_argument("--back")
    c.add_argument("--min", type=float, default=DEFAULT_MIN_CONTRAST)
    c.add_argument("--fore-color")
    f = sub.add_parser("flashes")
    f.add_argument("film")
    f.add_argument("--max-per-second", type=int, default=DEFAULT_MAX_FLASHES)
    lo = sub.add_parser("loudness")
    lo.add_argument("audio")
    lo.add_argument("--target", type=float, default=DEFAULT_TARGET_LUFS)
    lo.add_argument("--tolerance", type=float, default=DEFAULT_TOLERANCE_LU)
    lo.add_argument("--peak", type=float, default=DEFAULT_PEAK_DBTP)
    for timed in (f, lo):
        timed.add_argument("--timeout", type=positive_seconds, default=FFMPEG_TIMEOUT_S,
                           help="seconds before ffmpeg is stopped")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exit_:
        return 2 if exit_.code else 0
    handlers = {"greyscale": cmd_greyscale, "contrast": cmd_contrast,
                "flashes": cmd_flashes, "loudness": cmd_loudness}
    try:
        return handlers[args.command](args)
    except UsageError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
