"""Writes findings.md for the WPL 2027 preview from outputs/ (run analysis.py first). Every number comes from the outputs."""
import json
from pathlib import Path

import pandas as pd

H = Path(__file__).parent
O = H / "outputs"
S = json.loads((O / "summary.json").read_text(encoding="utf-8"))
T = json.loads((O / "teams.json").read_text(encoding="utf-8"))
SW = pd.read_csv(O / "swingers.csv")
DB = pd.read_csv(O / "death_bowlers.csv")
BD = pd.read_csv(O / "boundary_denial.csv")
OV = pd.read_csv(O / "overseas_other.csv")
U = pd.read_csv(O / "uncapped.csv")
NC = pd.read_csv(O / "new_caps.csv")
PW, PI = pd.read_csv(O / "phases_wpl.csv"), pd.read_csv(O / "phases_ipl.csv")
SE = pd.read_csv(O / "seasons.csv")
V = pd.read_csv(O / "venues.csv")
COV = pd.read_csv(O / "coverage_by_season.csv")
NOT = "not in a 2027 squad"
LAST = S["last_season"]
REN = {"Royal Challengers Bangalore": "Royal Challengers Bengaluru"}
SH = {"Royal Challengers Bengaluru": "RCB", "Mumbai Indians": "MI", "Delhi Capitals": "DC", "Gujarat Giants": "GG", "UP Warriorz": "UPW", NOT: NOT}
PH = ["powerplay", "middle", "death"]


def tbl(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def fr(a, b):
    return f"{a}/{b}" if b else "–"


def sr(r, b):
    return f"{100 * r / b:.0f}" if b else "–"


def ov(b):
    return f"{int(b) // 6}.{int(b) % 6}"


# ------------------------------------------------------------------ 1 format
fmt = f"""## 1. Format check (official sources)

| Item | WPL 2027 | Status | Source |
|---|---|---|---|
| Season dates | 14 January to 7 February 2027, 22 matches | official | [wplt20.com, 16 Sep 2026](https://www.wplt20.com/news/article/tata-wpl-2027-season-and-player-auction-dates-announced); [4 Nov 2026](https://www.wplt20.com/news/article/tata-wpl-2027-vadodara-and-mumbai-to-host-fifth-edition) |
| Host cities | Vadodara (11 matches, 14-24 Jan), Mumbai (11 matches from 26 Jan, incl. Eliminator 5 Feb and Final 7 Feb) | official | [4 Nov 2026](https://www.wplt20.com/news/article/tata-wpl-2027-vadodara-and-mumbai-to-host-fifth-edition) |
| Mumbai ground | Wankhede Stadium (moved from Brabourne; dates and fixtures unchanged) | official | [wplt20.com, 15 Nov 2026](https://www.wplt20.com/news/article/wankhede-stadium-to-host-mumbai-leg-of-tata-womens-premier-league-2027) |
| Vadodara ground | Kotambi Stadium (BCA Stadium, Kotambi); the release names the city only | **confirmed by Aryan** (21 Nov 2026) | as above |
| Opening match | Royal Challengers Bengaluru v Mumbai Indians, Thu 14 Jan 2027, Vadodara, 7:30 PM IST | official | [4 Nov 2026](https://www.wplt20.com/news/article/tata-wpl-2027-vadodara-and-mumbai-to-host-fifth-edition) |
| Full fixture list | 22 matches (20 league, Eliminator 5 Feb, Final 7 Feb at the Wankhede), all in data/fixtures.csv | official (PDF read with pdftotext, 23 Nov 2026) | [schedule PDF](https://www.wplt20.com/cms/files/vnnp2s7xqnss/hirRCGHhg7hoLrEfALEkB/58dbe35f7511d66b68d036b70e10a472/TATA_WPL_2027_Schedule_02.pdf) |
| Teams | 5: Delhi Capitals, Gujarat Giants, Mumbai Indians, Royal Challengers Bengaluru, UP Warriorz | official | [squads PDF](https://www.wplt20.com/cms/files/vnnp2s7xqnss/11URzu4iuoeht1sY581WOV/1313ebbc0893401f90101682f5e32a9b/TATA_WPL_2027_-_Playing_Squad_-_28.10.2026.pdf) |
| Squads | {S['squads']['players']} players: 17-18 per team, 6 overseas each (after the 28 Oct 2026 auction) | official | squads PDF; [auction page](https://www.wplt20.com/auction/2027) |
| Retentions / trade | retentions 28 Sep 2026; Tara Norris traded UP Warriorz -> Mumbai Indians (12 Oct 2026) | official | [retentions](https://www.wplt20.com/news/article/tata-wpl-2027-player-retention-list-announced); news index (trade article listed, not opened) |
| Overseas players in the XI | 4 (a 5th allowed if from an Associate nation) | **secondary sources only (2026 season)**: to confirm | not on wplt20.com/playing-conditions |
| Impact Player | none in the WPL | **secondary (2024 coverage)**: to confirm | not found officially |
| DRS, incl. reviewing wides and no-balls | introduced 2023 | **secondary (2023)**: 2027 review count not found | not found officially |

The official playing-conditions page (wplt20.com/playing-conditions) gives no season-specific rules; ESPNcricinfo pages
are blocked for automated reading. Nothing above about XI make-up affects the numbers in this file."""

# ------------------------------------------------------------------ coverage
cov = tbl(["Season", "Matches", "Playoffs (no match number)", "First", "Last", "No result"],
          [[r.season, r.matches, r.playoffs, r.first, r.last, int(r.no_result)] for r in COV.itertuples()])

# ------------------------------------------------------------------ 2 teams
lg = S["league_rpo_last"]
trows = []
for t in T:
    b, w = t["bat"], t["bowl"]
    trows.append([t["team"], f"{t['won']}-{t['lost']}" + (f" ({t['nr']} NR)" if t["nr"] else ""), t["bat_first"], t["chase"],
                  " / ".join(f"{b[p]['rpo']:.2f}" for p in PH), " / ".join(f"{w[p]['rpo']:.2f}" for p in PH),
                  ", ".join(t["titles"]) or "–", f"{t['kept_from_last']} of {t['used_last']}", f"{t['squad27']} ({t['overseas27']})"])
teams = tbl(["Team", f"{LAST} W-L", "Bat 1st won", "Chasing won", "Scored an over PP / mid / death", "Conceded an over PP / mid / death",
             "Titles", f"{LAST} players still in the 2027 squad", "2027 squad (overseas)"], trows)
venues_last = "\n".join(f"- {t['team']}: " + "; ".join(f"{v} {r}" for v, r in t["venues_last"].items()) + f". All seasons: batting first {t['bat_first_all']}, chasing {t['chase_all']}." for t in T)
balls_note = ", ".join(f"{t['team']} {sum(t['bat'][p]['balls'] for p in PH)}" for t in T)

# ------------------------------------------------------------------ 3 players
def swing_tbl(per, role, k=8):
    g = SW[(SW.period == per) & (SW.role == role)].sort_values("adj", ascending=False)
    sq = g[g.squad27 != NOT].head(k)
    out = g[g.squad27 == NOT].head(4)
    rows = [[r.name, REN.get(r.team, r.team), SH[r.squad27], r.main_role, r.matches, f"{r.adj:+.2f} ± {r.adj_margin:.2f}", r.adj_verdict] for r in sq.itertuples()]
    note = f"\n\nHigh on the list but {NOT}: " + ", ".join(f"{r.name} ({r.adj:+.2f})" for r in out.itertuples()) if len(out) else ""
    return f"{len(g)} ranked.\n\n" + tbl(["Player", "Team then", "2027", "Role", "M", "Role-adjusted swing (wins)", "Verdict"], rows) + note


db = tbl(["Bowler", "2027", "Death balls", "M", "Economy", "Wickets an over", "Runs saved an over v league"],
         [[r.name, SH[r.squad27], r.balls, r.matches, f"{r.econ:.2f}", f"{r.wpo:.2f}", f"{r.saved_per_over:+.2f}"] for r in DB.itertuples()])
bd = tbl(["Bowler", "2027", "Balls", "Boundary %", "Expected %", "Boundaries denied per 100 balls"],
         [[r.name, SH[r.squad27], r.balls, f"{r.boundary_pct:.1f}", f"{r.expected_pct:.1f}", f"{r.denied_per_100:+.1f} ± {r.margin:.1f}"] for r in BD.head(12).itertuples()])
clear_bd = BD[BD.denied_per_100 > BD.margin]
orows = []
for (pid, name, team, country), g in OV.groupby(["pid", "name", "squad27", "country"], sort=False):
    cells = {}
    for r in g.itertuples():
        bits = []
        if pd.notna(r.balls_faced) and r.balls_faced >= 30:
            bits.append(f"{int(r.runs)} off {int(r.balls_faced)} (SR {r.sr:.0f})")
        if pd.notna(r.balls_bowled) and r.balls_bowled >= 60:
            bits.append(f"{int(r.wkts)} wkts in {int(r.balls_bowled)} balls, {r.rpb * 6:.2f} an over" if r.comp != "The Hundred" else f"{int(r.wkts)} wkts in {int(r.balls_bowled)} balls, {r.rpb:.2f} a ball")
        cells[r.comp] = "; ".join(bits) or "small sample"
    orows.append([name, SH[team], country] + [cells.get(c, "–") for c in ("WBBL", "The Hundred", "Women's T20Is")])
orows.sort(key=lambda r: (r[1], r[0]))
ovt = tbl(["Player", "2027", "Country", "WBBL", "The Hundred", "Women's T20Is"], orows)

# ------------------------------------------------------------------ 4 uncapped / new caps
ut = tbl(["Player", "2027", "WPL M", "Batting", "Bowling", "Swing bat / bowl (2023-26)"],
         [[r.name, SH[r.squad27], r.matches, f"{int(r.runs)} off {int(r.balls_faced)}, out {int(r.outs)}" if pd.notna(r.balls_faced) else "–",
           f"{int(r.wkts)} wkts, {r.econ:.2f} an over in {ov(r.balls_bowled)} overs" if pd.notna(r.balls_bowled) else "–",
           " / ".join("–" if pd.isna(x) else f"{x:+.2f}" for x in (r.swing_bat, r.swing_bowl))] for r in U.sort_values("matches", ascending=False).itertuples()])


def bat(r, k):
    b = getattr(r, f"{k}_bf")
    return "–" if pd.isna(b) else f"{int(getattr(r, f'{k}_runs'))} off {int(b)} (SR {sr(getattr(r, f'{k}_runs'), b)}), out {int(getattr(r, f'{k}_outs'))}"


def bowl(r, k):
    b = getattr(r, f"{k}_bb")
    return "–" if pd.isna(b) else f"{int(getattr(r, f'{k}_wkts'))} wkts, {6 * getattr(r, f'{k}_runs_conceded') / b:.2f} an over ({ov(b)} ov)"


nct = tbl(["Player", "2027", "First India match in the data", "WPL batting", "T20I batting (India)", "WPL bowling", "T20I bowling (India)"],
          [[r.name, SH[r.squad27], r.first_india_in_data, bat(r, "wpl"), bat(r, "t20i"), bowl(r, "wpl"), bowl(r, "t20i")] for r in NC.itertuples()])

# ------------------------------------------------------------------ 5 storylines
m = PW.merge(PI, on=["season", "phase"], suffixes=("_w", "_i"))
pr = []
for r in m.sort_values(["season", "phase"], key=lambda s: s.map({p: i for i, p in enumerate(PH)}) if s.name == "phase" else s).itertuples():
    pr.append([r.season, r.phase, f"{r.rpo_w:.2f} ({r.balls_w})", f"{r.rpo_i:.2f} ({r.balls_i})", f"{r.rpo_i - r.rpo_w:.2f}",
               f"{r.balls_per_boundary_w:.1f} / {r.balls_per_boundary_i:.1f}"])
phase_cmp = tbl(["Season", "Phase", "WPL runs an over (balls)", "IPL men runs an over (balls)", "Gap", "Balls per boundary WPL / IPL"], pr)
gap = {(r.season, r.phase): r.rpo_i - r.rpo_w for r in m.itertuples()}
s0, s1 = min(m.season), max(m.season)
st = tbl(["Season", "M", "Avg 1st inns", "Runs an over", "Sixes a match", "Chasing side won", "Toss winners who bowled", "Toss winner won", "1st inns 180+"],
         [[r.season, r.matches, r.avg_first_inns, f"{r.rpo:.2f}", r.sixes_per_match, fr(r.chasing_won, r.results), fr(r.toss_bowl, r.matches),
           fr(r.toss_winner_won, r.results), r.scores_180] for r in SE.itertuples()])
to = S["toss"]

# ------------------------------------------------------------------ 6 unique stats
h2h = tbl(["Pair", "M", "Wins", "Playoffs", "Current run", "Last meeting"],
          [[h["pair"], h["matches"], " – ".join(f"{SH[t]} {h[t]}" for t in h["pair"].split(" v ")) + (f", {h['nr']} NR" if h["nr"] else ""),
            h["playoffs"], h["streak"], h["last"]] for h in S["h2h"]])
stk = tbl(["Team", "Titles", "Finals", "Current run", "Longest winning run", "Seasons since a title"],
          [[t, ", ".join(v["titles"]) or "none", v["finals"], v["current"], v["longest_win_run"], v["seasons_without_title"] if v["titles"] else f"never ({v['seasons_without_title']} seasons)"]
           for t, v in S["streaks"].items()])
R = S["records"]
vt = tbl(["Ground", "M", "Seasons", "Avg 1st inns", "Batting first won", "Highest"],
         [[r.venue, r.matches, r.seasons, r.avg_first_inns, fr(r.bat_first_won, r.results), r.highest] for r in V.itertuples()])
vad = S["vadodara"]
best_gap = max(T, key=lambda t: 0)
dc = S["streaks"]["Delhi Capitals"]
mi_gg = next(h for h in S["h2h"] if h["pair"] == "Gujarat Giants v Mumbai Indians")
fin = S["final_last"]

md = f"""# WPL 2027 preview: findings for review

Data through {S['data_through']} (Cricsheet ball-by-ball). WPL in the data: {len(S['seasons'])} seasons ({S['seasons'][0]}-{LAST}), all
{int(COV.matches.sum())} matches. Women's T20 only; standard T20 phases (powerplay 1-6, middle 7-15, death 16-20). Men's IPL
appears only as a labelled comparison, never in the same stat. "Last season" = {LAST}. **Champions: {', '.join(f'{s} {SH[w]}' for s, w in S['champions'].items())}.**
Coverage: WPL is complete in the data (22 matches a season, as scheduled), but it has not been audited against an official
match list, so every WPL fact below carries the tag **not checked** on the site.

{fmt}

**WPL matches in the data:**

{cov}

## 2. Team by team ({LAST})

{teams}

Phase rates are runs an over from all balls in that phase (extras included); league in {LAST}: powerplay {lg['powerplay']},
middle {lg['middle']}, death {lg['death']}. Legal balls batted: {balls_note}.
"Still in the 2027 squad" = players who batted or bowled for the team in {LAST} and are on its official 2027 list.

**Home grounds:** the WPL has no home grounds. Each season is played at two host venues for everyone ({LAST}: DY Patil Stadium,
Navi Mumbai and Kotambi Stadium, Vadodara; 2027: Vadodara and Wankhede). So "home record" is replaced by record per host ground:

{venues_last}

**Squads ({S['squads']['players']} players, official PDF).** Linked to a player in the WPL data: {S['squads']['linked_wpl_players']}
(by name, initials + surname when unique, and three spellings checked on ESPNcricinfo profiles: Tanuja Kanwer = TP Kanwar,
Asha Sobhana = S Asha, Vrinda Dinesh = D Vrinda). The other {len(S['squads']['no_wpl_match_in_data'])} have not played a WPL match
in the data: {', '.join(S['squads']['no_wpl_match_in_data'])}. "S Verma" in the data was **not** linked to Sushma Verma: the register
alias ("S Verma Devi") does not clearly point to her. To check.

## 3. Players to watch

**Match Swingers on the WPL (indicative: 4 seasons; win-chance look-up = WPL + WBBL)**, role-adjusted against players in the
same role. "Clearly" only beyond the 95% margin. Squad players ranked; others named below each table.

Batters, 2023-26 (min matches as in Match Swingers):

{swing_tbl('2023-26', 'bat')}

Bowlers, 2023-26:

{swing_tbl('2023-26', 'bowl')}

Last season ({LAST}), batters then bowlers:

{swing_tbl('2026', 'bat', 6)}

{swing_tbl('2026', 'bowl', 6)}

**Death bowlers** (overs 16-20, all {len(S['seasons'])} WPL seasons, 60+ death balls, best economy first; league death economy
{S['death_league_rpo']}; 60 balls = 10 overs, so read the top as small samples):

{db}

**Boundary denial** (240+ balls, all seasons; expected = league boundary rate in the phases each bowler bowled):

{bd}

Clearly above expected (beyond the margin): {', '.join(clear_bd.name) or 'none'}.

**Overseas players in 2027 squads, other competitions since 1 Jan 2024** (30+ balls faced / 60+ balls bowled; The Hundred is
shown per ball, because its overs are 5 balls; competitions are never added together):

{ovt}

## 4. Indian players: uncapped and newly capped

**Uncapped** = in a 2027 squad, not overseas, and no India international in the data (Cricsheet women's internationals can miss
matches: **may be incomplete**). Only {S['uncapped_n']} of them have played a WPL match; several 2025-26 breakthrough players have since been capped.

{ut}

Samples are tiny except Shweta Sehrawat and Simran Shaikh; neither has a positive role-adjusted swing.

**Newly capped** (first India match in the data in 2025 or 2026), WPL against women's T20Is for India:

{nct}

Domestic numbers (Senior Women's T20 Trophy etc.) are **not in the data** (Cricsheet has no Indian women's domestic cricket),
so the domestic comparison asked for can't be made from ball-by-ball data. Ages are not in the data either; "young" is
approximated by "first capped in 2025 or later".

## 5. Women's game storylines

**WPL v men's IPL, same seasons, by phase** (separate stats side by side; never combined):

{phase_cmp}

- The powerplay gap has grown: {gap[(s0, 'powerplay')]:.2f} runs an over in {s0}, {gap[(s1, 'powerplay')]:.2f} in {s1}. The death gap
  went from {gap[(s0, 'death')]:.2f} to {gap[(s1, 'death')]:.2f}: WPL death overs are the closest phase to the men's game.

**WPL across seasons:**

{st}

- First-innings average rose from {SE.avg_first_inns.iloc[0]} ({SE.season.iloc[0]}) to {SE.avg_first_inns.iloc[-1]} ({SE.season.iloc[-1]}).
- Toss: winners chose to bowl {to['field_first']} times in {to['matches']} results and won {to['won_after_fielding']}
  ({100 * to['won_after_fielding'] / to['field_first']:.0f}%); after choosing to bat they won {to['won_after_batting']} of {to['bat_n']}.
- Chasing sides won {int(SE.chasing_won.sum())} of {int(SE.results.sum())} results overall.

## 6. Unique stats (WPL)

**Rivalries** (all ten pairs):

{h2h}

**Titles, finals and runs** (runs at the end of {LAST}):

{stk}

- Delhi Capitals have reached {dc['finals']} finals and won none.
- Mumbai Indians lead Gujarat Giants {mi_gg['Mumbai Indians']}-{mi_gg['Gujarat Giants']}.
- The {LAST} final ({fin['date']}, {fin['venue']}): {fin['winner']} won it chasing{' — the highest successful chase in the WPL: ' + R['highest_chases'][0] if fin['date'][8:10] + ' ' in R['highest_chases'][0] and fin['winner'] in R['highest_chases'][0] else ''}.

**Firsts and records:**
- Hundreds: {'; '.join(R['hundreds'])} ({len(R['hundreds'])} in the data).
- Five-wicket hauls: {'; '.join(R['fivefors'])}.
- Highest totals: {'; '.join(R['highest_totals'])}.
- Highest successful chases: {'; '.join(R['highest_chases'])}.
- Lowest totals defended: {'; '.join(R['lowest_defended'])}.
- Fastest fifties (balls): {'; '.join(R['fastest_fifties'])}.

**Grounds:**

{vt}

## 7. Opening fixture pack: RCB v MI, Match 1, Vadodara, 14 Jan 2027

Fixture added to `data/fixtures.csv` as official (source: the 4 Nov 2026 release); built as a **draft** in
`data/packs_draft/2027-01-14-royal-challengers-bengaluru-v-mumbai-indians-match-1.json` (not published until you approve).
The ground is mapped to Kotambi Stadium (`data/grounds.csv`); the release names the city only, and Aryan confirmed the ground (21 Nov 2026).

- Vadodara (Kotambi) in the data: {vad['matches']} WPL matches; records there: {', '.join(f'{SH[t]} {r}' for t, r in vad['teams'].items())} (won/played).
- What the pack has: head-to-head, form, venue record, phases, matchups, facts. **What needs work before publishing:**
  1. Squads in the pack are "players from the last 2 matches", not the official 2027 lists.
  2. Captains are not in `data/captains.csv` for WPL teams.
  3. Coverage is "not checked" for WPL (no official match-list audit yet).
  4. Bowler types for WPL bowlers are outside the scope you set for pace v spin, so pace v spin is partial.
  5. Its top facts are a six drought (Shabnim Ismail) and Nat Sciver-Brunt's average at the ground on 5 innings: small, and they
     need the "to verify" check.

## Names, sources and limitations
- Full names: 27 added from the official 2027 squad list (exact spelling), and Alice Capsey, Saika Ishaque, Lizelle Lee and Issy Wong from
  ESPNcricinfo profiles (`analysis/names/add_wpl_names.py`). Scorecard names shared by two registry players stay as they are.
- Fixed this session: "Royal Challengers Bangalore" (2023-24) is now renamed to Bengaluru for the WPL in `data/competitions.py`
  (it already was for the IPL), so team records join up. The site's Match Swingers outputs still carry the old label until
  that analysis is rerun.
- Match Swingers for the WPL are reused from `analysis/match_swingers` (2023-26 and 2026 views), not recomputed.
- Toss and chasing figures exclude matches in `source_gaps.csv`; none are WPL.
"""
(H / "findings.md").write_text(md, encoding="utf-8")
print("findings.md written", len(md))
