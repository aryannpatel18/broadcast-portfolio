"""
One command to bring everything up to date with Cricsheet.

    data\\.venv\\Scripts\\python refresh.py            download -> pipeline -> validate -> export -> report
    data\\.venv\\Scripts\\python refresh.py --offline  skip the download; rebuild from data/raw/

Steps
  1. Download each competition's csv2 zip (only if Cricsheet's copy changed: ETag / Last-Modified), then the
     "recently added" (30 days) zip: new matches are sorted into our competitions, deduped by match id.
  2. Extract each changed zip into a fresh staging folder, then swap it in as data/raw/<key>/.
  3. data/pipeline.py   raw -> processed (stops on any failed accuracy check)
  4. data/validate.py   sanity checks + the check scorecards (stops on failure)
  5. site export        site/scripts/data.mjs, once the site exists
  6. Print what's new against the previous refresh (data/manifest.json).
It never builds or deploys the site.
"""
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
sys.path.insert(0, str(DATA))
from competitions import BASE_URL, COMPETITIONS  # noqa: E402

ZIPS = DATA / "zips"
RAW = DATA / "raw"
STAGING = DATA / "_staging"
CACHE = ZIPS / "cache.json"
MANIFEST = DATA / "manifest.json"
SUMMARY = DATA / "processed" / "summary.json"
PY = sys.executable
HEADERS = {"User-Agent": "cricket-data-refresh/1.0 (personal, non-commercial)"}


def load_json(p: Path, default):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def download(comp: dict, cache: dict) -> bool:
    """Download one zip if it changed. Returns True when a new copy was saved."""
    url = BASE_URL + comp["zip"] + ".zip"
    dest = ZIPS / (comp["zip"] + ".zip")
    h = dict(HEADERS)
    prev = cache.get(comp["zip"], {})
    if dest.exists() and (RAW / comp["key"]).exists():
        if prev.get("etag"):
            h["If-None-Match"] = prev["etag"]
        if prev.get("last_modified"):
            h["If-Modified-Since"] = prev["last_modified"]
    r = requests.get(url, headers=h, timeout=120, stream=True)
    if r.status_code == 304:
        print(f"  {comp['key']:<10} unchanged")
        return False
    r.raise_for_status()
    tmp = dest.with_suffix(".part")
    with open(tmp, "wb") as f:
        for chunk in r.iter_content(1 << 20):
            f.write(chunk)
    tmp.replace(dest)
    cache[comp["zip"]] = {"etag": r.headers.get("ETag"), "last_modified": r.headers.get("Last-Modified")}
    print(f"  {comp['key']:<10} downloaded ({dest.stat().st_size / 1e6:.1f} MB)")
    return True


def extract(comp: dict):
    """Extract only plain match csv files into a fresh folder, then swap it in."""
    src = ZIPS / (comp["zip"] + ".zip")
    stage = STAGING / comp["key"]
    shutil.rmtree(stage, ignore_errors=True)
    stage.mkdir(parents=True)
    n = 0
    with zipfile.ZipFile(src) as z:
        for info in z.infolist():
            name = info.filename
            # Untrusted archive: accept only "<digits>.csv" / "<digits>_info.csv" at the top level.
            stem = name[:-4] if name.endswith(".csv") else None
            if not stem or "/" in name or "\\" in name:
                continue
            if not (stem.isdigit() or (stem.endswith("_info") and stem[:-5].isdigit())):
                continue
            (stage / name).write_bytes(z.read(info))
            n += 1
    dest = RAW / comp["key"]
    shutil.rmtree(dest, ignore_errors=True)
    dest.parent.mkdir(parents=True, exist_ok=True)
    stage.replace(dest)
    return n


# BBL Power Surge overs are only in Cricsheet's JSON files (powerplays per innings), not the csv2 ones.
JSON_ZIPS = [{"key": "bbl", "zip": "bbl_json"}]


def download_json(comp: dict, cache: dict) -> bool:
    """Same as download(), for a JSON zip; extracted into data/raw_json/<key>."""
    fake = {"key": comp["key"], "zip": comp["zip"]}
    global RAW
    raw, RAW = RAW, DATA / "raw_json"
    try:
        return download(fake, cache)
    finally:
        RAW = raw


def extract_json(comp: dict):
    """Extract only "<digits>.json" at the top level into a fresh folder, then swap it in (untrusted archive)."""
    src = ZIPS / (comp["zip"] + ".zip")
    stage = STAGING / (comp["key"] + "_json")
    shutil.rmtree(stage, ignore_errors=True)
    stage.mkdir(parents=True)
    n = 0
    with zipfile.ZipFile(src) as z:
        for info in z.infolist():
            name = info.filename
            if "/" in name or "\\" in name or not name.endswith(".json") or not name[:-5].isdigit():
                continue
            (stage / name).write_bytes(z.read(info))
            n += 1
    dest = DATA / "raw_json" / comp["key"]
    shutil.rmtree(dest, ignore_errors=True)
    dest.parent.mkdir(parents=True, exist_ok=True)
    stage.replace(dest)
    return n


def run(script: Path, *args):
    print(f"\n> {script.relative_to(ROOT)}")
    # -I: isolated mode, so nothing in the data folders can be imported by accident.
    res = subprocess.run([PY, "-I", str(script), *args], cwd=script.parent)
    if res.returncode:
        raise SystemExit(f"\nSTOPPED: {script.name} failed (exit {res.returncode}). Nothing exported.")


def report(prev: dict, now: dict):
    print("\n" + "=" * 64)
    print("WHAT'S NEW")
    print("=" * 64)
    total_new = 0
    for comp in COMPETITIONS:
        k = comp["key"]
        cur = now["competitions"].get(k)
        if not cur:
            continue
        old_ids = set(prev.get("competitions", {}).get(k, {}).get("match_ids", []))
        new = [m for m in cur["matches"] if m["match_id"] not in old_ids] if prev else []
        total_new += len(new)
        flag = f"+{len(new)}" if new else "  -"
        print(f"  {comp['name']:<22} {flag:>5}   {cur['n_matches']:>5} matches   latest {cur['latest_date']}")
        for m in new[-8:]:
            print(f"        {m['date']}  {m['team1']} v {m['team2']}  ({m['match_id']})")
        if len(new) > 8:
            print(f"        ... and {len(new) - 8} more")
    if not prev:
        print("\n  First refresh: no previous manifest to compare against.")
    else:
        print(f"\n  Matches added since last refresh: {total_new}")
    print(f"  DATA THROUGH: {now['data_through']}")


# Cricsheet's "recently added" zip (last 30 days, all formats; it contains the 2- and 7-day ones). Matches there can appear
# before the competition zips are rebuilt. Each one is sorted into one of OUR competitions (internationals by gender and
# match type; leagues by event name, learned from the competition's own files) and added to data/raw/<key>/ unless that
# match id is already in the data (dedupe: the competition zip's copy wins). Anything else is listed and skipped.
RECENT = {"key": "recent", "zip": "recently_added_30_csv2"}
INTL = {("male", "T20"): "t20i_m", ("female", "T20"): "t20i_w", ("male", "ODI"): "odi_m", ("female", "ODI"): "odi_w",
        ("male", "Test"): "test_m", ("female", "Test"): "test_w"}


def _info(path: Path) -> dict:
    out = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines()[:40]:
        p = line.split(",", 2)
        if len(p) == 3 and p[0] == "info" and p[1] in ("event", "gender", "match_type", "team_type", "date") and p[1] not in out:
            out[p[1]] = p[2].strip().strip('"')
    return out


def add_recent(cache: dict) -> list:
    cache.pop(RECENT["zip"], None)  # always fetch: small, and its contents roll daily
    url = BASE_URL + RECENT["zip"] + ".zip"
    r = requests.get(url, headers=HEADERS, timeout=120)
    r.raise_for_status()
    src = ZIPS / (RECENT["zip"] + ".zip")
    src.write_bytes(r.content)
    stage = STAGING / "recent"
    shutil.rmtree(stage, ignore_errors=True)
    stage.mkdir(parents=True)
    with zipfile.ZipFile(src) as z:
        for info in z.infolist():
            name = info.filename
            stem = name[:-4] if name.endswith(".csv") else None
            if not stem or "/" in name or "\\" in name:
                continue
            if not (stem.isdigit() or (stem.endswith("_info") and stem[:-5].isdigit())):
                continue
            (stage / name).write_bytes(z.read(info))
    have = {f.name[:-9] for d in RAW.iterdir() if d.is_dir() for f in d.glob("*_info.csv")}
    leagues = {}
    for comp in COMPETITIONS:
        if comp["key"] in {v for v in INTL.values()}:
            continue
        for f in list((RAW / comp["key"]).glob("*_info.csv"))[-60:]:
            ev = _info(f).get("event")
            if ev:
                leagues[(comp["gender"], ev)] = comp["key"]
    added, skipped = [], []
    for f in sorted(stage.glob("*_info.csv")):
        mid = f.name[:-9]
        i = _info(f)
        if mid in have:
            continue
        key = INTL.get((i.get("gender"), i.get("match_type"))) if i.get("team_type") == "international" else leagues.get((i.get("gender"), i.get("event")))
        if not key or not (stage / f"{mid}.csv").exists():
            skipped.append(f"{i.get('date')} {i.get('event')} ({i.get('match_type')}, {mid})")
            continue
        for n in (f"{mid}.csv", f"{mid}_info.csv"):
            shutil.copyfile(stage / n, RAW / key / n)
        added.append(f"{key}: {i.get('date')} {i.get('event')} ({mid})")
    print(f"  recent     {len(added)} new matches added to our competitions; {len(skipped)} in competitions we don't carry")
    for a_ in added:
        print(f"        + {a_}")
    return added


def main():
    sys.stdout.reconfigure(line_buffering=True)   # keep our lines in order with the child scripts' output
    offline = "--offline" in sys.argv
    ZIPS.mkdir(parents=True, exist_ok=True)
    prev = load_json(MANIFEST, {})
    if not offline:
        print("Downloading from Cricsheet...")
        cache = load_json(CACHE, {})
        for comp in COMPETITIONS:
            if download(comp, cache):
                n = extract(comp)
                print(f"  {'':<10} extracted {n} files")
            CACHE.write_text(json.dumps(cache, indent=1), encoding="utf-8")
        add_recent(cache)
        for comp in JSON_ZIPS:
            if download_json(comp, cache):
                n = extract_json(comp)
                print(f"  {'':<10} extracted {n} JSON files ({comp['key']} powerplays)")
            CACHE.write_text(json.dumps(cache, indent=1), encoding="utf-8")
        shutil.rmtree(STAGING, ignore_errors=True)

    run(DATA / "pipeline.py")
    run(DATA / "validate.py")

    # BBL Power Surge table (data/processed/bbl_powerplays.csv) from the JSON files, before packs use it
    print("\n> BBL powerplays")
    if subprocess.run([PY, "-c", "from packs.bbl import build_powerplays; d = build_powerplays(); print(f'  {len(d)} powerplay rows')"], cwd=ROOT).returncode:
        raise SystemExit("STOPPED: BBL powerplays failed.")

    # Notes packs for every fixture from today (data/fixtures.csv). Provisional fixtures are built, not published.
    # Results Cricsheet doesn't have yet, then official totals. Not fatal: the gap guard hides what can't be trusted.
    for f in ("update_recent.py", "update_career.py"):
        print("> " + f)
        if subprocess.run([PY, "-I", str(DATA / f)] + (["--offline"] if "--offline" in sys.argv else []), cwd=ROOT).returncode:
            print(f"  WARNING: {f} failed; keeping its last output")
    print("\n> make_packs.py")
    if subprocess.run([PY, str(ROOT / "make_packs.py")], cwd=ROOT).returncode:
        raise SystemExit("STOPPED: make_packs.py failed.")

    exporter = ROOT / "site" / "scripts" / "data.mjs"
    if exporter.exists():
        print("\n> site export")
        if subprocess.run(["node", str(exporter)], cwd=exporter.parent.parent).returncode:
            raise SystemExit("STOPPED: site export failed.")
    else:
        print("\n(site export skipped: site/ not built yet)")

    now = load_json(SUMMARY, None)
    report(prev, now)
    MANIFEST.write_text(json.dumps({
        "data_through": now["data_through"],
        "competitions": {k: {"latest_date": v["latest_date"], "match_ids": [m["match_id"] for m in v["matches"]]}
                         for k, v in now["competitions"].items()},
    }, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
