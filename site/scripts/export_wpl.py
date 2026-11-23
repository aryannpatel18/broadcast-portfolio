"""
WPL 2027 preview for /wpl, from analysis/wpl_preview/outputs (run analysis.py first; Match Swingers outputs feed it).
Writes src/data/wpl.json. Every number from those outputs or packs.data; WPL and men's IPL are only ever shown side by side.
Season facts (dates, hosts, Match 1) are official announcements, each with its source URL.
"""
import json
import sys
from pathlib import Path

import pandas as pd

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.path.insert(0, str(ROOT))
from packs.data import matches  # noqa: E402

A = ROOT / "analysis" / "wpl_preview" / "outputs"
if not (A / "summary.json").exists():
    print("  wpl: analysis outputs missing, skipped")
    raise SystemExit(0)
S = json.loads((A / "summary.json").read_text(encoding="utf-8"))
LAST = S["last_season"]
SEAS = S["seasons"]
SPAN = f"{SEAS[0]}-{SEAS[-1][2:]}"


def r2(x, n=2):
    return None if x is None or pd.isna(x) else round(float(x), n)


def i0(x):
    return None if x is None or pd.isna(x) else int(x)


def frac(s):
    a, b = s.split("/")
    return [int(a), int(b)]


URL = {
    "dates": "https://www.wplt20.com/news/article/tata-wpl-2027-season-and-player-auction-dates-announced",
    "hosts": "https://www.wplt20.com/news/article/tata-wpl-2027-vadodara-and-mumbai-to-host-fifth-edition",
    "wankhede": "https://www.wplt20.com/news/article/wankhede-stadium-to-host-mumbai-leg-of-tata-womens-premier-league-2027",
    "retentions": "https://www.wplt20.com/news/article/tata-wpl-2027-player-retention-list-announced",
    "auction": "https://www.wplt20.com/auction/2027",
    "squads": "https://www.wplt20.com/cms/files/vnnp2s7xqnss/11URzu4iuoeht1sY581WOV/1313ebbc0893401f90101682f5e32a9b/TATA_WPL_2027_-_Playing_Squad_-_28.10.2026.pdf",
}
fx = pd.read_csv(ROOT / "data" / "fixtures.csv")
m1 = fx[(fx.competition == "wpl") & (fx.series == "TATA WPL 2027") & (fx.match_no == "Match 1")].iloc[0]
SLUG = "2027-01-14-royal-challengers-bengaluru-v-mumbai-indians-match-1"
pub = pd.read_csv(ROOT / "data" / "published_packs.csv")
season = {
    "rows": [
        {"item": "Season", "value": "14 January to 7 February 2027, 22 matches", "status": "official", "url": URL["dates"]},
        {"item": "Vadodara", "value": "11 matches, 14-24 January, Kotambi Stadium (BCA Stadium, Kotambi)", "status": "official; ground confirmed by Aryan", "url": URL["hosts"]},
        {"item": "Mumbai", "value": "11 matches from 26 January at the Wankhede Stadium, incl. the Eliminator (5 Feb) and Final (7 Feb)", "status": "official", "url": URL["wankhede"]},
        {"item": "Squads", "value": f"{S['squads']['players']} players, 6 overseas per team, after the 28 Oct 2026 auction", "status": "official", "url": URL["squads"]},
        {"item": "Retentions", "value": "announced 28 Sep 2026; Tara Norris traded UP Warriorz to Mumbai Indians", "status": "official", "url": URL["retentions"]},
        {"item": "Overseas in the XI, Impact Player, DRS", "value": "found only in secondary sources", "status": "to confirm", "url": None},
        {"item": "Fixtures", "value": "22 matches: 20 league, Eliminator 5 Feb and Final 7 Feb (both Wankhede); all 7:30 PM IST", "status": "official (schedule PDF, read with pdftotext)",
         "url": "https://www.wplt20.com/cms/files/vnnp2s7xqnss/hirRCGHhg7hoLrEfALEkB/58dbe35f7511d66b68d036b70e10a472/TATA_WPL_2027_Schedule_02.pdf"},
    ],
    "match1": {"date": m1.date, "team1": m1.team1, "team2": m1.team2, "venue": m1.venue, "time": "7:30 PM IST", "url": m1.source_url,
               "slug": SLUG, "published": bool((pub.slug == SLUG).any()) if "slug" in pub else False},
    "links": [{"label": k, "url": v} for k, v in URL.items()],
}

# lead: WPL v IPL by phase (two competitions side by side)
pw, pi = pd.read_csv(A / "phases_wpl.csv"), pd.read_csv(A / "phases_ipl.csv")
M = matches()
mcount = {c: int(((M.comp == c) & (M.season.astype(str) == LAST)).sum()) for c in ("wpl", "ipl")}


def gap_rows(s):
    out = []
    for ph in ("powerplay", "middle", "death"):
        w = pw[(pw.season.astype(str) == s) & (pw.phase == ph)].iloc[0]
        i = pi[(pi.season.astype(str) == s) & (pi.phase == ph)].iloc[0]
        out.append({"phase": ph, "wpl": float(w.rpo), "ipl": float(i.rpo), "gap": round(float(i.rpo - w.rpo), 2),
                    "wplBalls": int(w.balls), "iplBalls": int(i.balls), "wplBpb": float(w.balls_per_boundary), "iplBpb": float(i.balls_per_boundary)})
    return out


by_season = []
for s in SEAS:
    g = {r["phase"]: r["gap"] for r in gap_rows(s)}
    by_season.append({"season": s, "pp": g["powerplay"], "middle": g["middle"], "death": g["death"]})
gap = {"season": LAST, "rows": gap_rows(LAST), "wplMatches": mcount["wpl"], "iplMatches": mcount["ipl"],
       "bySeason": by_season, "first": by_season[0], "last": by_season[-1]}

# teams
teams = []
for t in json.loads((A / "teams.json").read_text(encoding="utf-8")):
    st = S["streaks"][t["team"]]
    ph = {p: {"bat": t["bat"][p]["rpo"], "bowl": t["bowl"][p]["rpo"], "batBalls": t["bat"][p]["balls"], "bowlBalls": t["bowl"][p]["balls"]}
          for p in ("powerplay", "middle", "death")}
    teams.append({"team": t["team"], "played": t["played"], "won": t["won"], "lost": t["lost"], "nr": t["nr"],
                  "champion": S["champions"].get(LAST) == t["team"], "titles": t["titles"], "phases": ph,
                  "batFirst": frac(t["bat_first"]), "chase": frac(t["chase"]), "batFirstAll": frac(t["bat_first_all"]), "chaseAll": frac(t["chase_all"]),
                  "venues": [{"venue": v, "rec": frac(r)} for v, r in t["venues_last"].items()],
                  "squad": t["squad27"], "overseas": t["overseas27"], "kept": t["kept_from_last"], "usedLast": t["used_last"],
                  "current": st["current"], "longestWin": st["longest_win_run"], "finals": st["finals"],
                  "vadodara": frac(S["vadodara"]["teams"][t["team"]]) if t["team"] in S["vadodara"]["teams"] else None})
teams.sort(key=lambda x: (-x["won"], x["team"]))
F = pd.read_csv(A / "finals.csv")
finals = [{"season": str(r.season), "date": r.date, "teams": [r.team1, r.team2], "winner": r.winner, "venue": r.venue} for r in F.itertuples()]
dc = next(t for t in teams if t["team"] == "Delhi Capitals")
dcf = [f for f in finals if "Delhi Capitals" in f["teams"]]
dc_story = {"finals": dc["finals"], "titles": len(dc["titles"]), "lost": [{"season": f["season"], "to": f["winner"]} for f in dcf if f["winner"] != "Delhi Capitals"],
            "seasons": len(SEAS)}

# players
SW = pd.read_csv(A / "swingers.csv")
sys.path.insert(0, str(SITE / "scripts"))
import hub_common as H  # noqa: E402
ST = H.player_stats("wpl", SEAS)
swing = {}
for per in SW.period.astype(str).unique():
    for role in ("bat", "bowl"):
        t = SW[(SW.period.astype(str) == per) & (SW.role == role)].sort_values("adj", ascending=False)
        swing[f"{per}|{role}"] = {"n": int(len(t)), "min": int(t.min_matches.iloc[0]) if len(t) else None, "rows": [
            {"name": x.name, "squad": x.squad27 if isinstance(x.squad27, str) else "not in a 2027 squad", "role": x.main_role,
             "matches": int(x.matches), "adj": r2(x.adj), "margin": r2(x.adj_margin), "verdict": x.adj_verdict, "nums": H.nums(ST, x.pid, role)} for x in t.head(8).itertuples()]}
periods = sorted(SW.period.astype(str).unique(), key=len, reverse=True)

DB = pd.read_csv(A / "death_bowlers.csv")
death = [{"name": r.name, "squad": r.squad27, "balls": int(r.balls), "matches": int(r.matches), "econ": r2(r.econ), "wpo": r2(r.wpo), "saved": r2(r.saved_per_over), "nums": H.nums(ST, r.bowler_id, "bowl")}
         for r in DB.sort_values("saved_per_over", ascending=False).head(12).itertuples()]
BD = pd.read_csv(A / "boundary_denial.csv")
denial = [{"name": r.name, "squad": r.squad27, "balls": int(r.balls), "pct": r2(r.boundary_pct, 1), "expected": r2(r.expected_pct, 1),
           "denied": r2(r.denied_per_100, 1), "margin": r2(r.margin, 1), "clear": bool(r.denied_per_100 > r.margin), "nums": H.nums(ST, r.bowler_id, "bowl")}
          for r in BD.sort_values("denied_per_100", ascending=False).head(12).itertuples()]

OV = pd.read_csv(A / "overseas_other.csv")
ov = []
for (pid, name, sq, ctry), g in OV.groupby(["pid", "name", "squad27", "country"], sort=False):
    recs = []
    for r in g.itertuples():
        rec = {"comp": r.comp}
        if not pd.isna(r.balls_faced) and r.balls_faced >= 30:
            rec.update(runs=i0(r.runs), bf=i0(r.balls_faced), outs=i0(r.outs), sr=r2(r.sr, 1))
        if not pd.isna(r.balls_bowled) and r.balls_bowled >= 60:
            rec.update(wkts=i0(r.wkts), bb=i0(r.balls_bowled), econ=r2(6 * r.runs_conceded / r.balls_bowled))
        if len(rec) > 1:
            recs.append(rec)
    if recs:
        ov.append({"name": name, "squad": sq, "country": ctry, "records": recs})
ov.sort(key=lambda x: (x["squad"], x["name"]))

U = pd.read_csv(A / "uncapped.csv")
uncapped = [{"name": r.name, "squad": r.squad27, "matches": int(r.matches), "runs": i0(r.runs), "bf": i0(r.balls_faced), "outs": i0(r.outs), "sr": r2(r.sr, 1),
             "wkts": i0(r.wkts), "bb": i0(r.balls_bowled), "econ": r2(r.econ), "swingBat": r2(r.swing_bat), "swingBowl": r2(r.swing_bowl)}
            for r in U.sort_values("matches", ascending=False).itertuples()]
NC = pd.read_csv(A / "new_caps.csv")
newcaps = [{"name": r.name, "squad": r.squad27, "first": r.first_india_in_data, "wplM": int(r.wpl_matches),
            "wpl": {"runs": i0(r.wpl_runs), "bf": i0(r.wpl_bf), "outs": i0(r.wpl_outs), "wkts": i0(r.wpl_wkts), "bb": i0(r.wpl_bb), "rc": i0(r.wpl_runs_conceded)},
            "t20i": {"runs": i0(r.t20i_runs), "bf": i0(r.t20i_bf), "outs": i0(r.t20i_outs), "wkts": i0(r.t20i_wkts), "bb": i0(r.t20i_bb), "rc": i0(r.t20i_runs_conceded)}}
           for r in NC.itertuples()]

SE = pd.read_csv(A / "seasons.csv")
seasons = [{"season": str(r.season), "matches": int(r.matches), "firstInns": r2(r.avg_first_inns, 1), "rpo": r2(r.rpo), "sixes": r2(r.sixes_per_match, 1),
            "chasingWon": int(r.chasing_won), "results": int(r.results), "tossBowl": int(r.toss_bowl), "tossWon": int(r.toss_winner_won), "s180": int(r.scores_180)}
           for r in SE.itertuples()]
V = pd.read_csv(A / "venues.csv")
venues = [{"venue": r.venue, "matches": int(r.matches), "seasons": r.seasons, "firstInns": r2(r.avg_first_inns, 1), "batFirstWon": int(r.bat_first_won),
           "results": int(r.results), "highest": int(r.highest)} for r in V.itertuples()]
COV = pd.read_csv(A / "coverage_by_season.csv")
coverage = [{"season": str(r.season), "matches": int(r.matches), "playoffs": int(r.playoffs), "first": r.first, "last": r.last, "nr": int(r.no_result)} for r in COV.itertuples()]

def gapof(h):
    a, b = h["pair"].split(" v ")
    return abs(h[a] - h[b])


riv = max(S["h2h"], key=gapof)
ra, rb = riv["pair"].split(" v ")
lead, trail = (ra, rb) if riv[ra] > riv[rb] else (rb, ra)
rivalry = f"{lead} lead {trail} {riv[lead]}-{riv[trail]} in {riv['matches']} matches"
best = max(S["records"]["fivefors"], key=lambda x: (int(x.split("/")[0].split()[-1]), -int(x.split("/")[1].split(",")[0])))

out = {"rivalry": rivalry, "bestBowling": best, "dataThrough": S["data_through"], "lastSeason": LAST, "seasons": SEAS, "span": SPAN, "champions": S["champions"], "finalLast": S["final_last"],
       "season": season, "gap": gap, "teams": teams, "finals": finals, "dc": dc_story, "leagueRpo": S["league_rpo_last"], "deathLeagueRpo": S["death_league_rpo"],
       "swing": swing, "periods": periods, "death": death, "denial": denial, "overseas": ov, "uncapped": uncapped, "newCaps": newcaps,
       "seasonTrend": seasons, "toss": S["toss"], "h2h": S["h2h"], "records": S["records"], "streaks": S["streaks"], "venues": venues,
       "vadodara": S["vadodara"], "coverage": coverage, "squads": S["squads"]}
# ---- season hub (23 Nov): fixtures, squads, key players, venue cards, team colours (scripts/hub_common.py)
from packs.data import player_names  # noqa: E402
out["fixtures"] = H.fixtures("wpl", "TATA WPL 2027")
SQ27 = pd.read_csv(ROOT / "data" / "wpl27_squads.csv")
out["squadList"] = {t: [{"name": " ".join(r.player.split()), "overseas": bool(r.overseas)} for r in g.itertuples()] for t, g in SQ27.groupby("team")}
out["squadSource"] = URL["squads"]
out["colours"] = H.colours("wpl")
SS = pd.read_csv(A / "squad_status.csv")
SS = SS[SS.team.isin(SQ27.team.unique())]
out["keyPlayers"] = H.key_players(SS.groupby("team").pid.apply(list).to_dict(), None, SW[SW.period.astype(str) == SPAN], ST, player_names(), SPAN)
WK = "Wankhede Stadium, Mumbai"
out["venueCards"] = H.venue_cards("wpl", SEAS, label=f"WPL {SPAN}")
out["wankhede"] = {"wpl": 0, "cards": H.venue_cards("t20i_w", sorted(matches()[matches().comp == "t20i_w"].season.astype(str).unique()), [WK], "Women's T20Is (all in the data)")
                   + H.venue_cards("ipl", [str(y) for y in range(2023, 2027)], [WK], "Men's IPL 2023-26")}
(SITE / "src" / "data" / "wpl.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
print(f"  wpl: {len(teams)} teams, {len(ov)} overseas, {len(uncapped)} uncapped, {len(newcaps)} newly capped")
