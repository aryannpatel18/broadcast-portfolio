"""
Selection-bias check (Aryan, 21 Nov): do spinners and part-timers bowl their death overs in soft moments?
Death overs (16-20) actually bowled, IPL and men's full-member T20Is, 2023-26, grouped by who bowled them:
  pace regular  = pace, 25%+ of his balls at the death and 60+ death balls (passes the role rules)
  spinner       = spin
  part-timer    = pace, fewer than 60 death balls or under 25% of his balls at the death
and compared on the situation at the start of the over (all measured before the ball is bowled):
  batters' quality = the two batters' death-overs runs per ball over the league average (1.00 = average)
  new batter on strike or at the other end (0-5 balls faced), wickets down, and in chases the required rate
plus expected v actual runs for the over. Writes outputs/bias.csv and prints a table.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

O = Path(__file__).parent / "outputs"
X = pd.read_parquet(O / "options.parquet")
C = pd.read_parquet(O / "calls.parquet")[["comp", "match_id", "innings", "over", "runs", "wkts", "actual_bowl_swing"]]
x = X[X.is_actual & (X.phase == "death")].merge(C, on=["comp", "match_id", "innings", "over"], how="left")
x["group"] = np.where(x.kind == "spin", "spinner",
                      np.where((x.kind == "pace") & (x.phase_balls >= 60) & (x.phase_share >= 0.25), "pace regular",
                               np.where(x.kind == "pace", "part-timer (pace)", "type unknown")))
x["bat_quality"] = (x.q1 + x.q2) / 2
x["new_batter"] = (x.set1.str.startswith("new") | x.set2.str.startswith("new"))
x["rrr"] = np.where(x.innings == 2, 6 * (x.target - x.s) / x.b.clip(lower=1), np.nan)
rows = []
for (comp, grp), g in x.groupby(["comp", "group"]):
    rows.append({"comp": comp, "group": grp, "overs": len(g), "bat_quality": g.bat_quality.mean(), "new_batter_pct": 100 * g.new_batter.mean(),
                 "wkts_down": g.w.mean(), "chase_rrr_median": g.rrr.median(), "chase_rrr_under_10_pct": 100 * (g.rrr < 10).sum() / max((g.innings == 2).sum(), 1), "chase_share_pct": 100 * (g.innings == 2).mean(),
                 "exp_runs": g.exp_runs.mean(), "runs": g.runs.mean(), "exp_wkts": g.exp_wkts.mean(), "wkts": g.wkts.mean()})
B = pd.DataFrame(rows).round(2)
B.to_csv(O / "bias.csv", index=False)
print(B.to_string())
