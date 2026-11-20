"""
TURNING POINT: the single ball that swung each match most (biggest change in the batting side's win chance).
Source: analysis/match_swingers (turning_points.csv = 3 biggest balls per match; winlines.parquet = win chance after
every ball). Scope: 2023-26, IPL, WPL, T20Is between full members (men and women).
Writes src/data/turning.json (one row per match), src/data/turning_lines.json (win-chance line per match, loaded
lazily), and adds the last meeting's turning point to each published pack (h2h.last_turning) and the sample match's to
live.json (meta.turning). Every number and every sentence part comes from the data.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.path.insert(0, str(ROOT))
from packs.data import matches, result_text  # noqa: E402
from packs.display import apply as display  # noqa: E402

A = ROOT / "analysis" / "match_swingers" / "outputs"
D = SITE / "src" / "data"
if not (A / "winlines.parquet").exists():
    print("  turning: analysis outputs missing, skipped")
    raise SystemExit(0)
COMPS = {"ipl": "IPL", "wpl": "WPL", "t20i_m_full": "Men's T20I", "t20i_w_full": "Women's T20I"}
M = matches().set_index("match_id")
tp = pd.read_csv(A / "turning_points.csv")
tp = tp[tp.comp.isin(COMPS)]
tp = tp.assign(a=tp.swing.abs()).sort_values("a", ascending=False).drop_duplicates("match_id")
wl = pd.read_parquet(A / "winlines.parquet")
wl = wl[wl.comp.isin(COMPS)]


def what(r):
    if r.is_wicket:
        s = f"{r.player_dismissed} out, {r.wicket_type}"
        if r.batter_runs:
            s += f" ({int(r.batter_runs)} off the bat)"
        return s
    if r.batter_runs == 6:
        return "six"
    if r.batter_runs == 4:
        return "four"
    if r.batter_runs:
        return f"{int(r.batter_runs)} run{'s' if r.batter_runs > 1 else ''}"
    if r.extras:
        return f"{int(r.extras)} extra{'s' if r.extras > 1 else ''}"
    return "dot ball"


NONBOWLER = {"run out", "retired out", "obstructing the field", "timed out", "handled the ball", "retired hurt"}


def headline(r, result):
    """The moment as a headline. A non-bowler dismissal is an event, not a batter-v-bowler contest."""
    if r.is_wicket and r.wicket_type in NONBOWLER:
        where = "Last-ball" if r.b0 == 1 else f"Ball {r.ball}"
        what = f"{r.player_dismissed} short" if r.wicket_type == "run out" else f"{r.player_dismissed} {r.wicket_type}"
        return f"{where} {r.wicket_type}: {what}; {result.replace(' won by ', ' win by ').replace('Match tied', 'match tied')}", True
    return f"{r.batter} v {r.bowler}", False


def situation(r):
    if r.innings == 2:
        need = int(r.target - r.s0)
        return f"{r.batting_team} {int(r.s0)}/{int(r.w0)}, needing {need} off {int(r.b0)} ball{'s' if r.b0 != 1 else ''}"
    return f"{r.batting_team} {int(r.s0)}/{int(r.w0)} with {int(r.b0)} ball{'s' if r.b0 != 1 else ''} left"


rows, lines = [], {}
for r in tp.itertuples():
    m = M.loc[r.match_id]
    mid = int(r.match_id)
    rows.append({
        "id": mid, "comp": COMPS[r.comp], "compKey": r.comp, "date": r.date[:10],
        "teams": [m.team1, m.team2], "series": m.event, "matchNo": None if pd.isna(m.match_number) else int(m.match_number),
        "venue": m.venue, "result": result_text(m),
        "headline": headline(r, result_text(m))[0], "event": headline(r, result_text(m))[1],
        "innings": int(r.innings), "ball": str(r.ball), "batter": r.batter, "bowler": r.bowler,
        "battingTeam": r.batting_team, "bowlingTeam": r.bowling_team, "what": what(r), "situation": situation(r),
        "before": round(r.p0 * 100), "after": round(r.pA * 100), "swing": round(r.swing * 100, 1),
        "indicative": r.comp == "wpl",
    })
    g = wl[(wl.match_id == r.match_id) & (wl.comp == r.comp)]
    first = g.iloc[0]
    pts = [round(first.p_bat1_before * 100)] + [int(round(v * 100)) for v in g.p_bat1]
    k = int(np.flatnonzero((g.innings.to_numpy() == r.innings) & (g.ball.astype(str).to_numpy() == str(r.ball)))[0]) + 1
    lines[str(mid)] = {"p": pts, "mark": k, "inn2": int((g.innings == 1).sum()), "bat1": None}
rows.sort(key=lambda x: (x["date"], x["id"]), reverse=True)
# side batting first for each line (from the turning ball's innings)
for x in rows:
    lines[str(x["id"])]["bat1"] = x["battingTeam"] if x["innings"] == 1 else x["bowlingTeam"]
lead = sorted([x for x in rows if x["date"] >= "2026-01-01" and not x["indicative"]], key=lambda x: -abs(x["swing"]))[:5]
(D / "turning.json").write_text(json.dumps({"since": "2023", "count": len(rows), "lead": [x["id"] for x in lead],
                                            "matches": rows}, ensure_ascii=False), encoding="utf-8")
(D / "turning_lines.json").write_text(json.dumps(lines, separators=(",", ":")), encoding="utf-8")
by_id = {x["id"]: x for x in rows}

# Published packs: the last meeting's turning point (T20 formats only; none for ODIs/Tests or matches not scored)
for f in sorted((D / "packs").glob("2*.json")):
    p = json.loads(f.read_text(encoding="utf-8"))
    last = (p.get("h2h") or {}).get("last5") or []
    if not last:
        continue
    mid = last[0].get("match_id")
    if p["fixture"]["format"] not in ("T20I", "T20"):
        p["h2h"]["last_turning"] = {"none": "Turning points are worked out for T20 matches only."}
    elif mid in by_id:
        # packs already through the display step get display names here (they are never processed twice)
        p["h2h"]["last_turning"] = display(by_id[mid]) if p.get("_display") else by_id[mid]
    else:
        p["h2h"]["last_turning"] = {"none": "The last meeting is outside the scored matches (2023-26, full-length, full-member)."}
    f.write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")

# Live notes: the sample match's turning point
lv = json.loads((D / "live.json").read_text(encoding="utf-8"))
if lv["meta"]["match"] in by_id:
    lv["meta"]["turning"] = display(by_id[lv["meta"]["match"]]) if lv.get("_display") else by_id[lv["meta"]["match"]]
    lv["meta"]["turning_line"] = lines[str(lv["meta"]["match"])]
    (D / "live.json").write_text(json.dumps(lv, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"  turning.json: {len(rows)} matches; 2026 lead: {[(x['batter'], x['swing']) for x in lead[:3]]}")
