"""Reusable Antigravity run_workflow script for /localize translate.

Runs fully automated, resumable, parallel translation + validation + fresh-agent review
across any game project's extracted localization batches.

Required Args (passed via run_workflow Args dict):
  work_dir:         Path to <docroot>/localization/work/<locale> (must hold manifest.json)
  locale:           Target locale code (e.g. "es", "zh-CN", "ja", "pt-BR", "ru")
  register:         Target register string (e.g. "informal (tú)", "polite (です/ます)")
  glossary_path:    Path to <docroot>/localization/glossary.csv
  meta_path:        Path to <docroot>/localization/strings-meta.json
  check_script:     Path to <skill dir>/scripts/check_strings.py
  game_context:     Dict with keys: title, genre_setting, tone, audience, placeholders
                    (optional key: extra_rules)

Optional Args:
  wave_size:        Concurrent agents per wave (default 7)
  review_mode:      "agent" (default, fresh inherit agent), "prompt-file", or "skip"
  dependent_tables: List of table names drafted in Stage 1B using canonical names from Stage 1A
  name_tables:      List of core table names to mine canonical translated names from
  name_field_suffix: Field suffix for canonical names (default ".Name")
  allowed_non_ascii: Optional string of allowed non-ASCII chars (for bitmap/CP437 fonts only;
                     omit or null for full Unicode/TTF fonts)
  normalize_ascii_punctuation: Bool; when true, normalizes curly quotes/em-dash/ellipsis to ASCII
  token_regex:      Optional regex string for inline markup tokens that must be preserved verbatim
"""

import csv
import json
import re
import subprocess
from pathlib import Path

WORK_DIR = Path(args["work_dir"])
LOCALE = args["locale"]
REGISTER = args["register"]
GLOSSARY_PATH = Path(args["glossary_path"])
META_PATH = Path(args["meta_path"])
CHECK_SCRIPT = str(args["check_script"])
GAME_CONTEXT = args["game_context"]

WAVE_SIZE = int(args.get("wave_size", 7))
REVIEW_MODE = args.get("review_mode", "agent")
DEPENDENT_TABLES = set(args.get("dependent_tables") or [])
NAME_TABLES = set(args.get("name_tables") or [])
NAME_FIELD_SUFFIX = args.get("name_field_suffix", ".Name")
ALLOWED_NON_ASCII = set(args["allowed_non_ascii"]) if args.get("allowed_non_ascii") else None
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


def load_glossary():
    rows = []
    keep_exact = set()
    if GLOSSARY_PATH.exists():
        with open(GLOSSARY_PATH, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                en = row.get("en", "").strip()
                tr = row.get(LOCALE, "").strip()
                note = row.get("note", "").strip()
                if not en:
                    continue
                rows.append((en, tr, note))
                if tr == "KEEP":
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


def validate_entry(src_item, translation, keep_exact):
    errs = []
    eid = src_item["id"]
    src = src_item["source"]

    if isinstance(src, str):
        if not isinstance(translation, str) or (src.strip() and not translation.strip()):
            return [f"{eid}: empty or non-string translation"]
        if src.strip() in keep_exact and translation.strip() != src.strip():
            errs.append(f"{eid}: KEEP term '{src}' must stay unchanged (got '{translation}')")
        if "max" in src_item and len(translation) > src_item["max"]:
            errs.append(f"{eid}: length {len(translation)} exceeds max {src_item['max']}")
        if TOKEN_RE:
            src_toks = sorted(TOKEN_RE.findall(src))
            if src_toks and sorted(TOKEN_RE.findall(translation)) != src_toks:
                errs.append(f"{eid}: inline tokens mismatch")
    elif isinstance(src, dict):
        if not isinstance(translation, dict) or not translation:
            return [f"{eid}: expected plural object"]
        if "max" in src_item:
            for cat, txt in translation.items():
                if isinstance(txt, str) and len(txt) > src_item["max"]:
                    errs.append(f"{eid}.{cat}: length {len(txt)} exceeds max {src_item['max']}")

    if ALLOWED_NON_ASCII is not None:
        for txt in iter_strings(translation):
            for ch in txt:
                if ch in ("\n", "\r", "\t") or 0x20 <= ord(ch) <= 0x7E or ch in ALLOWED_NON_ASCII:
                    continue
                errs.append(f"{eid}: disallowed character '{ch}' (U+{ord(ch):04X})")
                break

    return errs


def run_check_strings(source_path: Path, target_path: Path):
    cmd = [
        "python3",
        CHECK_SCRIPT,
        "--source",
        str(source_path),
        "--target",
        str(target_path),
        "--locale",
        LOCALE,
    ]
    if META_PATH.exists():
        cmd.extend(["--meta", str(META_PATH)])
    proc = subprocess.run(cmd, capture_output=True, text=True)
    fails = [ln for ln in proc.stdout.splitlines() if ln.startswith("FAIL")]
    return proc.returncode, fails, proc.stdout


def build_translation_prompt(batch_items, glossary_text, extra_glossary=""):
    glossary_block = glossary_text
    if extra_glossary:
        glossary_block += "\n\n**Canonical translated names from earlier tables (match exactly):**\n" + extra_glossary
    extra_rules = GAME_CONTEXT.get("extra_rules", "")
    extra_block = f"\n{extra_rules}\n" if extra_rules else ""

    return f"""You are a senior game localizer. Translate en-US game text into {LOCALE}. Write what a native player expects to read in a commercial game, not a word-for-word copy.

Do NOT call any file or shell tools. Return the JSON result directly via the `finish` tool.

**The game**
- Title: {GAME_CONTEXT["title"]}. Keep the title in English unless the glossary gives a local title.
- Genre and setting: {GAME_CONTEXT["genre_setting"]}
- Tone: {GAME_CONTEXT["tone"]}
- Audience and rating: {GAME_CONTEXT["audience"]}
- How the game addresses the player: {REGISTER}

**Glossary.** Use each term exactly as given. KEEP means the English term stays.

{glossary_block}

**Rules**
1. Keep every placeholder, tag, and escape exactly as written ({GAME_CONTEXT["placeholders"]}). Never add, drop, rename, or merge one. Keep positional placeholders in source order.
2. Keep each text within its `max` characters when the entry has one. When a natural translation does not fit, shorten it and set `"flag": "length"`.
3. For a plural object entry, return an object with every CLDR cardinal category that {LOCALE} uses, keyed by category name.
4. Leave key names, file names, email addresses, URLs, and text in backticks as they are.
5. Use natural punctuation and number style for {LOCALE} (subject to any font constraints below).
6. When an entry is ambiguous, translate your best reading, set `"flag": "context"`, and explain in `"note"`.
7. Give the same source text the same translation everywhere in the batch.
8. Output EVERY input entry in order, with exact matching `id`.
{extra_block}
**Batch ({len(batch_items)} entries)**

{json.dumps(batch_items, indent=2, ensure_ascii=False)}
"""


def build_review_prompt(joined_items, glossary_text, extra_glossary=""):
    glossary_block = glossary_text
    if extra_glossary:
        glossary_block += "\n\n**Canonical translated names in this game:**\n" + extra_glossary
    extra_rules = GAME_CONTEXT.get("extra_rules", "")
    extra_block = f"\nAdditional project constraints:\n{extra_rules}\n" if extra_rules else ""

    return f"""You review a {LOCALE} translation of en-US game text for {GAME_CONTEXT["title"]} (tone: {GAME_CONTEXT["tone"]}). The game addresses the player this way: {REGISTER}.

Do NOT call any file or shell tools. Return the JSON result directly via the `finish` tool.

Check every entry for:
- meaning that matches the source and tone;
- unchanged placeholders, line breaks, and inline tags/tokens;
- glossary terms and KEEP terms preserved;
- natural {LOCALE} game text in the specified register;
- strict length <= `max` when `max` is set.
{extra_block}
Glossary:
{glossary_block}

Entries ({len(joined_items)} entries):
{json.dumps(joined_items, indent=2, ensure_ascii=False)}

Return ONLY the entries you would change in `fixes` (`{{"fixes": [{{"id": "...", "fix": "...", "reason": "one line"}}]}}`). Return `{{"fixes": []}}` when every entry passes.
"""


def collect_canonical_names(manifest):
    if not NAME_TABLES:
        return {}
    pairs = {}
    for tbl in manifest["tables"]:
        if tbl["table"] not in NAME_TABLES:
            continue
        for bp in tbl["batches"]:
            src_path = Path(bp)
            draft_path = src_path.with_suffix(".draft.json")
            if not draft_path.exists():
                continue
            src_map = {x["id"]: x["source"] for x in json.loads(src_path.read_text(encoding="utf-8"))}
            for entry in json.loads(draft_path.read_text(encoding="utf-8")):
                if entry["id"].endswith(NAME_FIELD_SUFFIX):
                    en_name = src_map.get(entry["id"])
                    if isinstance(en_name, str) and isinstance(entry["translation"], str) and en_name not in pairs:
                        pairs[en_name] = entry["translation"]
    return pairs


def relevant_extra_glossary(batch_items, canonical_names):
    if not canonical_names:
        return ""
    blob = " ".join(x["source"] for x in batch_items if isinstance(x["source"], str))
    matched = [f"- {en} -> {tr}" for en, tr in sorted(canonical_names.items()) if en in blob]
    return "\n".join(matched[:150])


async def draft_batch(batch_path_str, glossary_text, keep_exact, canonical_names):
    src_path = Path(batch_path_str)
    draft_path = src_path.with_suffix(".draft.json")
    batch_name = src_path.stem
    batch_items = json.loads(src_path.read_text(encoding="utf-8"))
    src_by_id = {x["id"]: x for x in batch_items}

    if draft_path.exists():
        existing = json.loads(draft_path.read_text(encoding="utf-8"))
        if len(existing) == len(batch_items) and {x["id"] for x in existing} == set(src_by_id):
            rc, _, _ = run_check_strings(src_path, draft_path)
            custom_errs = [
                e for item in existing for e in validate_entry(src_by_id[item["id"]], item["translation"], keep_exact)
            ]
            if rc == 0 and not custom_errs:
                return {"batch": batch_name, "ok": True, "skipped": True, "count": len(existing)}

    extra = relevant_extra_glossary(batch_items, canonical_names)
    translator = agent(role=f"Translate {LOCALE} {batch_name}", model="inherit")

    try:
        res = await translator(build_translation_prompt(batch_items, glossary_text, extra), DRAFT_SCHEMA)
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

        for _ in range(2):
            missing_ids = [x["id"] for x in batch_items if x["id"] not in by_id]
            bad_items = []
            errors_list = []

            for x in batch_items:
                eid = x["id"]
                if eid not in by_id:
                    bad_items.append(x)
                    errors_list.append(f"{eid}: missing from output")
                else:
                    errs = validate_entry(x, by_id[eid]["translation"], keep_exact)
                    if errs:
                        bad_items.append({**x, "previous_translation": by_id[eid]["translation"]})
                        errors_list.extend(errs)

            ordered = [by_id[x["id"]] for x in batch_items if x["id"] in by_id]
            draft_path.write_text(json.dumps(ordered, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            if not missing_ids:
                rc, fails, _ = run_check_strings(src_path, draft_path)
                if rc != 0:
                    for fl in fails:
                        errors_list.append(fl)
                        m = re.match(r"FAIL\s+([^\s:]+)", fl)
                        if m and m.group(1) in src_by_id:
                            eid = m.group(1)
                            if not any(b["id"] == eid for b in bad_items):
                                bad_items.append({**src_by_id[eid], "previous_translation": by_id[eid]["translation"]})

            if not errors_list:
                del translator
                return {"batch": batch_name, "ok": True, "skipped": False, "count": len(ordered)}

            repair_prompt = (
                f"Fix ONLY these {len(bad_items)} entries that failed validation. "
                f"Return corrected entries in the same schema via `finish`.\n\n"
                f"Errors:\n" + "\n".join(errors_list[:40]) + "\n\n"
                f"Entries to fix:\n{json.dumps(bad_items, indent=2, ensure_ascii=False)}"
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
        draft_path.write_text(json.dumps(ordered, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        rc, fails, _ = run_check_strings(src_path, draft_path)
        del translator
        return {"batch": batch_name, "ok": (len(ordered) == len(batch_items) and rc == 0), "fails": fails, "count": len(ordered)}
    except Exception as exc:
        del translator
        log(f"ERROR drafting {batch_name}: {exc}")
        return {"batch": batch_name, "ok": False, "error": str(exc)}


async def review_batch(batch_path_str, glossary_text, keep_exact, canonical_names):
    src_path = Path(batch_path_str)
    draft_path = src_path.with_suffix(".draft.json")
    reply_path = src_path.with_suffix(".reply.json")
    final_path = src_path.with_suffix(".final.json")
    report_path = src_path.with_suffix(".review-report.json")
    batch_name = src_path.stem

    if final_path.exists():
        return {"batch": batch_name, "ok": True, "skipped": True, "taken": 0, "rejected": 0}

    batch_items = json.loads(src_path.read_text(encoding="utf-8"))
    draft_items = json.loads(draft_path.read_text(encoding="utf-8"))
    src_by_id = {x["id"]: x for x in batch_items}
    draft_by_id = {x["id"]: x for x in draft_items}

    if REVIEW_MODE == "skip":
        final_path.write_text(draft_path.read_text(encoding="utf-8"), encoding="utf-8")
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
    prompt = build_review_prompt(joined, glossary_text, extra)

    if REVIEW_MODE == "prompt-file":
        prompt_path = src_path.with_suffix(".review-prompt.md")
        prompt_path.write_text(prompt, encoding="utf-8")
        return {"batch": batch_name, "ok": True, "prompt_file": str(prompt_path), "taken": 0, "rejected": 0}

    try:
        res = await agent(prompt, schema=REVIEW_SCHEMA, role=f"Review {LOCALE} {batch_name}", model="inherit")
        fixes = res.get("fixes", [])
        reply_path.write_text(json.dumps(fixes, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        taken = []
        rejected = []
        final_map = {x["id"]: dict(x) for x in draft_items}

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
            tmp_src = WORK_DIR / f"_tmp_{batch_name}_src.json"
            tmp_tgt = WORK_DIR / f"_tmp_{batch_name}_tgt.json"
            tmp_src.write_text(json.dumps([src_by_id[eid]], ensure_ascii=False), encoding="utf-8")
            tmp_tgt.write_text(json.dumps([{"id": eid, "fix": cand}], ensure_ascii=False), encoding="utf-8")
            rc, fails, _ = run_check_strings(tmp_src, tmp_tgt)
            tmp_src.unlink(missing_ok=True)
            tmp_tgt.unlink(missing_ok=True)
            if rc != 0:
                rejected.append({"id": eid, "fix": cand, "reason": "; ".join(fails)})
                continue
            final_map[eid]["translation"] = cand
            taken.append({"id": eid, "before": draft_by_id[eid]["translation"], "after": cand, "reason": fx.get("reason", "")})

        final_ordered = [final_map[x["id"]] for x in batch_items]
        final_path.write_text(json.dumps(final_ordered, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        report_path.write_text(
            json.dumps({"batch": batch_name, "taken": taken, "rejected": rejected}, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        return {"batch": batch_name, "ok": True, "skipped": False, "taken": len(taken), "rejected": len(rejected)}
    except Exception as exc:
        log(f"ERROR reviewing {batch_name}: {exc}")
        return {"batch": batch_name, "ok": False, "error": str(exc)}


manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
glossary_text, keep_exact = load_glossary()

core_batches = []
dep_batches = []
for tbl in manifest["tables"]:
    if tbl["table"] in DEPENDENT_TABLES:
        dep_batches.extend(tbl["batches"])
    else:
        core_batches.extend(tbl["batches"])

log(f"Starting automated {LOCALE} workflow: {len(core_batches)} core + {len(dep_batches)} dependent batches (review_mode={REVIEW_MODE}).")

phase(f"Draft core batches ({len(core_batches)})")
core_results = []
for i in range(0, len(core_batches), WAVE_SIZE):
    wave = core_batches[i : i + WAVE_SIZE]
    core_results.extend(await parallel(wave, lambda bp: draft_batch(bp, glossary_text, keep_exact, {})))

canonical_names = collect_canonical_names(manifest)
dep_results = []
if dep_batches:
    phase(f"Draft dependent batches ({len(dep_batches)})")
    for i in range(0, len(dep_batches), WAVE_SIZE):
        wave = dep_batches[i : i + WAVE_SIZE]
        dep_results.extend(await parallel(wave, lambda bp: draft_batch(bp, glossary_text, keep_exact, canonical_names)))

all_drafts = core_results + dep_results
draft_failures = [r for r in all_drafts if not r.get("ok")]

if draft_failures:
    print(json.dumps({"draft_ok": len(all_drafts) - len(draft_failures), "draft_failures": draft_failures}, indent=2))
else:
    all_batches = core_batches + dep_batches
    phase(f"Review all batches ({len(all_batches)})")
    review_results = []
    for i in range(0, len(all_batches), WAVE_SIZE):
        wave = all_batches[i : i + WAVE_SIZE]
        review_results.extend(await parallel(wave, lambda bp: review_batch(bp, glossary_text, keep_exact, canonical_names)))

    rev_failures = [r for r in review_results if not r.get("ok")]
    print(json.dumps({
        "draft_ok": len(all_drafts),
        "review_ok": len(review_results) - len(rev_failures),
        "review_failures": rev_failures,
        "fixes_taken": sum(r.get("taken", 0) for r in review_results),
        "fixes_rejected": sum(r.get("rejected", 0) for r in review_results),
    }, indent=2))
