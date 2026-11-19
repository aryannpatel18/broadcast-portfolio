"""
Cricsheet csv2 ("Ashwin" format), every competition in competitions.py -> clean tables.

    python pipeline.py      (refresh.py runs this; it reads data/raw/<key>/, writes data/processed/)

Outputs (data/processed/)
  matches.parquet            one row per match, all competitions
  deliveries_<key>.parquet   one row per delivery, super overs EXCLUDED [RULE 5]
  super_overs.parquet        super-over deliveries only, all competitions
  players.parquet            player_id -> display name (latest name used anywhere) [RULE 7]
  summary.json               match counts, latest dates, "data through" (read by refresh.py)

The accuracy rules are copied from F:\\Portfolio\\cricket-portfolio\\data\\pipeline.py and
extended for Tests, ODIs and The Hundred. Each is tagged [RULE n] where it is applied.
The conventions follow the Laws of Cricket and ESPNcricinfo scorecards.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from competitions import COMPETITIONS  # noqa: E402

RAW = ROOT / "raw"
OUT = ROOT / "processed"

# [RULE 6] Dismissals NOT credited to the bowler.
NON_BOWLER_DISMISSALS = {
    "run out", "retired hurt", "retired out", "retired not out",
    "obstructing the field", "timed out", "handled the ball",
}
# Not wickets at all: the batter may come back, so they don't count in a team's total either.
NOT_A_WICKET = {"retired hurt", "retired not out"}

MULTI_DAY = {"Test", "MDM"}
UNRESOLVED = set()   # (comp, match_id, name) given a provisional id

# Phase boundaries by over (or 5-ball set for The Hundred), as written on scorecards (1-based).
PHASES = {
    "T20": [(1, 6, "powerplay"), (7, 15, "middle"), (16, 20, "death")],
    "ODI": [(1, 10, "powerplay"), (11, 40, "middle"), (41, 50, "death")],
    # The Hundred: 20 sets of 5 balls. Powerplay = first 25 balls = sets 1-5. "Death" = last 25 balls.
    "100": [(1, 5, "powerplay"), (6, 15, "middle"), (16, 20, "death")],
}


# --------------------------------------------------------------------------- #
# Loading
# --------------------------------------------------------------------------- #
def load_info(path: Path):
    """Parse one *_info.csv -> (match dict, [(name, registry id)])."""
    m = {"teams": [], "dates": [], "super_over_innings": []}
    reg = []
    with open(path, encoding="utf-8", newline="") as f:
        for parts in csv.reader(f):
            if not parts or parts[0] != "info":
                continue
            key, vals = parts[1], parts[2:]
            if key == "team":
                m["teams"].append(vals[0])
            elif key == "date":
                m["dates"].append(vals[0])          # Tests list every day played
            elif key == "registry":                 # info,registry,people,<name>,<id>
                reg.append((vals[1], vals[2]))
            elif key == "super_over":               # info,super_over,<innings number>
                m["super_over_innings"].append(int(vals[0]))
            elif key in ("target_runs", "target_overs"):   # info,target_runs,<value>
                m[key] = float(vals[-1])
            elif key in ("player", "players", "umpire", "reserve_umpire", "tv_umpire", "match_referee", "declared"):
                continue
            else:
                m.setdefault(key, vals[0] if vals else None)
    return m, reg


def load_competition(comp: dict):
    folder = RAW / comp["key"]
    info_files = sorted(folder.glob("*_info.csv"))
    if not info_files:
        raise SystemExit(f"No match files for {comp['key']} in {folder}. Run refresh.py first.")
    rows, reg = [], []
    for p in info_files:
        m, r = load_info(p)
        rows.append(m)
        mid = int(m["match_id"])
        reg.extend((mid, name, pid) for name, pid in r)
    matches = pd.DataFrame(rows)
    registry = pd.DataFrame(reg, columns=["match_id", "name", "player_id"]).drop_duplicates()
    ball_files = [p.with_name(p.name.replace("_info", "")) for p in info_files]
    dels = pd.concat((pd.read_csv(p, dtype={"ball": str}, low_memory=False) for p in ball_files),
                     ignore_index=True)
    return matches, registry, dels


# --------------------------------------------------------------------------- #
# Matches
# --------------------------------------------------------------------------- #
def build_matches(m: pd.DataFrame, comp: dict) -> pd.DataFrame:
    m = m.copy()
    for c in ["outcome", "method", "eliminator", "winner", "toss_winner"]:
        if c not in m:
            m[c] = None
    m["match_id"] = m["match_id"].astype(int)
    m["comp"] = comp["key"]
    m["comp_name"] = comp["name"]
    m["format"] = comp["format"]
    m["date"] = pd.to_datetime(m["dates"].str[0], format="%Y/%m/%d")       # start date
    m["end_date"] = pd.to_datetime(m["dates"].str[-1], format="%Y/%m/%d")
    m["season_raw"] = m["season"].astype(str)
    # Single-year leagues use match year (IPL 2007/08 -> 2008); others keep Cricsheet's label.
    m["season"] = m["date"].dt.year.astype(str) if comp["season"] == "year" else m["season_raw"]
    ren = comp.get("renames", {})
    m["team1"] = m["teams"].str[0].replace(ren)
    m["team2"] = m["teams"].str[1].replace(ren)
    for c in ["toss_winner", "winner", "eliminator"]:
        m[c] = m[c].replace(ren)
    m["outcome"] = m.get("outcome").fillna("result")          # result / draw / tie / no result
    for c in ["winner_runs", "winner_wickets", "winner_innings", "target_runs", "target_overs",
              "balls_per_over", "overs"]:
        m[c] = pd.to_numeric(m.get(c), errors="coerce")
    m["dl_method"] = m.get("method").fillna("")
    m["super_over_winner"] = m["eliminator"]
    m["match_winner"] = m["winner"].fillna(m["super_over_winner"])
    cols = ["match_id", "comp", "comp_name", "gender", "format", "match_type", "team_type", "event",
            "season", "season_raw", "date", "end_date", "match_number", "venue", "city",
            "team1", "team2", "toss_winner", "toss_decision", "outcome", "winner", "winner_runs",
            "winner_wickets", "winner_innings", "dl_method", "super_over_winner", "match_winner",
            "player_of_match", "target_runs", "target_overs", "balls_per_over", "overs",
            "super_over_innings"]
    for c in cols:
        if c not in m:
            m[c] = None
    return m[cols].sort_values(["date", "match_id"]).reset_index(drop=True)


# --------------------------------------------------------------------------- #
# Deliveries
# --------------------------------------------------------------------------- #
def build_deliveries(d: pd.DataFrame, matches: pd.DataFrame, registry: pd.DataFrame,
                     canon: dict, comp: dict) -> pd.DataFrame:
    d = d.copy()
    for c in ["runs_off_bat", "extras", "wides", "noballs", "byes", "legbyes", "penalty"]:
        d[c] = d[c].fillna(0).astype(int)

    # "ball" = "<over index from 0>.<delivery in over>". Read as TEXT so "0.10" (10th delivery
    # after extras) is not misread as 0.1. In The Hundred the "over" is a 5-ball set.
    ov, bl = d["ball"].str.split(".", expand=True).T.values
    d["over"] = ov.astype(int) + 1
    d["delivery_in_over"] = bl.astype(int)

    d = d.drop(columns=["season"]).merge(
        matches[["match_id", "match_type", "season", "date", "target_runs", "target_overs",
                 "balls_per_over"]], on="match_id", how="left", validate="many_to_one")
    assert d["match_type"].notna().all(), "deliveries with no matching info file"

    # [RULE 5] Super overs. In limited-overs csv2 data, super-over innings are numbered 3+.
    # NOT in Tests / multi-day matches, where innings 3 and 4 are normal innings.
    d["is_super_over"] = (d["innings"] > 2) & ~d["match_type"].isin(MULTI_DAY)

    # [RULE 4] Legal deliveries: not a wide and not a no-ball. Only these count toward overs,
    # and economy = bowler runs / legal balls * 6.
    d["is_wide"] = d["wides"] > 0
    d["is_noball"] = d["noballs"] > 0
    d["is_legal"] = ~(d["is_wide"] | d["is_noball"])

    # [RULE 1] Balls faced: wides are NOT balls faced; no-balls ARE (Law 17, ESPNcricinfo).
    d["ball_faced"] = ~d["is_wide"]

    # [RULE 2] Batter runs = runs off the bat only. Wides, byes, leg-byes, the no-ball
    # penalty and penalty runs are team extras, never batter runs.
    d["batter_runs"] = d["runs_off_bat"]

    # [RULE 3] Bowler runs conceded = off the bat + ALL wide runs + the no-ball penalty.
    # Byes, leg-byes and penalty runs are not charged to the bowler. In Cricsheet `noballs`
    # holds only the penalty; byes/leg-byes off a no-ball sit in byes/legbyes, so they stay out.
    d["bowler_runs"] = d["runs_off_bat"] + d["wides"] + d["noballs"]
    d["total_runs"] = d["runs_off_bat"] + d["extras"]
    d["is_four"] = (d["runs_off_bat"] == 4) & d.get("non_boundary", pd.Series(np.nan, index=d.index)).isna()
    d["is_six"] = d["runs_off_bat"] == 6

    # [RULE 6] Wickets. Rarely a ball records two dismissals (wicket_type + other_wicket_type).
    wt, owt = d["wicket_type"], d["other_wicket_type"]
    d["is_wicket"] = ((wt.notna() & ~wt.isin(NOT_A_WICKET)).astype(int)
                      + (owt.notna() & ~owt.isin(NOT_A_WICKET)).astype(int))
    d["is_bowler_wicket"] = ((wt.notna() & ~wt.isin(NON_BOWLER_DISMISSALS)).astype(int)
                             + (owt.notna() & ~owt.isin(NON_BOWLER_DISMISSALS)).astype(int))

    # [RULE 7] One player ID everywhere. Names are matched to ids WITHIN EACH MATCH (two
    # different players can share a scorecard name across matches), then every id gets one
    # display name: the name used in that player's most recent match in any competition.
    # A few ball files spell a player differently from that match's registry. Each known case
    # is listed with evidence in name_fixes.csv; anything new still stops the build.
    fixes = pd.read_csv(ROOT / "name_fixes.csv")
    fixes = fixes[fixes["comp"] == comp["key"]]
    if len(fixes):
        alias = registry.merge(fixes, left_on="name", right_on="squad_name")[["match_id", "ball_name", "player_id"]]
        alias = alias.rename(columns={"ball_name": "name"})
        known = set(zip(registry["match_id"], registry["name"]))
        alias = alias[[(a, b) not in known for a, b in zip(alias["match_id"], alias["name"])]]
        registry = pd.concat([registry, alias], ignore_index=True)
    reg = registry.set_index(["match_id", "name"])["player_id"]
    assert reg.index.is_unique, f"{comp['key']}: one name maps to two ids within a match"
    for col in ("striker", "non_striker", "bowler", "player_dismissed", "other_player_dismissed",
                "fielder_1", "fielder_2", "fielder_3"):
        if col not in d:
            continue
        d[col + "_raw"] = d[col]
        key = pd.MultiIndex.from_arrays([d["match_id"], d[col]])
        ids = pd.Series(reg.reindex(key).values, index=d.index)
        if col in ("striker", "non_striker", "bowler"):
            # Unresolved names (not in the match registry, not in name_fixes.csv) get a
            # provisional id of their own rather than a guessed identity. They are listed in
            # processed/unresolved_names.csv and printed on every refresh.
            miss = ids.isna()
            if miss.any():
                ids[miss] = "unreg:" + comp["key"] + ":" + d.loc[miss, col]
                for (mid, name) in d.loc[miss, ["match_id", col]].drop_duplicates().itertuples(index=False):
                    UNRESOLVED.add((comp["key"], int(mid), name))
        d[col + "_id"] = ids
        # Fielders can be substitutes outside the registry: keep their scorecard name.
        d[col] = ids.map(canon).astype(object).fillna(d[col].astype(object))

    ren = comp.get("renames", {})
    d["batting_team"] = d["batting_team"].replace(ren)
    d["bowling_team"] = d["bowling_team"].replace(ren)

    d = d.sort_values(["match_id", "innings", "over", "delivery_in_over"], kind="stable").reset_index(drop=True)

    # Phase (limited overs only; Tests have none).
    d["phase"] = None
    for lo, hi, name in PHASES.get(comp["format"], []):
        d.loc[d["over"].between(lo, hi) & ~d["is_super_over"], "phase"] = name

    # Running state before each ball (for live notes and chases).
    inn = ["match_id", "innings"]
    d["team_runs_before"] = d.groupby(inn)["total_runs"].cumsum() - d["total_runs"]
    d["team_wkts_before"] = d.groupby(inn)["is_wicket"].cumsum() - d["is_wicket"]
    d["legal_balls_before"] = d.groupby(inn)["is_legal"].cumsum() - d["is_legal"].astype(int)
    # Chase target from the match info, so D/L and reduced-overs targets are right.
    chase = (d["innings"] == 2) & ~d["match_type"].isin(MULTI_DAY)
    d["runs_required"] = np.where(chase, d["target_runs"] - d["team_runs_before"], np.nan)
    d["balls_remaining"] = np.where(chase, d["target_overs"] * d["balls_per_over"] - d["legal_balls_before"], np.nan)

    d = d.rename(columns={"striker": "batter", "striker_raw": "batter_raw", "striker_id": "batter_id"})
    return d.drop(columns=["target_runs", "target_overs"])


# --------------------------------------------------------------------------- #
# Checks: the build fails rather than writing bad data
# --------------------------------------------------------------------------- #
def sanity_checks(d: pd.DataFrame, matches: pd.DataFrame, comp: dict):
    k = comp["key"]
    parts = d["wides"] + d["noballs"] + d["byes"] + d["legbyes"] + d["penalty"]
    bad = d[parts != d["extras"]]
    assert bad.empty, f"{k}: extras components don't sum to extras in {bad.match_id.nunique()} matches"

    # Super overs found by RULE 5 must match the innings the info file lists as super overs.
    found = d[d["is_super_over"]].groupby("match_id")["innings"].apply(lambda s: sorted(set(s)))
    listed = matches.set_index("match_id")["super_over_innings"].map(sorted)
    listed = listed[listed.str.len() > 0]
    assert found.to_dict() == listed.to_dict(), f"{k}: super-over innings disagree with the info files"

    # Legal balls per over: one extra legal ball (umpire miscount) is warned about; more = bug.
    reg = d[~d["is_super_over"]]
    lb = reg.groupby(["match_id", "innings", "over"])["is_legal"].sum()
    bpo = reg.groupby(["match_id", "innings", "over"])["balls_per_over"].first()
    # Reviewed source anomalies (over_exceptions.csv) are allowed; any new one stops the build.
    exc = pd.read_csv(ROOT / "over_exceptions.csv")
    allowed = set(zip(exc["match_id"], exc["innings"], exc["over"]))
    too_long = [i for i in lb[lb > bpo + 1].index if i not in allowed]
    assert not too_long, f"{k}: overs with 2+ extra legal balls (parsing bug or new source anomaly): {too_long[:5]}"
    long_overs = int((lb == bpo + 1).sum())

    w = reg.groupby(["match_id", "innings"])["is_wicket"].sum()
    assert (w <= 10).all(), f"{k}: innings with more than 10 wickets: {list(w[w > 10].index)[:5]}"
    assert d["batter_id"].notna().all() and d["bowler_id"].notna().all(), f"{k}: missing player ids"
    note = f", {long_overs} overs with one extra legal ball (umpire miscounts, kept as played)" if long_overs else ""
    print(f"  {k:<10} {len(matches):>5} matches  {len(d):>9,} deliveries  checks passed{note}")


def main():
    OUT.mkdir(exist_ok=True)
    print("Reading match info...")
    loaded, all_matches, all_reg = {}, [], []
    for comp in COMPETITIONS:
        m_raw, reg, dels = load_competition(comp)
        matches = build_matches(m_raw, comp)
        loaded[comp["key"]] = (matches, reg, dels)
        all_matches.append(matches)
        all_reg.append(reg.merge(matches[["match_id", "date"]], on="match_id"))

    # [RULE 7] Display name = latest name used for that id in any competition.
    reg = pd.concat(all_reg, ignore_index=True)
    latest = reg.sort_values(["date", "match_id"]).groupby("player_id").agg(
        name=("name", "last"), latest_date=("date", "last"), n_matches=("match_id", "nunique"))
    canon = latest["name"].to_dict()
    latest.reset_index().to_parquet(OUT / "players.parquet", index=False)

    matches = pd.concat(all_matches, ignore_index=True)
    dup = matches["match_id"].duplicated(keep=False)
    assert not dup.any(), f"match ids in two competitions: {matches.loc[dup, ['match_id', 'comp']].values[:5]}"

    print("Building deliveries...")
    supers, summary = [], {"competitions": {}}
    for comp in COMPETITIONS:
        m, r, dels = loaded.pop(comp["key"])
        d = build_deliveries(dels, m, r, canon, comp)
        sanity_checks(d, m, comp)
        d[~d["is_super_over"]].to_parquet(OUT / f"deliveries_{comp['key']}.parquet", index=False)
        supers.append(d[d["is_super_over"]])
        summary["competitions"][comp["key"]] = {
            "name": comp["name"], "n_matches": len(m),
            "first_date": m["date"].min().strftime("%Y-%m-%d"),
            "latest_date": m["date"].max().strftime("%Y-%m-%d"),
            "matches": [{"match_id": int(x.match_id), "date": x.date.strftime("%Y-%m-%d"),
                         "team1": x.team1, "team2": x.team2} for x in m.itertuples()],
        }
        del d, dels

    pd.concat(supers, ignore_index=True).to_parquet(OUT / "super_overs.parquet", index=False)
    matches.to_parquet(OUT / "matches.parquet", index=False)
    summary["data_through"] = matches["date"].max().strftime("%Y-%m-%d")
    summary["n_matches"] = len(matches)
    summary["n_players"] = len(latest)
    un = pd.DataFrame(sorted(UNRESOLVED), columns=["comp", "match_id", "name"])
    un.to_csv(OUT / "unresolved_names.csv", index=False)
    summary["unresolved_names"] = sorted({f"{c}: {n}" for c, _, n in UNRESOLVED})
    if len(un):
        print(f"  NOTE: {un.name.nunique()} names had no registry id and got provisional ids "
              f"(see processed/unresolved_names.csv): {', '.join(summary['unresolved_names'])}")
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(f"  {len(matches):,} matches, {len(latest):,} players, data through {summary['data_through']}")


if __name__ == "__main__":
    main()
