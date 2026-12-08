#!/usr/bin/env python3
"""Print the oldest macOS each slice of a Mach-O library loads on.

Usage: macho_minos.py <file>

Prints one "<arch> <version>" line per slice, for example "x86_64 10.15",
with "unknown" when a slice has no macOS LC_BUILD_VERSION (platform 1) or
LC_VERSION_MIN_MACOSX load command. Exits 1, with the reason on stderr,
when the file is not a Mach-O file. check-steam.sh calls it, so the check
needs no otool and also runs on Linux.
"""
import struct
import sys

FAT_MAGIC = 0xCAFEBABE
FAT_MAGIC_64 = 0xCAFEBABF
MH_MAGIC = 0xFEEDFACE
MH_MAGIC_64 = 0xFEEDFACF
LC_VERSION_MIN_MACOSX = 0x24
LC_BUILD_VERSION = 0x32
PLATFORM_MACOS = 1
CPU_NAMES = {0x01000007: "x86_64", 0x0100000C: "arm64", 7: "x86_32", 12: "arm32"}


def slices(data):
    if len(data) < 8:
        raise ValueError("too short for a Mach-O file")
    magic = struct.unpack(">I", data[:4])[0]
    if magic == FAT_MAGIC:
        count = struct.unpack(">I", data[4:8])[0]
        for i in range(count):
            _, _, offset, size, _ = struct.unpack(">iiIII", data[8 + i * 20:28 + i * 20])
            yield data[offset:offset + size]
    elif magic == FAT_MAGIC_64:
        count = struct.unpack(">I", data[4:8])[0]
        for i in range(count):
            _, _, offset, size, _, _ = struct.unpack(">iiQQII", data[8 + i * 32:40 + i * 32])
            yield data[offset:offset + size]
    else:
        yield data


def version(value):
    major, minor, patch = value >> 16, (value >> 8) & 0xFF, value & 0xFF
    return "%d.%d.%d" % (major, minor, patch) if patch else "%d.%d" % (major, minor)


def minos(image):
    magic = struct.unpack("<I", image[:4])[0]
    if magic == MH_MAGIC_64:
        offset = 32
    elif magic == MH_MAGIC:
        offset = 28
    else:
        raise ValueError("not a Mach-O file")
    cpu, _, _, ncmds = struct.unpack("<iiII", image[4:20])
    arch = CPU_NAMES.get(cpu, "cpu%d" % cpu)
    for _ in range(ncmds):
        cmd, size = struct.unpack("<II", image[offset:offset + 8])
        if cmd == LC_BUILD_VERSION:
            platform, floor = struct.unpack("<II", image[offset + 8:offset + 16])
            if platform == PLATFORM_MACOS:
                return arch, version(floor)
        if cmd == LC_VERSION_MIN_MACOSX:
            return arch, version(struct.unpack("<I", image[offset + 8:offset + 12])[0])
        if size == 0:
            break
        offset += size
    return arch, "unknown"


def main():
    # Windows Python ends lines with \r\n. The shell's $(...) strips only the last
    # newline, so every slice but the last would keep a \r and its floor would not parse.
    sys.stdout.reconfigure(newline="\n")
    sys.stderr.reconfigure(newline="\n")
    if len(sys.argv) != 2:
        print("usage: macho_minos.py <file>", file=sys.stderr)
        return 2
    try:
        with open(sys.argv[1], "rb") as f:
            data = f.read()
        lines = [minos(s) for s in slices(data)]
    except (OSError, ValueError, struct.error) as e:
        print("%s: %s" % (sys.argv[1], e), file=sys.stderr)
        return 1
    for arch, value in lines:
        print(arch, value)
    return 0


if __name__ == "__main__":
    sys.exit(main())
