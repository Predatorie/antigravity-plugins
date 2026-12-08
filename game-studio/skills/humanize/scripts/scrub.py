#!/usr/bin/env python3
"""humanize scrub: detect AI-writing tells; mechanically clean Tier-1 artifacts.

Usage:
    python scrub.py INPUT [--json] [--clean] [--out PATH]
                    [--format {md,plain}] [--quotes {leave,straight}]

The detection report always prints to stdout. With --clean, a cleaned copy is
also written: assistant preambles and sign-offs stripped, decorative emoji
removed, quotes optionally normalized, markdown markers optionally stripped
(plain mode). Fenced code blocks pass through untouched, and inline code
spans are exempt from the character-level cleanups. Everything that needs
judgment (em dashes, wording, structure) is reported for the rewrite pass,
never changed here.

Stdlib only. The versioned wordlist lives in wordlist.json next to this file.
Intended for text already suspected to be AI-drafted; the preamble stripper
would also remove a human-written "Here's the plan:" opener.
"""

import argparse
import json
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

EMOJI_RE = re.compile(
    "[\\U0001F000-\\U0001FAFF\\u2600-\\u27BF\\u2B00-\\u2BFF\\uFE0F\\u20E3]")
EM_DASH_RE = re.compile("\\u2014")
SPACED_EN_RE = re.compile("\\s\\u2013\\s")
CURLY_MAP = {"‘": "'", "’": "'", "“": '"', "”": '"'}
CURLY_RE = re.compile("[\\u2018\\u2019\\u201c\\u201d]")
BOLD_BULLET_RE = re.compile(r"^\s*[-*+]\s+\*\*[^*\n]+\*\*\s*[:.]?")
BULLET_RE = re.compile(r"^\s*[-*+]\s+")
HEADING_RE = re.compile(r"^#{1,6}\s+")
TRIPLET_RE = re.compile(r"\b\w+, \w+, and \w+\b")
NUMERIC_RE = re.compile(r"\b\d[\d,.%/-]*")
DATEISH_RE = re.compile(
    r"(?i)\b(?:january|february|march|april|june|july|august|september|"
    r"october|november|december|q[1-4]|fy\d{2}|20\d{2})\b")
ACRONYM_RE = re.compile(r"\b[A-Z]{2,6}\b")
PREAMBLE_RE = re.compile(
    r"(?i)^\s*(?:(?:certainly|absolutely|of course|great question|sure thing|"
    r"happy to help|i'd be happy to)\b.{0,120}"
    r"|here(?:'s| is) (?:the|a|an|your)\b.{0,120}[:!])\s*$")
TRAILING_RE = re.compile(
    r"(?i)^\s*(?:i hope this helps|hope (?:this|that) helps|let me know if|"
    r"feel free to|don't hesitate to)\b.{0,160}$")
FENCE_RE = re.compile(r"^\s{0,3}(?:```|~~~)")
INLINE_CODE_RE = re.compile(r"(`[^`\n]+`)")


def read_text(path):
    p = Path(path)
    try:
        return p.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        pass
    try:
        return p.read_text(encoding="cp1252")
    except UnicodeDecodeError:
        return p.read_text(encoding="utf-8", errors="replace")


def load_wordlist():
    return json.loads((HERE / "wordlist.json").read_text(encoding="utf-8-sig"))


def normalize(text):
    """Straighten curly quotes/apostrophes so phrase patterns match."""
    return CURLY_RE.sub(lambda m: CURLY_MAP[m.group()], text)


def find_lines(text, regex):
    """1-based line number of each match of regex in text."""
    return [text.count("\n", 0, m.start()) + 1 for m in regex.finditer(text)]


def per_line_count(lines, regex):
    return sum(1 for l in lines if regex.search(l))


def sentence_stats(text):
    prose = re.sub(r"```.*?```", " ", text, flags=re.S)
    prose = re.sub(r"(?m)^#{1,6}\s+.*$", " ", prose)
    prose = re.sub(r"(?m)^\s*[-*+]\s+", "", prose)
    prose = prose.replace("|", " ")
    prose = re.sub(r"\s+", " ", prose).strip()
    parts = re.split(r"(?<=[.!?])\s+", prose)
    lengths = [len(p.split()) for p in parts if len(p.split()) >= 3]
    if len(lengths) < 2:
        return {"sentences": len(lengths), "mean_words": None,
                "stdev_words": None}
    return {"sentences": len(lengths),
            "mean_words": round(statistics.mean(lengths), 1),
            "stdev_words": round(statistics.stdev(lengths), 1)}


def build_report(text, wl, label):
    norm = normalize(text)
    lines = norm.split("\n")
    nonblank = [l for l in lines if l.strip()] or [""]
    words = max(1, len(norm.split()))

    def per1000(n):
        return round(n * 1000.0 / words, 1)

    r = {"file": label, "words": words,
         "wordlist_version": wl.get("version", "?")}

    r["tier1"] = {
        "preamble_lines": per_line_count(lines[:5], PREAMBLE_RE),
        "signoff_lines": per_line_count(lines[-5:], TRAILING_RE),
        "emoji": len(EMOJI_RE.findall(norm)),
        "bold_bullet_lines": per_line_count(lines, BOLD_BULLET_RE),
        "heading_lines": per_line_count(lines, HEADING_RE),
        "bullet_line_pct": round(
            100.0 * per_line_count(lines, BULLET_RE) / len(nonblank)),
    }

    em_lines = find_lines(norm, EM_DASH_RE)
    r["punctuation"] = {
        "em_dashes": len(em_lines),
        "em_dashes_per_1000": per1000(len(em_lines)),
        "em_dash_lines": sorted(set(em_lines)),
        "spaced_en_dashes": len(SPACED_EN_RE.findall(norm)),
        "curly_quotes": len(CURLY_RE.findall(text)),
    }

    word_hits = {}
    for stem in wl.get("excess_stems", []):
        rx = re.compile(r"\b" + re.escape(stem) + r"\w*", re.I)
        ln = find_lines(norm, rx)
        if ln:
            word_hits[stem] = {"count": len(ln), "lines": sorted(set(ln))}
    phrase_hits = {}
    for ph in wl.get("stock_phrases", []):
        rx = re.compile(re.escape(ph), re.I)
        ln = find_lines(norm, rx)
        if ln:
            phrase_hits[ph] = {"count": len(ln), "lines": sorted(set(ln))}
    watch = {}
    for w in wl.get("frequency_watch", []):
        n = len(re.findall(r"(?i)\b" + re.escape(w) + r"\b", norm))
        if n:
            watch[w] = n
    r["lexical"] = {"excess_words": word_hits, "stock_phrases": phrase_hits,
                    "frequency_watch": watch}

    contrast_lines = []
    for pat in wl.get("contrast_regexes", []):
        contrast_lines += find_lines(norm, re.compile(pat))
    tails = wl.get("participial_tails", [])
    tail_rx = re.compile(
        r"(?i),\s+(?:" + "|".join(tails) + r")\b[^.!?\n]{0,120}[.!?]")
    tail_lines = find_lines(norm, tail_rx)
    summary_rx = re.compile(
        r"(?im)(?:^|[.!?]\s+)(?:" +
        "|".join(re.escape(s) for s in wl.get("summary_openers", [])) + r")\b")
    hedge_hits = {}
    for ph in wl.get("hedge_phrases", []):
        n = len(re.findall(re.escape(ph), norm, re.I))
        if n:
            hedge_hits[ph] = n
    r["structural"] = {
        "contrast_reframes": {"count": len(contrast_lines),
                              "lines": sorted(set(contrast_lines))},
        "participial_tails": {"count": len(tail_lines),
                              "lines": sorted(set(tail_lines))},
        "triplets": len(TRIPLET_RE.findall(norm)),
        "summary_openers": len(summary_rx.findall(norm)),
        "hedges": hedge_hits,
    }

    r["rhythm"] = sentence_stats(norm)

    numerics = len(NUMERIC_RE.findall(norm))
    r["specificity"] = {
        "numeric_tokens": numerics,
        "numeric_per_1000": per1000(numerics),
        "dateish": len(DATEISH_RE.findall(norm)),
        "acronyms": len(set(ACRONYM_RE.findall(norm))),
    }
    return r


def _fmt(lines, cap=12):
    s = ", ".join(str(n) for n in lines[:cap])
    if len(lines) > cap:
        s += ", ..."
    return s


def print_report(r):
    print("== humanize scrub report: {} ({} words, wordlist {}) ==".format(
        r["file"], r["words"], r["wordlist_version"]))
    t = r["tier1"]
    print("Tier 1 mechanical (script-cleanable):")
    print("  preamble lines: {}   sign-off lines: {}   emoji: {}".format(
        t["preamble_lines"], t["signoff_lines"], t["emoji"]))
    print("  bold-bullet lines: {}   headings: {}   bullet lines: {}% of "
          "nonblank".format(t["bold_bullet_lines"], t["heading_lines"],
                            t["bullet_line_pct"]))
    p = r["punctuation"]
    print("Punctuation:")
    print("  em dashes: {} ({}/1000 words){}".format(
        p["em_dashes"], p["em_dashes_per_1000"],
        "  lines " + _fmt(p["em_dash_lines"]) if p["em_dash_lines"] else ""))
    print("  spaced en dashes: {}   curly quotes/apostrophes: {}".format(
        p["spaced_en_dashes"], p["curly_quotes"]))
    lex = r["lexical"]
    print("Lexical (cluster matters; single hits do not):")
    if lex["excess_words"]:
        top = sorted(lex["excess_words"].items(),
                     key=lambda kv: -kv[1]["count"])[:20]
        for stem, d in top:
            print("  {}*: {} (lines {})".format(
                stem, d["count"], _fmt(d["lines"])))
    else:
        print("  excess-word hits: none")
    for ph, d in list(lex["stock_phrases"].items())[:10]:
        print('  phrase "{}": {} (lines {})'.format(
            ph, d["count"], _fmt(d["lines"])))
    if lex["frequency_watch"]:
        print("  frequency watch (report-only): " + ", ".join(
            "{}={}".format(k, v) for k, v in lex["frequency_watch"].items()))
    s = r["structural"]
    print("Structural:")
    print("  'not X, it's Y' reframes: {}{}".format(
        s["contrast_reframes"]["count"],
        "  lines " + _fmt(s["contrast_reframes"]["lines"])
        if s["contrast_reframes"]["count"] else ""))
    print("  participial tails: {}{}".format(
        s["participial_tails"]["count"],
        "  lines " + _fmt(s["participial_tails"]["lines"])
        if s["participial_tails"]["count"] else ""))
    print("  triplets (x, y, and z): {}   summary openers: {}".format(
        s["triplets"], s["summary_openers"]))
    if s["hedges"]:
        print("  hedges: " + ", ".join(
            '"{}"={}'.format(k, v) for k, v in s["hedges"].items()))
    rh = r["rhythm"]
    if rh["stdev_words"] is not None:
        uniform = ("  (uniform; consider varying)"
                   if rh["stdev_words"] < 6 else "")
        print("Rhythm: {} sentences, mean {} words, stdev {}{}".format(
            rh["sentences"], rh["mean_words"], rh["stdev_words"], uniform))
    else:
        print("Rhythm: too few sentences to measure")
    sp = r["specificity"]
    low = ("  LOW: consider adding names/numbers/dates"
           if sp["numeric_per_1000"] < 5 and sp["dateish"] == 0 else "")
    print("Specificity: numeric tokens {} ({}/1000), date-ish {}, "
          "acronyms {}{}".format(sp["numeric_tokens"], sp["numeric_per_1000"],
                                 sp["dateish"], sp["acronyms"], low))


def clean_text(text, fmt, quotes):
    stats = {"preamble_lines_removed": 0, "signoff_lines_removed": 0,
             "emoji_removed": 0}
    if quotes == "straight":
        stats["curly_quotes_normalized"] = 0
    if fmt == "plain":
        stats["markdown_markers_stripped"] = True

    lines = text.split("\n")

    def strip_edge(regex, from_end):
        removed = 0
        while removed < 3 and lines:
            rng = (range(len(lines) - 1, -1, -1) if from_end
                   else range(len(lines)))
            idx = next((i for i in rng if lines[i].strip()), None)
            if idx is None:
                break
            if regex.match(normalize(lines[idx])):
                del lines[idx]
                removed += 1
            else:
                break
        return removed

    stats["preamble_lines_removed"] = strip_edge(PREAMBLE_RE, False)
    stats["signoff_lines_removed"] = strip_edge(TRAILING_RE, True)

    def clean_prose_line(line):
        # Inline code spans are exempt from the character-level cleanups.
        parts = INLINE_CODE_RE.split(line)
        for i in range(0, len(parts), 2):
            seg = parts[i]
            stats["emoji_removed"] += len(EMOJI_RE.findall(seg))
            seg = EMOJI_RE.sub("", seg)
            if quotes == "straight":
                stats["curly_quotes_normalized"] += len(CURLY_RE.findall(seg))
                seg = normalize(seg)
            if fmt == "plain":
                seg = re.sub(r"\*\*([^*\n]+)\*\*", r"\1", seg)
                seg = re.sub(r"__([^_\n]+)__", r"\1", seg)
            seg = re.sub(r"(?<=\S) {2,}(?=\S)", " ", seg)
            seg = re.sub(r" +([,.;:!?])", r"\1", seg)
            parts[i] = seg
        line = "".join(parts)
        if fmt == "plain":
            line = re.sub(r"^#{1,6}\s+", "", line)
        return line.rstrip()

    out_lines = []
    in_fence = False
    blanks = 0
    for raw in lines:
        if FENCE_RE.match(raw):
            in_fence = not in_fence
            out_lines.append(raw)
            blanks = 0
            continue
        if in_fence:
            out_lines.append(raw)
            continue
        line = clean_prose_line(raw)
        if line.strip():
            blanks = 0
        else:
            blanks += 1
            if blanks > 1:
                continue
            line = ""
        out_lines.append(line)
    return "\n".join(out_lines), stats


def main():
    ap = argparse.ArgumentParser(
        description="Detect AI-writing tells; clean Tier-1 artifacts.")
    ap.add_argument("input")
    ap.add_argument("--json", action="store_true",
                    help="print report as JSON")
    ap.add_argument("--clean", action="store_true",
                    help="write a Tier-1-cleaned copy")
    ap.add_argument("--out",
                    help="output path for --clean (default INPUT.clean.ext)")
    ap.add_argument("--format", dest="fmt", choices=["md", "plain"],
                    default="md")
    ap.add_argument("--quotes", choices=["leave", "straight"],
                    default="leave")
    args = ap.parse_args()

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

    text = read_text(args.input)
    wl = load_wordlist()

    if args.clean:
        cleaned, cstats = clean_text(text, args.fmt, args.quotes)
        src = Path(args.input)
        outp = (Path(args.out) if args.out
                else src.with_name(src.stem + ".clean" + src.suffix))
        outp.write_text(cleaned, encoding="utf-8")
        print("cleaned -> {}   {}".format(outp, json.dumps(cstats)))
        report = build_report(cleaned, wl, str(outp))
    else:
        report = build_report(text, wl, str(args.input))

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_report(report)


if __name__ == "__main__":
    main()
