"""
Which bowlers need a type for pace v spin to cover 90%+ of balls in every upcoming pack?
Looks at the balls each fixture team faced in its last 10 matches (what the pace v spin section uses) and lists
bowlers with no high-confidence type, biggest share first.

    data\\.venv\\Scripts\\python analysis\\coverage\\type_needs.py   -> outputs/type_needs.csv
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from packs.data import bowler_types, deliveries, matches, player_names, team_matches  # noqa: E402

f = pd.read_csv(ROOT / "data" / "fixtures.csv")
f = f[(f.team1 != "TBD") & (f.date >= "2026-11-20")]
bt = bowler_types()
nm = player_names()
need, cover = {}, []
for (comp, team), _ in pd.concat([f[["competition", "team1"]].rename(columns={"team1": "team"}),
                                  f[["competition", "team2"]].rename(columns={"team2": "team"})]).groupby(["competition", "team"]):
    m = matches()
    m = m[m.comp == comp].sort_values(["date", "match_id"])
    ids = team_matches(m, team).tail(10).match_id
    d = deliveries(comp)
    x = d[d.match_id.isin(ids) & (d.batting_team == team) & d.ball_faced]
    known = x.bowler_id.map(bt).notna()
    cover.append({"comp": comp, "team": team, "balls": len(x), "known_share": round(known.mean(), 3) if len(x) else None})
    for pid, n in x[~known].bowler_id.value_counts().items():
        k = (pid, comp)
        need.setdefault(pid, {"player_id": pid, "name": nm.get(pid, pid), "comps": set(), "teams": set(), "balls": 0})
        need[pid]["comps"].add(comp)
        need[pid]["teams"].add(x[x.bowler_id == pid].bowling_team.iloc[0])
        need[pid]["balls"] += int(n)
c = pd.DataFrame(cover).sort_values("known_share")
out = pd.DataFrame([{**v, "comps": ",".join(sorted(v["comps"])), "teams": ",".join(sorted(v["teams"]))} for v in need.values()])
out = out.sort_values("balls", ascending=False)
(Path(__file__).parent / "outputs").mkdir(exist_ok=True)
out.to_csv(Path(__file__).parent / "outputs" / "type_needs.csv", index=False)
print(f"{len(c)} team-competitions; below 90% known: {(c.known_share < 0.9).sum()}; bowlers without a type: {len(out)}")
print(c.head(15).to_string(index=False))
