"""Tables for findings.md from outputs/ (run analysis.py first). Writes outputs/tables.md and outputs/surprises.csv."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1]))
from packs.display import full_name  # noqa: E402

O = HERE / "outputs"
pt = pd.read_csv(O / "players.csv")
rw = pd.read_csv(O / "runs_wickets.csv")
cal = pd.read_csv(O / "calibration.csv")
tp = pd.read_csv(O / "turning_points.csv")
summ = json.loads((O / "summary.json").read_text(encoding="utf-8"))
LAB = {"t20i_m_full": "Men's T20Is between full members", "ipl": "IPL", "wpl": "WPL", "t20i_w_full": "Women's T20Is between full members",
       "t20i_m": "Men's T20Is, all teams", "t20i_w": "Women's T20Is, all teams"}
pt.to_csv(O / "players_with_full_member_view.csv", index=False)
pt["name"] = pt.player.map(full_name)
pt = pt.merge(rw, on=["pid", "comp", "period"], how="left")
md = []


def f(x, d=2):
    return f"{x:+.{d}f}"


def tab(t, role):
    stat = "runs" if role == "bat" else "wickets"
    lines = ["| # | Player | Team | Matches | Total swing (wins) | Per match | " + stat.capitalize() + " |", "|---|---|---|---|---|---|---|"]
    for i, r in enumerate(t.itertuples(), 1):
        lines.append(f"| {i} | {r.name} | {r.team} | {r.matches} | {f(r.total_wins)} ± {r.total_margin:.2f} | {f(r.per_match, 3)} ± {r.per_match_margin:.3f} | {int(r[ t.columns.get_loc(stat) + 1 ]) if pd.notna(getattr(r, stat)) else '–'} |")
    return "\n".join(lines)


sur = []
for comp, lab in LAB.items():
    md.append(f"\n### {lab}\n")
    s = summ["comps"][comp]
    if comp.endswith("_full"):
        md.append("Same win chances as the all-teams table; only matches where both sides are full members count.\n")
    md.append(f"Matches scored: {s['matches_in_tables']} of {s['scored_matches']} (since 2023; {s['left_out_thin']} left out: too few similar past matches). "
              f"Look-up history: {', '.join(s['history'])}.\n")
    for per in ("2023-26", "2026"):
        for role, rl in (("bat", "Batters"), ("bowl", "Bowlers")):
            t = pt[(pt.comp == comp) & (pt.period == per) & (pt.role == role)].sort_values("total_wins", ascending=False)
            if t.empty:
                continue
            mn = int(t.min_matches.iloc[0])
            md.append(f"\n**{rl}, {per}** (minimum {mn} matches; {len(t)} qualify). Best 10:\n\n{tab(t.head(10), role)}\n")
            md.append(f"\nWorst 10:\n\n{tab(t.tail(10).iloc[::-1], role)}\n")
            stat = "runs" if role == "bat" else "wickets"
            t = t.assign(swing_rank=t.total_wins.rank(ascending=False), stat_rank=t[stat].rank(ascending=False))
            rho = t[["total_wins", stat]].corr(method="spearman").iloc[0, 1]
            md.append(f"\nRank agreement with {stat} (Spearman): {rho:.2f}.\n")
            t["gap"] = t.stat_rank - t.swing_rank
            for _, r in pd.concat([t.nlargest(3, "gap"), t.nsmallest(3, "gap")]).iterrows():
                sur.append({"comp": lab, "period": per, "role": role, "player": r["name"], "team": r.team, "matches": r.matches,
                            "total_wins": round(r.total_wins, 2), "swing_rank": int(r.swing_rank), stat + "_rank": int(r.stat_rank),
                            stat: r[stat], "n_qualified": len(t)})
pd.DataFrame(sur).to_csv(O / "surprises.csv", index=False)
(O / "tables.md").write_text("\n".join(md), encoding="utf-8")
print("ok")
