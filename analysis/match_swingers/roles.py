"""
Role-adjusted swing (run after analysis.py). Writes outputs/roles.csv and outputs/verdict_changes.csv.

Plain words:
- Bowlers: each ball a bowler bowls is compared with what the average bowler gets from a ball in the same phase
  (powerplay overs 1-6, middle 7-15, death 16-20) in that competition and period. A bowler who bowls mostly at the death
  is measured against death bowlers' average, not against everyone.
- Batters: each ball faced is compared with the average for batters at the same batting position that innings
  (opener 1-2, top order 3, middle order 4-5, finisher 6+). A player's role = where he batted most often.
- Role-adjusted total = actual swing minus that expected swing, per match, added up. Error margin as before
  (95%, from the spread of the per-match differences).
- Verdict: "clearly positive" / "clearly negative" only when the total is beyond its margin; otherwise "within margin".
"""
from pathlib import Path

import numpy as np
import pandas as pd

O = Path(__file__).parent / "outputs"
cr = pd.read_parquet(O / "credits.parquet")
PERIODS = {"2023-26": ("2023-01-01", "2026-12-31"), "2026": ("2026-01-01", "2026-12-31")}
PHASE = lambda o: np.where(o <= 6, "powerplay", np.where(o <= 15, "middle", "death"))
SLOT = lambda p: np.where(p <= 2, "opener", np.where(p == 3, "top order", np.where(p <= 5, "middle order", "finisher")))


def mins(comp, per):
    if comp == "wpl":
        return 10 if per == "2023-26" else 5
    return 15 if per == "2023-26" else 8


def verdict(total, margin):
    return np.where(total - margin > 0, "clearly positive", np.where(total + margin < 0, "clearly negative", "within margin"))


rows = []
for comp in cr.comp.unique():
    for per, (a, b) in PERIODS.items():
        z = cr[(cr.comp == comp) & (cr.date >= a) & (cr.date <= b)].copy()
        for role in ("bat", "bowl"):
            x = z[z.role == role].copy()
            x["group"] = PHASE(x.over) if role == "bowl" else SLOT(x.pos.fillna(11))
            avg = x.groupby("group").v.mean()
            x["exp"] = x.group.map(avg)
            pm = x.groupby(["pid", "match_id"]).agg(v=("v", "sum"), e=("exp", "sum")).reset_index()
            pm["adj"] = pm.v - pm.e
            g = pm.groupby("pid").agg(matches=("match_id", "nunique"), total=("v", "sum"), sd=("v", "std"),
                                      adj=("adj", "sum"), adj_sd=("adj", "std"))
            g = g[g.matches >= mins(comp, per)]
            g["margin"] = 1.96 * g.sd * np.sqrt(g.matches)
            g["adj_margin"] = 1.96 * g.adj_sd * np.sqrt(g.matches)
            g["verdict"] = verdict(g.total, g.margin)
            g["adj_verdict"] = verdict(g.adj, g.adj_margin)
            mix = pd.crosstab(x.pid, x.group, normalize="index")
            g = g.join(mix.add_prefix("share_"))
            if role == "bat":
                inn = x.drop_duplicates(["pid", "match_id"])
                g["main_role"] = inn.groupby("pid").group.agg(lambda s: s.mode().iloc[0])
            else:
                g["main_role"] = mix.idxmax(axis=1).map(lambda p: f"mostly {p}")
            g["team"] = x.groupby("pid").team.agg(lambda s: s.mode().iloc[0])
            g["balls"] = x.groupby("pid").size()
            rows.append(g.reset_index().assign(comp=comp, period=per, role=role, min_matches=mins(comp, per)))
r = pd.concat(rows)
r.to_csv(O / "roles.csv", index=False)
ch = r[r.verdict != r.adj_verdict]
ch.to_csv(O / "verdict_changes.csv", index=False)
print(len(r), "player rows;", len(ch), "change verdict after role adjustment")
print(ch.groupby(["comp", "period", "role"]).size())
