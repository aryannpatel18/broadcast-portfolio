"""
Writes src/data/meta.json (data-through date, competition counts, ticker) and
src/data/sampleMatch.json (Home hero: the sample match, its top scorer and best bowler).
Every number comes from data/processed. Run via `node scripts/data.mjs`.
"""
import json
from pathlib import Path

import pandas as pd

SITE = Path(__file__).resolve().parents[1]
P = SITE.parent / "data" / "processed"
OUT = SITE / "src" / "data"
SAMPLE_MATCH = 1539436   # NZ v India, 5th T20I, Hamilton, 1 Nov 2026 (confirmed by Aryan)


def overs(balls, bpo):
    return f"{balls // bpo}" + (f".{balls % bpo}" if balls % bpo else "")


def result_text(r):
    if isinstance(r.winner, str):
        if pd.notna(r.winner_runs):
            return f"{r.winner} won by {int(r.winner_runs)} runs"
        if pd.notna(r.winner_wickets):
            return f"{r.winner} won by {int(r.winner_wickets)} wickets"
        if pd.notna(r.winner_innings):
            return f"{r.winner} won by an innings"
        return f"{r.winner} won"
    return r.outcome.capitalize()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    summary = json.loads((P / "summary.json").read_text(encoding="utf-8"))
    m = pd.read_parquet(P / "matches.parquet")

    latest = m.sort_values(["date", "match_id"]).tail(12).iloc[::-1]
    meta = {
        "dataThrough": summary["data_through"],
        "nMatches": summary["n_matches"],
        "nPlayers": summary["n_players"],
        "competitions": [{"key": k, "name": v["name"], "matches": v["n_matches"], "latest": v["latest_date"]}
                         for k, v in summary["competitions"].items()],
        "ticker": [{"date": r.date.strftime("%Y-%m-%d"), "comp": r.comp_name,
                    "teams": f"{r.team1} v {r.team2}", "result": result_text(r)} for r in latest.itertuples()],
    }
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")

    info = m.set_index("match_id").loc[SAMPLE_MATCH]
    d = pd.read_parquet(P / f"deliveries_{info['comp']}.parquet", filters=[("match_id", "==", SAMPLE_MATCH)])
    bpo = int(info["balls_per_over"])
    innings = []
    for i, g in d.groupby("innings"):
        innings.append({"team": g["batting_team"].iloc[0], "runs": int(g["total_runs"].sum()),
                        "wickets": int(g["is_wicket"].sum()), "overs": overs(int(g["is_legal"].sum()), bpo)})
    bat = d.groupby("batter").agg(runs=("batter_runs", "sum"), balls=("ball_faced", "sum"),
                                  team=("batting_team", "first")).sort_values(["runs", "balls"], ascending=[False, True])
    top = bat.iloc[0]
    bowl = d.groupby("bowler").agg(w=("is_bowler_wicket", "sum"), r=("bowler_runs", "sum"),
                                   lb=("is_legal", "sum"), team=("bowling_team", "first")).sort_values(["w", "r"], ascending=[False, True])
    best = bowl.iloc[0]
    sample = {
        "matchId": SAMPLE_MATCH,
        "label": (f"{int(info['match_number'])}{ {1: 'st', 2: 'nd', 3: 'rd'}.get(int(info['match_number']), 'th') } T20I"
                  if pd.notna(info["match_number"]) else info["event"]),
        "event": info["event"], "venue": info["venue"], "city": info["city"],
        "date": info["date"].strftime("%Y-%m-%d"), "result": result_text(info),
        "innings": innings,
        "topScorer": {"name": bat.index[0], "team": top["team"], "runs": int(top["runs"]), "balls": int(top["balls"]),
                      "sr": round(100 * top["runs"] / top["balls"], 2)},
        "bestBowler": {"name": bowl.index[0], "team": best["team"], "wickets": int(best["w"]), "runs": int(best["r"]),
                       "overs": overs(int(best["lb"]), bpo)},
    }
    (OUT / "sampleMatch.json").write_text(json.dumps(sample, indent=1), encoding="utf-8")
    print(f"  meta.json (data through {meta['dataThrough']}), sampleMatch.json ({sample['event']})")


if __name__ == "__main__":
    main()
