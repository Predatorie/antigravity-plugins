"""Reusable Antigravity run_workflow script for /localize translate.

Runs fully automated, resumable, parallel translation + validation + fresh-agent review
across any game project's extracted localization batches.

Required Args (passed via run_workflow Args dict):
  work_dir:         Path to <docroot>/localization/work/<locale> holding manifest.json.
                    manifest.json schema:
                      {"tables": [{"table": "<name>", "batches": ["<path>", ...]}]}
                    Batch paths may be absolute, CWD-relative, or work_dir-relative.
  locale:           Target locale code (e.g. "es", "zh-CN", "ja", "pt-BR", "ru")
  register:         Target register string (e.g. "informal (tú)", "polite (です/ます)")
  check_script:     Path to <skill dir>/scripts/check_strings.py
  game_context:     Dict with keys: title, genre_setting, tone, audience, placeholders
                    (optional key: extra_rules)

Optional Args:
  glossary_path:    Path to <docroot>/localization/glossary.csv (or None)
  meta_path:        Path to <docroot>/localization/strings-meta.json (or None)
  prompt_path:      Path to references/prompt.md (defaults to ../references/prompt.md)
  wave_size:        Concurrent agents per wave (default 7, must be >= 1)
  review_mode:      "agent" (default, fresh inherit agent), "prompt-file", or "skip"
  dependent_tables: List of table names drafted in Stage 1B using canonical names from Stage 1A
  name_tables:      List of core table names to mine canonical translated names from
  name_field_suffix: Field suffix for canonical names (default ".Name")
  allowed_non_ascii: Optional string of allowed non-ASCII chars (for bitmap/CP437 fonts only;
                     "" means ASCII-only; omit or null for full Unicode/TTF fonts)
  normalize_ascii_punctuation: Bool; when true, normalizes curly quotes/em-dash/ellipsis to ASCII
  token_regex:      Optional regex string for inline markup tokens that must be preserved verbatim
"""

import csv
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_WAVE_SIZE = 7
ASCII_PRINTABLE_MIN = 0x20
ASCII_PRINTABLE_MAX = 0x7E
MAX_EXTRA_GLOSSARY_ENTRIES = 150
MAX_REPAIR_TURNS = 2
MAX_REPAIR_ERRORS_SHOWN = 40
MAX_STDERR_CHARS = 400
JSON_INDENT = 2
MODEL_TIER = "inherit"
KEEP_SENTINEL = "KEEP"
DEFAULT_NAME_FIELD_SUFFIX = ".Name"
CHECK_FAIL_PREFIX = "FAIL"
CHECK_ERROR_PREFIX = "ERROR"
PLURAL_CATEGORIES = ("zero", "one", "two", "few", "many", "other")
PLURAL_KEY_SEPARATORS = (".", "_")
REQUIRED_GAME_CONTEXT_KEYS = ("title", "genre_setting", "tone", "audience", "placeholders")

REVIEW_MODE_AGENT = "agent"
REVIEW_MODE_PROMPT_FILE = "prompt-file"
REVIEW_MODE_SKIP = "skip"
VALID_REVIEW_MODES = {REVIEW_MODE_AGENT, REVIEW_MODE_PROMPT_FILE, REVIEW_MODE_SKIP}

SUFFIX_DRAFT = ".draft.json"
SUFFIX_REPLY = ".reply.json"
SUFFIX_FINAL = ".final.json"
SUFFIX_REPORT = ".review-report.json"
SUFFIX_REVIEW_PROMPT = ".review-prompt.md"

PLURAL_CAT_SUFFIX_RE = re.compile(r"\[([a-z]+)\]$")
FAIL_LINE_RE = re.compile(r"^FAIL\s+(.+?):\s+")
SLOT_RE = re.compile(r"\{\{([A-Z0-9_]+)\}\}")

WORK_DIR = Path(args["work_dir"])
LOCALE = args["locale"]
REGISTER = args["register"]
GLOSSARY_PATH = Path(args["glossary_path"]) if args.get("glossary_path") else None
META_PATH = Path(args["meta_path"]) if args.get("meta_path") else None
CHECK_SCRIPT = str(args["check_script"])
if not Path(CHECK_SCRIPT).is_file():
    raise FileNotFoundError(f"check_script not found: {CHECK_SCRIPT}")

PROMPT_PATH = (
    Path(args["prompt_path"])
    if args.get("prompt_path")
    else Path(CHECK_SCRIPT).resolve().parent.parent / "references" / "prompt.md"
)
GAME_CONTEXT = args["game_context"]
missing_ctx = [k for k in REQUIRED_GAME_CONTEXT_KEYS if not GAME_CONTEXT.get(k)]
if missing_ctx:
    raise ValueError(f"game_context missing required key(s): {', '.join(missing_ctx)}")

WAVE_SIZE = int(args.get("wave_size", DEFAULT_WAVE_SIZE))
if WAVE_SIZE < 1:
    raise ValueError(f"wave_size must be >= 1, got {WAVE_SIZE}")

REVIEW_MODE = args.get("review_mode", REVIEW_MODE_AGENT)
if REVIEW_MODE not in VALID_REVIEW_MODES:
    raise ValueError(f"review_mode must be one of {sorted(VALID_REVIEW_MODES)}, got {REVIEW_MODE!r}")

DEPENDENT_TABLES = set(args.get("dependent_tables") or [])
RAW_NAME_TABLES = args.get("name_tables")
NAME_TABLES = set(RAW_NAME_TABLES) if RAW_NAME_TABLES is not None else None
NAME_FIELD_SUFFIX = args.get("name_field_suffix", DEFAULT_NAME_FIELD_SUFFIX)
ALLOWED_NON_ASCII = (
    set(args["allowed_non_ascii"])
    if args.get("allowed_non_ascii") is not None
    else None
)
NORMALIZE_PUNCT = bool(args.get("normalize_ascii_punctuation", False))
TOKEN_RE = re.compile(args["token_regex"]) if args.get("token_regex") else None

MANIFEST_PATH = WORK_DIR / "manifest.json"

DRAFT_SCHEMA = {
    "type": "object",
    "properties": {
        "entries": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "translation": {"type": ["string", "object"]},
                    "flag": {"type": ["string", "null"]},
                    "note": {"type": ["string", "null"]},
                },
                "required": ["id", "translation"],
            },
        }
    },
    "required": ["entries"],
}

REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "fixes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "fix": {"type": ["string", "object"]},
                    "reason": {"type": "string"},
                },
                "required": ["id", "fix", "reason"],
            },
        }
    },
    "required": ["fixes"],
}


def resolve_batch_path(raw_path: str) -> Path:
    p = Path(raw_path)
    if p.is_absolute() or p.exists():
        return p
    candidate = WORK_DIR / p
    return candidate if candidate.exists() else p


def atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def load_prompt_templates() -> tuple[str, str]:
    raw = PROMPT_PATH.read_text(encoding="utf-8")
    trans_match = re.search(r"## Translation prompt\s*\n(.*?)\n---\s*\n## Review prompt\s*\n(.*)\Z", raw, re.S)
    if not trans_match:
        raise ValueError(f"Could not parse Translation/Review prompts from {PROMPT_PATH}")
    return trans_match.group(1).strip(), trans_match.group(2).strip()


def fill_template(template: str, slots: dict[str, str]) -> str:
    return SLOT_RE.sub(lambda m: slots[m.group(1)] if m.group(1) in slots else m.group(0), template)


def load_glossary():
    rows = []
    keep_exact = set()
    locale_key = LOCALE.strip().lower()
    if GLOSSARY_PATH is not None and GLOSSARY_PATH.exists():
        with open(GLOSSARY_PATH, newline="", encoding="utf-8-sig") as f:
            for raw_row in csv.DictReader(f):
                row = {(k or "").strip().lower(): (v or "").strip() for k, v in raw_row.items()}
                en = row.get("en", "")
                tr = row.get(locale_key, "")
                note = row.get("note", "")
                if not en or not tr:
                    continue
                rows.append((en, tr, note))
                if tr == KEEP_SENTINEL:
                    keep_exact.add(en)
    text = "\n".join(
        f"- {en} -> {tr}" + (f" ({note})" if note else "") for en, tr, note in rows
    )
    return text or "(none)", keep_exact


def normalize_text(val):
    if not NORMALIZE_PUNCT:
        return val
    if isinstance(val, dict):
        return {k: normalize_text(v) for k, v in val.items()}
    if not isinstance(val, str):
        return val
    return (
        val.replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2026", "...")
        .replace("\u2014", "-")
        .replace("\u2013", "-")
        .replace("\u00a0", " ")
    )


def iter_strings(val):
    if isinstance(val, str):
        yield val
    elif isinstance(val, dict):
        for v in val.values():
            if isinstance(v, str):
                yield v


def valid_max_limit(src_item):
    max_val = src_item.get("max")
    return max_val if isinstance(max_val, int) and not isinstance(max_val, bool) else None


def validate_entry(src_item, translation, keep_exact):
    errs = []
    eid = src_item["id"]
    src = src_item["source"]
    max_len = valid_max_limit(src_item)

    if isinstance(src, str):
        if not isinstance(translation, str) or (src.strip() and not translation.strip()):
            return [f"{eid}: empty or non-string translation"]
        if src.strip() in keep_exact and translation.strip() != src.strip():
            errs.append(f"{eid}: KEEP term '{src}' must stay unchanged (got '{translation}')")
        if max_len is not None and len(translation) > max_len:
            errs.append(f"{eid}: length {len(translation)} exceeds max {max_len}")
        if TOKEN_RE:
            src_toks = sorted(TOKEN_RE.findall(src))
            tr_toks = sorted(TOKEN_RE.findall(translation))
            if tr_toks != src_toks:
                errs.append(f"{eid}: inline tokens mismatch (expected {src_toks}, got {tr_toks})")
    elif isinstance(src, dict):
        if not isinstance(translation, dict) or not translation:
            return [f"{eid}: expected non-empty plural object"]
        ref_other = src.get("other") if isinstance(src.get("other"), str) else next(iter(src.values()), "")
        other_toks = tuple(sorted(TOKEN_RE.findall(ref_other))) if TOKEN_RE else ()
        for cat, txt in translation.items():
            if not isinstance(txt, str) or not txt.strip():
                errs.append(f"{eid}[{cat}]: plural form must be a non-empty string")
                continue
            if max_len is not None and len(txt) > max_len:
                errs.append(f"{eid}[{cat}]: length {len(txt)} exceeds max {max_len}")
            if TOKEN_RE:
                tr_toks = tuple(sorted(TOKEN_RE.findall(txt)))
                allowed_toks = {other_toks}
                if isinstance(src.get(cat), str):
                    allowed_toks.add(tuple(sorted(TOKEN_RE.findall(src[cat]))))
                if tr_toks not in allowed_toks:
                    errs.append(f"{eid}[{cat}]: inline tokens mismatch (expected one of {sorted(allowed_toks)}, got {tr_toks})")

    if ALLOWED_NON_ASCII is not None:
        for txt in iter_strings(translation):
            for ch in txt:
                if (
                    ch in ("\n", "\r", "\t")
                    or ASCII_PRINTABLE_MIN <= ord(ch) <= ASCII_PRINTABLE_MAX
                    or ch in ALLOWED_NON_ASCII
                ):
                    continue
                errs.append(f"{eid}: disallowed character '{ch}' (U+{ord(ch):04X})")
                break

    return errs


def run_check_strings(source_path: Path, target_path: Path):
    cmd = [
        sys.executable,
        CHECK_SCRIPT,
        "--source",
        str(source_path),
        "--target",
        str(target_path),
        "--locale",
        LOCALE,
    ]
    if META_PATH is not None and META_PATH.exists():
        cmd.extend(["--meta", str(META_PATH)])
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    fails = [ln for ln in proc.stdout.splitlines() if ln.startswith(CHECK_FAIL_PREFIX)]
    if proc.returncode != 0 and not fails:
        err_lines = [ln for ln in proc.stdout.splitlines() if ln.startswith(CHECK_ERROR_PREFIX)]
        if err_lines:
            fails.extend(err_lines)
        elif proc.stderr.strip():
            fails.append(f"check_strings.py exited {proc.returncode}: {proc.stderr.strip()[:MAX_STDERR_CHARS]}")
        else:
            fails.append(f"check_strings.py exited with non-zero code {proc.returncode}")
    return proc.returncode, fails, proc.stdout


def extract_failing_ids(fail_lines, src_by_id):
    found = []
    seen = set()
    for fl in fail_lines:
        m = FAIL_LINE_RE.match(fl)
        if not m:
            continue
        raw_key = m.group(1).strip()
        cat_match = PLURAL_CAT_SUFFIX_RE.search(raw_key)
        base_key = PLURAL_CAT_SUFFIX_RE.sub("", raw_key)
        candidates = [raw_key, base_key]
        if cat_match:
            cat = cat_match.group(1)
            for sep in PLURAL_KEY_SEPARATORS:
                candidates.append(f"{base_key}{sep}{cat}")
        for sep in PLURAL_KEY_SEPARATORS:
            for cat in PLURAL_CATEGORIES:
                candidates.append(f"{base_key}{sep}{cat}")
        for cand in candidates:
            if cand in src_by_id and cand not in seen:
                seen.add(cand)
                found.append(cand)
    return found


def build_translation_prompt(trans_template, batch_items, glossary_text, extra_glossary=""):
    glossary_block = glossary_text
    if extra_glossary:
        glossary_block += "\n\n**Canonical translated names from earlier tables (match exactly):**\n" + extra_glossary
    extra_rules = GAME_CONTEXT.get("extra_rules", "")
    rendered = fill_template(
        trans_template,
        {
            "LOCALE": LOCALE,
            "GAME": GAME_CONTEXT["title"],
            "GENRE_AND_SETTING": GAME_CONTEXT["genre_setting"],
            "TONE": GAME_CONTEXT["tone"],
            "AUDIENCE": GAME_CONTEXT["audience"],
            "ADDRESS": REGISTER,
            "GLOSSARY": glossary_block,
            "PLACEHOLDERS": GAME_CONTEXT["placeholders"],
            "BATCH": json.dumps(batch_items, indent=JSON_INDENT, ensure_ascii=False),
        },
    )
    extra_block = f"\n\n**Project-specific constraints**\n{extra_rules}" if extra_rules else ""
    agent_footer = (
        "\n\n**Execution rule:** Do NOT call any file or shell tools. Return the result directly via "
        'the `finish` tool using the schema `{"entries": [{"id": "...", "translation": ..., "flag": ..., "note": ...}]}` '
        "covering EVERY input entry in order."
    )
    return rendered + extra_block + agent_footer


def build_review_prompt(review_template, joined_items, glossary_text, extra_glossary="", for_agent=True):
    glossary_block = glossary_text
    if extra_glossary:
        glossary_block += "\n\n**Canonical translated names in this game:**\n" + extra_glossary
    extra_rules = GAME_CONTEXT.get("extra_rules", "")
    rendered = fill_template(
        review_template,
        {
            "LOCALE": LOCALE,
            "GAME": GAME_CONTEXT["title"],
            "TONE": GAME_CONTEXT["tone"],
            "ADDRESS": REGISTER,
            "GLOSSARY": glossary_block,
            "BATCH": json.dumps(joined_items, indent=JSON_INDENT, ensure_ascii=False),
        },
    )
    extra_block = f"\n\nProject-specific constraints:\n{extra_rules}" if extra_rules else ""
    if not for_agent:
        return rendered + extra_block
    agent_footer = (
        "\n\nExecution rule: Do NOT call any file or shell tools. Return ONLY the entries to change "
        'directly via the `finish` tool using `{"fixes": [{"id": "...", "fix": ..., "reason": "one line"}]}` '
        '(or `{"fixes": []}` when every entry passes).'
    )
    return rendered + extra_block + agent_footer


def collect_canonical_names(manifest):
    if NAME_TABLES is not None:
        selected_tables = NAME_TABLES
    elif DEPENDENT_TABLES:
        selected_tables = {t["table"] for t in manifest["tables"] if t["table"] not in DEPENDENT_TABLES}
    else:
        return {}
    if not selected_tables:
        return {}
    pairs = {}
    for tbl in manifest["tables"]:
        if tbl["table"] not in selected_tables:
            continue
        for bp in tbl["batches"]:
            src_path = resolve_batch_path(bp)
            draft_path = src_path.with_suffix(SUFFIX_DRAFT)
            if not draft_path.exists():
                continue
            src_map = {x["id"]: x["source"] for x in json.loads(src_path.read_text(encoding="utf-8"))}
            for entry in json.loads(draft_path.read_text(encoding="utf-8")):
                if entry["id"].endswith(NAME_FIELD_SUFFIX):
                    en_name = src_map.get(entry["id"])
                    if (
                        isinstance(en_name, str)
                        and en_name.strip()
                        and isinstance(entry["translation"], str)
                        and entry["translation"].strip()
                        and en_name not in pairs
                    ):
                        pairs[en_name] = entry["translation"]
    return pairs


def relevant_extra_glossary(batch_items, canonical_names):
    if not canonical_names:
        return ""
    blob = " ".join(s for x in batch_items for s in iter_strings(x["source"]))
    matched = [f"- {en} -> {tr}" for en, tr in sorted(canonical_names.items()) if en in blob]
    return "\n".join(matched[:MAX_EXTRA_GLOSSARY_ENTRIES])


def is_valid_completed_batch(src_path: Path, target_path: Path, batch_items, src_by_id, keep_exact) -> bool:
    if not target_path.exists():
        return False
    try:
        existing = json.loads(target_path.read_text(encoding="utf-8"))
        if not isinstance(existing, list) or len(existing) != len(batch_items):
            return False
        if {x["id"] for x in existing} != set(src_by_id):
            return False
        rc, _, _ = run_check_strings(src_path, target_path)
        if rc != 0:
            return False
        for item in existing:
            if validate_entry(src_by_id[item["id"]], item["translation"], keep_exact):
                return False
        return True
    except (OSError, ValueError, KeyError, TypeError):
        return False


async def draft_batch(batch_path_str, trans_template, glossary_text, keep_exact, canonical_names):
    src_path = resolve_batch_path(batch_path_str)
    draft_path = src_path.with_suffix(SUFFIX_DRAFT)
    batch_name = src_path.stem

    try:
        batch_items = json.loads(src_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        log(f"ERROR reading source batch {batch_name}: {exc}")
        return {"batch": batch_name, "ok": False, "error": str(exc)}

    src_by_id = {x["id"]: x for x in batch_items}

    if is_valid_completed_batch(src_path, draft_path, batch_items, src_by_id, keep_exact):
        return {"batch": batch_name, "ok": True, "skipped": True, "count": len(batch_items)}

    extra = relevant_extra_glossary(batch_items, canonical_names)
    translator = agent(role=f"Translate {LOCALE} {batch_name}", model=MODEL_TIER)

    try:
        res = await translator(build_translation_prompt(trans_template, batch_items, glossary_text, extra), DRAFT_SCHEMA)
        by_id = {}
        for e in res.get("entries", []):
            eid = e["id"]
            if eid in src_by_id:
                by_id[eid] = {
                    "id": eid,
                    "translation": normalize_text(e["translation"]),
                    "flag": e.get("flag"),
                    "note": e.get("note"),
                }

        for _ in range(MAX_REPAIR_TURNS):
            missing_ids = [x["id"] for x in batch_items if x["id"] not in by_id]
            bad_items = []
            bad_ids = set()
            errors_list = []

            for x in batch_items:
                eid = x["id"]
                if eid not in by_id:
                    bad_items.append(x)
                    bad_ids.add(eid)
                    errors_list.append(f"{eid}: missing from output")
                else:
                    errs = validate_entry(x, by_id[eid]["translation"], keep_exact)
                    if errs:
                        bad_items.append({**x, "previous_translation": by_id[eid]["translation"]})
                        bad_ids.add(eid)
                        errors_list.extend(errs)

            ordered = [by_id[x["id"]] for x in batch_items if x["id"] in by_id]
            atomic_write_text(draft_path, json.dumps(ordered, indent=JSON_INDENT, ensure_ascii=False) + "\n")
            if not missing_ids:
                rc, fails, _ = run_check_strings(src_path, draft_path)
                if rc != 0:
                    errors_list.extend(fails)
                    for eid in extract_failing_ids(fails, src_by_id):
                        if eid not in bad_ids:
                            bad_ids.add(eid)
                            bad_items.append({**src_by_id[eid], "previous_translation": by_id[eid]["translation"]})

            if not errors_list:
                return {"batch": batch_name, "ok": True, "skipped": False, "count": len(ordered)}

            if not bad_items:
                return {"batch": batch_name, "ok": False, "fails": errors_list, "count": len(ordered)}

            repair_prompt = (
                f"Fix ONLY these {len(bad_items)} entries that failed validation. "
                f"Return corrected entries in the same schema via `finish`.\n\n"
                f"Errors:\n" + "\n".join(errors_list[:MAX_REPAIR_ERRORS_SHOWN]) + "\n\n"
                f"Entries to fix:\n{json.dumps(bad_items, indent=JSON_INDENT, ensure_ascii=False)}"
            )
            rep = await translator(repair_prompt, DRAFT_SCHEMA)
            for e in rep.get("entries", []):
                eid = e["id"]
                if eid in src_by_id:
                    by_id[eid] = {
                        "id": eid,
                        "translation": normalize_text(e["translation"]),
                        "flag": e.get("flag"),
                        "note": e.get("note"),
                    }

        ordered = [by_id[x["id"]] for x in batch_items if x["id"] in by_id]
        atomic_write_text(draft_path, json.dumps(ordered, indent=JSON_INDENT, ensure_ascii=False) + "\n")
        rc, fails, _ = run_check_strings(src_path, draft_path)
        custom_errs = [
            err for item in ordered for err in validate_entry(src_by_id[item["id"]], item["translation"], keep_exact)
        ]
        all_fails = fails + custom_errs
        ok = len(ordered) == len(batch_items) and rc == 0 and not custom_errs
        return {"batch": batch_name, "ok": ok, "fails": all_fails, "count": len(ordered)}
    except Exception as exc:
        log(f"ERROR drafting {batch_name}: {exc}")
        return {"batch": batch_name, "ok": False, "error": str(exc)}
    finally:
        del translator


async def review_batch(batch_path_str, review_template, glossary_text, keep_exact, canonical_names):
    src_path = resolve_batch_path(batch_path_str)
    draft_path = src_path.with_suffix(SUFFIX_DRAFT)
    reply_path = src_path.with_suffix(SUFFIX_REPLY)
    final_path = src_path.with_suffix(SUFFIX_FINAL)
    report_path = src_path.with_suffix(SUFFIX_REPORT)
    batch_name = src_path.stem

    try:
        batch_items = json.loads(src_path.read_text(encoding="utf-8"))
        draft_items = json.loads(draft_path.read_text(encoding="utf-8"))
        src_by_id = {x["id"]: x for x in batch_items}
        draft_by_id = {x["id"]: x for x in draft_items}
        draft_mtime = draft_path.stat().st_mtime

        if REVIEW_MODE == REVIEW_MODE_SKIP:
            if (
                final_path.exists()
                and final_path.stat().st_mtime >= draft_mtime
                and is_valid_completed_batch(src_path, final_path, batch_items, src_by_id, keep_exact)
            ):
                return {"batch": batch_name, "ok": True, "skipped": True, "taken": 0, "rejected": 0}
            atomic_write_text(final_path, draft_path.read_text(encoding="utf-8"))
            return {"batch": batch_name, "ok": True, "skipped": True, "taken": 0, "rejected": 0}

        if REVIEW_MODE == REVIEW_MODE_AGENT:
            if (
                final_path.exists()
                and report_path.exists()
                and final_path.stat().st_mtime >= draft_mtime
                and report_path.stat().st_mtime >= draft_mtime
                and is_valid_completed_batch(src_path, final_path, batch_items, src_by_id, keep_exact)
            ):
                return {"batch": batch_name, "ok": True, "skipped": True, "taken": 0, "rejected": 0}

        joined = []
        for x in batch_items:
            d = draft_by_id[x["id"]]
            row = {
                "id": x["id"],
                "source": x["source"],
                "context": x.get("context", ""),
                "translation": d["translation"],
                "note": d.get("note"),
            }
            if "max" in x:
                row["max"] = x["max"]
            joined.append(row)

        extra = relevant_extra_glossary(batch_items, canonical_names)

        if REVIEW_MODE == REVIEW_MODE_PROMPT_FILE:
            prompt_path = src_path.with_suffix(SUFFIX_REVIEW_PROMPT)
            if not (prompt_path.exists() and prompt_path.stat().st_mtime >= draft_mtime):
                prompt = build_review_prompt(review_template, joined, glossary_text, extra, for_agent=False)
                atomic_write_text(prompt_path, prompt + "\n")
            return {"batch": batch_name, "ok": True, "prompt_file": str(prompt_path), "taken": 0, "rejected": 0}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        log(f"ERROR preparing review for {batch_name}: {exc}")
        return {"batch": batch_name, "ok": False, "error": str(exc)}

    prompt = build_review_prompt(review_template, joined, glossary_text, extra, for_agent=True)

    try:
        res = await agent(prompt, schema=REVIEW_SCHEMA, role=f"Review {LOCALE} {batch_name}", model=MODEL_TIER)
        fixes = res.get("fixes", [])
        atomic_write_text(reply_path, json.dumps(fixes, indent=JSON_INDENT, ensure_ascii=False) + "\n")

        taken = []
        rejected = []
        final_map = {x["id"]: dict(x) for x in draft_items}

        with tempfile.TemporaryDirectory(dir=WORK_DIR, prefix=f".rev_{batch_name}_") as tmp_dir:
            tmp_tgt = Path(tmp_dir) / "candidate.json"
            for fx in fixes:
                eid = fx.get("id")
                if eid not in src_by_id:
                    rejected.append({"id": eid, "reason": "unknown id"})
                    continue
                cand = normalize_text(fx.get("fix", ""))
                errs = validate_entry(src_by_id[eid], cand, keep_exact)
                if errs:
                    rejected.append({"id": eid, "fix": cand, "reason": "; ".join(errs)})
                    continue
                # Validate against the full batch so split-key plurals keep sibling keys.
                candidate_batch = [
                    {"id": x["id"], "translation": cand if x["id"] == eid else final_map[x["id"]]["translation"]}
                    for x in batch_items
                ]
                tmp_tgt.write_text(json.dumps(candidate_batch, ensure_ascii=False), encoding="utf-8")
                rc, fails, _ = run_check_strings(src_path, tmp_tgt)
                if rc != 0:
                    rejected.append({"id": eid, "fix": cand, "reason": "; ".join(fails)})
                    continue
                final_map[eid]["translation"] = cand
                taken.append(
                    {
                        "id": eid,
                        "before": draft_by_id[eid]["translation"],
                        "after": cand,
                        "reason": fx.get("reason", ""),
                    }
                )

        final_ordered = [final_map[x["id"]] for x in batch_items]
        atomic_write_text(final_path, json.dumps(final_ordered, indent=JSON_INDENT, ensure_ascii=False) + "\n")
        atomic_write_text(
            report_path,
            json.dumps({"batch": batch_name, "taken": taken, "rejected": rejected}, indent=JSON_INDENT, ensure_ascii=False) + "\n",
        )
        return {"batch": batch_name, "ok": True, "skipped": False, "taken": len(taken), "rejected": len(rejected)}
    except Exception as exc:
        log(f"ERROR reviewing {batch_name}: {exc}")
        return {"batch": batch_name, "ok": False, "error": str(exc)}


trans_template, review_template = load_prompt_templates()
manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
glossary_text, keep_exact = load_glossary()

core_batches = []
dep_batches = []
for tbl in manifest["tables"]:
    if tbl["table"] in DEPENDENT_TABLES:
        dep_batches.extend(tbl["batches"])
    else:
        core_batches.extend(tbl["batches"])

log(
    f"Starting automated {LOCALE} workflow: {len(core_batches)} core + {len(dep_batches)} "
    f"dependent batches (review_mode={REVIEW_MODE})."
)

phase(f"Draft core batches ({len(core_batches)})")
core_results = []
for i in range(0, len(core_batches), WAVE_SIZE):
    wave = core_batches[i : i + WAVE_SIZE]
    core_results.extend(await parallel(wave, lambda bp: draft_batch(bp, trans_template, glossary_text, keep_exact, {})))

core_failures = [r for r in core_results if not r.get("ok")]
dep_results = []
canonical_names = {}

if core_failures:
    log(f"Stopping before Stage 1B: {len(core_failures)} Stage 1A batch(es) failed.")
    print(json.dumps({"draft_ok": len(core_results) - len(core_failures), "draft_failures": core_failures}, indent=JSON_INDENT))
else:
    canonical_names = collect_canonical_names(manifest)
    if dep_batches:
        phase(f"Draft dependent batches ({len(dep_batches)})")
        for i in range(0, len(dep_batches), WAVE_SIZE):
            wave = dep_batches[i : i + WAVE_SIZE]
            dep_results.extend(
                await parallel(
                    wave,
                    lambda bp: draft_batch(bp, trans_template, glossary_text, keep_exact, canonical_names),
                )
            )

    all_drafts = core_results + dep_results
    draft_failures = [r for r in all_drafts if not r.get("ok")]

    if draft_failures:
        print(json.dumps({"draft_ok": len(all_drafts) - len(draft_failures), "draft_failures": draft_failures}, indent=JSON_INDENT))
    else:
        all_batches = core_batches + dep_batches
        phase(f"Review all batches ({len(all_batches)})")
        review_results = []
        for i in range(0, len(all_batches), WAVE_SIZE):
            wave = all_batches[i : i + WAVE_SIZE]
            review_results.extend(
                await parallel(
                    wave,
                    lambda bp: review_batch(bp, review_template, glossary_text, keep_exact, canonical_names),
                )
            )

        rev_failures = [r for r in review_results if not r.get("ok")]
        summary = {
            "draft_ok": len(all_drafts),
            "review_ok": len(review_results) - len(rev_failures),
            "review_failures": rev_failures,
            "fixes_taken": sum(r.get("taken", 0) for r in review_results),
            "fixes_rejected": sum(r.get("rejected", 0) for r in review_results),
        }
        prompt_files = [r["prompt_file"] for r in review_results if r.get("prompt_file")]
        if prompt_files:
            summary["prompt_files"] = prompt_files
        print(json.dumps(summary, indent=JSON_INDENT))
