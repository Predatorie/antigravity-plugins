#!/usr/bin/env python3
"""Checks a translated string table against its source table.

Usage:
  check_strings.py --target <file> --locale <code> [--source <file>] [--meta <file>]
                   [--source-col <name>] [--target-col <name>]

Formats, by extension:
  .json  {key: text} or {key: {plural category: text}}; nested objects are joined with '.'.
  .csv   one row per key, first column the key, one column per language (Godot).
         --source-col and --target-col name the columns.
  .resx  <data name=...><value>; data with a type= attribute is not text and is skipped.
  .po    gettext; with no --source, each msgid is the source text.

--meta is a JSON file {key: {"context": "...", "max": N}}. N is a count of characters
(code points). It is not a width: CJK glyphs are wider, so the screenshot pass still
decides whether a string fits.

Checks:
  FAIL a key with no target text, a placeholder or tag that differs from the source, a
       text over its max, a plural form the locale needs that is missing.
  WARN a key the source does not have, a line break count that differs, a text that is
       the source copied unchanged.
  NOTE what was not checked, and why.

Exit 0: no FAIL. Exit 1: at least one FAIL. Exit 2: a file cannot be read or parsed.
"""

import argparse
import csv
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

# Required and optional cardinal plural categories per CLDR 49 (plurals.json). Required:
# some whole number below a million selects it. Optional: only decimals or millions do,
# which a game count rarely reaches. Regenerate from CLDR when a locale is added.
PLURALS = {
    "en": (("one", "other"), ()),
    "zh": (("other",), ()),
    "ru": (("one", "few", "many"), ("other",)),
    "es": (("one", "other"), ("many",)),
    "pt": (("one", "other"), ("many",)),
    "pt-PT": (("one", "other"), ("many",)),
    "de": (("one", "other"), ()),
    "ja": (("other",), ()),
    "fr": (("one", "other"), ("many",)),
    "pl": (("one", "few", "many"), ("other",)),
    "ko": (("other",), ()),
    "tr": (("one", "other"), ()),
    "it": (("one", "other"), ("many",)),
    "uk": (("one", "few", "many"), ("other",)),
    "cs": (("one", "few", "other"), ("many",)),
    "th": (("other",), ()),
    "nl": (("one", "other"), ()),
    "sv": (("one", "other"), ()),
    "hu": (("one", "other"), ()),
    "ar": (("zero", "one", "two", "few", "many", "other"), ()),
    "vi": (("one", "other"), ()),
    "id": (("other",), ()),
    "da": (("one", "other"), ()),
    "fi": (("one", "other"), ()),
    "nb": (("one", "other"), ()),
    "ro": (("one", "few", "other"), ()),
    "el": (("one", "other"), ()),
    "bg": (("one", "other"), ()),
    "ms": (("other",), ()),
}
CATEGORIES = ("zero", "one", "two", "few", "many", "other")
# Locale codes the engines write that CLDR files under another key.
PLURAL_ALIASES = {"no": "nb", "pt-br": "pt", "pt-pt": "pt-PT"}
# A key with one of these endings and a sibling ending in "other" is one plural string.
PLURAL_KEY_SEPARATORS = (".", "_")

# Rich text tag names from Godot BBCode, HTML and TextMeshPro, in either bracket style.
# The TextMeshPro names stay so that a translator who drops one of them still fails the
# check. A bracketed word outside this set ("[Space]") is prose a translator may change,
# so it is not compared.
TAG_NAMES = {
    "b", "i", "u", "s", "color", "size", "font", "url", "img", "center", "right", "left",
    "fill", "indent", "code", "p", "br", "sup", "sub", "mark", "align", "sprite", "link",
    "style", "nobr", "lowercase", "uppercase", "smallcaps", "voffset", "cspace", "mspace",
    "line-height", "pos", "rotate", "alpha", "gradient", "margin", "font-weight", "table",
    "cell", "ul", "ol", "hint", "dropcap", "lb", "rb", "outline_size", "outline_color",
    "fgcolor", "bgcolor", "wave", "shake", "pulse", "tornado", "rainbow", "fade", "lang",
}
TAG = re.compile(r"[<\[](/?)([A-Za-z][\w-]*)[^<>\[\]]*[>\]]")
# printf conversions. No space flag, so "50 % de" is prose. A % right after a digit is a
# percent sign ("100%done"), not a conversion.
PRINTF = re.compile(r"(?<![0-9%])%(?:\d+\$)?[-+0#]*\d*(?:\.\d+)?[sdifuxXeEgGc@]")
LINE_BREAK = re.compile(r"\\n|\n")
# Letters in any script; a source with none ("--", "%d") is fine to copy unchanged.
HAS_LETTER = re.compile(r"[^\W\d_]")
MIN_COPY_CHECK_LENGTH = 4
INTEGER_CONVERSIONS = "diu"
# Placeholder names that hold a count, for the "plural forms not checked" note.
COUNT_NAMES = {"count", "n", "num", "number", "amount", "qty", "quantity"}
NOTE_KEY_LIMIT = 10
BATCH_TEXT_FIELDS = ("fix", "translation", "source")
PO_FIELD = re.compile(r'(msgctxt|msgid_plural|msgid|msgstr(?:\[\d+\])?)\s+(".*")$')
PO_FORM_INDEX = re.compile(r"\[(\d+)\]")
PO_NPLURALS = re.compile(r"nplurals\s*=\s*(\d+)")
# gettext joins msgctxt and msgid with EOT in its own lookup key.
PO_CONTEXT_SEP = "\x04"
# The field po_blocks adds for a "#, fuzzy" entry; gettext skips fuzzy text at run time.
PO_FUZZY = "fuzzy"
MUSTACHE = re.compile(r"\{\{\s*([A-Za-z_][\w.]*)\s*\}\}")


class TableError(Exception):
    pass


def read_text(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            return f.read()
    except (OSError, UnicodeDecodeError) as e:
        raise TableError(f"{path}: {e}")


def flatten_json(obj, prefix, out):
    for key, value in obj.items():
        name = f"{prefix}{key}"
        if isinstance(value, str):
            out[name] = value
        elif isinstance(value, dict) and value and set(value) <= set(CATEGORIES) \
                and all(isinstance(v, str) for v in value.values()):
            out[name] = dict(value)
        elif isinstance(value, dict):
            flatten_json(value, f"{name}.", out)
        else:
            raise TableError(f"key '{name}': expected text or an object")


def load_json(path):
    try:
        data = json.loads(read_text(path))
    except ValueError as e:
        raise TableError(f"{path}: {e}")
    if isinstance(data, list):
        return load_batch(data, path)
    if not isinstance(data, dict):
        raise TableError(f"{path}: expected an object of keys")
    out = {}
    flatten_json(data, "", out)
    return out


def load_batch(entries, path):
    """A /localize batch, draft or review reply: [{"id", <text field>}]. The text is the
    first field present of BATCH_TEXT_FIELDS."""
    out = {}
    for entry in entries:
        if not isinstance(entry, dict) or "id" not in entry:
            raise TableError(f"{path}: each entry needs an 'id'")
        text = next((entry[f] for f in BATCH_TEXT_FIELDS if f in entry), None)
        if not isinstance(text, (str, dict)):
            raise TableError(f"{path}: entry '{entry['id']}' has no text")
        out[entry["id"]] = text
    return out


def find_column(header, want, path):
    want_l = want.lower()
    for i, name in enumerate(header):
        name_l = name.strip().lower()
        if name_l == want_l:
            return i
    raise TableError(f"{path}: no column '{want}' in {header}")


def load_csv(path, column):
    # newline="" keeps a line break inside a quoted cell as part of the cell.
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.reader(f))
    except (OSError, UnicodeDecodeError, csv.Error) as e:
        raise TableError(f"{path}: {e}")
    if not rows:
        raise TableError(f"{path}: empty")
    col = find_column(rows[0], column, path)
    out = {}
    for row in rows[1:]:
        if not row or not row[0].strip():
            continue
        out[row[0]] = row[col] if col < len(row) else ""
    return out


def load_resx(path):
    try:
        root = ET.fromstring(read_text(path))
    except ET.ParseError as e:
        raise TableError(f"{path}: {e}")
    out = {}
    for data in root.iter("data"):
        if data.get("type") or data.get("mimetype"):
            continue
        value = data.find("value")
        out[data.get("name")] = (value.text or "") if value is not None else ""
    return out


def po_unquote(line):
    try:
        return json.loads(line)
    except ValueError:
        return line.strip('"')


def po_blocks(path):
    """Each entry of a .po file as {field: text}, with continued lines joined."""
    blocks, cur, field = [], {}, None
    pending_fuzzy = False
    for raw in read_text(path).splitlines():
        line = raw.strip()
        if line.startswith("#,") and "fuzzy" in line:
            pending_fuzzy = True
            continue
        if line.startswith("#"):
            continue
        if not line:
            if cur:
                blocks.append(cur)
            cur, field = {}, None
            continue
        m = PO_FIELD.match(line)
        if m:
            name = m.group(1)
            # An entry with no blank line before the next one still ends at its msgstr.
            if name in ("msgctxt", "msgid") and any(k.startswith("msgstr") for k in cur):
                blocks.append(cur)
                cur = {}
            if not cur:
                cur[PO_FUZZY] = pending_fuzzy
                pending_fuzzy = False
            field = name
            cur[field] = po_unquote(m.group(2))
        elif line.startswith('"') and field:
            cur[field] += po_unquote(line)
        else:
            raise TableError(f"{path}: cannot read line '{raw}'")
    if cur:
        blocks.append(cur)
    return blocks


def load_po(path):
    """({key: (source, translation, fuzzy)}, nplurals or None). A plural entry's source
    and translation are lists of forms."""
    entries, nplurals = {}, None
    for b in po_blocks(path):
        if "msgid" not in b:
            continue
        if b["msgid"] == "" and "msgctxt" not in b:
            m = PO_NPLURALS.search(b.get("msgstr", ""))
            nplurals = int(m.group(1)) if m else None
            continue
        key = f"{b['msgctxt']}{PO_CONTEXT_SEP}{b['msgid']}" if "msgctxt" in b else b["msgid"]
        if "msgid_plural" in b:
            count = 1 + max((int(PO_FORM_INDEX.search(k).group(1)) for k in b
                             if k.startswith("msgstr[")), default=-1)
            forms = [b.get(f"msgstr[{i}]", "") for i in range(count)]
            entries[key] = ([b["msgid"], b["msgid_plural"]], forms, b.get(PO_FUZZY, False))
        else:
            entries[key] = (b["msgid"], b.get("msgstr", ""), b.get(PO_FUZZY, False))
    return entries, nplurals


def load(path, column):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".json":
        return load_json(path)
    if ext == ".csv":
        if not column:
            raise TableError(f"{path}: a CSV table needs --source-col and --target-col")
        return load_csv(path, column)
    if ext == ".resx":
        return load_resx(path)
    raise TableError(f"{path}: unknown format '{ext}'")


def brace_names(text):
    """Each top-level brace placeholder: '{name}' for a format or ICU argument (so
    '{0:plural:one {# item}}' counts as '{0}'), '{{name}}' for a Mustache or i18next one.
    Any other '{{' or '}}' is an escaped brace."""
    names, depth, start = [], 0, 0
    i = 0
    while i < len(text):
        if depth == 0:
            mustache = MUSTACHE.match(text, i)
            if mustache:
                names.append(f"{{{{{mustache.group(1)}}}}}")
                i = mustache.end()
                continue
        two = text[i:i + 2]
        if depth == 0 and two in ("{{", "}}"):
            i += 2
            continue
        ch = text[i]
        if ch == "{":
            if depth == 0:
                start = i + 1
            depth += 1
        elif ch == "}" and depth:
            depth -= 1
            if depth == 0:
                names.append(f"{{{re.split(r'[:,]', text[start:i], maxsplit=1)[0].strip()}}}")
        i += 1
    return names


def tokens(text):
    """Named and numbered placeholders and tags, sorted, since a translation may move them;
    then the positional printf conversions in order, since moving one swaps the values
    ('%s has %d' -> '%d ... %s' fails at run time)."""
    conversions = PRINTF.findall(text)
    found = brace_names(text)
    found += [c for c in conversions if "$" in c]
    found += [f"<{slash}{name.lower()}>" for slash, name in TAG.findall(text)
              if name.lower() in TAG_NAMES]
    return sorted(found) + [c for c in conversions if "$" not in c]


def is_count_text(text):
    """A text that shows a number, so its wording may need a plural form."""
    return any(c[-1] in INTEGER_CONVERSIONS for c in PRINTF.findall(text)) or \
        any(n.strip("{}").lower() in COUNT_NAMES for n in brace_names(text))


def plural_rule(locale):
    code = locale.replace("_", "-")
    lower = code.lower()
    if lower in PLURAL_ALIASES:
        return PLURALS[PLURAL_ALIASES[lower]]
    if code in PLURALS:
        return PLURALS[code]
    base = lower.split("-")[0]
    return PLURALS.get(base)


def plural_stems(source):
    """{stem: separator} for each key.<category> group in the source: a key ending in
    'other' with no plain key of the stem's own name."""
    stems = {}
    for key in source:
        for sep in PLURAL_KEY_SEPARATORS:
            stem, _, cat = key.rpartition(sep)
            if stem and cat == "other" and stem not in source:
                stems[stem] = sep
    return stems


def group_plural_keys(table, stems):
    """Joins key.one / key.few ... (or key_one ...) into {key: {category: text}} for the
    source's stems. A target needs no 'other' key of its own to be grouped."""
    out = {}
    for key, text in table.items():
        group = None
        for sep in PLURAL_KEY_SEPARATORS:
            stem, _, cat = key.rpartition(sep)
            if cat in CATEGORIES and stems.get(stem) == sep:
                group = (stem, cat)
                break
        if group and not isinstance(out.get(group[0]), str):
            out.setdefault(group[0], {})[group[1]] = text
        else:
            out[key] = text
    return out


def max_for(meta, *keys):
    for key in keys:
        limit = meta.get(key, {}).get("max")
        if isinstance(limit, int):
            return limit
    return None


class Report:
    def __init__(self):
        self.fails = self.warns = 0
        self.lines = []

    def fail(self, key, msg):
        self.fails += 1
        self.lines.append(f"FAIL {key}: {msg}")

    def warn(self, key, msg):
        self.warns += 1
        self.lines.append(f"WARN {key}: {msg}")

    def note(self, msg):
        self.lines.append(f"NOTE {msg}")


def compare_text(key, src, dst, limit, report):
    if tokens(src) != tokens(dst):
        report.fail(key, f"placeholders or tags differ: source {tokens(src)}, target {tokens(dst)}")
    if len(LINE_BREAK.findall(src)) != len(LINE_BREAK.findall(dst)):
        report.warn(key, "line break count differs from the source")
    if dst == src and len(src) >= MIN_COPY_CHECK_LENGTH and HAS_LETTER.search(src):
        report.warn(key, "same as the source; translate it or confirm it stays")
    if limit is not None and len(dst) > limit:
        report.fail(key, f"{len(dst)} characters, max {limit}")


def check_pair(source, target, locale, meta, report):
    """Returns the number of keys checked, and how many of them have no max in meta."""
    rule = plural_rule(locale)
    stems = plural_stems(source)
    source, target = group_plural_keys(source, stems), group_plural_keys(target, stems)
    optional_missing = 0
    count_texts = []
    no_max = 0
    for key, src in source.items():
        form_keys = [f"{key}{stems[key]}{cat}" for cat in CATEGORIES] if key in stems else []
        if max_for(meta, key, *form_keys) is None:
            no_max += 1
        if isinstance(src, str) and is_count_text(src):
            count_texts.append(key)
        dst = target.get(key)
        if dst in (None, "") or (isinstance(dst, dict) and not any(dst.values())):
            report.fail(key, "no translation")
            continue
        if isinstance(src, dict):
            if not isinstance(dst, dict):
                report.fail(key, "the source has plural forms, the target has one text")
                continue
            if rule is None:
                continue
            required, optional = rule
            for cat in required:
                if not dst.get(cat):
                    report.fail(key, f"no '{cat}' plural form, which {locale} needs")
            optional_missing += sum(1 for cat in optional if not dst.get(cat))
            for cat, text in dst.items():
                # A form may follow the source form of its own category ("One item") or
                # the 'other' form: Russian 'one' also covers 21, so it needs {count}.
                ref = src.get("other") or next(iter(src.values()))
                if src.get(cat) and tokens(text) == tokens(src[cat]):
                    ref = src[cat]
                form_key = f"{key}{stems[key]}{cat}" if key in stems else key
                if cat not in required + optional:
                    report.warn(key, f"plural form '{cat}' is not used in {locale}")
                elif text:
                    compare_text(f"{key}[{cat}]", ref, text, max_for(meta, form_key, key), report)
        elif isinstance(dst, dict):
            report.fail(key, "the target has plural forms, the source has one text")
        else:
            compare_text(key, src, dst, max_for(meta, key), report)
    for key in target:
        if key not in source:
            report.warn(key, "not in the source")
    if count_texts and rule is not None and len(rule[0]) > 1:
        shown = ", ".join(count_texts[:NOTE_KEY_LIMIT])
        more = f" and {len(count_texts) - NOTE_KEY_LIMIT} more" if len(count_texts) > NOTE_KEY_LIMIT else ""
        report.note(f"{len(count_texts)} key(s) show a count with one text, so their plural forms "
                    f"are not checked ({locale} has {len(rule[0])}): {shown}{more}")
    if rule is None:
        report.note(f"plural forms not checked: no CLDR row for '{locale}'")
    elif optional_missing:
        report.note(f"{optional_missing} optional plural form(s) left out; {locale} uses them "
                    "only for decimals or millions")
    return len(source), no_max


def check_po(path, locale, meta, report):
    entries, nplurals = load_po(path)
    for key, (src, dst, fuzzy) in entries.items():
        label = key.replace(PO_CONTEXT_SEP, "|")
        if fuzzy:
            report.fail(label, "marked fuzzy, so the game shows the source text")
            continue
        if isinstance(src, list):
            if nplurals is None:
                report.fail(label, "plural entry, but the header has no Plural-Forms nplurals")
                continue
            if len(dst) < nplurals or not all(dst[:nplurals]):
                report.fail(label, f"needs {nplurals} msgstr forms (header), has "
                                   f"{sum(1 for d in dst if d)}")
                continue
            for i, form in enumerate(dst[:nplurals]):
                compare_text(f"{label}[{i}]", src[1] if i else src[0], form, max_for(meta, label), report)
        elif not dst:
            report.fail(label, "no translation")
        else:
            compare_text(label, src, dst, max_for(meta, label), report)
    report.note("plural forms checked against the header's nplurals, not against CLDR")
    return len(entries)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--target", required=True)
    ap.add_argument("--locale", required=True)
    ap.add_argument("--source")
    ap.add_argument("--meta")
    ap.add_argument("--source-col")
    ap.add_argument("--target-col")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    report = Report()
    try:
        meta = {}
        if args.meta:
            try:
                meta = json.loads(read_text(args.meta))
            except ValueError as e:
                raise TableError(f"{args.meta}: {e}")
            if not isinstance(meta, dict) or not all(isinstance(v, dict) for v in meta.values()):
                raise TableError(f"{args.meta}: expected {{key: {{\"context\", \"max\"}}}}")
        else:
            report.note("length not checked: no --meta")
        if args.target.lower().endswith(".po"):
            if args.source:
                report.note("--source ignored: a .po file holds its own source text")
            count = check_po(args.target, args.locale, meta, report)
        else:
            if not args.source:
                raise TableError("--source is needed for this format")
            source = load(args.source, args.source_col)
            target = load(args.target, args.target_col or (args.locale if args.target.lower()
                                                          .endswith(".csv") else None))
            count, no_max = check_pair(source, target, args.locale, meta, report)
            if args.meta:
                if no_max:
                    report.note(f"{no_max} key(s) have no max in {args.meta}; their length is not checked")
    except TableError as e:
        print(f"ERROR {e}")
        return 2

    for line in report.lines:
        print(line)
    print(f"{count} keys checked: {report.fails} FAIL, {report.warns} WARN")
    return 1 if report.fails else 0


if __name__ == "__main__":
    sys.exit(main())
