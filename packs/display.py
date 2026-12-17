"""
Display layer: run on generated JSON just before it reaches the site.
- Player scorecard names -> known-as names (data/player_names.csv known_as, else full_name; scorecard name stays when no row exists).
- Files displayed before a known_as was added are upgraded by name only (known()); the key "formal" keeps the formal name.
- Ground names (full or any Cricsheet spelling) -> short display name (data/grounds.csv: short_name).
Keys that hold the full ground name or a source are left alone, so the full name can be shown in small print.
Every file gets "_display": true and is never processed twice.
"""
import re
import time
from functools import lru_cache

import pandas as pd

from packs.data import DATA

SKIP_KEYS = {"names", "venue_full", "venueFull", "source_url", "source", "url", "slug", "id", "player_id", "matchId", "match_id",
             "full_name", "formal", "scorecard", "coverage_note"}


@lru_cache(None)
def _maps():
    n = pd.read_csv(DATA / "player_names.csv").dropna(subset=["player", "full_name"])
    n["show"] = n.known_as.fillna(n.full_name)
    # A scorecard name used by two or more registry players is left as it is: text can't tell them apart.
    reg = pd.read_parquet(DATA / "processed" / "players.parquet")
    shared = set(reg.name[reg.name.duplicated(keep=False)])
    names = {p: f for p, f in zip(n.player, n.show) if p != f and p not in shared}
    # Everyone else: the full name from the Cricsheet register (data/external/cricsheet_register_names.csv), keyed by player id.
    for sc, f in register_full(reg).items():
        if sc not in names and sc not in shared and sc != f:
            names[sc] = f
    # Manual overrides for players missing from the register file (data/name_overrides.csv)
    ov = DATA / "name_overrides.csv"
    if ov.exists():
        for sc, f in pd.read_csv(ov).dropna(subset=["scorecard", "full_name"])[["scorecard", "full_name"]].itertuples(index=False):
            if sc not in shared:
                names[sc] = f
    g = pd.read_csv(DATA / "grounds.csv").fillna("")
    grounds = {}
    for r in g.itertuples():
        for v in [x for x in r.cricsheet_venues.split("|") if x] + [r.ground]:
            if r.short_name:
                grounds[v] = r.short_name
    return names, grounds


def _looks_full(x):
    t = x.split()
    return len(t) >= 2 and any(c.islower() for c in t[0]) and len(t[0]) > 1


def register_full(reg=None):
    """Scorecard name -> full name, from the register's other names for the same player id (longest full-looking one)."""
    reg = reg if reg is not None else pd.read_parquet(DATA / "processed" / "players.parquet")
    r = pd.read_csv(DATA / "external" / "cricsheet_register_names.csv", dtype=str).dropna()
    r = r[r.name.map(_looks_full)]
    best = r.assign(n=r.name.str.len()).sort_values("n").groupby("identifier").name.last()
    out = {}
    for pid, sc in zip(reg.player_id, reg.name):
        f = best.get(pid)
        if isinstance(f, str) and f != sc and not _looks_full(sc):
            out[sc] = f
    return out


def _pattern(keys):
    keys = sorted(keys, key=len, reverse=True)
    return re.compile(r"(?<![\w])(" + "|".join(re.escape(k) for k in keys) + r")(?![\w])") if keys else None


@lru_cache(None)
def _patterns():
    names, grounds = _maps()
    return (_pattern(grounds), grounds), (_pattern(names), names)


@lru_cache(None)
def _known():
    """Formal or scorecard name -> known-as, safe to run again on displayed text (a key inside its own value is left out)."""
    n = pd.read_csv(DATA / "player_names.csv").dropna(subset=["player", "full_name"])
    reg = set(pd.read_parquet(DATA / "processed" / "players.parquet").name)
    m = dict(_maps()[0])
    for f, k in zip(n.full_name, n.known_as):
        if isinstance(k, str) and k != f and f not in reg:      # a formal name that is also someone's scorecard name is left alone
            m[f] = k
    return {a: b for a, b in m.items() if not re.search(r"(?<!\w)" + re.escape(a) + r"(?!\w)", b)}


@lru_cache(None)
def stamp():
    import hashlib
    return hashlib.md5(repr(sorted(_known().items())).encode()).hexdigest()[:10]


@lru_cache(None)
def _known_pattern():
    return _pattern(_known())


def known(obj):
    """Names only (never grounds), for files that were already displayed."""
    if isinstance(obj, dict):
        return {k: v if k in SKIP_KEYS or (isinstance(k, str) and "url" in k.lower()) else known(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [known(v) for v in obj]
    return _known_pattern().sub(lambda m: _known()[m.group(1)], obj) if isinstance(obj, str) else obj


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
            return obj if obj.get("_known") == stamp() else {**known(obj), "_known": stamp()}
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
    if not isinstance(d, dict) or (d.get("_display") and d.get("_known") == stamp()):
        return False
    if not d.get("_display") and isinstance(d.get("fixture"), dict):
        d["fixture"]["venue_full"] = d["fixture"].get("venue")
    d = apply(d)
    d["_display"], d["_known"] = True, stamp()
    compact = path.parent.name in ("captains", "matches", "hubs", "players")  # per-page files loaded on demand: keep them small
    text = json.dumps(d, ensure_ascii=False, **({"separators": (",", ":")} if compact else {"indent": 1}))
    for attempt in range(6):      # Windows: a virus scan or file watcher can hold a just-written file for a moment
        try:
            path.write_text(text, encoding="utf-8")
            break
        except OSError:
            if attempt == 5:
                raise
            time.sleep(0.5 * (attempt + 1))
    return True
