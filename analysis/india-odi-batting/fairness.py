"""Part A fairness check: TOP FIRES innings (top 3 made 150+), positions 4-7.
Writes output/middle-order/part0_fairness.json. Run with -I.
"""
import json, runpy
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ns = runpy.run_path(str(HERE / "middle_order.py"))
D, G, info, TEAMS = ns["D"], ns["G"], ns["info"], ns["TEAMS"]
rows = []
for t in TEAMS:
    rs = [r for r in D if r["team"] == t and r["group"].startswith("TOP FIRES")]
    ent = []
    for r in rs:
        g = G[(r["match_id"], r["inn"])]
        later = set(json.loads(info.loc[(r["match_id"], r["inn"])].order)[3:])
        hit = g[g.batter.isin(later) | g.non_striker.isin(later)]
        # overs remaining when #4 came in; innings where no #4 batted count as 0 remaining
        done = int(hit.iloc[0].legal_n - hit.iloc[0].legal) if len(hit) else int(g.legal.sum())
        ent.append((300 - done) / 6)
    b = [r["block 4-7"] for r in rs]
    R_, B_, O_ = sum(x["runs"] for x in b), sum(x["balls"] for x in b), sum(x["outs"] for x in b)
    rows.append(dict(team=t, n=len(rs), balls_per_inns=round(B_ / len(rs), 1), overs_left_at_entry=round(np.mean(ent), 1),
                     runs_per_100=round(R_ / B_ * 100, 1), balls_per_dismissal=round(B_ / O_, 1) if O_ else None,
                     no_4_batted=sum(1 for r in rs if not r["block 4-7"]["batted"]), small=len(rs) < 5))
T = pd.DataFrame(rows)
others = T[T.team != "India"]
avg_balls = others.balls_per_inns.mean()
ind = T[T.team == "India"].iloc[0]
gap = float(round((1 - ind.balls_per_inns / avg_balls) * 100, 1))
ranks = {}
for c in ["balls_per_inns", "overs_left_at_entry", "runs_per_100", "balls_per_dismissal"]:
    l = T.dropna(subset=[c]).sort_values(c, ascending=False).team.tolist()
    ranks[c] = (l.index("India") + 1, len(l))
print(T.to_string(index=False))
print("comparison average balls per innings:", round(avg_balls, 1), "| India gap %:", gap)
print("India ranks (1 = highest):", ranks)
json.dump(dict(table=rows, comparison_avg_balls=round(avg_balls, 1), india_balls_gap_pct=gap, india_rank=ranks,
               stop=bool(gap >= 15), second_panel=bool(10 <= gap < 15)),
          open(HERE / "output" / "middle-order" / "part0_fairness.json", "w"), indent=1)
