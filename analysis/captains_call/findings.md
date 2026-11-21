# Captain's Call: findings (for Aryan's review)

Analysis only: no page yet. Code: `analysis.py` (options and expected values), `calls.py` (calls, agreement),
`write_findings.py` (this file). Outputs: `outputs/options.parquet` (every option for every over), `outputs/calls.parquet`
(one row per over), `outputs/teams.csv`, `outputs/biggest_2026.csv`, `outputs/summary.json`.

_Expected values only: nothing here says what another bowler would actually have done._

## 1. Method in plain words

**Scope.** IPL and men's T20Is between full members, 2023-26, full-length matches with a result: 281 IPL matches (10,873 overs), 305 Men's T20Is (full members) matches (11,597 overs).

**No hindsight.** Everything about a bowler or batter comes from men's T20 matches before the 1st of the match's month,
last 3 years (T20Is and the men's leagues in the data, The Hundred left out; combined only for player records and labelled
so). The match state is the score at the start of the over.

**Options before an over.** Players in the bowling side's XI who have bowled at least 120 balls in that history, with
overs left and who didn't bowl the previous over. The bowler who actually bowled is always an option. Players with almost
no bowling record aren't options (the captain may know better: see limitations).

**Expected over for each option.**
1. His runs and wickets per ball in this phase (powerplay 1-6, middle 7-15, death 16-20), **measured against the average
   for the league and phase where he bowled them**, then scaled to this competition's own phase average. (Found while
   checking: 61 BBL death balls at 7.9 an over, mostly at about 141/5, made a part-timer look cheaper than IPL death
   specialists; a BBL death over is now "a bit better than the BBL average", not "cheap by IPL standards".) With few balls
   in the phase he is pulled toward his own overall record, itself pulled toward average (as if 120 such balls were added
   for runs, 300 for wickets). Not toward the phase average: that is made of bowlers captains chose for the phase.
2. Adjusted for the two batters at the crease, who count equally:
   - each batter's record against this bowler (if 30+ balls) or against his type (pace / spin, from `bowler_types.csv`),
     league-relative as above, pulled toward "average" when small (60 balls for runs, 120 for wickets);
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

**Data's call** = the option with the best expected change for the bowling side, **among bowlers with 60+ balls in that
phase in the previous 3 years** (Aryan, 21 Nov). Others stay listed as options, labelled "little data in this phase",
never the call.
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
| (4.318, 7.066] | 4,494 | 6.53 | 7.65 |
| (7.066, 7.823] | 4,494 | 7.46 | 8.50 |
| (7.823, 8.576] | 4,495 | 8.20 | 8.83 |
| (8.576, 9.655] | 4,493 | 9.06 | 9.58 |
| (9.655, 17.187] | 4,494 | 10.82 | 10.54 |

By phase and how much the bowler had bowled in that phase before:

| Phase | Bowler's balls in that phase before | Overs | Expected runs | Actual runs | Expected wkts | Actual wkts |
|---|---|---|---|---|---|---|
| death | <30 balls | 725 | 9.98 | 9.97 | 0.45 | 0.50 |
| death | 30-100 | 901 | 9.83 | 9.89 | 0.48 | 0.49 |
| death | 100-300 | 1,838 | 9.68 | 10.01 | 0.50 | 0.52 |
| death | 300+ | 1,577 | 9.67 | 10.00 | 0.48 | 0.50 |
| middle | <30 balls | 856 | 8.15 | 9.03 | 0.24 | 0.30 |
| middle | 30-100 | 1,118 | 8.26 | 9.16 | 0.27 | 0.29 |
| middle | 100-300 | 2,781 | 8.14 | 8.60 | 0.28 | 0.30 |
| middle | 300+ | 5,654 | 7.76 | 8.37 | 0.27 | 0.29 |
| powerplay | <30 balls | 735 | 8.29 | 9.30 | 0.21 | 0.28 |
| powerplay | 30-100 | 760 | 8.65 | 9.18 | 0.23 | 0.26 |
| powerplay | 100-300 | 1,916 | 8.13 | 9.07 | 0.24 | 0.30 |
| powerplay | 300+ | 3,609 | 8.02 | 8.86 | 0.25 | 0.27 |

- Higher expected runs do mean more runs, but the spread is narrow: one over is mostly luck (correlation of expected and
  actual runs 0.20), so single-over calls are weak evidence; totals over hundreds of overs are where it means something.
- Death overs: right on average, including bowlers with under 30 death balls (when captains did use them).
- Powerplay and middle overs: about 0.5-1 run an over low across the board (scoring rose in 2023-26 against the 3-year
  history), a little more for bowlers new to the phase. This shifts all options alike, so calls change little.

## 3. Agreement with captains

| Competition | Overs | Matches | Options per over (median) | Agree (this over) | Agree (keeping overs) | Within 0.5 pts | Saving-overs check changed the call |
|---|---|---|---|---|---|---|---|
| IPL | 10,873 | 281 | 4 | 30.6% | 30.1% | 65.1% | 2.9% |
| Men's T20Is (full members) | 11,597 | 305 | 4 | 28.6% | 28.3% | 64.3% | 3.2% |

Verdict per over: IPL: close call 61.7%, agree 30.1%, data's call 8.2%; Men's T20Is (full members): close call 65.4%, agree 28.3%, data's call 6.3%.
"Agree" = the captain chose the data's call; "close call" = a different bowler within the margin or under 2 points;
"data's call" = a different bowler, clearly behind on expected values.

"Within 0.5 pts" = the captain's choice was expected to be no more than half a win-chance point worse than the call:
most disagreements are close calls. With a median of 4 options, picking at random
would agree about one time in five.

Agreement by phase (keeping overs):

| Competition | Powerplay | Middle | Death |
|---|---|---|---|
| IPL | 28.5% | 25.5% | 41.6% |
| Men's T20Is (full members) | 28.1% | 23.4% | 39.2% |

**By team** (sides with 100+ overs). "Avg expected gap" = how much better, on expected values, the data's call was than the
captain's choice, per over. "Chosen overs: expected / actual" = the chosen bowlers' expected change in win chance v what the
overs actually did (bowling side's view, points per over). Captains aren't in Cricsheet's data, so this is by team;
per-captain figures need a sourced list of who captained each match.

| Competition | Bowling side | Overs | Options per over | Agree | Within 0.5 pts | Avg expected gap (pts) | Chosen overs: expected | Chosen overs: actual |
|---|---|---|---|---|---|---|---|---|
| IPL | Royal Challengers Bengaluru | 1114 | 3.6 | 52% | 74% | 0.50 | -0.17 | -0.29 |
| IPL | Kolkata Knight Riders | 980 | 4.1 | 30% | 62% | 0.90 | -0.19 | -0.25 |
| IPL | Rajasthan Royals | 1144 | 4.1 | 30% | 68% | 0.55 | +0.08 | -0.56 |
| IPL | Chennai Super Kings | 1081 | 3.7 | 30% | 64% | 0.77 | -0.15 | -0.34 |
| IPL | Delhi Capitals | 1068 | 3.5 | 29% | 65% | 0.68 | -0.12 | -0.35 |
| IPL | Sunrisers Hyderabad | 1105 | 4.1 | 29% | 73% | 0.42 | -0.33 | -0.66 |
| IPL | Mumbai Indians | 1105 | 4.0 | 27% | 59% | 1.01 | -0.13 | -0.70 |
| IPL | Gujarat Titans | 1135 | 4.1 | 27% | 60% | 0.88 | +0.23 | -0.21 |
| IPL | Lucknow Super Giants | 1062 | 4.3 | 24% | 64% | 0.60 | -0.06 | -0.54 |
| IPL | Punjab Kings | 1079 | 4.6 | 23% | 59% | 0.93 | -0.36 | -0.89 |
| Men's T20Is (full members) | Sri Lanka | 1103 | 3.4 | 34% | 68% | 0.51 | +0.71 | -0.41 |
| Men's T20Is (full members) | Pakistan | 1205 | 3.3 | 32% | 71% | 0.36 | +0.67 | -0.04 |
| Men's T20Is (full members) | Bangladesh | 945 | 3.2 | 32% | 67% | 0.55 | +0.37 | +0.34 |
| Men's T20Is (full members) | India | 1650 | 4.3 | 30% | 66% | 0.66 | +0.71 | +0.26 |
| Men's T20Is (full members) | Ireland | 490 | 4.0 | 30% | 61% | 0.71 | +0.21 | -0.71 |
| Men's T20Is (full members) | South Africa | 1026 | 3.9 | 28% | 64% | 0.65 | +0.14 | -0.43 |
| Men's T20Is (full members) | New Zealand | 1313 | 3.5 | 26% | 63% | 0.70 | +0.32 | -0.32 |
| Men's T20Is (full members) | West Indies | 1231 | 4.7 | 26% | 60% | 0.78 | +0.26 | -0.81 |
| Men's T20Is (full members) | Zimbabwe | 893 | 3.9 | 25% | 60% | 0.74 | +0.55 | -0.51 |
| Men's T20Is (full members) | Australia | 803 | 6.3 | 24% | 61% | 0.62 | +0.74 | -0.35 |
| Men's T20Is (full members) | England | 938 | 4.5 | 21% | 62% | 0.65 | +0.01 | -0.26 |

_Expected values only: nothing here says what another bowler would actually have done._

## 4. The 10 biggest disagreements of 2026

Only overs labelled "data's call" (gap beyond its margin and 2+ points), ranked by the expected gap, with what the chosen
over actually did:

1. (IPL) 30 Apr 2026, Gujarat Titans bowling to Royal Challengers Bengaluru, over 18 (136/8): captain chose Arshad Khan (expected -25.3 pts for the bowling side), data's call Washington Sundar (-1.3 pts; gap 24.0 ± 9.7). The over went 7 runs, 0 wkt; bowling side's win chance moved -1.2 pts.
   Why the data favoured it: Washington Sundar: death 9.6 runs and 0.46 wickets an over (72 balls); Arshad Khan: 13.3 and 0.42 (56 balls). Matchups overall: v Washington Sundar x0.85 runs (231 balls v spin; 38 balls v spin); v Arshad Khan x1.00 (type unknown; type unknown).
2. (IPL) 29 Apr 2026, Mumbai Indians bowling to Sunrisers Hyderabad, over 16 (chasing 244, 193/3): captain chose AM Ghazanfar (expected -6.5 pts for the bowling side), data's call Jasprit Bumrah (+7.9 pts; gap 14.4 ± 5.0). The over went 19 runs, 0 wkt; bowling side's win chance moved -21.1 pts.
   Why the data favoured it: Jasprit Bumrah: death 7.8 runs and 0.51 wickets an over (456 balls); AM Ghazanfar: 10.2 and 0.47 (67 balls). Matchups overall: v Jasprit Bumrah x0.95 runs (763 balls v pace; 230 balls v pace); v AM Ghazanfar x1.19 (682 balls v spin; 160 balls v spin).
3. (IPL) 11 May 2026, Punjab Kings bowling to Delhi Capitals, over 19 (chasing 211, 194/6): captain chose Yash Thakur (expected -24.2 pts for the bowling side), data's call Cooper Connolly (-10.5 pts; gap 13.7 ± 11.0). The over went 22 runs, 1 wkt; bowling side's win chance moved -28.8 pts.
   Why the data favoured it: Cooper Connolly: death 10.0 runs and 0.43 wickets an over (67 balls); Yash Thakur: 11.6 and 0.40 (158 balls).
4. (Men's T20Is (full members)) 22 Oct 2026, New Zealand bowling to India, over 20 (chasing 226, 218/6): captain chose Matt Henry (expected +9.6 pts for the bowling side), data's call LH Ferguson (+23.1 pts; gap 13.5 ± 9.9). The over went 12 runs, 0 wkt; bowling side's win chance moved -27.2 pts.
   Why the data favoured it: LH Ferguson: death 7.8 runs and 0.49 wickets an over (376 balls); Matt Henry: 10.0 and 0.64 (128 balls).
5. (IPL) 18 Apr 2026, Royal Challengers Bengaluru bowling to Delhi Capitals, over 4 (chasing 176, 22/3): captain chose Rasikh Salam (expected -25.1 pts for the bowling side), data's call Josh Hazlewood (-12.0 pts; gap 13.1 ± 7.5). The over went 9 runs, 0 wkt; bowling side's win chance moved -19.8 pts.
   Why the data favoured it: Josh Hazlewood: powerplay 7.9 runs and 0.31 wickets an over (414 balls); Rasikh Salam: 10.9 and 0.22 (24 balls).
6. (IPL) 26 Apr 2026, Kolkata Knight Riders bowling to Lucknow Super Giants, over 12 (chasing 156, 67/2): captain chose Kartik Tyagi (expected -11.7 pts for the bowling side), data's call Sunil Narine (-0.3 pts; gap 11.4 ± 4.0). The over went 7 runs, 0 wkt; bowling side's win chance moved -1.2 pts.
   Why the data favoured it: Sunil Narine: middle-overs 6.7 runs and 0.21 wickets an over (1926 balls); Kartik Tyagi: 10.5 and 0.23 (36 balls). Batting hand: Sunil Narine x1.06 runs v these batters' hands (left-hander (818 balls v that hand); left-hander (818 balls v that hand)); Kartik Tyagi x1.00. Matchups overall: v Sunil Narine x1.03 runs (215 balls v spin; 88 balls v this bowler); v Kartik Tyagi x1.09 (340 balls v pace; 1511 balls v pace).
7. (IPL) 03 May 2026, Punjab Kings bowling to Gujarat Titans, over 19 (chasing 164, 147/5): captain chose Arshdeep Singh (expected -18.2 pts for the bowling side), data's call Cooper Connolly (-6.9 pts; gap 11.3 ± 9.6). The over went 6 runs, 1 wkt; bowling side's win chance moved +22.3 pts.
   Why the data favoured it: Cooper Connolly: death 10.0 runs and 0.43 wickets an over (67 balls); Arshdeep Singh: 11.5 and 0.47 (696 balls). Matchups overall: v Cooper Connolly x1.02 runs (113 balls v spin; 229 balls v spin); v Arshdeep Singh x1.11 (179 balls v pace; 348 balls v pace).
8. (IPL) 24 May 2026, Delhi Capitals bowling to Kolkata Knight Riders, over 7 (chasing 204, 55/1): captain chose M Tiwari (expected -3.6 pts for the bowling side), data's call Kuldeep Singh Yadav (+7.7 pts; gap 11.3 ± 5.8). The over went 9 runs, 0 wkt; bowling side's win chance moved -2.9 pts.
   Why the data favoured it: Kuldeep Singh Yadav: middle-overs 8.3 runs and 0.34 wickets an over (1112 balls); M Tiwari: 9.3 and 0.26 (6 balls). Matchups overall: v Kuldeep Singh Yadav x0.85 runs (68 balls v spin; 266 balls v spin); v M Tiwari x0.99 (64 balls v pace; 360 balls v pace).
9. (IPL) 30 Apr 2026, Gujarat Titans bowling to Royal Challengers Bengaluru, over 20 (155/8): captain chose Arshad Khan (expected -15.9 pts for the bowling side), data's call Washington Sundar (-4.7 pts; gap 11.2 ± 3.6). The over went 0 runs, 2 wkt; bowling side's win chance moved +3.9 pts.
   Why the data favoured it: Washington Sundar: death 9.6 runs and 0.46 wickets an over (72 balls); Arshad Khan: 13.3 and 0.42 (56 balls). Matchups overall: v Washington Sundar x0.85 runs (231 balls v spin; 38 balls v spin); v Arshad Khan x1.00 (type unknown; type unknown).
10. (IPL) 28 Apr 2026, Punjab Kings bowling to Rajasthan Royals, over 18 (chasing 223, 188/4): captain chose Arshdeep Singh (expected -12.2 pts for the bowling side), data's call Cooper Connolly (-1.6 pts; gap 10.6 ± 6.4). The over went 17 runs, 0 wkt; bowling side's win chance moved -25.5 pts.
   Why the data favoured it: Cooper Connolly: death 10.0 runs and 0.43 wickets an over (67 balls); Arshdeep Singh: 11.3 and 0.49 (720 balls). Matchups overall: v Cooper Connolly x1.02 runs (170 balls v spin; 18 balls v spin); v Arshdeep Singh x1.17 (211 balls v pace; 65 balls v pace).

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

## 5. Limitations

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
