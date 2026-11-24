"""
Display layer: run on generated JSON just before it reaches the site.
- Player scorecard names -> full display names (data/player_names.csv; scorecard name stays when no row exists).
- Ground names (full or any Cricsheet spelling) -> short display name (data/grounds.csv: short_name).
Keys that hold the full ground name or a source are left alone, so the full name can be shown in small print.
Every file gets "_display": true and is never processed twice.
"""
import re
from functools import lru_cache

import pandas as pd

from packs.data import DATA

SKIP_KEYS = {"names", "venue_full", "venueFull", "source_url", "source", "url", "slug", "id", "player_id", "matchId", "match_id",
             "full_name", "coverage_note"}


@lru_cache(None)
def _maps():
    n = pd.read_csv(DATA / "player_names.csv").dropna(subset=["player", "full_name"])
    # A scorecard name used by two or more registry players is left as it is: text can't tell them apart.
    reg = pd.read_parquet(DATA / "processed" / "players.parquet")
    shared = set(reg.name[reg.name.duplicated(keep=False)])
    names = {p: f for p, f in zip(n.player, n.full_name) if p != f and p not in shared}
    g = pd.read_csv(DATA / "grounds.csv").fillna("")
    grounds = {}
    for r in g.itertuples():
        for v in [x for x in r.cricsheet_venues.split("|") if x] + [r.ground]:
            if r.short_name:
                grounds[v] = r.short_name
    return names, grounds


def _pattern(keys):
    keys = sorted(keys, key=len, reverse=True)
    return re.compile(r"(?<![\w])(" + "|".join(re.escape(k) for k in keys) + r")(?![\w])") if keys else None


@lru_cache(None)
def _patterns():
    names, grounds = _maps()
    return (_pattern(grounds), grounds), (_pattern(names), names)


def text(s):
    (gp, gm), (np_, nm) = _patterns()
    if gp:
        s = gp.sub(lambda m: gm[m.group(1)], s)
    if np_:
        s = np_.sub(lambda m: nm[m.group(1)], s)
    return s


def full_name(scorecard):
    return _maps()[0].get(scorecard, scorecard)


def short_ground(ground):
    return _maps()[1].get(ground, ground)


def apply(obj, key=None):
    if isinstance(obj, dict):
        if obj.get("_display"):
            return obj
        out = {}
        for k, v in obj.items():
            out[k] = v if k in SKIP_KEYS or (isinstance(k, str) and "url" in k.lower()) else apply(v, k)
        return out
    if isinstance(obj, list):
        return [apply(v, key) for v in obj]
    if isinstance(obj, str):
        return text(obj)
    return obj


def apply_file(path):
    import json
    d = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(d, dict) or d.get("_display"):
        return False
    if isinstance(d, dict) and isinstance(d.get("fixture"), dict):
        d["fixture"]["venue_full"] = d["fixture"].get("venue")
    d = apply(d)
    d["_display"] = True
    compact = path.parent.name in ("captains", "matches", "hubs", "players")  # per-page files loaded on demand: keep them small
    path.write_text(json.dumps(d, ensure_ascii=False, **({"separators": (",", ":")} if compact else {"indent": 1})), encoding="utf-8")
    return True
