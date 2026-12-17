"""Writes findings.md from outputs/ (run analysis.py and swingers.py first). Prose fixed; numbers read from outputs."""
import json
import sys
from pathlib import Path

import pandas as pd

H = Path(__file__).parent
ROOT = H.parents[1]
sys.path.insert(0, str(ROOT))
from packs.data import matches, player_names  # noqa: E402
from packs.display import full_name  # noqa: E402

O = H / "outputs"
S = json.loads((O / "summary.json").read_text(encoding="utf-8"))
T = pd.read_csv(O / "teams.csv")
V = pd.read_csv(O / "venues.csv")
DB = pd.read_csv(O / "death_bowlers.csv")
BD = pd.read_csv(O / "boundary_denial.csv")
OV = pd.read_csv(O / "overseas_other_leagues.csv")
ST = pd.read_csv(O / "surge_teams.csv")
SW = json.loads((O / "swingers" / "summary.json").read_text(encoding="utf-8"))["comps"]["bbl"]
CAL = pd.read_csv(O / "swingers" / "calibration.csv")
RO = pd.read_csv(O / "swingers" / "roles.csv")
COV = pd.read_csv(O / "coverage_by_season.csv")
SQ = pd.read_csv(O / "squad_status.csv").set_index("pid")
CH = json.loads((O / "chepauk.json").read_text(encoding="utf-8"))
CHP = pd.read_csv(O / "chepauk_players.csv")


def squad(pid):
    t = SQ.bbl16_team.get(pid) if pid in SQ.index else None
    return t if isinstance(t, str) else "not in a current squad"
PACK = json.loads((ROOT / "site" / "src" / "data" / "packs" / "2026-12-12-melbourne-renegades-v-perth-scorchers-match-1.json").read_text(encoding="utf-8"))
names = player_names()
N = lambda s: full_name(s)
LAST, R3 = S["last_season"], S["recent_seasons"]
M = matches()
B = M[M.comp == "bbl"]


def tbl(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


cov = tbl(["Season", "Matches in data", "Finals", "No result"], [[r.season, int(r.matches), int(r.finals), int(r.no_result)] for r in COV[COV.season >= "2020/21"].itertuples()])
lr = S["league_rpo"]
teams = tbl(["Team", "P", "W", "L", "NR", "Batting first W/P", "Chasing W/P", f"3 seasons bat first", "3 seasons chasing"],
            [[r.team + (" (champions)" if r.champion else ""), r.played, r.won, r.lost, r.no_result, f"{r.bat_first_won}/{r.bat_first_played}",
              f"{r.chase_won}/{r.chase_played}", f"{r.bf3_won}/{r.bf3_played}", f"{r.ch3_won}/{r.ch3_played}"] for r in T.itertuples()])


def ph(r, side):
    return [f"{getattr(r, f'{side}_{p}_rpo', float('nan')):.2f}" for p in ("powerplay", "surge", "middle", "death")]


bat = tbl(["Team", "Powerplay", "Surge", "Middle", "Death"], [[r.team] + ph(r, "bat") for r in T.itertuples()] +
          [["League", f"{lr['powerplay']:.2f}", f"{lr['surge']:.2f}", f"{lr['middle']:.2f}", f"{lr['death']:.2f}"]])
bowl = tbl(["Team", "Powerplay", "Surge", "Middle", "Death"], [[r.team] + ph(r, "bowl") for r in T.itertuples()])
home = tbl(["Team", "Most-played ground (3 seasons)", "Team there W/P", "All matches there", "Avg 1st innings", "Batting first won"],
           [[r.team, r.home, f"{r.home_won}/{r.home_played}", r.home_matches_all, r.home_avg_first_inns, f"{r.home_bat_first_won}/{r.home_results}"] for r in T.itertuples()])
sw = S["surge"]
win = tbl(["Over (relative to surge)", "Runs an over", "Wickets an over", "Overs"],
          [[{-2: "2 overs before", -1: "1 over before", 0: "Surge over 1", 1: "Surge over 2", 2: "1 over after", 3: "2 overs after"}[int(k)],
            f"{v['runs']:.2f}", f"{v['wkts']:.2f}", v["overs"]] for k, v in sw["window"].items()])
tim = tbl(["Surge started", "Innings", "Surge runs an over", "Wickets in the surge", "Score at 10 overs", "Runs from over 11"],
          [[k, int(v["innings"]), f"{v['surge_rpo']:.2f}", f"{v['surge_w']:.2f}", f"{v['at10']:.1f}", f"{v['from11']:.1f}"] for k, v in sw["timing"].items()])
starts = ", ".join(f"over {k}: {v}" for k, v in sw["start_counts"].items())
bi = sw["by_innings"]
STd = ST.sort_values("surge_runs", ascending=False)
st = tbl(["Team", "Surges (since 2020/21)", "Median start over", "Surge runs (avg, 2 overs)", "Surge wickets (avg)", f"{LAST}: runs", f"{LAST}: start"],
         [[r.team, int(r.innings), f"{r.start:.0f}", f"{r.surge_runs:.1f}", f"{r.surge_w:.2f}", f"{r.surge_runs_last:.1f}" if pd.notna(r.surge_runs_last) else "–",
           f"{r.start_last:.0f}" if pd.notna(r.start_last) else "–"] for r in STd.itertuples()])
cal = tbl(["Look-up said", "Sides won", "Matches"], [[f"{100 * r.predicted:.0f}%", f"{100 * r.actual:.0f}%", int(r.matches)] for r in CAL.itertuples()])


def swt(per, role, top=True, k=6):
    t = RO[(RO.period == per) & (RO.role == role)].sort_values("adj", ascending=not top).head(k)
    t = t[[squad(p) != "not in a current squad" for p in t.pid]] if k else t
    return tbl(["Player", "Team then", "BBL|16", "Role", "M", "Role-adjusted (wins)", "Verdict"],
               [[N(names.get(r.pid, r.pid)), r.team, squad(r.pid), r.main_role, r.matches, f"{r.adj:+.2f} ± {r.adj_margin:.2f}", r.adj_verdict] for r in t.itertuples()])


db = tbl(["Bowler", "Team then", "BBL|16", "Death balls", "Economy", "Wickets an over", "Runs saved an over v league"],
         [[N(r.name), r.team, squad(r.bowler_id), int(r.balls), f"{r.econ:.2f}", f"{r.wpo:.2f}", f"{r.runs_saved_per_over:+.2f}"] for r in DB.itertuples()])
bd = tbl(["Bowler", "Team then", "BBL|16", "Balls", "Boundary %", "Expected % (his phases)", "Boundaries denied per 100 balls"],
         [[N(r.name), r.team, squad(r.bowler_id), int(r.balls), f"{r.boundary_pct:.1f}", f"{r.expected_pct:.1f}", f"{r.denied_per_100:+.1f} ± {1.96 * r.se:.1f}"] for r in BD.head(10).itertuples()])
ov = OV.copy()
LAB = {"ipl": "IPL", "sa20": "SA20", "ilt20": "ILT20", "cpl": "CPL", "mlc": "MLC", "t20i_m": "T20Is"}
ovr = []
for (p, nm, team, country), g in ov.groupby(["pid", "name", "bbl_team", "country"]):
    parts = []
    for r in g.itertuples():
        s = LAB[r.comp] + ": "
        if pd.notna(r.runs) and r.balls_faced >= 30:
            s += f"{int(r.runs)} runs (SR {100 * r.runs / r.balls_faced:.0f})"
        if pd.notna(r.wkts) and r.balls_bowled >= 60:
            s += ("; " if s[-2:] != ": " else "") + f"{int(r.wkts)} wkts (econ {6 * r.runs_conceded / r.balls_bowled:.1f})"
        if not s.endswith(": "):
            parts.append(s)
    if parts:
        ovr.append([N(nm), team, squad(p), country, "; ".join(parts)])
ovt = tbl(["Player", "BBL team then", "BBL|16", "Country (T20Is)", "Other leagues and T20Is since Jan 2024 (30+ balls faced / 60+ bowled)"], ovr)
der = "\n".join(f"- **{d['pair']}**: {d['matches']} matches since {d['since'][:4]}: " +
                ", ".join(f"{k} {v}" for k, v in d.items() if k not in ("pair", "matches", "since", "no_result", "streak", "last5", "highest", "finals")) +
                f", {d['no_result']} no result; {d['finals']} final{'s' if d['finals'] != 1 else ''} since 2015/16 (earlier seasons have no match numbers to tell finals apart). Current run: {d['streak']}. Highest total: {d['highest']}. Last meeting: {d['last5'][0]}."
                for d in S["derbies"])
strk = "\n".join(f"- {t}: {s}" for t, s in sorted(S["streaks"].items()))
tit = "\n".join(f"- {t}: {len(v['titles'])} title{'s' if len(v['titles']) != 1 else ''} in the data" + (f" ({', '.join(v['titles'])}); last {v['last_title']}, {v['seasons_since']} season{'s' if v['seasons_since'] != 1 else ''} ago" if v['titles'] else "")
                for t, v in sorted(S["titles"].items(), key=lambda kv: -len(kv[1]["titles"])))
ven = tbl(["Ground", "Matches (since 2020/21)", "Avg 1st inns", "Batting first won", "Highest", "Highest chase", "Lowest defended"],
          [[r.venue, r.matches, r.avg_first_inns, f"{r.bat_first_won}/{r.results}", r.highest, r.highest_chase, r.lowest_defended] for r in V.itertuples()])
fx = PACK["fixture"]
bcity = B.city.dropna().unique()
pph = PACK["phases"]
pkt = tbl(["Team (last 10 matches)", "Side"] + list(pph["labels"].values()),
          [[t, side] + [f"{v[side].get(k, {}).get('rr', '–')} ({v[side].get(k, {}).get('wkts', '–')}w)" for k in pph["labels"]] for t, v in pph["teams"].items() for side in ("batting", "bowling")])
chp = tbl(["Player", "BBL|16", "Matches there", "Batting", "Bowling"],
          [[r.name, r.team, r.matches, (f"{r.runs} off {r.balls}" + (f", out {r.outs}" if r.outs else "")) if r.balls else "–",
            (f"{r.wkts} for {r.runs_conceded} in {r.balls_bowled // 6}.{r.balls_bowled % 6} overs") if r.balls_bowled else "–"] for r in CHP.itertuples()])
facts = "\n".join(f"- {N(f['text'])} ({f['sample']}; coverage: {f['coverage']})" for f in PACK["facts"]["top"])

md = f"""# BBL|16 (2026-27) season preview: findings (for Aryan's review)

Analysis only: no page yet. Data through {S['data_through']}; last BBL season in the data: {LAST}. Code: `analysis.py`,
`swingers.py`, `write_findings.py`; shared BBL phases in `packs/bbl.py`. Outputs in `outputs/`.

## 1. Rules check

| Rule | Status | Source |
|---|---|---|
| Opening powerplay = overs 1-4 | current for 2026-27 | [cricket.com.au, 31 Aug 2026](https://www.cricket.com.au/news/4568917/) |
| Power Surge = 2 overs, only 2 fielders outside the circle | current for 2026-27 | same |
| Surge called by the batting side from the 11th over | from the 2020 rule introduction; not restated in 2026 | [cricket.com.au, 16 Nov 2020](https://www.cricket.com.au/news/3305336/power-surges-bash-boosts-new-bbl-rules-revealed) |
| Over-rate: one 84-minute timer per innings; when it runs out, full powerplay field restrictions for the rest of the innings; no fines or points deductions | new simplified rule, current for 2026-27 | [cricket.com.au, 31 Aug 2026](https://www.cricket.com.au/news/4568917/) |
| X-Factor sub and Bash Boost bonus point | scrapped (ESPNcricinfo headline: "BBL and WBBL to finally have DRS; Bash Boost and X-Factor scrapped") | [ESPNcricinfo](https://espncricinfo.com/story/bbl-and-wbbl-drs-confirmed-for-bbl-and-wbbl-with-bash-boost-and-x-factor-scrapped-1337150) |
| Whether the surge must be taken by a set over, and what happens if not | **not found in an official source** | to confirm |

**What the data shows** (Cricsheet's JSON files record each innings' powerplays; the csv2 files we use don't):
- "mandatory" powerplay = overs 1-6 up to 2019/20, overs 1-4 from 2020/21; "batting" powerplay = the Power Surge, from 2020/21.
- A surge is recorded in {100 - sw['unrecorded_innings_pct']:.1f}% of innings since 2020/21 (the rest ended early or weren't recorded).
- Surge start overs ({sw['innings']} complete two-over surges): {starts}. None started in the 20th over and a handful before the
  11th (likely reduced-overs matches); this fits "from the 11th over", and suggests it can't start in the last over (to confirm).

**BBL phases used everywhere (never the standard T20 ones):** powerplay 1-4; Power Surge = the two overs taken; middle = 5-16
outside the surge; death = 17-20 outside the surge. Phase stats use 2020/21 onwards. The notes-pack generator now uses these
phases for BBL fixtures too.

**Coverage** (matches per season in the data; not checked against an official list, so totals carry a "not checked" tag):

{cov}

## 2. Team by team ({LAST})

Champions: **{S['champion']['team']}** (final {S['champion']['date']}). Squads = players who appeared for each team in {LAST}; to
be replaced with official BBL|16 squads.

{teams}

**Batting run rate by BBL phase, {LAST}** (runs an over; league average in the last row):

{bat}

**Bowling: runs conceded an over by phase, {LAST}:**

{bowl}

**Home grounds** (the team's most-played ground over {R3[0]}-{R3[-1]}; Cricsheet has no home flag):

{home}

## 3. Power Surge study (2020/21 onwards)

What happens around the surge (complete two-over surges; the overs before and after in the same innings):

{win}

- Scoring jumps by about 3 runs an over in the surge, and wickets fall more than twice as fast as in the over before it.
  The overs after stay quicker than the overs before (a set batter or a looser field), with even more wickets.

**Does timing matter?** By when the surge was taken:

{tim}

- Teams surging later had about the same score at 10 overs; runs from over 11 to the end differ by only a few runs across
  buckets, so on these numbers **timing barely changes the total** (descriptive only: teams choose when, so it isn't a test).
  Late surges (18-19) are rare ({sw['timing'].get('18-19', {}).get('innings', 0):.0f} innings).
- First innings: surge {bi['1']['rpo']:.2f} an over, {bi['1']['wkts']:.2f} wickets, median start over {bi['1']['start']:.0f} ({bi['1']['n']} innings).
  Chasing: {bi['2']['rpo']:.2f} an over, {bi['2']['wkts']:.2f} wickets, median start {bi['2']['start']:.0f} ({bi['2']['n']}).

**By team** (average runs from their two surge overs):

{st}

## 4. Players to watch

**Squads:** official BBL|16 lists from cricket.com.au's "Full squads" page (updated 19 Nov 2026), saved as
`data/bbl16_squads.csv`. A player is linked to a squad by his full name, or by initials + surname when unique across all
squads (a written-out first name must match exactly). "BBL|16" = his team this season; "not in a current squad" = not on
any list (e.g. retired, unsigned). Tom Rogers is listed by both Melbourne clubs on that page, so stays unresolved. Player
tables below show only players in a current squad where marked "squad players".

**Match Swingers on the BBL** (same method as /swingers: a BBL-only look-up of past results, role-adjusted with BBL phases).
Scored {SW['matches_in_tables']} of {SW['scored_matches']} matches since Jan 2023; accuracy {SW['brier']} (coin flip {SW['brier_coin_flip']}).
History window: I tested 3, 5 and 8 seasons; 8 scored best and was best calibrated at the extremes, so the 2020 format change
matters less than having more history.

{cal}

Calibration is a little over-confident at the extremes (when it says 97%, sides won {100 * CAL.actual.iloc[-1]:.0f}%), close in the middle.

Batters, {R3[0]}-{R3[-1]} (15+ matches), best role-adjusted, squad players:

{swt('2023/24-2025/26', 'bat')}

Bowlers, {R3[0]}-{R3[-1]}, squad players:

{swt('2023/24-2025/26', 'bowl')}

Last season ({LAST}, 6+ matches), batters then bowlers, squad players:

{swt('2025/26', 'bat')}

{swt('2025/26', 'bowl')}

**Death bowlers** (overs 17-20 outside the surge, {R3[0]}-{R3[-1]}, 60+ death balls, best economy first; league death economy
{S['death_league_rpo']}; samples are small: 60 balls = 10 overs):

{db}

**Best boundary denial** (boundary % conceded v the league's boundary % for the phases he bowled, 240+ balls, ± 95%):

{bd}

**Overseas players** in {LAST} squads ({S['overseas_n']} players whose T20I team isn't Australia), their records elsewhere since Jan 2024:

{ovt}

## 5. Unique stats (BBL)

**Derbies:**

{der}

**Current runs** (results at the end of {LAST}, all matches incl. finals; no-results skipped):

{strk}

**Titles in the data** (winner of each season's last match; data since {S['first_season_in_data']}; coverage not checked):

{tit}

**Ground records since 2020/21** (10+ matches):

{ven}

## 6. Opening fixture pack: {fx['team1']} v {fx['team2']}, {fx['match_no']}, {fx['date']}

- Venue: {fx['venue']}, {fx['city']} (official fixture; Aryan confirmed Chennai). **No BBL match in the data has been played
  there**: all {len(B)} BBL matches since {S['first_season_in_data']} were in {len(bcity)} cities ({', '.join(sorted(bcity))}).
- Head to head: {PACK['h2h']['wins'][fx['team1']]}-{PACK['h2h']['wins'][fx['team2']]} ({fx['team2']} lead) in {PACK['h2h']['matches']} matches since {PACK['h2h']['since'][:4]};
  last meeting {PACK['h2h']['last5'][0]['date']}: {PACK['h2h']['last5'][0]['result']}.
- Phases, each team's last 10 matches (run rate, wickets), BBL phases:

{pkt}

**Chepauk, the first BBL match in India.** None of the BBL matches in the data was played in India (cities listed above). What the ground's
men's T20 record says (IPL + men's T20Is; standard T20 phases, as these are IPL/T20I matches, not BBL):

| | {CH['all']['label']} | {CH['recent']['label']} |
|---|---|---|
| Matches | {CH['all']['matches']} | {CH['recent']['matches']} |
| Average first innings | {CH['all']['avg_first_inns']} | {CH['recent']['avg_first_inns']} |
| Chasing side won | {CH['all']['chasing_won']} of {CH['all']['results']} | {CH['recent']['chasing_won']} of {CH['recent']['results']} |
| Spin share of balls | {CH['all']['spin_share_balls']}% | {CH['recent']['spin_share_balls']}% |
| Spin share of wickets | {CH['all']['spin_share_wkts']}% | {CH['recent']['spin_share_wkts']}% |
| Run rate: powerplay / middle / death | {CH['all']['rpo']['powerplay']} / {CH['all']['rpo']['middle']} / {CH['all']['rpo']['death']} | {CH['recent']['rpo']['powerplay']} / {CH['recent']['rpo']['middle']} / {CH['recent']['rpo']['death']} |

Bowler type known for {CH['all']['type_known_pct']}% of balls overall and {CH['recent']['type_known_pct']}% since 2023, so read
the older spin shares as partial. Par for a first innings on recent form: about {CH['recent_par']:.0f} ({CH['recent']['matches']} matches).

Renegades and Scorchers squad players at Chepauk (any T20 in the data):

{chp}

- Did you know (unique-stats engine):
{facts}

The full pack is built (`data/packs_draft/{fx['slug']}.json`); it goes on the site once you add it to published_packs.csv.

## 7. Names and limitations

- Full names: the 13 earlier missing (Adam Zampa, Peter Siddle, Spencer Johnson, Tabraiz Shamsi, Chris Jordan, Tom Curran,
  Reece Topley, Sam Billings, Tanveer Sangha, Luke Wood, Harry Manenti, Ollie Peake, Josh Brown) sourced from ESPNcricinfo
  profiles, and the four summary matches confirmed there (`analysis/names/add_bbl_names2.py`). Earlier: 18 added from the eight Wikipedia BBL team player lists (one unique initial+surname match per team;
  `analysis/names/add_bbl_names.py`).
- BBL totals are "in the data": Cricsheet's BBL coverage isn't checked against an official match list; no-result matches
  and abandoned games without a ball aren't in phase stats.
- Home grounds are inferred (most-played ground); the surge timing comparison is descriptive (teams choose when).
- Overseas = players whose T20I team in the data isn't Australia; players without T20Is in the data aren't caught.
- Squads are last season's; official BBL|16 squads to come.
"""
(H / "findings.md").write_text(md, encoding="utf-8")
print("findings.md written")
