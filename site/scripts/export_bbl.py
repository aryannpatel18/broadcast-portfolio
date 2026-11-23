"""
BBL|16 preview for /bbl, from analysis/bbl_preview/outputs (run analysis.py, swingers.py and extra.py first).
Writes src/data/bbl.json. Every number from those outputs; BBL phases only (packs/bbl.py).
"""
import json
import sys
from pathlib import Path

import pandas as pd

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.path.insert(0, str(ROOT))
from packs.data import player_names  # noqa: E402

A = ROOT / "analysis" / "bbl_preview" / "outputs"
if not (A / "squad_status.csv").exists():
    print("  bbl: analysis outputs missing, skipped")
    raise SystemExit(0)
S = json.loads((A / "summary.json").read_text(encoding="utf-8"))
names = player_names()
SQ = pd.read_csv(A / "squad_status.csv").set_index("pid")
NOT = "not in a current squad"


def squad(pid):
    t = SQ.bbl16_team.get(pid) if pid in SQ.index else None
    return t if isinstance(t, str) else NOT


def r2(x, n=2):
    return None if pd.isna(x) else round(float(x), n)


T = pd.read_csv(A / "teams.csv")
ST = pd.read_csv(A / "surge_teams.csv").set_index("team")
teams = []
for r in T.itertuples():
    ph = {}
    for p in ("powerplay", "surge", "middle", "death"):
        ph[p] = {"bat": r2(getattr(r, f"bat_{p}_rpo", None)), "bowl": r2(getattr(r, f"bowl_{p}_rpo", None)),
                 "batBalls": int(getattr(r, f"bat_{p}_balls", 0) or 0), "bowlBalls": int(getattr(r, f"bowl_{p}_balls", 0) or 0)}
    s = ST.loc[r.team] if r.team in ST.index else None
    teams.append({"team": r.team, "played": int(r.played), "won": int(r.won), "lost": int(r.lost), "nr": int(r.no_result),
                  "champion": bool(r.champion), "batFirst": [int(r.bat_first_won), int(r.bat_first_played)], "chase": [int(r.chase_won), int(r.chase_played)],
                  "batFirst3": [int(r.bf3_won), int(r.bf3_played)], "chase3": [int(r.ch3_won), int(r.ch3_played)], "phases": ph,
                  "home": r.home, "homeRecord": [int(r.home_won), int(r.home_played)], "homeMatches": int(r.home_matches_all),
                  "homeFirstInns": r2(r.home_avg_first_inns, 1), "homeBatFirst": [int(r.home_bat_first_won), int(r.home_results)],
                  "surge": None if s is None else {"runs": r2(s.surge_runs, 1), "wkts": r2(s.surge_w), "start": r2(s.start, 0), "n": int(s.innings),
                                                   "runsLast": r2(s.surge_runs_last, 1), "startLast": r2(s.start_last, 0)},
                  "streak": S["streaks"].get(r.team), "titles": S["titles"].get(r.team, {}).get("titles", [])})

W = pd.read_csv(A / "surge_window.csv")
TM = pd.read_csv(A / "surge_timing.csv")
RO = pd.read_csv(A / "swingers" / "roles.csv")
sys.path.insert(0, str(SITE / "scripts"))
import hub_common as H  # noqa: E402
ST = H.player_stats("bbl", S["recent_seasons"])
swing = {}
for per in RO.period.unique():
    for role in ("bat", "bowl"):
        t = RO[(RO.period == per) & (RO.role == role)].sort_values("adj", ascending=False)
        rows = [{"name": names.get(x.pid, x.pid), "teamThen": x.team, "bbl16": squad(x.pid), "role": x.main_role, "matches": int(x.matches),
                 "adj": r2(x.adj), "margin": r2(x.adj_margin), "verdict": x.adj_verdict, "nums": H.nums(ST, x.pid, role)} for x in t.itertuples()]
        swing[f"{per}|{role}"] = {"n": len(rows), "squad": [x for x in rows if x["bbl16"] != NOT][:8], "out": [x for x in rows if x["bbl16"] == NOT][:4]}
DB = pd.read_csv(A / "death_bowlers.csv")
death = [{"name": r.name, "teamThen": r.team, "bbl16": squad(r.bowler_id), "balls": int(r.balls), "econ": r2(r.econ), "wpo": r2(r.wpo),
          "saved": r2(r.runs_saved_per_over), "nums": H.nums(ST, r.bowler_id, "bowl")} for r in DB.itertuples()]
BD = pd.read_csv(A / "boundary_denial.csv")
denial = [{"name": r.name, "teamThen": r.team, "bbl16": squad(r.bowler_id), "balls": int(r.balls), "pct": r2(r.boundary_pct, 1),
           "expected": r2(r.expected_pct, 1), "denied": r2(r.denied_per_100, 1), "margin": r2(1.96 * r.se, 1), "nums": H.nums(ST, r.bowler_id, "bowl")} for r in BD.head(12).itertuples()]
OV = pd.read_csv(A / "overseas_other_leagues.csv")
LAB = {"ipl": "IPL", "sa20": "SA20", "ilt20": "ILT20", "cpl": "CPL", "mlc": "MLC", "t20i_m": "T20Is"}
overseas = []
for (pid, nm, team, country), g in OV.groupby(["pid", "name", "bbl_team", "country"]):
    recs = []
    for r in g.itertuples():
        if pd.notna(r.runs) and r.balls_faced >= 30:
            recs.append({"comp": LAB[r.comp], "kind": "bat", "runs": int(r.runs), "sr": r2(100 * r.runs / r.balls_faced, 0), "balls": int(r.balls_faced)})
        if pd.notna(r.wkts) and r.balls_bowled >= 60:
            recs.append({"comp": LAB[r.comp], "kind": "bowl", "wkts": int(r.wkts), "econ": r2(6 * r.runs_conceded / r.balls_bowled, 1), "balls": int(r.balls_bowled)})
    if recs:
        overseas.append({"name": nm, "teamThen": team, "bbl16": squad(pid), "country": country, "records": recs})
overseas.sort(key=lambda x: (x["bbl16"] == NOT, x["bbl16"], x["name"]))
V = pd.read_csv(A / "venues.csv")
CH = json.loads((A / "chepauk.json").read_text(encoding="utf-8"))
CHP = pd.read_csv(A / "chepauk_players.csv")
COV = pd.read_csv(A / "coverage_by_season.csv")
out = {
    "dataThrough": S["data_through"], "lastSeason": S["last_season"], "recent": S["recent_seasons"], "champion": S["champion"],
    "leagueRpo": S["league_rpo"], "deathLeagueRpo": S["death_league_rpo"],
    "surge": {"window": [{"rel": int(r.rel), "runs": r2(r.runs), "wkts": r2(r.wkts, 3), "overs": int(r.overs)} for r in W.itertuples()],
              "timing": [{"when": r.when, "innings": int(r.innings), "rpo": r2(r.surge_rpo), "wkts": r2(r.surge_w), "at10": r2(r.at10, 1), "from11": r2(r.from11, 1)} for r in TM.itertuples()],
              "byInnings": S["surge"]["by_innings"], "starts": S["surge"]["start_counts"], "innings": S["surge"]["innings"],
              "unrecordedPct": S["surge"]["unrecorded_innings_pct"]},
    "teams": teams, "swing": swing, "death": death, "denial": denial, "overseas": overseas,
    "derbies": S["derbies"], "venues": V.to_dict("records"),
    "chepauk": {**CH, "players": CHP.to_dict("records")},
    "coverage": COV[COV.season >= "2020/21"].to_dict("records"),
    "match1": "2026-12-12-melbourne-renegades-v-perth-scorchers-match-1",
    "rules": [
        {"rule": "Opening powerplay: overs 1-4", "status": "current for 2026-27", "url": "https://www.cricket.com.au/news/4568917/"},
        {"rule": "Power Surge: two overs, two fielders outside the circle", "status": "current for 2026-27", "url": "https://www.cricket.com.au/news/4568917/"},
        {"rule": "Surge called by the batting side from the 11th over", "status": "2020 introduction; not restated in 2026", "url": "https://www.cricket.com.au/news/3305336/power-surges-bash-boosts-new-bbl-rules-revealed"},
        {"rule": "84-minute innings timer; if it runs out, powerplay field restrictions for the rest of the innings", "status": "current for 2026-27", "url": "https://www.cricket.com.au/news/4568917/"},
        {"rule": "Whether the surge must be taken by a set over", "status": "not found in an official source", "url": None},
    ],
    "squadsSource": "https://www.cricket.com.au/news/4440305/every-squad-updated-lists-big-bash-2026-27-bbl16-ins-and-outs-player-movement-strikers-heat-hurricanes-renegades-stars-scorchers-sixers-thunder",
}
# ---- season hub (23 Nov): fixtures, squads, key players, venue cards, team colours (scripts/hub_common.py)
span = f"{S['recent_seasons'][0]}-{S['recent_seasons'][-1]}"
out["span"] = span
out["fixtures"] = H.fixtures("bbl", "BBL|16")
SQ16 = pd.read_csv(ROOT / "data" / "bbl16_squads.csv")
out["squads"] = {t: g.player.tolist() for t, g in SQ16.groupby("team")}
out["colours"] = H.colours("bbl")
inpids = SQ.reset_index().groupby("bbl16_team").pid.apply(list).to_dict()
out["keyPlayers"] = H.key_players(inpids, None, RO[RO.period == span], ST, names, span)
out["venueCards"] = H.venue_cards("bbl", S["recent_seasons"], label=f"BBL {span}")
hosts = {f["venue"] for f in out["fixtures"]}
for v in out["venueCards"]:
    v["host"] = v["venue"] in hosts  # hosts a BBL|16 fixture (fixtures.csv venue = grounds.csv key)
missing = hosts - {v["venue"] for v in out["venueCards"]} - {"TBD", "MA Chidambaram Stadium"}
out["noCard"] = sorted(missing)
if missing:
    print("  bbl: BBL|16 grounds with no BBL match in the span:", sorted(missing))
(SITE / "src" / "data" / "bbl.json").write_text(json.dumps(out, ensure_ascii=False, default=str), encoding="utf-8")
print(f"  bbl.json: {len(teams)} teams, {len(death)} death bowlers, {len(overseas)} overseas")
