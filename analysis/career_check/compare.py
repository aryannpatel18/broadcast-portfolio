"""
Compares Cricsheet career totals with the official totals in data/career_totals.csv, both counted up to the
official row's as-of date, so a difference means matches missing from Cricsheet (or a source error).

    ../../data/.venv/Scripts/python compare.py   -> outputs/differences.csv
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "data" / "processed"
COMP = {"ODI": "odi_m", "Test": "test_m", "T20I": "t20i_m"}

ct = pd.read_csv(ROOT / "data" / "career_totals.csv")
names = pd.read_parquet(P / "players.parquet")
rows = []
for fmt, g in ct.groupby("format"):
    d = pd.read_parquet(P / f"deliveries_{COMP[fmt]}.parquet",
                        columns=["match_id", "date", "batter", "non_striker", "bowler", "batter_runs", "is_bowler_wicket"])
    for r in g.itertuples():
        x = d[d.date <= pd.Timestamp(r.as_of)]
        mids = set(x.loc[(x.batter == r.player) | (x.bowler == r.player) | (x.non_striker == r.player), "match_id"])
        runs = int(x.loc[x.batter == r.player, "batter_runs"].sum())
        wk = int(x.loc[x.bowler == r.player, "is_bowler_wicket"].sum())
        rows.append({"player": r.player, "format": fmt, "as_of": r.as_of,
                     "official_matches": r.matches, "data_matches_batted_or_bowled": len(mids),
                     "official_runs": r.runs, "data_runs": runs,
                     "runs_diff": runs - r.runs if pd.notna(r.runs) else None,
                     "official_wkts": r.wickets, "data_wkts": wk,
                     "wkts_diff": wk - r.wickets if pd.notna(r.wickets) else None})
out = pd.DataFrame(rows)
(Path(__file__).parent / "outputs").mkdir(exist_ok=True)
out.to_csv(Path(__file__).parent / "outputs" / "differences.csv", index=False)
diff = out[(out.runs_diff.fillna(0) != 0) | (out.wkts_diff.fillna(0) != 0)]
print(f"{len(out)} player-format rows; {len(diff)} differ; {len(out) - len(diff)} match exactly.\n")
print(diff[["player", "format", "as_of", "official_runs", "data_runs", "runs_diff", "official_wkts", "data_wkts", "wkts_diff",
            "official_matches", "data_matches_batted_or_bowled"]].sort_values("runs_diff").to_string(index=False))
