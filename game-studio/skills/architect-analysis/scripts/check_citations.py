#!/usr/bin/env python3
"""Checks each path:line citation in a doc against the files under a root.

    check_citations.py <doc> <citation-root>
    check_citations.py --selftest

A citation is a path relative to the root, with forward slashes, then a colon
and its lines: core/save.gd:23, tools/build.sh:10-14 or core/save.gd:3,7-9
(no space in the list). Inside backticks the path can hold a space.

Each citation gets one of three results:
  good         the file is there and holds each cited line
  bad          a path with a "/" names no file, a line is past the end, the
               lines are no number, range or list, the file's name has another
               letter case on disk, or the path is not relative to the root
               (res://, a drive, a backslash, a leading slash, "..")
  not checked  a token with no "/" that names no file, as localhost:8080,
               Some.Package:13 or a mistyped Makefil:12 do; a reader must
               decide which it is

The check proves that a cited line exists, not that it says what the doc says.

Exit status: 0 when the doc has a citation and none is bad, 1 when one is bad
or the doc has none, 2 on a usage error or a doc that cannot be read.
"""

from __future__ import annotations

import contextlib
import io
import os
import re
import sys
import tempfile
from pathlib import Path

LINES = r"(\d+(?:[-\u2013,]\d+)*)"
LINE_LIST = re.compile(r"\d+(?:[-\u2013]\d+)?(?:,\d+(?:[-\u2013]\d+)?)*")
IN_BACKTICKS = re.compile(r"`([^`\n]+?):" + LINES + r"`")
BARE = re.compile(r"(?<![\w./\\+#@~-])([\w./\\+#@~-]+):" + LINES + r"(?!\w|\.\d)")
URL_SCHEME = re.compile(r"([A-Za-z][\w+.-]*):$")
NOT_RELATIVE = "use a path relative to the root, with forward slashes"
PATH_LEAVES_ROOT = "the path leaves the root"

EXIT_OK = 0
EXIT_BAD = 1
EXIT_USAGE = 2
LINE_READ_CHUNK_BYTES = 65536
IO_REPARSE_TAG_MOUNT_POINT = 0xA0000003

STATUS_GOOD = "good"
STATUS_BAD = "bad"
STATUS_SKIP = "skip"
GODOT_RES_SCHEME = "res"
DOT_SLASH_PREFIX = "./"

_line_counts: dict[str, int] = {}
_listings: dict[str, list[str]] = {}


def _check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def line_count(path: str) -> int:
    """Newline-ended lines, as an editor numbers them."""
    if path not in _line_counts:
        count = 0
        last_byte = b""
        with open(path, "rb") as f:
            while True:
                chunk = f.read(LINE_READ_CHUNK_BYTES)
                if not chunk:
                    break
                count += chunk.count(b"\n")
                last_byte = chunk[-1:]
        _line_counts[path] = count + (1 if last_byte and last_byte != b"\n" else 0)
    return _line_counts[path]


def listing(folder: str) -> list[str]:
    if folder not in _listings:
        try:
            _listings[folder] = os.listdir(folder)
        except OSError:
            _listings[folder] = []
    return _listings[folder]


def _within_root(root: str, target: str) -> bool:
    real_root = os.path.realpath(root)
    real_target = os.path.realpath(target)
    try:
        return os.path.commonpath([real_root, real_target]) == real_root
    except ValueError:
        return False


def _is_link_or_junction(path: str) -> bool:
    if os.path.islink(path):
        return True
    is_junction = getattr(os.path, "isjunction", None)
    if is_junction is not None:
        return bool(is_junction(path))
    if os.name == "nt":
        try:
            return getattr(os.lstat(path), "st_reparse_tag", 0) == IO_REPARSE_TAG_MOUNT_POINT
        except OSError:
            return False
    return False


def on_disk(root: str, path: str) -> tuple[str | None, bool, bool]:
    """(the path as it is on disk or None, it has these letter cases, escaped via symlink)."""
    exact = True
    here = root
    for part in path.split("/"):
        names = listing(here)
        if part not in names:
            exact = False
            match = [n for n in names if n.lower() == part.lower()]
            if not match:
                return None, False, False
            part = match[0]
        here = os.path.join(here, part)
        if _is_link_or_junction(here):
            return None, False, True
    if not _within_root(root, here):
        return None, False, True
    return here, exact, False


def relative(path: str) -> str:
    return path.removeprefix(DOT_SLASH_PREFIX)


def parse_lines(text: str):
    for part in text.split(","):
        first, _, last = part.replace("\u2013", "-").partition("-")
        yield int(first), int(last or first)


def judge(root: str, path: str, lines: str) -> tuple[str, str]:
    """(STATUS_GOOD | STATUS_BAD | STATUS_SKIP, the reason for a bad one)."""
    # A drive path such as C:/x arrives here as /x: the colon ends a token.
    if "\\" in path or path.startswith("/"):
        return STATUS_BAD, NOT_RELATIVE
    path = relative(path)
    if ".." in path.split("/"):
        return STATUS_BAD, PATH_LEAVES_ROOT
    found, exact, escaped = on_disk(root, path)
    if escaped:
        return STATUS_BAD, PATH_LEAVES_ROOT
    if found is None or not os.path.isfile(found):
        # With no "/" the token can be a host, a package or a folder name.
        return (STATUS_BAD, "no such file") if "/" in path else (STATUS_SKIP, "")
    if not exact:
        return STATUS_BAD, "the file's name has another letter case on disk"
    if not LINE_LIST.fullmatch(lines):
        return STATUS_BAD, "bad line range"
    try:
        count = line_count(found)
    except OSError:
        return STATUS_BAD, "the file cannot be read"
    for first, last in parse_lines(lines):
        if first < 1 or last < first:
            return STATUS_BAD, "bad line range"
        if last > count:
            return STATUS_BAD, f"the file has {count} lines"
    return STATUS_GOOD, ""


def citations(text: str, root: str):
    """Each (token, path, lines) of one doc line, with a URL left out."""
    found: list[tuple[int, str, str, str]] = []

    def take(match: re.Match[str]) -> str:
        # Only a path that is on disk (or a blocked symlink) can hold a space.
        # Any other span, such as prose that ends on a citation, is left to BARE.
        disk_path, _, escaped = on_disk(root, relative(match.group(1)))
        if disk_path is None and not escaped:
            return match.group(0)
        found.append((match.start(), match.group(0)[1:-1], match.group(1), match.group(2)))
        return " " * len(match.group(0))

    rest = IN_BACKTICKS.sub(take, text)
    for match in BARE.finditer(rest):
        found.append((match.start(), match.group(0), match.group(1), match.group(2)))
    for start, token, path, lines in sorted(found):
        if not re.search(r"[A-Za-z]", path):
            continue
        scheme = URL_SCHEME.search(text[:start]) if path.startswith("//") else None
        if scheme is None and "://" in path:
            scheme = re.match(r"([A-Za-z][\w+.-]*):", path)
        if scheme is not None:
            if scheme.group(1) == GODOT_RES_SCHEME:
                yield token if "://" in path else f"{GODOT_RES_SCHEME}:{token}", None, lines
            continue
        yield token, path, lines


def _run_main_captured(argv: list[str]) -> tuple[int, str, str]:
    out_buf = io.StringIO()
    err_buf = io.StringIO()
    with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
        rc = main(argv)
    return rc, out_buf.getvalue(), err_buf.getvalue()


def run_selftest() -> int:
    """Verify SKILL.md / stack-file contracts and citation-checking edge cases."""
    skill_dir = Path(__file__).resolve().parent.parent
    skill_md = skill_dir / "SKILL.md"
    _check(skill_md.is_file(), f"Missing {skill_md}")
    skill_text = skill_md.read_text(encoding="utf-8")

    # 1. Contract checks between SKILL.md and linked stack-*.md files
    stacks = sorted(set(re.findall(r"\]\((stack-[a-z0-9-]+\.md)\)", skill_text)))
    _check(len(stacks) >= 2, f"Expected >= 2 stack files in SKILL.md, found {stacks}")

    template_match = re.search(r"```markdown\r?\n(.*?)\r?\n```", skill_text, re.DOTALL)
    _check(template_match is not None, "SKILL.md missing markdown doc template")
    sections = [
        line[3:].strip()
        for line in template_match.group(1).splitlines()
        if line.startswith("## ") and not line.startswith("## Overview") and not line.startswith("## Findings")
    ]
    _check(len(sections) == 5, f"Expected 5 analyst sections, found {sections}")

    skill_lines = set(skill_text.splitlines())
    for idx, section in enumerate(sections, 1):
        _check(f"{idx}. **{section}**" in skill_lines, f"SKILL.md missing section list item: {idx}. **{section}**")

    _check("scripts/check_citations.py" in skill_text, "SKILL.md must reference scripts/check_citations.py")
    _check("## Agent rules" in skill_lines, "SKILL.md missing ## Agent rules")

    for stack_name in stacks:
        stack_path = skill_dir / stack_name
        _check(stack_path.is_file(), f"Missing linked stack file: {stack_path}")
        stext = stack_path.read_text(encoding="utf-8")
        slines = set(stext.splitlines())
        for part in ("## Detect", "## Inventory", "## Section charters"):
            _check(part in slines, f"{stack_name} missing {part}")
        _check(
            bool(re.search(r"^(- )?\*\*Search excludes:\*\*", stext, re.MULTILINE)),
            f"{stack_name} missing Search excludes",
        )
        for idx, section in enumerate(sections, 1):
            _check(f"{idx}. **{section}**" in stext, f"{stack_name} missing charter {idx}. **{section}**")

    # 2. Citation validation fixture suite (good, bad, none, usage errors, unreadable file)
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        root = tmp / "root"
        (root / "core").mkdir(parents=True)
        (root / "C++").mkdir(parents=True)
        (root / "My Game").mkdir(parents=True)

        (root / "core" / "save.gd").write_text("one\ntwo\nthree\n", encoding="utf-8")
        (root / "C++" / "x.cpp").write_text("int x;\n", encoding="utf-8")
        (root / "ff.c").write_bytes(b"a\n\x0cb\n")
        (root / "Makefile").write_text("all:\n\ttrue\n", encoding="utf-8")
        (root / "My Game" / "x.cs").write_text("class X {\n}\n", encoding="utf-8")

        good_doc = tmp / "good.md"
        good_doc.write_text(
            "# Good\n\n"
            "The save code is at `core/save.gd:1` and core/save.gd:2-3. The build is at Makefile:2.\n"
            "A list with an en dash range: `core/save.gd:1,2\u20133`. A path with a space: `My Game/x.cs:2`.\n"
            "The server listens on localhost:8080, at 12:30, as https://example.com:443 says.\n"
            "The packages are Some.Package:13.0.3 and registry.example.com/sdk:8.0, on node.js:18.\n"
            "A search note in backticks ends on a citation: `search: \"save\" over core/; 1 hit, core/save.gd:2`.\n"
            "More forms: ./core/save.gd:1, `core/save.gd:2:5` with a column, and C++/x.cpp:1.\n"
            "No citation: the folder Core:2 and the word Missing.cs:12.\n",
            encoding="utf-8",
        )
        rc, out, _ = _run_main_captured(["check_citations.py", str(good_doc), str(root)])
        _check(rc == EXIT_OK, f"Expected good.md exit 0, got {rc}:\n{out}")
        _check(out.strip().splitlines()[-1] == "9 citations, 0 bad, 4 not checked", f"Unexpected summary:\n{out}")
        for tok in ("localhost:8080", "node.js:18", "Core:2", "Missing.cs:12"):
            _check(f"{tok}: not checked" in out, f"Expected {tok}: not checked in:\n{out}")

        bad_doc = tmp / "bad.md"
        bad_doc.write_text(
            "# Bad\n\n"
            "Past the end: `core/save.gd:4`. A range past the end: core/save.gd:2-9.\n"
            "No such file: core/load.gd:1. A range that runs backward: core/save.gd:3-2.\n"
            "A list with a bad part: core/save.gd:1,99.\n"
            "A Godot path: res://core/save.gd:1. A backslash: core\\save.gd:1. From the top: `/core/save.gd:1`.\n"
            "Out of the root: ../root/core/save.gd:1. Another letter case: core/Save.gd:1.\n"
            "A folder that is not there: nosuch/x.cs:1. A drive: C:/proj/a.cs:1.\n"
            "An en dash range past the end: `core/save.gd:1,2\u20139`. Three numbers: core/save.gd:1-2-3.\n"
            "A form feed is no line end: ff.c:3.\n"
            "One good citation: core/save.gd:3.\n",
            encoding="utf-8",
        )
        rc, out, _ = _run_main_captured(["check_citations.py", str(bad_doc), str(root)])
        _check(rc == EXIT_BAD, f"Expected bad.md exit 1, got {rc}:\n{out}")
        _check(out.strip().splitlines()[-1] == "16 citations, 15 bad, 0 not checked", f"Unexpected bad summary:\n{out}")
        expected_errors = (
            "core/save.gd:4: the file has 3 lines",
            "core/save.gd:2-9: the file has 3 lines",
            "core/load.gd:1: no such file",
            "core/save.gd:3-2: bad line range",
            "core/save.gd:1,99: the file has 3 lines",
            "res://core/save.gd:1: use a path relative",
            "core\\save.gd:1: use a path relative",
            " /core/save.gd:1: use a path relative",
            "../root/core/save.gd:1: the path leaves the root",
            "core/Save.gd:1: the file's name has another letter case",
            "nosuch/x.cs:1: no such file",
            "/proj/a.cs:1: use a path relative",
            "core/save.gd:1,2\u20139: the file has 3 lines",
            "core/save.gd:1-2-3: bad line range",
            "ff.c:3: the file has 2 lines",
        )
        for want in expected_errors:
            _check(want in out, f"Missing expected bad-citation diagnostic {want!r} in:\n{out}")

        none_doc = tmp / "none.md"
        none_doc.write_text("# None\n\nThis doc cites nothing. The port is localhost:8080.\n", encoding="utf-8")
        rc, _, _ = _run_main_captured(["check_citations.py", str(none_doc), str(root)])
        _check(rc == EXIT_BAD, f"Expected none.md exit 1, got {rc}")

        # Usage errors
        _check(
            _run_main_captured(["check_citations.py", str(tmp / "missing.md"), str(root)])[0] == EXIT_USAGE,
            "Missing doc should exit 2",
        )
        _check(
            _run_main_captured(["check_citations.py", str(good_doc), str(tmp / "missing_dir")])[0] == EXIT_USAGE,
            "Missing root should exit 2",
        )
        _check(
            _run_main_captured(["check_citations.py", str(good_doc)])[0] == EXIT_USAGE,
            "One argument should exit 2",
        )

        # Unreadable file check (skip when running as root or on platforms that ignore chmod 000)
        locked_root = tmp / "locked"
        (locked_root / "core").mkdir(parents=True)
        locked_file = locked_root / "core" / "save.gd"
        locked_file.write_text("a\nb\n", encoding="utf-8")
        locked_doc = tmp / "locked.md"
        locked_doc.write_text("See core/save.gd:1.\n", encoding="utf-8")
        try:
            os.chmod(locked_file, 0)
            if not os.access(locked_file, os.R_OK):
                rc, out, _ = _run_main_captured(["check_citations.py", str(locked_doc), str(locked_root)])
                _check(rc == EXIT_BAD, f"Expected unreadable file exit 1, got {rc}")
                _check("core/save.gd:1: the file cannot be read" in out, f"Missing unreadable diagnostic:\n{out}")
                _check("1 citations, 1 bad, 0 not checked" in out, f"Unexpected unreadable summary:\n{out}")
        finally:
            os.chmod(locked_file, 0o600)

        # Chunk-boundary line_count regression test (> LINE_READ_CHUNK_BYTES, no trailing newline)
        chunk_file = root / "chunked.txt"
        chunk_lines = 4000
        chunk_payload = ("0123456789abcdef0123456789abcdef\n" * (chunk_lines - 1)) + "final_line_no_lf"
        _check(len(chunk_payload.encode("utf-8")) > LINE_READ_CHUNK_BYTES, "Chunk fixture must exceed one chunk")
        chunk_file.write_text(chunk_payload, encoding="utf-8")
        _check(line_count(str(chunk_file)) == chunk_lines, f"Expected {chunk_lines} lines in chunked.txt")

        # Symlink escape checks (file symlink, parent-dir symlink, and dangling symlink)
        sym_root = tmp / "sym_root"
        (sym_root / "sub").mkdir(parents=True)
        outside_dir = tmp / "outside_dir"
        outside_dir.mkdir()
        outside_file = outside_dir / "secret.txt"
        outside_file.write_text("line1\nline2\nline3\n", encoding="utf-8")
        symlinks_created = False
        try:
            os.symlink(outside_file, sym_root / "sub" / "leak.txt")
            os.symlink(outside_dir, sym_root / "ext")
            os.symlink(tmp / "does_not_exist.txt", sym_root / "sub" / "dangling.txt")
            symlinks_created = True
        except (OSError, NotImplementedError):
            # Only Windows without Developer Mode / SeCreateSymbolicLinkPrivilege may skip symlink creation.
            if os.name != "nt":
                raise
        if symlinks_created:
            sym_doc = tmp / "sym.md"
            sym_doc.write_text(
                "See sub/leak.txt:1, ext/secret.txt:1, and sub/dangling.txt:1.\n",
                encoding="utf-8",
            )
            rc, out, _ = _run_main_captured(["check_citations.py", str(sym_doc), str(sym_root)])
            _check(rc == EXIT_BAD, f"Expected symlink escape exit 1, got {rc}")
            _check(f"sub/leak.txt:1: {PATH_LEAVES_ROOT}" in out, f"Missing file symlink diagnostic:\n{out}")
            _check(f"ext/secret.txt:1: {PATH_LEAVES_ROOT}" in out, f"Missing dir symlink diagnostic:\n{out}")
            _check(f"sub/dangling.txt:1: {PATH_LEAVES_ROOT}" in out, f"Missing dangling symlink diagnostic:\n{out}")
            _check("3 citations, 3 bad, 0 not checked" in out, f"Unexpected symlink summary:\n{out}")

    print("CHECK_CITATIONS_SELFTEST_OK")
    return EXIT_OK


def main(argv: list[str]) -> int:
    _line_counts.clear()
    _listings.clear()
    if len(argv) == 2 and argv[1] == "--selftest":
        return run_selftest()
    if len(argv) != 3 or not os.path.isfile(argv[1]) or not os.path.isdir(argv[2]):
        print("usage: check_citations.py <doc> <citation-root> | --selftest", file=sys.stderr)
        return EXIT_USAGE
    if hasattr(sys.stdout, "reconfigure"):
        # A Windows pipe defaults to cp1252, which turns an en dash into one byte.
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    doc, root = argv[1], argv[2]
    try:
        with open(doc, encoding="utf-8", errors="replace") as f:
            doc_lines = f.read().split("\n")
    except OSError as error:
        print(f"check_citations.py: {doc}: {error.strerror}", file=sys.stderr)
        return EXIT_USAGE
    total = bad = skipped = 0
    for number, text in enumerate(doc_lines, 1):
        for token, path, lines in citations(text, root):
            result, reason = (STATUS_BAD, NOT_RELATIVE) if path is None else judge(root, path, lines)
            if result == STATUS_SKIP:
                skipped += 1
                print(f"{doc}:{number}: {token}: not checked, it names no file under the root")
                continue
            total += 1
            if result == STATUS_BAD:
                bad += 1
                print(f"{doc}:{number}: {token}: {reason}")
    print(f"{total} citations, {bad} bad, {skipped} not checked")
    if total == 0:
        print("check_citations.py: the doc has no citation", file=sys.stderr)
    return EXIT_BAD if bad or total == 0 else EXIT_OK


if __name__ == "__main__":
    sys.exit(main(sys.argv))
