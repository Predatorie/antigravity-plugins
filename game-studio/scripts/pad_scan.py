#!/usr/bin/env python3
"""Find controller dead ends in game source: GDScript, Redot scenes, C#, GML and Defold Lua.

The rule is game-studio/references/controller-support.md. Valve fails a build that claims
Full Controller Support when a pad cannot reach a function, and a failed review
costs weeks. This is a line scanner, not a parser, so it errs toward a report.
The pad audit test in each game proves reach at run time; this scan catches the
patterns behind the rejections before a test or a reviewer does.

Checks:
  bind-unbuilt  (gd)  .bind(x.member) where x was made with .new() earlier in
                      the same function and has not been passed to a call yet.
                      bind() reads the member now, before x builds it, so the
                      bound value is null. The Dark Cafe, 2026-11-28: focus went
                      back to null when Settings closed, and a pad was stuck.
  mouse-only    (gd, tscn)  a button with focus off: a pad can never press it.
  mouse-input   (gd, cs, gml, lua)  a mouse button test with no pad or action
                      input beside it (in the same function for gd, the same
                      file for cs, gml and lua). In Defold Lua the test is a
                      node hit test (gui.pick_node), and the pad path is a use
                      of an action that the project's .input_binding maps from
                      a gamepad_trigger ("confirm" in hash("confirm")), or a
                      pad module (pad.press). Lua is scanned only in a Defold
                      project (a game.project at the root or above the file),
                      outside tools/ and doc/.
  pad-binding   (input_binding)  a Defold binding with triggers and no
                      gamepad_trigger: no pad input reaches the game at all.
  text-input    (gd, tscn, cs, gml, lua)  a text field (Defold: action.text): a pad needs an on-screen
                      keyboard to fill it. Toxicode, 2026-11-26: the manual's
                      search had none.

A line that is fine takes a trailing comment `pad-scan: ok <reason>`. On a mouse
test, the mark covers the rest of its function (gd) or file (cs, gml, lua). The reason
names the pad path ("A opens PadKeyboard") or why it gates nothing ("critters
are flavor"). In a .tscn file, give the node `metadata/pad_scan_ok = "<reason>"`,
which the editor keeps when it saves the scene.

Usage:
  pad_scan.py FILE...       report every finding, exit 1 on any, 2 on a failed scan
  pad_scan.py --root DIR    scan the git-tracked game source of DIR
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

OK_MARK = "pad-scan: ok"
TSCN_OK = "metadata/pad_scan_ok"
EXTENSIONS = {
	".gd": "gd", ".tscn": "tscn", ".cs": "cs", ".gml": "gml",
	".lua": "lua", ".script": "lua", ".gui_script": "lua", ".input_binding": "binding",
}
# Third-party code, engine caches, build output and tests: a test may click on
# purpose, and an addon is not ours to fix.
SKIP_PARTS = {"addons", ".godot", "bin", "obj", "tests", "test", "vendor", "node_modules", "builds"}
# A .NET test project: MyGame.Tests, MyGame.Test.

FUNC = re.compile(r"^\s*(static\s+)?func\s")
# A node made here and not in the tree yet: Foo.new() or SCENE.instantiate(),
# into a new var or a member.
MADE = re.compile(r"^\s*(?:var\s+)?(\w+)\s*(?::=|:\s*[\w.]+\s*=|=)\s*[\w.]+\.(?:new|instantiate)\(")
FOCUS_NONE_GD = re.compile(r"focus_mode\s*=\s*(Control\.)?FOCUS_NONE|set_focus_mode\(\s*(Control\.)?FOCUS_NONE")
MOUSE_GD = re.compile(r"InputEventMouseButton|MOUSE_BUTTON_(LEFT|RIGHT|MIDDLE)")
PAD_GD = re.compile(r"is_action|InputEventJoypad|InputEventAction|ui_accept")
TEXT_GD = re.compile(r"\b(LineEdit|TextEdit|CodeEdit)\.new\(")
MOUSE_CS = re.compile(r"Mouse\.GetState|\bMouseState\b|LeftButton\s*==\s*ButtonState\.Pressed")
PAD_CS = re.compile(r"GamePad\.|GamePadState|\bButtons\.")
TEXT_CS = re.compile(r"\bTextInput\s*\+=")
MOUSE_GML = re.compile(r"\b(device_)?mouse_check_button(_pressed|_released)?\s*\(")
PAD_GML = re.compile(r"\bgamepad_")
TEXT_GML = re.compile(r"\bkeyboard_string\b|\bget_string(_async)?\s*\(")
# A node hit test: a pointer position read alone may be hover or parallax.
MOUSE_LUA = re.compile(r"\bgui\.pick_node\s*\(")
PAD_MODULE_LUA = re.compile(r"\bpad\.\w")
TEXT_LUA = re.compile(r"\baction\.(text|marked_text)\b")
ANY_TRIGGER = re.compile(r"^\s*\w+_trigger\s*\{")
GAMEPAD_TRIGGER = re.compile(r"^\s*gamepad_trigger\s*\{")
BINDING_ACTION = re.compile(r'^\s*action:\s*"([^"]+)"')
LUA_LONG_OPEN = re.compile(r"\[(=*)\[")
DEFOLD_PROJECT = "game.project"
# game.project names the binding the game loads, compiled: /input/game.input_bindingc.
GAME_BINDING = re.compile(r"^\s*game_binding\s*=\s*/?(\S+?)c?\s*$", re.M)
LUA_SKIP_PARTS = {"tools", "doc", "docs"}
COMMENT_MARKERS = {"gd": "#", "lua": "--"}
TSCN_NODE = re.compile(r'^\[node name="([^"]*)"(?:.*?\btype="(\w+)")?')
BUTTONS = {"Button", "TextureButton", "CheckBox", "CheckButton", "OptionButton", "MenuButton", "LinkButton", "ColorPickerButton"}
TEXT_NODES = {"LineEdit", "TextEdit", "CodeEdit"}


class Finding:
	def __init__(self, path: str, line: int, check: str, message: str, source: str) -> None:
		self.path, self.line, self.check, self.message, self.source = path, line, check, message, source

	def __str__(self) -> str:
		return "%s:%d: %s: %s | %s" % (self.path, self.line, self.check, self.message, self.source.strip()[:120])


STRING = re.compile(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'')


def _code(line: str, lang: str) -> str:
	"""The line without its comment, so a comment that names a pattern is not code.
	A # or // inside a string ("#ffffff", a URL) is not a comment."""
	marker = COMMENT_MARKERS.get(lang, "//")
	at = STRING.sub(lambda m: "x" * len(m.group(0)), line).find(marker)
	return line if at < 0 else line[:at]


def _blank(chunk: str) -> str:
	return re.sub(r"[^\n]", " ", chunk)


def strip_lua_comments(text: str) -> str:
	"""Lua source with every comment blanked and every long string's body blanked,
	newlines kept, so line numbers hold. Quoted strings stay, so hash("confirm")
	still reads. A left-to-right scan: "[[" inside a quoted string or a line
	comment opens nothing, and "---[[" is a line comment, not a block."""
	out: list[str] = []
	i, n = 0, len(text)
	while i < n:
		c = text[i]
		if c in "\"'":
			j = i + 1
			while j < n and text[j] != c and text[j] != "\n":
				j += 2 if text[j] == "\\" else 1
			out.append(text[i:j + 1])
			i = j + 1
		elif text.startswith("--", i):
			long = LUA_LONG_OPEN.match(text, i + 2)
			if long:
				close = "]" + long.group(1) + "]"
				end = text.find(close, long.end())
				end = n if end < 0 else end + len(close)
			else:
				end = text.find("\n", i)
				end = n if end < 0 else end
			out.append(_blank(text[i:end]))
			i = end
		else:
			long = LUA_LONG_OPEN.match(text, i) if c == "[" else None
			if long:
				close = "]" + long.group(1) + "]"
				end = text.find(close, long.end())
				end = n if end < 0 else end + len(close)
				out.append(_blank(text[i:end]))
				i = end
			else:
				out.append(c)
				i += 1
	return "".join(out)


def pad_actions(binding_text: str) -> set[str]:
	"""The action names a .input_binding maps from a gamepad_trigger."""
	actions: set[str] = set()
	in_pad = False
	for line in binding_text.splitlines():
		if ANY_TRIGGER.match(line):
			in_pad = bool(GAMEPAD_TRIGGER.match(line))
		m = BINDING_ACTION.match(line)
		if m and in_pad:
			actions.add(m.group(1))
	return actions


def _pad_lua(actions: set[str]) -> re.Pattern:
	"""A hashed pad-mapped action, hash("confirm"), or a pad module call. A bare
	"up" in a table of names is not input."""
	names = "|".join(re.escape(a) for a in sorted(actions))
	hashed = r"""\bhash\s*\(\s*["']({})["']\s*\)""".format(names) if names else r"(?!x)x"
	return re.compile(r"{}|{}".format(hashed, PAD_MODULE_LUA.pattern))


def _ok(line: str) -> bool:
	return OK_MARK in line


def _functions(lines: list[str]) -> list[tuple[int, int]]:
	"""The (start, end) line ranges of each top-level or inner func in a GDScript file."""
	starts = [i for i, line in enumerate(lines) if FUNC.match(line)]
	return [(start, starts[n + 1] if n + 1 < len(starts) else len(lines)) for n, start in enumerate(starts)]


def _line_checks_gd(path: str, i: int, raw: str, code: str) -> list[Finding]:
	found: list[Finding] = []
	if _ok(raw):
		return found
	if FOCUS_NONE_GD.search(code):
		found.append(Finding(path, i + 1, "mouse-only", "focus off: a pad can never press this control", raw))
	if TEXT_GD.search(code):
		found.append(Finding(path, i + 1, "text-input", "a text field: name its pad keyboard in a pad-scan: ok comment", raw))
	return found


def scan_gd(path: str, text: str) -> list[Finding]:
	found: list[Finding] = []
	lines = text.splitlines()
	ranges = _functions(lines)
	# Class-level lines (a member var, before the first func) get the per-line checks.
	first = ranges[0][0] if ranges else len(lines)
	for i in range(first):
		found.extend(_line_checks_gd(path, i, lines[i], _code(lines[i], "gd")))
	for start, end in ranges:
		pending: set[str] = set()
		has_pad = any(PAD_GD.search(_code(line, "gd")) for line in lines[start:end])
		mouse_reported = False
		for i in range(start, end):
			raw = lines[i]
			code = _code(raw, "gd")
			for name in sorted(pending):
				if re.search(r"\.bind\([^)]*\b%s\.\w+" % re.escape(name), code) and not _ok(raw):
					found.append(Finding(path, i + 1, "bind-unbuilt", "bind() reads %s's member before %s is built; read it in a lambda when the signal fires" % (name, name), raw))
			for name in list(pending):
				if re.search(r"[(,]\s*%s\s*[,)]" % re.escape(name), code):
					pending.discard(name)
			made = MADE.match(code)
			if made:
				pending.add(made.group(1))
			found.extend(_line_checks_gd(path, i, raw, code))
			if MOUSE_GD.search(code) and not has_pad and not mouse_reported:
				# One report or one ok mark covers the function.
				if not _ok(raw):
					found.append(Finding(path, i + 1, "mouse-input", "a mouse button test with no pad or action input in the same function", raw))
				mouse_reported = True
	return found


def scan_tscn(path: str, text: str) -> list[Finding]:
	found: list[Finding] = []
	lines = text.splitlines()
	# Each node block: its header line, name, type and body lines.
	blocks: list[tuple[int, str, str, list[str]]] = []
	for i, line in enumerate(lines):
		header = TSCN_NODE.match(line)
		if header:
			blocks.append((i, header.group(1), header.group(2) or "", []))
		elif line.startswith("["):
			blocks.append((i, "", "", []))
		elif blocks:
			blocks[-1][3].append(line)
	for at, name, kind, body in blocks:
		if any(line.startswith(TSCN_OK) for line in body):
			continue
		if kind in BUTTONS and any(re.match(r"focus_mode\s*=\s*0\b", line) for line in body):
			found.append(Finding(path, at + 1, "mouse-only", "%s has focus off: a pad can never press it" % name, lines[at]))
		if kind in TEXT_NODES:
			found.append(Finding(path, at + 1, "text-input", "%s is a text field: give it %s naming its pad keyboard" % (name, TSCN_OK), lines[at]))
	return found


def _scan_file_level(path: str, text: str, lang: str, mouse: re.Pattern, pad: re.Pattern, text_input: re.Pattern,
		code_lines: list[str] | None = None) -> list[Finding]:
	"""code_lines: the lines with comments already gone (Lua); else _code cuts each."""
	found: list[Finding] = []
	lines = text.splitlines()
	codes = code_lines if code_lines is not None else [_code(line, lang) for line in lines]
	has_pad = any(pad.search(code) for code in codes)
	mouse_reported = False
	for i, raw in enumerate(lines):
		code = codes[i] if i < len(codes) else ""
		if _ok(raw):
			# An ok mark on a mouse test covers the file's other mouse tests.
			mouse_reported = mouse_reported or bool(mouse.search(code))
			continue
		if text_input.search(code):
			found.append(Finding(path, i + 1, "text-input", "text entry: name its pad keyboard in a pad-scan: ok comment", raw))
		if mouse.search(code) and not has_pad and not mouse_reported:
			found.append(Finding(path, i + 1, "mouse-input", "a mouse button test in a file with no pad input", raw))
			mouse_reported = True
	return found


def scan_binding(path: str, text: str) -> list[Finding]:
	"""A Defold .input_binding with any trigger needs a gamepad trigger too."""
	lines = text.splitlines()
	if any(GAMEPAD_TRIGGER.match(line) for line in lines):
		return []
	for i, line in enumerate(lines):
		if ANY_TRIGGER.match(line):
			return [Finding(path, i + 1, "pad-binding", "triggers and no gamepad_trigger: a pad cannot play", line)]
	return []


def scan(path: str, text: str, lang: str, actions: set[str] | None = None) -> list[Finding]:
	if lang == "gd":
		return scan_gd(path, text)
	if lang == "tscn":
		return scan_tscn(path, text)
	if lang == "cs":
		return _scan_file_level(path, text, lang, MOUSE_CS, PAD_CS, TEXT_CS)
	if lang == "gml":
		return _scan_file_level(path, text, lang, MOUSE_GML, PAD_GML, TEXT_GML)
	if lang == "lua":
		return _scan_file_level(path, text, lang, MOUSE_LUA, _pad_lua(actions or set()), TEXT_LUA,
			strip_lua_comments(text).splitlines())
	if lang == "binding":
		return scan_binding(path, text)
	return []


def skipped(path: str) -> bool:
	parts = Path(path).parts
	if EXTENSIONS.get(Path(path).suffix) == "lua" and any(part in LUA_SKIP_PARTS for part in parts):
		return True
	return any(part in SKIP_PARTS or part.endswith((".Tests", ".Test")) for part in parts)


def defold_root(path: Path) -> Path | None:
	"""The folder at or above path that holds a game.project, or None."""
	for folder in [path] + list(path.parents):
		if (folder / DEFOLD_PROJECT).is_file():
			return folder
	return None


def game_binding(root: Path) -> Path | None:
	"""The binding that game.project names, or None when it names none."""
	m = GAME_BINDING.search((root / DEFOLD_PROJECT).read_text(encoding="utf-8", errors="replace"))
	return root / m.group(1) if m else None


def project_pad_actions(root: Path) -> set[str]:
	"""The pad actions of the binding the game loads; with none named, of every
	binding in scope (not a test fixture, a tool or a doc)."""
	named = game_binding(root)
	if named is not None and named.is_file():
		bindings = [named]
	else:
		bindings = [b for b in root.rglob("*.input_binding") if not skipped(str(b.relative_to(root)))]
	actions: set[str] = set()
	for binding in bindings:
		actions |= pad_actions(binding.read_text(encoding="utf-8", errors="replace"))
	return actions


def tracked(root: str) -> list[str]:
	# -z: no quoting of non-ASCII names, which would hide the file's suffix.
	out = subprocess.run(["git", "-C", root, "ls-files", "-z"], capture_output=True, check=True).stdout
	names = out.decode("utf-8", errors="replace").split("\0")
	return [p for p in names if p and Path(p).suffix in EXTENSIONS and not skipped(p)]


def main(argv: list[str]) -> int:
	# An older Python on Windows writes a pipe in cp1252; a source line may not fit.
	for stream in (sys.stdout, sys.stderr):
		if hasattr(stream, "reconfigure"):
			stream.reconfigure(errors="replace")
	parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
	parser.add_argument("files", nargs="*")
	parser.add_argument("--root", help="scan the git-tracked game source of this folder")
	args = parser.parse_args(argv)
	try:
		if args.root:
			pairs = [(p, Path(args.root) / p) for p in tracked(args.root)]
		else:
			pairs = [(p, Path(p)) for p in args.files]
		findings: list[Finding] = []
		actions_by_root: dict[Path, set[str]] = {}
		for shown, full in pairs:
			lang = EXTENSIONS.get(full.suffix)
			if lang is None:
				continue
			actions: set[str] | None = None
			if lang in ("lua", "binding"):
				root = defold_root(full.resolve().parent)
				if lang == "lua" and root is None:
					continue
				if root is not None and skipped(str(full.resolve().relative_to(root))):
					continue
				if lang == "binding" and root is not None:
					named = game_binding(root)
					# A second binding (a debug tool's) is not the one a player uses.
					if named is not None and named.resolve() != full.resolve():
						continue
			if lang == "lua":
				if root not in actions_by_root:
					actions_by_root[root] = project_pad_actions(root)
				actions = actions_by_root[root]
			findings.extend(scan(shown, full.read_text(encoding="utf-8", errors="replace"), lang, actions))
	except (OSError, subprocess.CalledProcessError) as err:
		print("pad_scan: %s" % err, file=sys.stderr)
		return 2
	for finding in findings:
		print(finding)
	if findings:
		print("pad_scan: %d finding(s); see game-studio/references/controller-support.md" % len(findings), file=sys.stderr)
	return 1 if findings else 0


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
