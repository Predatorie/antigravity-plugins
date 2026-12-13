#!/usr/bin/env python3
"""Pulls the Steam language data that /localize plan ranks languages by.

Usage:
  fetch_market.py --out <dir> [--games N] [--time-limit S]
  fetch_market.py --from <dir>

--out fetches from the network and saves the raw files in <dir>:
  survey.html   Valve's Hardware & Software Survey page (client language share)
  top.json      SteamSpy top 100 games by players in the last two weeks
  indie.json    SteamSpy rows tagged Indie; the N with the most concurrent players are used
  apps/<id>.json  Steam store appdetails for each of those games (supported languages)
--from reads a <dir> that an earlier --out wrote, with no network.

Either way it prints a Markdown table: language, survey share, and how many of the top and
indie games ship it. It writes market.json beside the raw files on --out.

Exit 0: every source parsed.
Exit 1: the survey parsed, but some game data is missing (time limit, failed request); the
        table says how many games each count is out of.
Exit 2: the survey did not parse. Use references/market-snapshot.md instead.
"""

import argparse
import html
import json
import os
import re
import sys
import time
import urllib.request

SURVEY_URL = "https://store.steampowered.com/hwsurvey/Steam-Hardware-Software-Survey-Welcome-to-Steam"
TOP_URL = "https://steamspy.com/api.php?request=top100in2weeks"
INDIE_URL = "https://steamspy.com/api.php?request=tag&tag=Indie"
APP_URL = "https://store.steampowered.com/api/appdetails?appids={}&filters=basic&l=english"
USER_AGENT = "Mozilla/5.0 (compatible; localize-market-check)"

SURVEY_FILE = "survey.html"
TOP_FILE = "top.json"
INDIE_FILE = "indie.json"
APPS_DIR = "apps"
RESULT_FILE = "market.json"
LANGUAGE_HEADING = '<div class="stats_col_left">Language</div>'
# A Steam app id is digits only. An id from SteamSpy names a file under apps/, so any
# other id ("../x", "/abs/path") would let a bad reply write or read outside that folder.
APP_ID_PATTERN = re.compile(r"[0-9]+", re.ASCII)

REQUEST_TIMEOUT_S = 20
MAX_RESPONSE_BYTES = 10 * 1024 * 1024
# The store API throttles bursts; this gap keeps 200 requests inside its limit.
APP_REQUEST_GAP_S = 0.4
DEFAULT_GAMES = 100
DEFAULT_TIME_LIMIT_S = 300
# The shares of one month sum to 100 give or take rounding. Outside this band the page
# changed shape and the parse picked up the wrong rows.
SHARE_SUM_MIN = 99.0
SHARE_SUM_MAX = 101.0
ROWS_SHOWN = 20


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_S) as resp:
        data = resp.read(MAX_RESPONSE_BYTES + 1)
        if len(data) > MAX_RESPONSE_BYTES:
            raise OSError(f"Response from {url} exceeded {MAX_RESPONSE_BYTES} bytes")
        return data.decode("utf-8", errors="replace")


def norm_language(name):
    """One spelling per language: the survey writes 'Portuguese-Brazil', the store
    'Portuguese - Brazil'."""
    return re.sub(r"\s*-\s*", " - ", name.strip())


def parse_survey(page):
    """{language: share %} from the survey's Language block, the month's name, or None
    when the block is missing or its shares do not add up."""
    month = re.search(r"Steam Hardware (?:&amp;|&) Software Survey: ([A-Z][a-z]+ \d{4})", page)
    start = page.find(LANGUAGE_HEADING)
    if start < 0:
        return None, None
    details = page.find("stats_row_details", start)
    end = page.find('<div class="stats_row ', details)
    block = page[details:end if end > 0 else len(page)]
    names = re.findall(r'stats_col_mid data_row"><nobr>(.*?)</nobr>', block, re.S)
    shares = re.findall(r'stats_col_right data_row">(.*?)%', block, re.S)
    if not names or len(names) != len(shares):
        return None, None
    rows = {}
    for name, share in zip(names, shares):
        name = norm_language(html.unescape(re.sub(r"<[^>]+>", "", name)))
        try:
            rows[name] = float(re.sub(r"<[^>]+>", "", share))
        except ValueError:
            return None, None
    total = sum(rows.values())
    if "English" not in rows or not SHARE_SUM_MIN <= total <= SHARE_SUM_MAX:
        return None, None
    return rows, month.group(1) if month else None


def app_languages(text):
    """The set of languages an appdetails reply lists, or None when it has none."""
    try:
        reply = list(json.loads(text).values())[0]
        raw = reply["data"]["supported_languages"]
    except (ValueError, IndexError, KeyError, TypeError, AttributeError):
        return None
    # The footnote after <br> explains the * marks (full audio); it names no language.
    raw = re.sub(r"<br>.*", "", raw, flags=re.S)
    raw = html.unescape(re.sub(r"<[^>]+>", "", raw)).replace("*", "")
    return {norm_language(x) for x in raw.split(",") if x.strip()}


def top_indie_ids(text, count):
    """The ids of the count rows with the most concurrent players, and the row total."""
    rows = json.loads(text)
    ranked = sorted(rows.values(), key=lambda r: -int(r.get("ccu") or 0))
    return [str(r["appid"]) for r in ranked[:count]], len(rows)


def count_languages(ids, apps):
    """Counter of languages over the ids that have data, and how many had data."""
    counts = {}
    seen = 0
    for app_id in ids:
        langs = apps.get(app_id)
        if langs is None:
            continue
        seen += 1
        for lang in langs:
            counts[lang] = counts.get(lang, 0) + 1
    return counts, seen


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def gather_online(out, games, time_limit):
    deadline = time.monotonic() + time_limit
    os.makedirs(os.path.join(out, APPS_DIR), exist_ok=True)
    notes = []
    sources = {}
    for name, url in ((SURVEY_FILE, SURVEY_URL), (TOP_FILE, TOP_URL), (INDIE_FILE, INDIE_URL)):
        try:
            sources[name] = fetch(url)
            write(os.path.join(out, name), sources[name])
        except OSError as e:
            notes.append(f"{name}: request failed ({e})")
            sources[name] = None
    top_ids, indie_ids, indie_rows = ids_from(sources, games, notes)
    apps = {}
    failed = []
    for app_id in dict.fromkeys(top_ids + indie_ids):
        if time.monotonic() > deadline:
            notes.append(f"time limit of {time_limit} s reached; later games are left out")
            break
        path = os.path.join(out, APPS_DIR, f"{app_id}.json")
        try:
            text = fetch(APP_URL.format(app_id))
        except OSError as e:
            failed.append(f"{app_id} ({e})")
        else:
            write(path, text)
            apps[app_id] = app_languages(text)
        # The gap matters most after a refusal (HTTP 429), so it follows every request.
        time.sleep(APP_REQUEST_GAP_S)
    if failed:
        notes.append(f"{len(failed)} store request(s) failed, first: {failed[0]}")
    return sources[SURVEY_FILE], top_ids, indie_ids, indie_rows, apps, notes


def gather_offline(src, games):
    notes = []
    sources = {}
    for name in (SURVEY_FILE, TOP_FILE, INDIE_FILE):
        path = os.path.join(src, name)
        sources[name] = read(path) if os.path.exists(path) else None
        if sources[name] is None:
            notes.append(f"{name}: not in {src}")
    top_ids, indie_ids, indie_rows = ids_from(sources, games, notes)
    apps = {}
    for app_id in dict.fromkeys(top_ids + indie_ids):
        path = os.path.join(src, APPS_DIR, f"{app_id}.json")
        if os.path.exists(path):
            apps[app_id] = app_languages(read(path))
    return sources[SURVEY_FILE], top_ids, indie_ids, indie_rows, apps, notes


def ids_from(sources, games, notes):
    top_ids, indie_ids, indie_rows = [], [], 0
    try:
        if sources[TOP_FILE]:
            top_ids = list(json.loads(sources[TOP_FILE]).keys())
        if sources[INDIE_FILE]:
            indie_ids, indie_rows = top_indie_ids(sources[INDIE_FILE], games)
    except (ValueError, KeyError, AttributeError) as e:
        notes.append(f"SteamSpy reply did not parse ({e})")
    return valid_ids(top_ids, notes), valid_ids(indie_ids, notes), indie_rows


def valid_ids(ids, notes):
    """The ids that are Steam app ids; each other id is dropped with a note."""
    kept = [i for i in ids if APP_ID_PATTERN.fullmatch(i)]
    for bad in sorted(set(ids) - set(kept)):
        notes.append(f"SteamSpy id {bad!r} is not a Steam app id; left out")
    return kept


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", help="fetch and save the raw files here")
    mode.add_argument("--from", dest="src", help="read the raw files an earlier --out saved")
    ap.add_argument("--games", type=int, default=DEFAULT_GAMES)
    ap.add_argument("--time-limit", type=int, default=DEFAULT_TIME_LIMIT_S)
    args = ap.parse_args()
    # A Windows console defaults to a code page that cannot print every language name.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    if args.out:
        page, top_ids, indie_ids, indie_rows, apps, notes = gather_online(args.out, args.games, args.time_limit)
    else:
        page, top_ids, indie_ids, indie_rows, apps, notes = gather_offline(args.src, args.games)

    survey, month = parse_survey(page) if page else (None, None)
    if survey is None:
        print("FAIL survey: the Language block did not parse; use references/market-snapshot.md")
        for n in notes:
            print(f"NOTE {n}")
        return 2

    top, top_seen = count_languages(top_ids, apps)
    indie, indie_seen = count_languages(indie_ids, apps)
    overlap = len(set(top_ids) & set(indie_ids))
    print(f"Survey month: {month or 'not found on the page'}")
    print(f"Top games with language data: {top_seen} of {len(top_ids)}")
    print(f"Indie games with language data: {indie_seen} of {len(indie_ids)}, the most played of "
          f"{indie_rows} Indie rows (overlap with top: {overlap})")
    print()
    print(f"| Language | Survey share | Top {top_seen} | Indie {indie_seen} |")
    print("| --- | --- | --- | --- |")
    ranked = sorted(survey.items(), key=lambda kv: -kv[1])[:ROWS_SHOWN]
    for lang, share in ranked:
        print(f"| {lang} | {share:.2f}% | {top.get(lang, 0)} | {indie.get(lang, 0)} |")
    for n in notes:
        print(f"NOTE {n}")

    if args.out:
        result = {"month": month, "survey": survey, "top": top, "top_games": top_seen,
                  "indie": indie, "indie_games": indie_seen, "indie_rows": indie_rows, "overlap": overlap, "notes": notes}
        write(os.path.join(args.out, RESULT_FILE), json.dumps(result, indent=2, ensure_ascii=False))

    complete = top_seen == len(top_ids) > 0 and indie_seen == len(indie_ids) > 0
    return 0 if complete else 1


if __name__ == "__main__":
    sys.exit(main())
