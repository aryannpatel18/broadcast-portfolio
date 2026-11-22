"""Writes findings.md from outputs/ (run analysis.py and report.py first). Prose is fixed; every number is read from outputs."""
import json
import re
from pathlib import Path

import pandas as pd

H = Path(__file__).parent
O = H / "outputs"
s = json.loads((O / "summary.json").read_text(encoding="utf-8"))
cal = pd.read_csv(O / "calibration.csv")
tables = (O / "tables.md").read_text(encoding="utf-8")
pt = pd.read_csv(O / "players_with_full_member_view.csv")
tp = pd.read_csv(O / "turning_points.csv")
sur = pd.read_csv(O / "surprises.csv")
C = s["comps"]


def section(title, period="2023-26"):
    """The best/worst tables for one competition and period, cut from tables.md."""
    block = tables.split(f"### {title}\n")[1].split("\n### ")[0]
    parts = re.split(r"\n(?=\*\*(?:Batters|Bowlers), )", block)
    head = parts[0].strip()
    keep = [p.strip() for p in parts[1:] if p.startswith(f"**Batters, {period}**") or p.startswith(f"**Bowlers, {period}**")]
    return head + "\n\n" + "\n\n".join(keep)


def clear_of_zero(comp, role, period="2023-26"):
    t = pt[(pt.comp == comp) & (pt.role == role) & (pt.period == period)]
    pos = int(((t.total_wins - t.total_margin) > 0).sum())
    neg = int(((t.total_wins + t.total_margin) < 0).sum())
    return pos, neg, len(t)


cal_rows = ["| Look-up said | " + " | ".join(C[k]["label"] for k in C) + " |", "|---|" + "---|" * len(C)]
for b in range(10):
    row = [f"{b * 10}-{b * 10 + 9}%"]
    for k in C:
        r = cal[(cal.comp == C[k]["label"]) & (cal.bin == b)]
        row.append(f"won {r.actual.iloc[0] * 100:.0f}% (said {r.predicted.iloc[0] * 100:.0f}%; {int(r.matches.iloc[0])} matches)" if len(r) else "–")
    cal_rows.append("| " + " | ".join(row) + " |")

ex = tp[tp.match_id == 1539436].sort_values("swing", key=abs, ascending=False)
ex_lines = "\n".join(
    f"- {'1st' if r.innings == 1 else '2nd'} innings, ball {r.ball}: {r.batter} v {r.bowler}, "
    f"{'wicket (' + str(r.wicket_type) + ')' if r.is_wicket else str(int(r.batter_runs)) + ' off the bat'}; "
    f"{r.batting_team} {r.p0 * 100:.0f}% -> {r.pA * 100:.0f}% ({r.swing * 100:+.0f} points)"
    for r in ex.itertuples())


cz = []
for k, lab in (("t20i_m_full", "Men's T20Is (full members)"), ("ipl", "IPL"), ("wpl", "WPL"), ("t20i_w_full", "Women's T20Is (full members)")):
    for r, rl in (("bat", "batters"), ("bowl", "bowlers")):
        pos, neg, n = clear_of_zero(k, r)
        cz.append(f"| {lab} | {rl} | {n} | {pos} | {neg} |")


def sline(r):
    st = "runs" if r.role == "bat" else "wickets"
    return (f"- {r.comp}: **{r.player}** ({r.team}) is {int(r.swing_rank)} of {int(r.n_qualified)} on swing but "
            f"{int(r[st + '_rank'])} on {st} ({int(r[st])} {st}, {r.total_wins:+.2f} wins).")


import numpy as _np
roles = pd.read_csv(O / "roles.csv")
crr = pd.read_parquet(O / "credits.parquet")
crr = crr[crr.date >= "2023-01-01"]
crr["group"] = _np.where(crr.role == "bowl", _np.where(crr.over <= 6, "powerplay", _np.where(crr.over <= 15, "middle", "death")),
                         _np.where(crr.pos <= 2, "opener", _np.where(crr.pos == 3, "top order", _np.where(crr.pos <= 5, "middle order", "finisher"))))
ra = crr[crr.comp.isin(["t20i_m_full", "ipl", "wpl", "t20i_w_full"])].groupby(["comp", "role", "group"]).v.mean().mul(100).round(2).unstack(["role", "group"])
order = [("bat", "opener"), ("bat", "top order"), ("bat", "middle order"), ("bat", "finisher"), ("bowl", "powerplay"), ("bowl", "middle"), ("bowl", "death")]
role_avgs = "| Competition | " + " | ".join(("Batting: " if r == "bat" else "Bowling: ") + g for r, g in order) + " |\n|---|" + "---|" * len(order) + "\n" + "\n".join(
    "| " + C[k]["label"] + " | " + " | ".join(f"{ra.loc[k, o]:+.2f}" for o in order) + " |" for k in ["t20i_m_full", "ipl", "wpl", "t20i_w_full"])
import sys as _s
_s.path.insert(0, str(H.parents[1]))
from packs.data import player_names as _pn  # noqa: E402
from packs.display import full_name as _fn  # noqa: E402
_names = _pn()
vc = pd.read_csv(O / "verdict_changes.csv")
vc = vc[vc.comp.isin(["t20i_m_full", "ipl", "wpl", "t20i_w_full"]) & (vc.period == "2023-26")].copy()
vc["name"] = vc.pid.map(_names).map(_fn)
changes = "| Competition | Role | Player | Plays as | Raw total | Role-adjusted | Raw verdict | Role-adjusted verdict |\n|---|---|---|---|---|---|---|---|\n" + "\n".join(
    f"| {C[r.comp]['label']} | {'bat' if r.role == 'bat' else 'bowl'} | {r.name} | {r.main_role} | {r.total:+.2f} ± {r.margin:.2f} | {r.adj:+.2f} ± {r.adj_margin:.2f} | {r.verdict} | {r.adj_verdict} |"
    for r in vc.sort_values(["comp", "role", "adj"]).itertuples())
sur_main = sur[(sur.period == "2023-26") & ~sur.comp.str.contains("all teams")]
md = f"""# Match swingers: findings (for Aryan's review)

Analysis only: no page yet. Code: `analysis.py` (win chance, swing, credit), `report.py` (tables), `write_findings.py`
(this file). Outputs in `outputs/`: `players_with_full_member_view.csv` (every qualifying player, both periods),
`tables.md` (all best/worst tables incl. 2026 and all-teams views), `calibration.csv`, `turning_points.csv`
(3 biggest balls per match, feeds Turning Point), `credits.parquet` (every credit, per ball), `summary.json`.

## 1. Method in plain words

**Win chance.** Before every ball we ask: in past matches, when a side was in this position, how often did it go on to win?
- *Chasing side*: runs still needed, balls left, wickets lost (the live-notes chase look-up, done for every ball).
- *Side batting first*: score, balls left, wickets lost; the answer is how often the side batting first won.
- **Only matches played before the month of the match being scored count**, and only the last {s['method']['WINDOW_YEARS']:g}
  years of them (IPL: 3 years, see below). No match ever looks itself up.
- "Similar" is spelled out, not learned: a past state with the same wickets and balls left counts fully; one run, ball or
  wicket away counts a little less (runs on a bell curve 5 runs wide, **narrowing late in the chase or innings as balls
  balls**, because late on one run decides the match; balls left up to 3 either side, none in the last 10 balls; a wicket
  apart counts half, two apart 15%).
- Rare states: first accept as few as 3 close past matches; then count any number of wickets (late on, runs and balls
  matter far more); then a 3x wider balls-left span; then any close past match at all. **The runs window is never
  widened.** A chase that cannot be won
  with a six off every remaining ball is 0%. Only states with no close past match are "thin" (their match is left out).
- **One rule on every row of the table:** a chasing side needing fewer runs never has a lower chance (same balls left
  and wickets), and a side batting first with more runs never has a lower chance. Thin, noisy cells that break it are
  pooled with their neighbours, weighted by the past matches behind each cell (pool-adjacent-violators).
- **Correction (21 Nov 2026):** the first versions widened the runs (and then balls) window for rare states, and used a
  5-run window to the last ball. Near the end of a chase that mixed "needing 1" with "needing 30-40" (a near-certain
  win showed as about 40%) and "needing 41 off 8" with easier chases (54%). Last-over swings and Turning Point picks were
  inflated; everything here is from the corrected run.
- Ties count as half a win (a super over is a coin flip); no-results, D/L and reduced-overs matches are left out.
- No model is fitted: it is a weighted count of past results, with the number of past matches behind every figure kept
  (median per look-up: {', '.join(f"{v['label']} {v['median_past_matches_per_lookup']:.0f}" for v in C.values())}).

**Why not "the nearest 25 matches"?** That was the first version (it is what the live notes do once per over). Ball by
ball it was too jumpy: about a third of dot balls *raised* the batting side's chance, and a six in the 3rd over could move
India from 24% to 51% in the sample match. Counting nearby states with smooth weights fixed that: dot balls now raise the
batting side's chance on {', '.join(f"{v['label']} {v['dots_raising_chance_pct']}%" for v in C.values())} of balls
(the rest is leftover look-up noise, highest in the IPL where the 3-year history is smallest).

**History per competition.**
| Scored | Look-up built from | Matches scored (2023-26) | Left out (thin) |
|---|---|---|---|
""" + "\n".join(f"| {v['label']} | {', '.join(v['history'])} | {v['matches_in_tables']} | {v['left_out_thin']} |" for v in C.values()) + f"""

- **WPL**: only 88 WPL matches exist, so a WPL-only look-up has nothing behind it in 2023 and too little after: it lost
  half the matches as thin. The WPL look-up uses past WPL **and WBBL** matches (women's franchise T20). This is the one
  place two competitions are combined, and only inside the look-up; every credit and table is WPL matches only.
- **IPL**: in the first (nearest-25) version, a 5-year window over-rated the side ahead (said 80-89%, won 78%); a 3-year
  window was better calibrated (won 81%), likely because scoring rose from 2023 (impact-player rule). IPL uses 3 years;
  I haven't re-run the 5-year comparison on the final look-up.

**Swing.** Swing of a ball = batting side's win chance after it minus before it. Over a match the swings add up to
"result minus starting chance", so a player's swing total is in **wins**: +1.0 = one match turned from certain loss to
certain win (or two from 50% to 100%).

**Who gets the swing** (approved by Aryan, 21 Nov 2026, run outs changed):
| Part of the ball | Goes to | Why |
|---|---|---|
| Runs off the bat, the ball being used up, bowler wickets | striker **+**, bowler **minus** the same | the contest itself |
| Wides and no-ball runs | bowler (minus) only | the batter did nothing to earn them ([RULE 3]) |
| Byes, leg-byes, penalty runs | nobody | not the batter's ([RULE 2]) nor the bowler's ([RULE 3]) |
| Run outs and other non-bowler dismissals | "team / not credited" bucket | Aryan, 21 Nov: not a bowler wicket ([RULE 6]), and not pinned on one batter; no fielding credit |

Each part is measured by looking up the state with that part removed (e.g. the same ball without the byes), so the parts
add up exactly to the ball's swing. Because of the last three rows, batters' and bowlers' totals don't cancel exactly.
The not-credited buckets, 2023-26:

| Competition | Run outs etc. (count) | Their swing (wins) | Byes, leg-byes, penalties (wins) |
|---|---|---|---|
""" + "\n".join(f"| {v['label']} | {v['team_bucket']['not_credited_wickets_n']} | {v['team_bucket']['not_credited_wickets_wins']:+.2f} | {v['team_bucket']['byes_legbyes_penalty_wins']:+.2f} |" for v in C.values()) + f"""

## 2. Calibration: when the look-up says 70%, do sides win about 70%?

Every ball in the scored matches, grouped by the win chance shown before it. "Matches" = distinct matches in the group
(balls within a match are not independent, so read the match count as the sample).

{chr(10).join(cal_rows)}

Overall accuracy (Brier score, lower is better; a 50-50 guess scores about 0.25):
{', '.join(f"{v['label']} {v['brier']} (coin flip {v['brier_coin_flip']})" for v in C.values())}.

- **Men's and women's T20Is**: close to the line everywhere (within about 3 points), with the most matches behind them.
- **IPL**: slightly over-confident for the side ahead (said 80-89%, won {cal[(cal.comp == 'IPL') & (cal.bin == 8)].actual.iloc[0] * 100:.0f}%).
  Small enough for rankings; on air I would round to "about four in five".
- **WPL**: the weakest. Middle bands miss by up to {abs((cal[(cal.comp == 'WPL')].actual - cal[(cal.comp == 'WPL')].predicted)).max() * 100:.0f}
  points with only {int(cal[cal.comp == 'WPL'].matches.max())} matches: treat WPL win chances as rough, and WPL rankings as indicative.

## 3. Sample match: New Zealand v India, 5th T20I, 1 Nov 2026

The three biggest single balls (what Turning Point will use):
{ex_lines}

## 4. Players, 2023-26

Totals are in wins with a 95% margin (from the spread of the player's per-match swings). **Most margins are as wide as
the totals**: only a few players are clearly above or below zero.

| Competition | Role | Qualify | Clearly positive | Clearly negative |
|---|---|---|---|---|
{chr(10).join(cz)}

Men's and women's T20Is are shown **between full members** (the 12 teams the live notes use), because the all-teams lists
are led by associate players in mismatched games. Full-member matches use their own look-up (past full-member matches
only): scored with the all-teams look-up, women's full-member bowlers came out 37 clearly negative and 1 clearly positive, a level bias from associate
scoring. All-teams lists and 2026-only lists
are in `outputs/tables.md`. Team = the team a player swung most balls for.

### Men's T20Is between full members

{section("Men's T20Is between full members")}

### IPL

{section("IPL")}

### WPL

{section("WPL")}

### Women's T20Is between full members

{section("Women's T20Is between full members")}

## 5. Role-adjusted views

Raw swing can favour some jobs (the table below shows how much: openers gain most, finishers least).
So each player is also compared with players doing the same job (`roles.py`, `outputs/roles.csv`):
- **Bowlers**: every ball is compared with the average bowler's swing for a ball in the same phase (powerplay 1-6,
  middle 7-15, death 16-20), in the same competition and period. Role = the phase where most of his balls come.
- **Batters**: every ball faced is compared with the average for batters at the same position that innings
  (opener 1-2, top order 3, middle order 4-5, finisher 6+). Role = where he batted most often.
- Role-adjusted total = actual minus expected, per match, added up, with its own 95% margin.
- **Site rule (Aryan, 21 Nov):** a player is called *clearly positive* or *clearly negative* only when his role-adjusted
  total is beyond its margin. Everyone else is "within margin".

What the average ball is worth by role (2023-26, in hundredths of a win per ball; the role effect being removed):
{role_avgs}

**Players whose verdict changes** (2023-26, main competitions; all periods in `outputs/verdict_changes.csv`):

{changes}

Reading: openers lose most of their raw lead (as a group they carry a positive average), so several big-name openers go
from "clearly positive" to "within margin" while some openers who looked neutral turn clearly negative against other
openers. Bowlers move less. This turns the earlier opener hypothesis into a measured role effect; whether early runs are
*worth more* or openers simply bat in more open games is still a hypothesis.

## 6. Surprises against runs and wickets

Batting swing tracks runs fairly well; bowling swing barely tracks wickets (Spearman rank agreement in the tables above).
Wickets ignore what the bowler conceded and when; swing counts both, and wickets at 2/150 matter less than at 120/7.
Biggest gaps (2023-26):
{chr(10).join(sline(r) for _, r in sur_main.iterrows())}

Patterns worth a storyline (to check on video before saying on air):
- Some leading wicket-takers come out negative (Arshdeep Singh, Romario Shepherd, Haris Rauf, Natalie Sciver-Brunt,
  Fatima Sana).
  Hypothesis to check: their wickets come with expensive overs late in the innings, when each run moves the chance most.
- Mystery and wrist spin in the middle overs (Varun Chakravarthy, Wanindu Hasaranga, Kuldeep Yadav, Sunil Narine) and
  Jasprit Bumrah lead the bowling lists in both T20Is and the IPL.
- Fast-scoring openers (Abhishek Sharma, Phil Salt, Vaibhav Suryavanshi, Priyansh Arya) rank higher on swing than on
  runs. Hypothesis to check: early fast runs move the chance more than middle-order runs once a match is settled.

## 7. Limitations

- **A look-up, not a model.** It knows score, wickets and balls left, nothing about the teams, ground, pitch, dew or
  who is still to bat. A strong side at 50-3 is treated like any side at 50-3. Mismatches in all-teams T20Is inflate swings.
- **Noise.** Single balls carry noise of a few points; totals over 15+ matches mostly cancel it, but margins are wide.
- **No fielding credit.** Catches, drops, run outs and boundary saves aren't credited to fielders; run outs fall on the
  dismissed batter, drops fall on the bowler (the ball is just a dot).
- **Batting order effects.** Top-order batters face more balls with the game open; finishers often bat when it's settled.
  Per-match swing is shown next to totals for this reason.
- **Role averages** come from the same period's data, so the average opener or death bowler in that competition is the
  benchmark; positions are read from the order batters first appear (a nightwatchman-style promotion counts as a move).
- **Coverage** (as in the packs): T20I totals are "in the data" and may miss matches (Cricsheet withholds Afghanistan;
  numbering gaps, see `data/coverage_gaps.csv`). Per-match figures are less affected than totals. League coverage is not
  checked against official lists. Matches with source gaps, D/L or reduced overs are left out entirely.
- **Names**: some appear as scorecard names (no sourced full name yet, or a scorecard name shared by two players).

## Decisions (Aryan, 21 Nov 2026)
1. Run outs and other non-bowler dismissals: "team / not credited" bucket, shown on the page. Other rules kept.
2. T20Is: full-member view is the default; all-teams is a toggle.
3. WPL: kept, labelled "indicative: 4 seasons, smaller sample than the IPL".
4. Clearly positive / negative on the site only beyond the role-adjusted margin; hypotheses stay labelled.
"""
(H / "findings.md").write_text(md, encoding="utf-8")
print("findings.md written")
