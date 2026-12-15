"""Read Cricsheet men's ODI JSON (analysis/data/odis_male_json) -> output/balls.parquet + output/innings.parquet.

Window: 1 Jan 2025 - 13 Dec 2026. Run with -I:  data\\.venv\\Scripts\\python -I analysis\\india-odi-batting\\load.py
Rules: legal ball = not a wide and not a no-ball (for overs / run rate / 30-ball windows);
batter runs = runs.batter; team runs = runs.total; retired hurt / retired not out are not wickets;
super overs (innings flagged super_over) left out. Batting position = order of first appearance as
striker or non-striker in the innings.
"""
import json, sys
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "data" / "odis_male_json"
OUT = HERE / "output"
OUT.mkdir(exist_ok=True)
START, END = "2025-01-01", "2026-12-12"   # fixed window for the story: Vizag (13 Dec 2026) is checked separately, check_vizag.py
NOT_WICKET = {"retired hurt", "retired not out"}

balls, inns, skipped = [], [], []
for f in sorted(SRC.glob("*.json")):
    m = json.loads(f.read_text(encoding="utf-8"))
    info = m["info"]
    date = info["dates"][0]
    if not (START <= date <= END):
        continue
    mid = f.stem
    teams = info["teams"]
    outc = info.get("outcome", {})
    winner = outc.get("winner")
    result = outc.get("result")  # 'no result' / 'tie' / 'draw'
    sched = info.get("overs", 50)
    reg = [i for i in m.get("innings", []) if not i.get("super_over")]
    for n, inn in enumerate(reg, 1):
        bat = inn["team"]
        opp = [t for t in teams if t != bat][0]
        tgt = inn.get("target", {})
        order, total, wk, legal = [], 0, 0, 0
        for ov in inn.get("overs", []):
            for d in ov["deliveries"]:
                for p in (d["batter"], d["non_striker"]):
                    if p not in order:
                        order.append(p)
                ex = d.get("extras", {})
                is_legal = not ("wides" in ex or "noballs" in ex)
                w = [x for x in d.get("wickets", []) if x["kind"] not in NOT_WICKET]
                total += d["runs"]["total"]
                wk += len(w)
                legal += is_legal
                balls.append(dict(
                    match_id=mid, date=date, inn=n, bat=bat, opp=opp, over=ov["over"] + 1,
                    batter=d["batter"], non_striker=d["non_striker"],
                    bat_runs=d["runs"]["batter"], runs=d["runs"]["total"], legal=is_legal,
                    wides="wides" in ex, noball="noballs" in ex,
                    four=d["runs"]["batter"] == 4 and not d["runs"].get("non_boundary"),
                    six=d["runs"]["batter"] == 6 and not d["runs"].get("non_boundary"),
                    out=";".join(x["player_out"] for x in w), kind=";".join(x["kind"] for x in w),
                    retired=";".join(x["player_out"] for x in d.get("wickets", []) if x["kind"] in NOT_WICKET),
                    score=total, wkts=wk, legal_n=legal))
        inns.append(dict(match_id=mid, date=date, inn=n, bat=bat, opp=opp, venue=info.get("venue"),
                         city=info.get("city"), winner=winner, result=result, sched_overs=sched,
                         target_runs=tgt.get("runs"), target_overs=tgt.get("overs"),
                         total=total, wkts=wk, legal_balls=legal, order=json.dumps(order),
                         event=info.get("event", {}).get("name"), match_no=info.get("event", {}).get("match_number")))

b = pd.DataFrame(balls); i = pd.DataFrame(inns)
b.to_parquet(OUT / "balls.parquet"); i.to_parquet(OUT / "innings.parquet")
print(f"matches {i.match_id.nunique()}  innings {len(i)}  balls {len(b)}  dates {i.date.min()}..{i.date.max()}")
names = sorted(set(b.batter) | set(b.non_striker))
for key in ("Rohit", "Kohli", "Gill"):
    print(key, "->", [n for n in names if key in n])
ind = i[i.bat == "India"].sort_values("date")
print("latest India ODIs:"); print(ind.tail(4)[["date", "opp", "venue", "total", "winner", "result"]].to_string())
vz = i[(i.date == "2026-12-13")]
print("13 Dec 2026 matches in data:", vz[["bat", "opp", "venue"]].to_dict("records") or "NONE")
