"""
public/data/matchups.json (fetched by /analysis/matchups and Home, not bundled): bowler v batter rivalries in 7 tabs.

Tabs: India v Australia, India v England, India v Pakistan (men's Tests, ODIs, T20Is between the two sides), the Ashes
(men's Tests, England v Australia), IPL, WPL, BBL (all matches in that league).
- minimum balls faced in the pair: T20 30, ODI 40, Test 60 (packs.sections.MATCHUP_MIN, the same as the notes packs)
- real roles: the batter came in at 1-7 in 70%+ of his or her innings; the bowler bowled T20 120 / ODI 300 / Test 600+
  legal balls in the competition since CURRENT
- current players only: both have played that competition since CURRENT (international tabs: the format, any opponent)
- the batter needs 60+ balls against everyone else for a comparison; verdicts and thresholds in h2h_common.py
- order: marquee players first (data/marquee_players.csv: both marquee, then one), then strength of the edge
- up to 6 "bowler on top" + 6 "batter on top" per tab, at most 2 cards per player in each list; fewer = said honestly
- DATA GAP GUARD: a format is held back if the two sides (or, in a league, the pair's teams) have played since the data ends
Every number is computed here from the ball-by-ball data; every sentence is a template in h2h_common.py.
"""
import json
import sys
from pathlib import Path

import pandas as pd

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from packs.data import deliveries, matches, slugify  # noqa: E402
from packs.display import text as display_text  # noqa: E402
from packs.recent import gap  # noqa: E402
from packs.sections import MATCHUP_MIN  # noqa: E402
from h2h_common import colour_pair, pair  # noqa: E402

OUT = SITE / "public" / "data" / "matchups.json"
M = matches()
END = M.date.max()
CURRENT = "2023-01-01"
SINCE = "2022-01-01"
MQ = pd.read_csv(ROOT / "data" / "marquee_players.csv", dtype=str)
MARQUEE = set(MQ.player_id)
TC = pd.read_csv(ROOT / "data" / "team_colours.csv")
COL = {(r.competition, r.team): r.primary for r in TC.itertuples()}
FMT = {"test_m": ("Test", "Tests"), "odi_m": ("ODI", "ODIs"), "t20i_m": ("T20", "T20Is"), "ipl": ("T20", "IPL"), "wpl": ("T20", "WPL"), "bbl": ("T20", "BBL")}

TABS = [
    {"key": "ind-aus", "label": "India v Australia", "comps": ["test_m", "odi_m", "t20i_m"], "teams": ("India", "Australia")},
    {"key": "ind-eng", "label": "India v England", "comps": ["test_m", "odi_m", "t20i_m"], "teams": ("India", "England")},
    {"key": "ind-pak", "label": "India v Pakistan", "comps": ["test_m", "odi_m", "t20i_m"], "teams": ("India", "Pakistan")},
    {"key": "ashes", "label": "The Ashes", "comps": ["test_m"], "teams": ("England", "Australia")},
    {"key": "ipl", "label": "IPL", "comps": ["ipl"], "teams": None},
    {"key": "wpl", "label": "WPL", "comps": ["wpl"], "teams": None, "note": "WPL: four seasons, a smaller sample than the IPL."},
    {"key": "bbl", "label": "BBL", "comps": ["bbl"], "teams": None},
]

_d = {}


def balls(c):
    if c not in _d:
        x = deliveries(c)
        _d[c] = x[~x.is_super_over & (x.date >= SINCE)]   # matchups use 2022 on only, so every pair is current
    return _d[c]


_names = dict(zip(MQ.player_id, MQ.name))      # marquee names as written in the curated list


def nm(pid, raw):
    if pid not in _names:
        _names[pid] = display_text(raw)
    return _names[pid]


BOWL_MIN = {"T20": 120, "ODI": 300, "Test": 600}   # a real bowler: balls bowled in the competition since CURRENT


def top_order(d):
    """Batters who came in at 1-7 in at least 70% of their innings in this competition (keeps tail-enders out)."""
    a = pd.concat([d[["match_id", "innings", "batter_id"]].rename(columns={"batter_id": "p"}).assign(o=d.index),
                   d[["match_id", "innings", "non_striker_id"]].rename(columns={"non_striker_id": "p"}).assign(o=d.index)])
    first = a.groupby(["match_id", "innings", "p"]).o.min().reset_index()
    first["pos"] = first.groupby(["match_id", "innings"]).o.rank(method="first")
    share = (first.pos <= 7).groupby(first.p).mean()
    return set(share[share >= 0.7].index)


def cards_for(tab):
    out, held = [], []
    for c in tab["comps"]:
        d = balls(c)
        fmt, lab = FMT[c]
        mn = MATCHUP_MIN[fmt]
        cur = d[d.date >= CURRENT]
        bowlers = cur.groupby("bowler_id").is_legal.sum()
        bowlers = set(bowlers[bowlers >= BOWL_MIN[fmt]].index)
        batters = set(cur.batter_id) & top_order(d)
        x = d[d.batter_id.isin(batters) & d.bowler_id.isin(bowlers)]
        if tab["teams"]:
            a, b = tab["teams"]
            if gap(c, (a, b), True)["n"]:
                held.append(f"{lab}: {a} and {b} have met since the data ends ({END:%d %b %Y})")
                continue
            x = x[((x.batting_team == a) & (x.bowling_team == b)) | ((x.batting_team == b) & (x.bowling_team == a))]
        cnt = x.groupby(["batter_id", "bowler_id"]).ball_faced.sum()
        for (bt, bw), n in cnt[cnt >= mn].items():
            g = x[(x.batter_id == bt) & (x.bowler_id == bw)]
            last = g.sort_values("date").iloc[-1]
            bat_team, bowl_team = last.batting_team, last.bowling_team
            if not tab["teams"] and gap(c, (bat_team, bowl_team), True)["n"]:
                held.append(f"{lab}: {bowl_team} v {bat_team} have met since the data ends")
                continue
            bn, wn = nm(bt, last.batter), nm(bw, last.bowler)
            # the comparison: the batter against everyone else in the same competition (international tabs: all opponents)
            p = pair(d, bt, bw, bn, wn)
            p["line"]["since"] = int(SINCE[:4])   # the window, not the first meeting: one label everywhere
            assert p["line"]["balls"] == int(n), (bn, wn)
            if not p["h2h"]["compare"]:
                continue
            mq = int(bt in MARQUEE) + int(bw in MARQUEE)
            out.append({"id": f"{tab['key']}-{c}-{slugify(wn, bn)}", "tab": tab["key"], "comp": c, "format": lab,
                        "bowler": wn, "batter": bn, "teams": [bowl_team, bat_team],
                        "colors": colour_pair(c, bowl_team, bat_team), "marquee": mq,
                        **p, "sample": f"{p['line']['balls']} balls in {p['line']['matches']} {lab if lab.endswith('s') else lab + ' matches'} since {p['line']['since']}. "
                                      f"'Everyone else' = the batter's other {p['h2h']['restBalls']:,} balls in {lab}.",
                        "_p": (bt, bw)})
    return out, sorted(set(held))


def pick(cs, edge, k=6):
    cs = sorted([g for g in cs if g["h2h"]["edge"] == edge], key=lambda g: (-g["marquee"], -g["h2h"]["strength"]))
    res, use = [], {}
    for g in cs:
        if all(use.get(p, 0) < 2 for p in g["_p"]):
            res.append(g)
            for p in g["_p"]:
                use[p] = use.get(p, 0) + 1
        if len(res) == k:
            break
    return res


tabs = []
for t in TABS:
    cs, held = cards_for(t)
    bw, bt = pick(cs, "bowler"), pick(cs, "batter")
    for g in bw + bt:
        g.pop("_p")
    n = len(bw) + len(bt)
    tabs.append({"key": t["key"], "label": t["label"], "formats": [FMT[c][1] for c in t["comps"]],
                 "min": {FMT[c][1]: MATCHUP_MIN[FMT[c][0]] for c in t["comps"]}, "bowler": bw, "batter": bt, "pairs": len(cs),
                 "held": held, "note": t.get("note"),
                 "short": None if n >= 4 else f"Only {n} pair{'s' if n != 1 else ''} with a clear edge clear the minimum balls among current players."})
    print(f"  {t['label']}: {len(cs)} qualifying pairs -> {len(bw)} bowler on top, {len(bt)} batter on top; "
          f"marquee in {sum(g['marquee'] > 0 for g in bw + bt)}; held {len(held)}")

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps({"dataThrough": f"{END:%Y-%m-%d}", "current": CURRENT[:4], "since": SINCE[:4], "tabs": tabs}, ensure_ascii=False, indent=1), encoding="utf-8")
print("matchups.json:", sum(len(t["bowler"]) + len(t["batter"]) for t in tabs), "cards")
