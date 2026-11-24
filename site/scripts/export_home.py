"""
Builds src/data/home.json: extra data for the Home page ("Match-day Edition", docs/design-brief-v2.md).
- matchup story: one entry per dismissal, batter SR v this bowler and v all bowlers of the same style
- lead: the next published pack (fixture date >= today) that has a fact with coverage "clear", and its best clear fact
- the sample match's score v par from live.json
Every number from processed data; nothing typed.
"""
import json
import sys
from pathlib import Path

import pandas as pd

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.path.insert(0, str(ROOT))
from packs.data import deliveries, matches  # noqa: E402

DATA = SITE / "src" / "data"
M = matches()
g = json.loads((DATA / "graphics.json").read_text(encoding="utf-8"))
mu = next(x for x in g["graphics"] if x["id"] == "matchup-men")
COMPS = {"T20I": "t20i_m", "IPL": "ipl", "BBL": "bbl", "SA20": "sa20", "CPL": "cpl", "MLC": "mlc", "ILT20": "ilt20"}
comps = [COMPS[c] for c in mu["lines"]["All T20 in the data"]["comps"]]

bt = pd.read_csv(ROOT / "data" / "bowler_types.csv")
bt = bt[bt.player_id.notna() & bt.confidence.eq("high")]
style = dict(zip(bt.player_id, bt["style"]))

d = pd.concat([deliveries(c).assign(comp=c) for c in comps])
bat = d[d.batter == mu["batter"]].batter_id.mode()[0]
bowl = d[d.bowler == mu["bowler"]].bowler_id.mode()[0]
x = d[(d.batter_id == bat) & (d.bowler_id == bowl)]
outs = x[(x.is_bowler_wicket > 0) & (x.player_dismissed_id == bat)].merge(
    M[["match_id", "event", "match_number"]], on="match_id", how="left")
LAB = {v: k for k, v in COMPS.items()}
dismissals = [{"date": f"{r.date:%Y-%m-%d}", "comp": LAB[r.comp], "event": r.event,
               "match_no": None if pd.isna(r.match_number) else int(r.match_number), "how": r.wicket_type, "bat_team": r.batting_team, "bowl_team": r.bowling_team,
               "over": r.ball}
              for r in outs.sort_values("date").itertuples()]

sty = style.get(bowl)
b = d[d.batter_id == bat]
known = b[b.bowler_id.isin(style)]
same = b[b.bowler_id.map(style) == sty]


def sr(f):
    balls = int(f.ball_faced.sum())
    return {"balls": balls, "runs": int(f.batter_runs.sum()), "sr": round(100 * f.batter_runs.sum() / balls, 1) if balls else None}


story = {"dismissals": dismissals, "style": sty, "v_bowler": sr(x), "v_style": sr(same),
         "type_coverage_pct": round(100 * known.ball_faced.sum() / b.ball_faced.sum(), 1),
         "comps": [LAB[c] for c in comps], "since": int(x.date.min().year)}

import datetime
today = f"{datetime.date.today():%Y-%m-%d}"
idx = json.loads((DATA / "packs" / "index.json").read_text(encoding="utf-8"))
upcoming = sorted([p for p in idx if p.get("published") and p["date"] >= today], key=lambda p: p["date"])
lead = None
for i, p in enumerate(upcoming):
    pk = json.loads((DATA / "packs" / f"{p['slug']}.json").read_text(encoding="utf-8"))
    clear = [f for f in pk["facts"]["top"] if f.get("coverage") == "clear"]
    if clear:
        nxt = json.loads((DATA / "packs" / f"{upcoming[0]['slug']}.json").read_text(encoding="utf-8"))["fixture"]
        # Home carries only the parts of the lead pack it shows (packs are no longer bundled into Home).
        lead = {"slug": p["slug"], "fact_id": clear[0]["id"], "is_next": i == 0,
                "next_slug": upcoming[0]["slug"] if upcoming else None, "nextFixture": nxt,
                "pack": {k: pk[k] for k in ("fixture", "venue", "h2h", "facts", "form", "milestones", "badge") if k in pk}}
        break
assert lead, "no upcoming published pack has a fact with coverage 'clear'"

live = json.loads((DATA / "live.json").read_text(encoding="utf-8"))
ends = {}
for o in live["overs"]:
    ends[o["innings"]] = o
par = [{"team": o["team"], "score": o["score"], "over": o["over"], "run_rate": o["run_rate"],
        "par": o["par"]["full_members"]["avg"], "par_n": o["par"]["full_members"]["n"], "par_since": o["par"]["full_members"]["since"],
        "par_rr": round(o["par"]["full_members"]["avg"] / o["over"], 2)} for o in ends.values()]

out = {"matchupStory": story, "lead": lead, "samplePar": par}
(DATA / "home.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, allow_nan=False), encoding="utf-8")
print("home.json: lead", lead)
