# Captain's Call: findings (for Aryan's review)

Analysis only: no page yet. Code: `analysis.py` (options and expected values), `calls.py` (calls, agreement),
`write_findings.py` (this file). Outputs: `outputs/options.parquet` (every option for every over), `outputs/calls.parquet`
(one row per over), `outputs/teams.csv`, `outputs/biggest_2026.csv`, `outputs/summary.json`.

_Expected values only: nothing here says what another bowler would actually have done._

## 1. Method in plain words

**Scope.** IPL and men's T20Is between full members, 2023-26, full-length matches with a result: 281 IPL matches (10,882 overs), 309 Men's T20Is (full members) matches (11,763 overs).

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
from 2019-22 first innings: each extra wicket down at the start of over 16 meant 4.5 fewer
runs in overs 16-20.

## 2. Does the expected over match what happened?

Before comparing with captains, a check on the over model itself (the overs actually bowled, 2023-26):

| Expected runs (fifth of overs) | Overs | Expected (mean) | Actual (mean) |
|---|---|---|---|
| (2.8930000000000002, 6.65] | 4,529 | 5.81 | 7.13 |
| (6.65, 7.746] | 4,529 | 7.21 | 8.24 |
| (7.746, 8.784] | 4,529 | 8.26 | 9.05 |
| (8.784, 10.173] | 4,530 | 9.43 | 9.65 |
| (10.173, 20.144] | 4,528 | 11.92 | 11.05 |

By phase and how much the bowler had bowled in that phase before:

| Phase | Bowler's balls in that phase before | Overs | Expected runs | Actual runs | Expected wkts | Actual wkts |
|---|---|---|---|---|---|---|
| death | <30 balls | 728 | 10.08 | 9.96 | 0.45 | 0.51 |
| death | 30-100 | 908 | 10.09 | 9.91 | 0.49 | 0.49 |
| death | 100-300 | 1,852 | 10.28 | 10.00 | 0.51 | 0.53 |
| death | 300+ | 1,591 | 10.38 | 10.00 | 0.49 | 0.50 |
| middle | <30 balls | 858 | 8.33 | 9.03 | 0.24 | 0.30 |
| middle | 30-100 | 1,121 | 8.52 | 9.17 | 0.27 | 0.29 |
| middle | 100-300 | 2,792 | 8.35 | 8.61 | 0.28 | 0.30 |
| middle | 300+ | 5,715 | 7.92 | 8.37 | 0.28 | 0.29 |
| powerplay | <30 balls | 747 | 8.01 | 9.35 | 0.22 | 0.28 |
| powerplay | 30-100 | 772 | 8.32 | 9.16 | 0.23 | 0.26 |
| powerplay | 100-300 | 1,923 | 7.93 | 9.06 | 0.25 | 0.30 |
| powerplay | 300+ | 3,638 | 7.73 | 8.87 | 0.25 | 0.27 |

- Higher expected runs do mean more runs, but the spread is narrow: one over is mostly luck (correlation of expected and
  actual runs 0.27), so single-over calls are weak evidence; totals over hundreds of overs are where it means something.
- Death overs: right on average, including bowlers with under 30 death balls (when captains did use them).
- Powerplay and middle overs: about 0.5-1 run an over low across the board (scoring rose in 2023-26 against the 3-year
  history), a little more for bowlers new to the phase. This shifts all options alike, so calls change little.

## 3. Agreement with captains

| Competition | Overs | Matches | Options per over (median) | Agree (this over) | Agree (keeping overs) | Within 0.5 pts | Saving-overs check changed the call |
|---|---|---|---|---|---|---|---|
| IPL | 10,882 | 281 | 3 | 38.9% | 38.5% | 79.1% | 2.6% |
| Men's T20Is (full members) | 11,763 | 309 | 3 | 34.7% | 34.5% | 75.6% | 3.1% |

Verdict per over: IPL: close call 58.1%, agree 38.5%, data's call 3.4%; Men's T20Is (full members): close call 62.5%, agree 34.5%, data's call 3.0%.
"Agree" = the captain chose the data's call; "close call" = a different bowler within the margin or under 2 points;
"data's call" = a different bowler, clearly behind on expected values.

"Within 0.5 pts" = the captain's choice was expected to be no more than half a win-chance point worse than the call:
most disagreements are close calls. **With the role rules a typical over has only 3
eligible bowlers ("options per over" counts those), so picking at random among them would agree about one time in
3 - close to what captains score.** Agreement mostly says the captain picked a
regular in the role; the useful signal is the small share of clear calls.

Agreement by phase (keeping overs):

| Competition | Powerplay | Middle | Death |
|---|---|---|---|
| IPL | 42.1% | 28.5% | 53.7% |
| Men's T20Is (full members) | 35.6% | 27.0% | 48.8% |

**By team** (sides with 100+ overs). "Avg expected gap" = how much better, on expected values, the data's call was than the
captain's choice, per over. "Chosen overs: expected / actual" = the chosen bowlers' expected change in win chance v what the
overs actually did (bowling side's view, points per over). Captains aren't in Cricsheet's data, so this is by team;
per-captain figures need a sourced list of who captained each match.

| Competition | Bowling side | Overs | Options per over | Agree | Within 0.5 pts | Avg expected gap (pts) | Chosen overs: expected | Chosen overs: actual |
|---|---|---|---|---|---|---|---|---|
| IPL | Royal Challengers Bengaluru | 1114 | 2.6 | 53% | 82% | 0.27 | -0.23 | -0.27 |
| IPL | Chennai Super Kings | 1081 | 2.8 | 46% | 83% | 0.20 | -0.24 | -0.34 |
| IPL | Mumbai Indians | 1105 | 2.9 | 39% | 76% | 0.41 | -0.31 | -0.65 |
| IPL | Delhi Capitals | 1068 | 2.3 | 38% | 77% | 0.30 | -0.52 | -0.32 |
| IPL | Gujarat Titans | 1135 | 2.6 | 38% | 81% | 0.13 | -0.07 | -0.17 |
| IPL | Rajasthan Royals | 1144 | 2.3 | 37% | 79% | 0.21 | -0.41 | -0.53 |
| IPL | Kolkata Knight Riders | 980 | 3.0 | 36% | 82% | 0.14 | -0.25 | -0.25 |
| IPL | Sunrisers Hyderabad | 1109 | 3.4 | 36% | 80% | 0.32 | -0.45 | -0.62 |
| IPL | Punjab Kings | 1080 | 2.9 | 31% | 71% | 0.54 | -0.81 | -0.86 |
| IPL | Lucknow Super Giants | 1066 | 3.1 | 29% | 81% | 0.15 | -0.37 | -0.52 |
| Men's T20Is (full members) | India | 1660 | 2.9 | 41% | 80% | 0.28 | +0.63 | +0.30 |
| Men's T20Is (full members) | Pakistan | 1205 | 2.5 | 38% | 76% | 0.32 | +0.47 | -0.07 |
| Men's T20Is (full members) | Sri Lanka | 1103 | 2.6 | 37% | 77% | 0.27 | +0.40 | -0.43 |
| Men's T20Is (full members) | Zimbabwe | 893 | 2.6 | 36% | 77% | 0.30 | +0.22 | -0.54 |
| Men's T20Is (full members) | New Zealand | 1313 | 2.7 | 35% | 73% | 0.43 | +0.09 | -0.31 |
| Men's T20Is (full members) | Bangladesh | 946 | 2.8 | 35% | 75% | 0.33 | +0.30 | +0.32 |
| Men's T20Is (full members) | Ireland | 490 | 2.3 | 34% | 81% | 0.14 | +0.30 | -0.74 |
| Men's T20Is (full members) | South Africa | 1026 | 3.0 | 32% | 73% | 0.41 | +0.00 | -0.40 |
| Men's T20Is (full members) | Australia | 877 | 4.5 | 31% | 74% | 0.34 | +0.40 | -0.36 |
| Men's T20Is (full members) | West Indies | 1232 | 3.8 | 29% | 70% | 0.45 | +0.17 | -0.78 |
| Men's T20Is (full members) | England | 1018 | 3.2 | 29% | 77% | 0.28 | +0.07 | -0.23 |

_Expected values only: nothing here says what another bowler would actually have done._

**How much the role rules changed the calls** (old model v new, same overs): the data's call changed type (pace <-> spin)
in 5,442 of 21,321 overs (26%):

- death pace->spin: 43 overs
- death spin->pace: 1,296 overs
- middle pace->spin: 2,017 overs
- middle spin->pace: 304 overs
- powerplay pace->spin: 156 overs
- powerplay spin->pace: 1,626 overs

Of the old model's clear calls, 446 of 1487 changed type. Unusual options worth
considering: IPL 4.4% of overs, Men's T20Is (full members) 2.1% of overs.

## 4. The 10 biggest disagreements of 2026

Only overs labelled "data's call" (gap beyond its margin and 2+ points), ranked by the expected gap, with what the chosen
over actually did:

1. (IPL) 29 Apr 2026, Mumbai Indians bowling to Sunrisers Hyderabad, over 16 (chasing 244, 193/3): captain chose Allah Mohammad Ghazanfar (expected -15.5 pts for the bowling side), data's call Jasprit Bumrah (-2.1 pts; gap 13.4 ± 4.9). The over went 19 runs, 0 wkt; bowling side's win chance moved -20.7 pts.
   Why the data favoured it: Jasprit Bumrah: death 8.4 runs and 0.50 wickets an over (456 balls); Allah Mohammad Ghazanfar: 9.8 and 0.44 (67 balls). These batters in this situation: x1.34 runs v Jasprit Bumrah, x1.70 v Allah Mohammad Ghazanfar (phase record, set or new, record v type, required rate).
2. (IPL) 24 May 2026, Delhi Capitals bowling to Kolkata Knight Riders, over 7 (chasing 204, 55/1): captain chose M Tiwari (expected -8.7 pts for the bowling side), data's call Kuldeep Yadav (+3.8 pts; gap 12.5 ± 5.4). The over went 9 runs, 0 wkt; bowling side's win chance moved -2.9 pts.
   Why the data favoured it: Kuldeep Yadav: middle-overs 8.4 runs and 0.33 wickets an over (1112 balls); M Tiwari: 9.7 and 0.28 (6 balls). These batters in this situation: x0.99 runs v Kuldeep Yadav, x1.15 v M Tiwari (phase record, set or new, record v type, required rate).
3. (IPL) 04 Apr 2026, Mumbai Indians bowling to Delhi Capitals, over 9 (chasing 163, 54/2): captain chose Corbin Bosch (expected -12.4 pts for the bowling side), data's call Mitchell Santner (-2.6 pts; gap 9.7 ± 2.9). The over went 12 runs, 0 wkt; bowling side's win chance moved -14.0 pts.
   Why the data favoured it: Mitchell Santner: middle-overs 8.5 runs and 0.25 wickets an over (1176 balls); Corbin Bosch: 9.8 and 0.31 (390 balls). Batting hand: Mitchell Santner x0.93 runs v these batters' hands (right-hander (991 balls v that hand); right-hander (991 balls v that hand)); Corbin Bosch x1.01. These batters in this situation: x0.92 runs v Mitchell Santner, x1.24 v Corbin Bosch (phase record, set or new, record v type, required rate).
4. (IPL) 26 Apr 2026, Kolkata Knight Riders bowling to Lucknow Super Giants, over 12 (chasing 156, 67/2): captain chose Kartik Tyagi (expected -9.5 pts for the bowling side), data's call Sunil Narine (-0.2 pts; gap 9.3 ± 3.9). The over went 7 runs, 0 wkt; bowling side's win chance moved -1.0 pts.
   Why the data favoured it: Sunil Narine: middle-overs 6.8 runs and 0.21 wickets an over (1926 balls); Kartik Tyagi: 9.8 and 0.27 (36 balls). Batting hand: Sunil Narine x1.06 runs v these batters' hands (left-hander (818 balls v that hand); left-hander (818 balls v that hand)); Kartik Tyagi x1.00. These batters in this situation: x1.04 runs v Sunil Narine, x1.13 v Kartik Tyagi (phase record, set or new, record v type, required rate).
5. (IPL) 10 May 2026, Mumbai Indians bowling to Royal Challengers Bengaluru, over 17 (chasing 167, 131/6): captain chose Deepak Chahar (expected -8.4 pts for the bowling side), data's call Jasprit Bumrah (+0.5 pts; gap 8.9 ± 5.5). The over went 6 runs, 0 wkt; bowling side's win chance moved +3.3 pts.
   Why the data favoured it: Jasprit Bumrah: death 8.4 runs and 0.49 wickets an over (492 balls); Deepak Chahar: 11.9 and 0.46 (34 balls). These batters in this situation: x1.10 runs v Jasprit Bumrah, x1.11 v Deepak Chahar (phase record, set or new, record v type, required rate).
6. (Men's T20Is (full members)) 29 Jan 2026, West Indies bowling to South Africa, over 12 (chasing 222, 129/1): captain chose Jayden Seales (expected -7.6 pts for the bowling side), data's call Roston Chase (+1.1 pts; gap 8.7 ± 4.0). The over went 25 runs, 0 wkt; bowling side's win chance moved -18.6 pts.
   Why the data favoured it: Roston Chase: middle-overs 7.1 runs and 0.28 wickets an over (804 balls); Jayden Seales: 8.9 and 0.34 (90 balls). Batting hand: Roston Chase x0.91 runs v these batters' hands (left-hander (462 balls v that hand); left-hander (462 balls v that hand)); Jayden Seales x1.01. These batters in this situation: x1.33 runs v Roston Chase, x1.53 v Jayden Seales (phase record, set or new, record v type, required rate).
7. (IPL) 09 Apr 2026, Kolkata Knight Riders bowling to Lucknow Super Giants, over 12 (chasing 182, 90/3): captain chose Kartik Tyagi (expected -10.3 pts for the bowling side), data's call Sunil Narine (-2.1 pts; gap 8.2 ± 5.3). The over went 6 runs, 1 wkt; bowling side's win chance moved +4.3 pts.
   Why the data favoured it: Sunil Narine: middle-overs 6.8 runs and 0.21 wickets an over (1926 balls); Kartik Tyagi: 9.8 and 0.27 (36 balls). These batters in this situation: x1.18 runs v Sunil Narine, x1.23 v Kartik Tyagi (phase record, set or new, record v type, required rate).
8. (IPL) 24 May 2026, Delhi Capitals bowling to Kolkata Knight Riders, over 13 (chasing 204, 115/3): captain chose M Tiwari (expected -3.7 pts for the bowling side), data's call Axar Patel (+4.5 pts; gap 8.2 ± 3.9). The over went 11 runs, 0 wkt; bowling side's win chance moved -3.6 pts.
   Why the data favoured it: Axar Patel: middle-overs 8.5 runs and 0.28 wickets an over (1086 balls); M Tiwari: 9.7 and 0.28 (6 balls). These batters in this situation: x0.94 runs v Axar Patel, x1.15 v M Tiwari (phase record, set or new, record v type, required rate).
9. (Men's T20Is (full members)) 16 Feb 2026, Australia bowling to Sri Lanka, over 15 (chasing 182, 121/2): captain chose Marcus Stoinis (expected -3.4 pts for the bowling side), data's call Cooper Connolly (+4.3 pts; gap 7.7 ± 4.8). The over went 20 runs, 0 wkt; bowling side's win chance moved -32.1 pts.
   Why the data favoured it: Cooper Connolly: middle-overs 6.3 runs and 0.33 wickets an over (311 balls); Marcus Stoinis: 7.6 and 0.31 (797 balls). These batters in this situation: x1.25 runs v Cooper Connolly, x1.35 v Marcus Stoinis (phase record, set or new, record v type, required rate).
10. (IPL) 16 Apr 2026, Punjab Kings bowling to Mumbai Indians, over 8 (67/2): captain chose Xavier Bartlett (expected -10.1 pts for the bowling side), data's call Cooper Connolly (-2.4 pts; gap 7.7 ± 4.2). The over went 7 runs, 0 wkt; bowling side's win chance moved +0.1 pts.
   Why the data favoured it: Cooper Connolly: middle-overs 8.0 runs and 0.28 wickets an over (353 balls); Xavier Bartlett: 10.1 and 0.26 (304 balls). These batters in this situation: x1.18 runs v Cooper Connolly, x1.24 v Xavier Bartlett (phase record, set or new, record v type, required rate).

What stands out: specialists held back (Jasprit Bumrah, Josh Hazlewood, Sunil Narine, Kuldeep Yadav, Lockie Ferguson)
while a less proven bowler bowled a key over, and a few death overs where a spinner or part-timer had the better record.
**Selection bias (Aryan's note):** part-timers bowl death overs in soft moments (a big total already posted, the tail in,
a slow pitch), so their death records look better than they would be in a tight finish. The 60-ball rule and the
league-relative records reduce this but can't remove it: a "data's call" for a part-timer at the death is a question to
put to the captain, not evidence he erred. When part-timers did bowl at the death they went as expected (section 2) -
but those were the moments captains chose.
The actual result of the over is shown for context only: one over is mostly luck, and it says nothing about the other
bowler.

_Expected values only: nothing here says what another bowler would actually have done._

## 5. Selection bias: do spinners and part-timers bowl their death overs in soft moments?

Death overs actually bowled, 2023-26, by who bowled them (situation at the start of the over; `bias.py`):

| Competition | Who bowled the death over | Overs | Batters' death quality (1 = avg) | New batter in | Wickets down | Chase: median required rate | Chase overs needing under 10 | Expected runs | Actual runs |
|---|---|---|---|---|---|---|---|---|---|
| IPL | pace regular | 1322 | 1.06 | 56% | 4.7 | 13.5 | 33% | 11.8 | 10.7 |
| IPL | part-timer (pace) | 652 | 1.06 | 58% | 4.8 | 13.1 | 35% | 12.0 | 11.0 |
| IPL | spinner | 451 | 1.06 | 61% | 4.6 | 10.0 | 49% | 9.7 | 9.4 |
| IPL | type unknown | 69 | 1.07 | 52% | 4.5 | 11.8 | 44% | 10.3 | 10.8 |
| Men's T20Is (full members) | pace regular | 1408 | 1.05 | 58% | 5.3 | 12.0 | 38% | 9.3 | 9.6 |
| Men's T20Is (full members) | part-timer (pace) | 477 | 1.05 | 59% | 5.3 | 14.0 | 32% | 9.9 | 10.0 |
| Men's T20Is (full members) | spinner | 556 | 1.05 | 60% | 5.3 | 12.0 | 39% | 8.0 | 8.6 |
| Men's T20Is (full members) | type unknown | 104 | 1.04 | 57% | 5.2 | 6.0 | 69% | 8.7 | 9.3 |

- **IPL: partly yes.** Spinners' death overs come in easier chases: median required rate 10.0
  against 13.5 for pace regulars, and
  49% of their chase overs needed under 10 an over
  (pace regulars 33%), with a new batter in a little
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
