"""Writes findings.md from outputs/ (run analysis.py and calls.py first). Prose fixed; numbers read from outputs."""
import json
from pathlib import Path

import pandas as pd

H = Path(__file__).parent
O = H / "outputs"
s = json.loads((O / "summary.json").read_text(encoding="utf-8"))
C = pd.read_parquet(O / "calls.parquet")
LAB = {"ipl": "IPL", "t20i_m_full": "Men's T20Is (full members)"}
B = pd.read_csv(O / "bias.csv")
TC = json.loads((O / "type_changes.json").read_text(encoding="utf-8"))
biast = ["| Competition | Who bowled the death over | Overs | Batters' death quality (1 = avg) | New batter in | Wickets down | Chase: median required rate | Chase overs needing under 10 | Expected runs | Actual runs |",
         "|---|---|---|---|---|---|---|---|---|---|"]
for r in B.itertuples():
    biast.append(f"| {LAB[r.comp]} | {r.group} | {r.overs} | {r.bat_quality:.2f} | {r.new_batter_pct:.0f}% | {r.wkts_down:.1f} | {r.chase_rrr_median:.1f} | {r.chase_rrr_under_10_pct:.0f}% | {r.exp_runs:.1f} | {r.runs:.1f} |")
tct = "\n".join(f"- {k}: {v:,} overs" for k, v in TC["by"].items())
NOTE = "_Expected values only: nothing here says what another bowler would actually have done._"


def pct(x):
    return f"{100 * x:.0f}%"


agree = ["| Competition | Overs | Matches | Options per over (median) | Agree (this over) | Agree (keeping overs) | Within 0.5 pts | Saving-overs check changed the call |",
         "|---|---|---|---|---|---|---|---|"]
for k, v in s["comps"].items():
    agree.append(f"| {LAB[k]} | {v['overs']:,} | {v['matches']} | {v['median_options']:.0f} | {v['agree_pct']}% | {v['agree_keep_pct']}% | {v['near_pct']}% | {v['saving_flag_pct']}% |")
phase = ["| Competition | Powerplay | Middle | Death |", "|---|---|---|---|"]
for k, v in s["comps"].items():
    b = v["by_phase_agree_keep"]
    phase.append(f"| {LAB[k]} | {b['powerplay']}% | {b['middle']}% | {b['death']}% |")

C["near"] = C.gap <= 0.005
tm = C.groupby(["comp", "bowl_team"]).agg(overs=("agree", "size"), opts=("n_options", "mean"), agree=("agree_keep", "mean"),
                                          near=("near", "mean"), gap=("gap", "mean"), exp=("actual_exp", "mean"),
                                          act=("actual_bowl_swing", "mean")).reset_index()
tm = tm[tm.overs >= 100].sort_values(["comp", "agree"], ascending=[True, False])
teams = ["| Competition | Bowling side | Overs | Options per over | Agree | Within 0.5 pts | Avg expected gap (pts) | Chosen overs: expected | Chosen overs: actual |",
         "|---|---|---|---|---|---|---|---|---|"]
for r in tm.itertuples():
    teams.append(f"| {LAB[r.comp]} | {r.bowl_team} | {r.overs} | {r.opts:.1f} | {pct(r.agree)} | {pct(r.near)} | {100 * r.gap:.2f} | {100 * r.exp:+.2f} | {100 * r.act:+.2f} |")

C["exp_bin"] = pd.cut(C.act_n, [-1, 30, 100, 300, 10 ** 6], labels=["<30 balls", "30-100", "100-300", "300+"])
cal = C.groupby(["phase", "exp_bin"], observed=True).agg(overs=("runs", "size"), e=("actual_exp_runs", "mean"), a=("runs", "mean"),
                                                         ew=("actual_exp_wkts", "mean"), aw=("wkts", "mean")).reset_index()
calt = ["| Phase | Bowler's balls in that phase before | Overs | Expected runs | Actual runs | Expected wkts | Actual wkts |",
        "|---|---|---|---|---|---|---|"]
for r in cal.itertuples():
    calt.append(f"| {r.phase} | {r.exp_bin} | {r.overs:,} | {r.e:.2f} | {r.a:.2f} | {r.ew:.2f} | {r.aw:.2f} |")
C["q"] = pd.qcut(C.actual_exp_runs, 5)
q = C.groupby("q", observed=True).agg(n=("runs", "size"), e=("actual_exp_runs", "mean"), a=("runs", "mean")).reset_index()
qt = ["| Expected runs (fifth of overs) | Overs | Expected (mean) | Actual (mean) |", "|---|---|---|---|"]
for r in q.itertuples():
    qt.append(f"| {r.q} | {r.n:,} | {r.e:.2f} | {r.a:.2f} |")

big = "\n".join(f"{i}. ({LAB[b['comp']]}) {b['text']}\n   Why the data favoured it: {b['reason']}." for i, b in enumerate(s["biggest_2026"], 1))
allc = C
corr = C.actual_exp_runs.corr(C.runs)
md = f"""# Captain's Call: findings (for Aryan's review)

Analysis only: no page yet. Code: `analysis.py` (options and expected values), `calls.py` (calls, agreement),
`write_findings.py` (this file). Outputs: `outputs/options.parquet` (every option for every over), `outputs/calls.parquet`
(one row per over), `outputs/teams.csv`, `outputs/biggest_2026.csv`, `outputs/summary.json`.

{NOTE}

## 1. Method in plain words

**Scope.** IPL and men's T20Is between full members, 2023-26, full-length matches with a result: {', '.join(f"{v['matches']} {LAB[k]} matches ({v['overs']:,} overs)" for k, v in s['comps'].items())}.

**No hindsight.** Everything about a bowler or batter comes from men's T20 matches before the 1st of the match's month,
last 3 years (T20Is and the men's leagues in the data, The Hundred left out; combined only for player records and labelled
so). The match state is the score at the start of the over.

**Options before an over.** Players in the bowling side's XI who have bowled at least 120 balls in that history, with
overs left and who didn't bowl the previous over. The bowler who actually bowled is always an option. Players with almost
no bowling record aren't options (the captain may know better: see limitations).

**Cricket roles (Aryan, 21 Nov, after "a spinner as the 18th-over call is not credible").** A bowler can be the data's
call only if he is a regular in the phase AND his type is normal for that over in that league:
- 60+ balls in that phase in the last 3 years, and at least 25% of his balls in that phase;
- his type (pace / spin; `data/bowler_kind.csv`: sourced `bowler_types.csv` first, then the hackathon players file,
  known for 97% of IPL and 95% of full-member T20I balls) bowls at least 15% of that over-number in that league, measured
  from matches before the month (spin at the 18th over in the IPL is below that line).
Bowlers outside these rules stay listed as options. One who rates clearly better than the call (2+ points, beyond the
margin) is labelled **"unusual option worth considering"** - a separate label, never the call.

**Expected over for each option.**
1. His runs and wickets per ball in this phase (powerplay 1-6, middle 7-15, death 16-20), **measured against the average
   for the league and phase where he bowled them**, then scaled to this competition's own phase average. (Found while
   checking: 61 BBL death balls at 7.9 an over, mostly at about 141/5, made a part-timer look cheaper than IPL death
   specialists; a BBL death over is now "a bit better than the BBL average", not "cheap by IPL standards".) With few balls
   in the phase he is pulled toward **the average for his bowling type in that phase in that league** (e.g. spin at the
   death in the IPL; Aryan, 21 Nov), as if 120 such balls were added for runs, 300 for wickets.
2. Adjusted for the two batters at the crease, who count equally, and the match situation:
   - each batter's runs and dismissals per ball **in this phase**, league-relative (his strike rate / boundary hitting there);
   - **set or new**: balls he has faced so far this innings (0-5, 6-15, 16-30, 31+), with multipliers measured from
     2019-22 (before the scored period);
   - **required rate and wickets in hand** (chases), or wickets in hand (batting first), multipliers from 2019-22;
   - each batter's record against this bowler (if 30+ balls) or against his type, relative to his overall record (his
     tilt against pace or spin), league-relative, pulled toward "no difference" when small;
   - **batting hand**: the bowler's record against left- or right-handers relative to his record against everyone,
     pulled toward "no difference" with 120 balls. Hands come from the hackathon players file
     (`data/batting_hand.csv`, built by `analysis/names/batting_hand.py` with the cricket-portfolio name-matching rules;
     known for 92% of IPL balls and 84% of full-member T20I balls in scope; unknown = no adjustment).
3. Six balls of that = expected runs and wickets for the over.
4. Turned into the expected change in the batting side's win chance with the Match Swingers look-up: state at the start
   of the over -> state after the expected runs, for 0, 1 or 2+ wickets weighted by their chance. **Last over** (found
   while checking: valuing it as "1 ball left" made last-over gaps far too big): in a chase, the chance the over goes
   for at least the runs needed, with real last overs' spread around the expected runs (sd 5.6 runs); batting first, the
   chase's starting chance at the new target.

**Data's call** = the option with the best expected change for the bowling side **among bowlers who pass the role rules**.
**Shown only when clear** (Aryan, 21 Nov): the gap between the call and the captain's choice must be beyond its error
margin (95%, from how uncertain each bowler's record is, times how much a run and a wicket move the chance at that
moment) **and** at least 2 win-chance points. Otherwise the over is a **close call: either choice is reasonable**.
**Keeping overs for later** (the saving-overs check): before over 16, if the call would leave the side's three best death
bowlers with fewer overs between them than death overs remaining, while another option would not, the call becomes the
best option that doesn't. Death bowlers are ranked by runs an over plus the runs a wicket is worth at the death, measured
from 2019-22 first innings: each extra wicket down at the start of over 16 meant {s['wicket_worth_runs_death']:.1f} fewer
runs in overs 16-20.

## 2. Does the expected over match what happened?

Before comparing with captains, a check on the over model itself (the overs actually bowled, 2023-26):

{chr(10).join(qt)}

By phase and how much the bowler had bowled in that phase before:

{chr(10).join(calt)}

- Higher expected runs do mean more runs, but the spread is narrow: one over is mostly luck (correlation of expected and
  actual runs {corr:.2f}), so single-over calls are weak evidence; totals over hundreds of overs are where it means something.
- Death overs: right on average, including bowlers with under 30 death balls (when captains did use them).
- Powerplay and middle overs: about 0.5-1 run an over low across the board (scoring rose in 2023-26 against the 3-year
  history), a little more for bowlers new to the phase. This shifts all options alike, so calls change little.

## 3. Agreement with captains

{chr(10).join(agree)}

Verdict per over: {"; ".join(f"{LAB[k]}: " + ", ".join(f"{a} {b}%" for a, b in v["verdicts"].items()) for k, v in s["comps"].items())}.
"Agree" = the captain chose the data's call; "close call" = a different bowler within the margin or under 2 points;
"data's call" = a different bowler, clearly behind on expected values.

"Within 0.5 pts" = the captain's choice was expected to be no more than half a win-chance point worse than the call:
most disagreements are close calls. **With the role rules a typical over has only {s['comps']['ipl']['median_options']:.0f}
eligible bowlers ("options per over" counts those), so picking at random among them would agree about one time in
{s['comps']['ipl']['median_options']:.0f} - close to what captains score.** Agreement mostly says the captain picked a
regular in the role; the useful signal is the small share of clear calls.

Agreement by phase (keeping overs):

{chr(10).join(phase)}

**By team** (sides with 100+ overs). "Avg expected gap" = how much better, on expected values, the data's call was than the
captain's choice, per over. "Chosen overs: expected / actual" = the chosen bowlers' expected change in win chance v what the
overs actually did (bowling side's view, points per over). Captains aren't in Cricsheet's data, so this is by team;
per-captain figures need a sourced list of who captained each match.

{chr(10).join(teams)}

{NOTE}

**How much the role rules changed the calls** (old model v new, same overs): the data's call changed type (pace <-> spin)
in {TC["changed"]:,} of {TC["overs"]:,} overs ({100 * TC["changed"] / TC["overs"]:.0f}%):

{tct}

Of the old model's clear calls, {TC["old_clear_changed"]} of {TC["old_clear"]} changed type. Unusual options worth
considering: {", ".join(f"{LAB[k]} {v.get('unusual_pct', 0)}% of overs" for k, v in s["comps"].items())}.

## 4. The 10 biggest disagreements of 2026

Only overs labelled "data's call" (gap beyond its margin and 2+ points), ranked by the expected gap, with what the chosen
over actually did:

{big}

What stands out: specialists held back (Jasprit Bumrah, Josh Hazlewood, Sunil Narine, Kuldeep Yadav, Lockie Ferguson)
while a less proven bowler bowled a key over, and a few death overs where a spinner or part-timer had the better record.
**Selection bias (Aryan's note):** part-timers bowl death overs in soft moments (a big total already posted, the tail in,
a slow pitch), so their death records look better than they would be in a tight finish. The 60-ball rule and the
league-relative records reduce this but can't remove it: a "data's call" for a part-timer at the death is a question to
put to the captain, not evidence he erred. When part-timers did bowl at the death they went as expected (section 2) -
but those were the moments captains chose.
The actual result of the over is shown for context only: one over is mostly luck, and it says nothing about the other
bowler.

{NOTE}

## 5. Selection bias: do spinners and part-timers bowl their death overs in soft moments?

Death overs actually bowled, 2023-26, by who bowled them (situation at the start of the over; `bias.py`):

{chr(10).join(biast)}

- **IPL: partly yes.** Spinners' death overs come in easier chases: median required rate {B[(B.comp == "ipl") & (B.group == "spinner")].chase_rrr_median.iloc[0]:.1f}
  against {B[(B.comp == "ipl") & (B.group == "pace regular")].chase_rrr_median.iloc[0]:.1f} for pace regulars, and
  {B[(B.comp == "ipl") & (B.group == "spinner")].chase_rrr_under_10_pct.iloc[0]:.0f}% of their chase overs needed under 10 an over
  (pace regulars {B[(B.comp == "ipl") & (B.group == "pace regular")].chase_rrr_under_10_pct.iloc[0]:.0f}%), with a new batter in a little
  more often. The batters' own death-overs quality is the same. So IPL spinners' death numbers are partly soft-moment
  numbers - one reason they can no longer be the death call.
- **Men's T20Is: no clear difference** in required rate, wickets or batter quality between the groups.
- Part-timers (pace) bowl in much the same situations as pace regulars in the IPL; in T20Is in harder chases.

## 6. Limitations

- **Expected values only.** No output says what another bowler would have done.
- **What the data can't see:** field settings, pitch and dew, injuries and niggles, a bowler's form that day, the plan
  for the batters still to come, match-ups the captain knew about (weaknesses not yet in the data; batting hand where unknown), and
  tactics such as holding a bowler for a specific batter.
- **Options:** only XI players with 120+ T20 balls before the month; a debutant or rarely-used bowler isn't an option
  unless he actually bowled the over. Bowler type is known for part of the bowlers (others get no type adjustment).
- **Expected over:** expected runs, not the full spread; wickets as a chance of 0, 1 or 2+. Last over of the first
  innings is valued at the state with one ball left (small approximation).
- **One over at a time:** the same bowler can be the best option for several overs running (e.g. a leading spinner in
  the powerplay); the page names the data's bowler only on clear calls for this reason.
- **Saving overs** is a simple rule (top three death bowlers' remaining overs v death overs left), not a full plan of every
  remaining over; the consecutive-overs rule is only applied to the current over.
- **Coverage:** T20I records are "in the data" (Cricsheet withholds Afghanistan matches, and Afghanistan matches against
  full members are missing from both the records and the scored matches); league coverage not checked.
- **Win chances** come from the Match Swingers look-up, with its calibration and limits (see that findings file).

## Decisions (Aryan, 21 Nov 2026)
1. The data's call needs 60+ balls in that phase (previous 3 years); others are listed as "little data in this phase".
2. Agreement stays per team; per-match captains not sourced for now.
3. A data's call is shown only beyond its margin and at least 2 points; otherwise "close call: either choice is reasonable".
4. Batting hand from the hackathon players file, matched as in the cricket-portfolio namelib; left/right matchups added.
"""
(H / "findings.md").write_text(md, encoding="utf-8")
print("findings.md written")
