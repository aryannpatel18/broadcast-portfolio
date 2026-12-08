# Match swingers: findings (for Aryan's review)

Analysis only: no page yet. Code: `analysis.py` (win chance, swing, credit), `report.py` (tables), `write_findings.py`
(this file). Outputs in `outputs/`: `players_with_full_member_view.csv` (every qualifying player, both periods),
`tables.md` (all best/worst tables incl. 2026 and all-teams views), `calibration.csv`, `turning_points.csv`
(3 biggest balls per match, feeds Turning Point), `credits.parquet` (every credit, per ball), `summary.json`.

## 1. Method in plain words

**Win chance.** Before every ball we ask: in past matches, when a side was in this position, how often did it go on to win?
- *Chasing side*: runs still needed, balls left, wickets lost (the live-notes chase look-up, done for every ball).
- *Side batting first*: score, balls left, wickets lost; the answer is how often the side batting first won.
- **Only matches played before the month of the match being scored count**, and only the last 5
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
  (median per look-up: Men's T20Is 921, IPL 159, WPL 206, Women's T20Is 531, Men's T20Is between full members 263, Women's T20Is between full members 195).

**Why not "the nearest 25 matches"?** That was the first version (it is what the live notes do once per over). Ball by
ball it was too jumpy: about a third of dot balls *raised* the batting side's chance, and a six in the 3rd over could move
India from 24% to 51% in the sample match. Counting nearby states with smooth weights fixed that: dot balls now raise the
batting side's chance on Men's T20Is 0.9%, IPL 7.1%, WPL 5.3%, Women's T20Is 1.9%, Men's T20Is between full members 5.6%, Women's T20Is between full members 3.2% of balls
(the rest is leftover look-up noise, highest in the IPL where the 3-year history is smallest).

**History per competition.**
| Scored | Look-up built from | Matches scored (2023-26) | Left out (thin) |
|---|---|---|---|
| Men's T20Is | t20i_m | 1876 | 5 |
| IPL | ipl | 277 | 4 |
| WPL | wpl, wbbl | 86 | 2 |
| Women's T20Is | t20i_w | 1365 | 1 |
| Men's T20Is between full members | t20i_m | 307 | 2 |
| Women's T20Is between full members | t20i_w | 279 | 1 |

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
| Men's T20Is | 1876 | -59.07 | +82.78 |
| IPL | 185 | -5.37 | +11.98 |
| WPL | 78 | -2.27 | +3.06 |
| Women's T20Is | 2397 | -82.45 | +57.55 |
| Men's T20Is between full members | 215 | -6.37 | +12.25 |
| Women's T20Is between full members | 334 | -9.91 | +12.77 |

## 2. Calibration: when the look-up says 70%, do sides win about 70%?

Every ball in the scored matches, grouped by the win chance shown before it. "Matches" = distinct matches in the group
(balls within a match are not independent, so read the match count as the sample).

| Look-up said | Men's T20Is | IPL | WPL | Women's T20Is | Men's T20Is between full members | Women's T20Is between full members |
|---|---|---|---|---|---|---|
| 0-9% | won 2% (said 4%; 1156 matches) | won 4% (said 6%; 132 matches) | won 8% (said 6%; 45 matches) | won 1% (said 4%; 860 matches) | won 3% (said 5%; 163 matches) | won 3% (said 6%; 171 matches) |
| 10-19% | won 12% (said 15%; 1349 matches) | won 16% (said 15%; 184 matches) | won 18% (said 15%; 63 matches) | won 13% (said 15%; 942 matches) | won 14% (said 15%; 220 matches) | won 11% (said 14%; 211 matches) |
| 20-29% | won 23% (said 25%; 1525 matches) | won 22% (said 25%; 228 matches) | won 29% (said 25%; 69 matches) | won 24% (said 25%; 992 matches) | won 26% (said 26%; 264 matches) | won 24% (said 25%; 215 matches) |
| 30-39% | won 30% (said 35%; 1559 matches) | won 32% (said 35%; 245 matches) | won 40% (said 35%; 70 matches) | won 35% (said 35%; 1061 matches) | won 34% (said 35%; 269 matches) | won 31% (said 35%; 231 matches) |
| 40-49% | won 45% (said 46%; 1876 matches) | won 43% (said 46%; 274 matches) | won 46% (said 46%; 86 matches) | won 44% (said 45%; 1170 matches) | won 45% (said 46%; 303 matches) | won 42% (said 46%; 279 matches) |
| 50-59% | won 55% (said 55%; 1600 matches) | won 52% (said 54%; 261 matches) | won 47% (said 55%; 82 matches) | won 55% (said 54%; 1360 matches) | won 55% (said 55%; 295 matches) | won 53% (said 55%; 242 matches) |
| 60-69% | won 68% (said 65%; 1449 matches) | won 64% (said 65%; 251 matches) | won 54% (said 65%; 76 matches) | won 63% (said 65%; 1104 matches) | won 65% (said 65%; 261 matches) | won 62% (said 65%; 221 matches) |
| 70-79% | won 77% (said 75%; 1390 matches) | won 73% (said 75%; 248 matches) | won 73% (said 75%; 72 matches) | won 74% (said 75%; 1023 matches) | won 72% (said 75%; 262 matches) | won 75% (said 75%; 218 matches) |
| 80-89% | won 86% (said 85%; 1162 matches) | won 84% (said 85%; 211 matches) | won 80% (said 85%; 67 matches) | won 87% (said 85%; 901 matches) | won 87% (said 84%; 216 matches) | won 88% (said 85%; 219 matches) |
| 90-99% | won 98% (said 97%; 1047 matches) | won 98% (said 94%; 132 matches) | won 99% (said 96%; 51 matches) | won 97% (said 96%; 876 matches) | won 98% (said 95%; 140 matches) | won 98% (said 95%; 178 matches) |

Overall accuracy (Brier score, lower is better; a 50-50 guess scores about 0.25):
Men's T20Is 0.1571 (coin flip 0.2471), IPL 0.1858 (coin flip 0.2481), WPL 0.1852 (coin flip 0.2469), Women's T20Is 0.1558 (coin flip 0.2488), Men's T20Is between full members 0.1766 (coin flip 0.2474), Women's T20Is between full members 0.1562 (coin flip 0.249).

- **Men's and women's T20Is**: close to the line everywhere (within about 3 points), with the most matches behind them.
- **IPL**: slightly over-confident for the side ahead (said 80-89%, won 84%).
  Small enough for rankings; on air I would round to "about four in five".
- **WPL**: the weakest. Middle bands miss by up to 11
  points with only 86 matches: treat WPL win chances as rough, and WPL rankings as indicative.

## 3. Sample match: New Zealand v India, 5th T20I, 1 Nov 2026

The three biggest single balls (what Turning Point will use):
- 2nd innings, ball 8.3: DJ Mitchell v CV Varun, wicket (caught); New Zealand 59% -> 44% (-15 points)
- 1st innings, ball 19.6: Arshdeep Singh v AF Milne, 1 off the bat; India 57% -> 70% (+13 points)
- 2nd innings, ball 8.3: DJ Mitchell v CV Varun, wicket (caught); New Zealand 40% -> 29% (-11 points)
- 2nd innings, ball 10.5: TL Seifert v Abhishek Sharma, 6 off the bat; New Zealand 39% -> 48% (+9 points)
- 2nd innings, ball 6.6: DJ Mitchell v CV Varun, 6 off the bat; New Zealand 27% -> 36% (+9 points)
- 1st innings, ball 19.2: Nithish Kumar Reddy v AF Milne, wicket (caught); India 62% -> 55% (-8 points)

## 4. Players, 2023-26

Totals are in wins with a 95% margin (from the spread of the player's per-match swings). **Most margins are as wide as
the totals**: only a few players are clearly above or below zero.

| Competition | Role | Qualify | Clearly positive | Clearly negative |
|---|---|---|---|---|
| Men's T20Is (full members) | batters | 119 | 8 | 12 |
| Men's T20Is (full members) | bowlers | 90 | 5 | 7 |
| IPL | batters | 100 | 10 | 5 |
| IPL | bowlers | 84 | 1 | 11 |
| WPL | batters | 48 | 7 | 4 |
| WPL | bowlers | 42 | 0 | 8 |
| Women's T20Is (full members) | batters | 100 | 13 | 15 |
| Women's T20Is (full members) | bowlers | 87 | 4 | 8 |

Men's and women's T20Is are shown **between full members** (the 12 teams the live notes use), because the all-teams lists
are led by associate players in mismatched games. Full-member matches use their own look-up (past full-member matches
only): scored with the all-teams look-up, women's full-member bowlers came out 37 clearly negative and 1 clearly positive, a level bias from associate
scoring. All-teams lists and 2026-only lists
are in `outputs/tables.md`. Team = the team a player swung most balls for.

### Men's T20Is between full members

Same win chances as the all-teams table; only matches where both sides are full members count.

Matches scored: 307 of 309 (since 2023; 2 left out: too few similar past matches). Look-up history: t20i_m.

**Batters, 2023-26** (minimum 15 matches; 119 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Abhishek Sharma | India | 58 | +4.01 ± 1.78 | +0.069 ± 0.031 | 1971 |
| 2 | Mitch Marsh | Australia | 34 | +3.08 ± 2.83 | +0.091 ± 0.083 | 1328 |
| 3 | Philip Salt | England | 42 | +2.69 ± 1.81 | +0.064 ± 0.043 | 1599 |
| 4 | Tim Seifert | New Zealand | 40 | +1.95 ± 1.64 | +0.049 ± 0.041 | 1420 |
| 5 | Harry Brook | England | 40 | +1.88 ± 2.38 | +0.047 ± 0.059 | 1305 |
| 6 | Glenn Maxwell | Australia | 22 | +1.66 ± 3.02 | +0.075 ± 0.137 | 668 |
| 7 | Travis Head | Australia | 24 | +1.51 ± 1.18 | +0.063 ± 0.049 | 752 |
| 8 | Finn Allen | New Zealand | 31 | +1.45 ± 0.99 | +0.047 ± 0.032 | 1115 |
| 9 | Sahibzada Farhan | Pakistan | 34 | +1.40 ± 1.31 | +0.041 ± 0.039 | 1197 |
| 10 | Suryakumar Yadav | India | 57 | +1.26 ± 2.00 | +0.022 ± 0.035 | 1624 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Roston Chase | West Indies | 37 | -1.44 ± 1.05 | -0.039 ± 0.028 | 726 |
| 2 | Ryan Burl | Zimbabwe | 39 | -1.32 ± 1.10 | -0.034 ± 0.028 | 788 |
| 3 | Wessly Madhevere | Zimbabwe | 22 | -1.32 ± 0.34 | -0.060 ± 0.016 | 313 |
| 4 | Axar Patel | India | 44 | -1.24 ± 1.17 | -0.028 ± 0.027 | 601 |
| 5 | Dion Myers | Zimbabwe | 20 | -1.17 ± 0.49 | -0.058 ± 0.025 | 380 |
| 6 | Maheesh Theekshana | Sri Lanka | 27 | -1.16 ± 0.83 | -0.043 ± 0.031 | 116 |
| 7 | Rishad Hossain | Bangladesh | 25 | -1.11 ± 0.65 | -0.044 ± 0.026 | 209 |
| 8 | Kamindu Mendis | Sri Lanka | 36 | -1.03 ± 1.53 | -0.029 ± 0.042 | 693 |
| 9 | Charith Asalanka | Sri Lanka | 37 | -0.91 ± 1.27 | -0.025 ± 0.034 | 780 |
| 10 | T Musekiwa | Zimbabwe | 20 | -0.88 ± 0.77 | -0.044 ± 0.038 | 189 |


Rank agreement with runs (Spearman): 0.50.

**Bowlers, 2023-26** (minimum 15 matches; 90 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Varun Chakravarthy | India | 35 | +2.18 ± 1.59 | +0.062 ± 0.045 | 65 |
| 2 | Adil Rashid | England | 51 | +2.07 ± 1.52 | +0.041 ± 0.030 | 72 |
| 3 | Jasprit Bumrah | India | 29 | +1.83 ± 1.33 | +0.063 ± 0.046 | 47 |
| 4 | Mustafizur Rahman | Bangladesh | 30 | +1.63 ± 1.66 | +0.054 ± 0.055 | 39 |
| 5 | Wanindu Hasaranga | Sri Lanka | 39 | +1.54 ± 1.29 | +0.040 ± 0.033 | 70 |
| 6 | Axar Patel | India | 59 | +1.49 ± 1.88 | +0.025 ± 0.032 | 67 |
| 7 | Mahedi Hasan | Bangladesh | 28 | +1.49 ± 1.72 | +0.053 ± 0.062 | 45 |
| 8 | Gudakesh Motie | West Indies | 38 | +1.13 ± 1.65 | +0.030 ± 0.043 | 44 |
| 9 | Kuldeep Yadav | India | 25 | +1.08 ± 1.57 | +0.043 ± 0.063 | 46 |
| 10 | Mohammad Nawaz | Pakistan | 27 | +0.89 ± 1.36 | +0.033 ± 0.050 | 39 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Shamar Joseph | West Indies | 23 | -1.52 ± 1.23 | -0.066 ± 0.053 | 33 |
| 2 | Marcus Stoinis | Australia | 19 | -1.46 ± 1.07 | -0.077 ± 0.056 | 23 |
| 3 | Romario Shepherd | West Indies | 51 | -1.39 ± 2.13 | -0.027 ± 0.042 | 54 |
| 4 | Sam Curran | England | 35 | -1.28 ± 1.58 | -0.037 ± 0.045 | 32 |
| 5 | Shadab Khan | Pakistan | 27 | -1.26 ± 1.18 | -0.047 ± 0.044 | 19 |
| 6 | Dilshan Madushanka | Sri Lanka | 16 | -1.21 ± 0.98 | -0.076 ± 0.061 | 14 |
| 7 | BJ McCarthy | Ireland | 15 | -1.18 ± 1.56 | -0.079 ± 0.104 | 17 |
| 8 | C Campher | Ireland | 16 | -1.07 ± 0.64 | -0.067 ± 0.040 | 5 |
| 9 | Lungi Ngidi | South Africa | 25 | -0.95 ± 1.57 | -0.038 ± 0.063 | 25 |
| 10 | Haris Rauf | Pakistan | 29 | -0.92 ± 1.92 | -0.032 ± 0.066 | 52 |


Rank agreement with wickets (Spearman): 0.31.

### IPL

Matches scored: 277 of 281 (since 2023; 4 left out: too few similar past matches). Look-up history: ipl.

**Batters, 2023-26** (minimum 15 matches; 100 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Virat Kohli | Royal Challengers Bengaluru | 58 | +3.42 ± 1.93 | +0.059 ± 0.033 | 2712 |
| 2 | Shubman Gill | Gujarat Titans | 58 | +3.14 ± 2.19 | +0.054 ± 0.038 | 2698 |
| 3 | Vaibhav Suryavanshi | Rajasthan Royals | 22 | +2.83 ± 1.57 | +0.129 ± 0.071 | 1028 |
| 4 | Philip Salt | Royal Challengers Bengaluru | 38 | +2.45 ± 1.39 | +0.065 ± 0.036 | 1258 |
| 5 | Sai Sudharsan | Gujarat Titans | 50 | +2.39 ± 1.60 | +0.048 ± 0.032 | 2370 |
| 6 | Yashasvi Jaiswal | Rajasthan Royals | 58 | +2.38 ± 1.54 | +0.041 ± 0.027 | 2046 |
| 7 | Shreyas Iyer | Punjab Kings | 41 | +2.16 ± 2.23 | +0.053 ± 0.054 | 1453 |
| 8 | Heinrich Klaasen | Sunrisers Hyderabad | 51 | +1.98 ± 1.91 | +0.039 ± 0.037 | 2038 |
| 9 | Abhishek Sharma | Sunrisers Hyderabad | 52 | +1.97 ± 1.92 | +0.038 ± 0.037 | 1712 |
| 10 | Priyansh Arya | Punjab Kings | 28 | +1.93 ± 1.39 | +0.069 ± 0.050 | 909 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Deepak Jagbir Hooda | Lucknow Super Giants | 25 | -1.47 ± 1.02 | -0.059 ± 0.041 | 260 |
| 2 | Hardik Pandya | Mumbai Indians | 45 | -1.43 ± 1.21 | -0.032 ± 0.027 | 992 |
| 3 | MS Dhoni | Chennai Super Kings | 35 | -1.06 ± 1.21 | -0.030 ± 0.035 | 461 |
| 4 | Ayush Badoni | Lucknow Super Giants | 43 | -1.01 ± 1.03 | -0.024 ± 0.024 | 1017 |
| 5 | Aiden Markram | Lucknow Super Giants | 45 | -0.97 ± 1.20 | -0.022 ± 0.027 | 1144 |
| 6 | Sherfane Rutherford | Gujarat Titans | 16 | -0.91 ± 0.83 | -0.057 ± 0.052 | 414 |
| 7 | Naman Dhir | Mumbai Indians | 29 | -0.85 ± 1.06 | -0.029 ± 0.037 | 710 |
| 8 | Bhuvneshwar Kumar | Sunrisers Hyderabad | 19 | -0.82 ± 1.27 | -0.043 ± 0.067 | 113 |
| 9 | Rahul Tripathi | Sunrisers Hyderabad | 24 | -0.74 ± 0.89 | -0.031 ± 0.037 | 493 |
| 10 | Shardul Thakur | Kolkata Knight Riders | 18 | -0.74 ± 0.87 | -0.041 ± 0.049 | 176 |


Rank agreement with runs (Spearman): 0.66.

**Bowlers, 2023-26** (minimum 15 matches; 84 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Sunil Narine | Kolkata Knight Riders | 49 | +1.75 ± 1.88 | +0.036 ± 0.038 | 55 |
| 2 | Varun Chakravarthy | Kolkata Knight Riders | 48 | +1.68 ± 2.85 | +0.035 ± 0.059 | 69 |
| 3 | Krunal Pandya | Royal Challengers Bengaluru | 51 | +1.60 ± 1.58 | +0.031 ± 0.031 | 46 |
| 4 | Jasprit Bumrah | Mumbai Indians | 34 | +1.42 ± 1.70 | +0.042 ± 0.050 | 42 |
| 5 | Matheesha Pathirana | Chennai Super Kings | 29 | +1.28 ± 1.43 | +0.044 ± 0.049 | 45 |
| 6 | Kuldeep Yadav | Delhi Capitals | 48 | +1.27 ± 2.02 | +0.026 ± 0.042 | 51 |
| 7 | Bhuvneshwar Kumar | Royal Challengers Bengaluru | 56 | +1.25 ± 2.20 | +0.022 ± 0.039 | 72 |
| 8 | Josh Hazlewood | Royal Challengers Bengaluru | 26 | +1.22 ± 1.77 | +0.047 ± 0.068 | 40 |
| 9 | Mohammed Siraj | Gujarat Titans | 59 | +1.11 ± 1.82 | +0.019 ± 0.031 | 69 |
| 10 | Harpreet Brar | Punjab Kings | 31 | +0.70 ± 1.29 | +0.023 ± 0.041 | 28 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Sam Curran | Punjab Kings | 30 | -2.13 ± 1.88 | -0.071 ± 0.063 | 27 |
| 2 | Yash Dayal | Royal Challengers Bengaluru | 33 | -1.73 ± 2.55 | -0.052 ± 0.077 | 30 |
| 3 | Arshad Khan | Gujarat Titans | 24 | -1.65 ± 1.04 | -0.069 ± 0.043 | 18 |
| 4 | Shahbaz Ahmed | Sunrisers Hyderabad | 25 | -1.59 ± 1.49 | -0.064 ± 0.059 | 14 |
| 5 | Marcus Stoinis | Punjab Kings | 24 | -1.54 ± 1.46 | -0.064 ± 0.061 | 12 |
| 6 | Shardul Thakur | Lucknow Super Giants | 33 | -1.53 ± 1.51 | -0.046 ± 0.046 | 37 |
| 7 | Thangarasu Natarajan | Sunrisers Hyderabad | 36 | -1.42 ± 1.33 | -0.039 ± 0.037 | 35 |
| 8 | Sandeep Sharma | Rajasthan Royals | 37 | -1.35 ± 1.99 | -0.037 ± 0.054 | 37 |
| 9 | Arshdeep Singh | Punjab Kings | 54 | -1.32 ± 2.81 | -0.024 ± 0.052 | 71 |
| 10 | Mitchell Starc | Delhi Capitals | 28 | -1.28 ± 1.98 | -0.046 ± 0.071 | 42 |


Rank agreement with wickets (Spearman): 0.38.

### WPL

Matches scored: 86 of 88 (since 2023; 2 left out: too few similar past matches). Look-up history: wpl, wbbl.

**Batters, 2023-26** (minimum 10 matches; 48 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Nat Sciver-Brunt | Mumbai Indians | 35 | +3.19 ± 1.77 | +0.091 ± 0.051 | 1348 |
| 2 | Grace Harris | UP Warriorz | 30 | +2.84 ± 2.17 | +0.095 ± 0.072 | 818 |
| 3 | Harmanpreet Kaur | Mumbai Indians | 33 | +2.59 ± 2.42 | +0.079 ± 0.073 | 1193 |
| 4 | Meg Lanning | Delhi Capitals | 34 | +1.92 ± 1.41 | +0.056 ± 0.042 | 1200 |
| 5 | Shafali Verma | Delhi Capitals | 36 | +1.80 ± 1.01 | +0.050 ± 0.028 | 1124 |
| 6 | Beth Mooney | Gujarat Giants | 26 | +1.76 ± 1.38 | +0.068 ± 0.053 | 780 |
| 7 | Smriti Mandhana | Royal Challengers Bengaluru | 34 | +1.56 ± 1.67 | +0.046 ± 0.049 | 1023 |
| 8 | Laura Wolvaardt | Gujarat Giants | 23 | +1.31 ± 1.38 | +0.057 ± 0.060 | 659 |
| 9 | Sophie Devine | Royal Challengers Bengaluru | 26 | +1.11 ± 1.63 | +0.043 ± 0.063 | 645 |
| 10 | Richa Ghosh | Royal Challengers Bengaluru | 31 | +1.00 ± 1.64 | +0.032 ± 0.053 | 814 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Deepti Sharma | UP Warriorz | 31 | -1.23 ± 1.22 | -0.040 ± 0.039 | 638 |
| 2 | Dayalan Hemalatha | Gujarat Giants | 22 | -0.83 ± 0.67 | -0.038 ± 0.031 | 304 |
| 3 | Simran Shaikh | UP Warriorz | 14 | -0.69 ± 0.54 | -0.049 ± 0.038 | 115 |
| 4 | Shweta Sehrawat | UP Warriorz | 26 | -0.63 ± 0.63 | -0.024 ± 0.024 | 307 |
| 5 | Pooja Vastrakar | Mumbai Indians | 10 | -0.58 ± 0.80 | -0.058 ± 0.080 | 126 |
| 6 | S Rana | Delhi Capitals | 13 | -0.57 ± 0.98 | -0.044 ± 0.076 | 136 |
| 7 | Marizanne Kapp | Delhi Capitals | 26 | -0.52 ± 1.85 | -0.020 ± 0.071 | 411 |
| 8 | Annabel Sutherland | Delhi Capitals | 13 | -0.49 ± 0.50 | -0.037 ± 0.038 | 150 |
| 9 | Amelia Kerr | Mumbai Indians | 28 | -0.48 ± 0.85 | -0.017 ± 0.030 | 511 |
| 10 | Phoebe Litchfield | Gujarat Giants | 20 | -0.44 ± 0.69 | -0.022 ± 0.034 | 442 |


Rank agreement with runs (Spearman): 0.55.

**Bowlers, 2023-26** (minimum 10 matches; 42 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Sophie Devine | Gujarat Giants | 22 | +1.33 ± 2.20 | +0.061 ± 0.100 | 26 |
| 2 | Marizanne Kapp | Delhi Capitals | 33 | +0.70 ± 1.59 | +0.021 ± 0.048 | 38 |
| 3 | Sophie Molineux | Royal Challengers Bengaluru | 10 | +0.47 ± 1.31 | +0.047 ± 0.131 | 12 |
| 4 | Hayley Matthews | Mumbai Indians | 33 | +0.43 ± 1.60 | +0.013 ± 0.048 | 46 |
| 5 | Asha Sobhana | Royal Challengers Bengaluru | 22 | +0.37 ± 1.66 | +0.017 ± 0.076 | 20 |
| 6 | Georgia Wareham | Royal Challengers Bengaluru | 27 | +0.25 ± 1.53 | +0.009 ± 0.057 | 27 |
| 7 | Grace Harris | UP Warriorz | 21 | +0.18 ± 0.87 | +0.009 ± 0.041 | 15 |
| 8 | Pooja Vastrakar | Mumbai Indians | 11 | +0.17 ± 0.52 | +0.015 ± 0.047 | 7 |
| 9 | Issy Wong | Mumbai Indians | 11 | +0.16 ± 0.72 | +0.015 ± 0.066 | 18 |
| 10 | Sanskriti Gupta | Mumbai Indians | 11 | +0.11 ± 0.63 | +0.010 ± 0.057 | 5 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | S Rana | Gujarat Giants | 25 | -2.07 ± 1.35 | -0.083 ± 0.054 | 13 |
| 2 | Ashleigh Gardner | Gujarat Giants | 33 | -1.83 ± 1.62 | -0.056 ± 0.049 | 31 |
| 3 | Nat Sciver-Brunt | Mumbai Indians | 35 | -1.83 ± 2.28 | -0.052 ± 0.065 | 40 |
| 4 | Renuka Singh | Royal Challengers Bengaluru | 31 | -1.72 ± 1.48 | -0.055 ± 0.048 | 20 |
| 5 | Annabel Sutherland | Delhi Capitals | 16 | -1.07 ± 1.80 | -0.067 ± 0.113 | 13 |
| 6 | Arundhati Reddy | Delhi Capitals | 24 | -1.00 ± 0.94 | -0.042 ± 0.039 | 16 |
| 7 | Kranti Goud | UP Warriorz | 16 | -0.99 ± 0.73 | -0.062 ± 0.046 | 9 |
| 8 | Rajeshwari Gayakwad | UP Warriorz | 24 | -0.99 ± 0.91 | -0.041 ± 0.038 | 24 |
| 9 | Deandra Dottin | Gujarat Giants | 11 | -0.92 ± 0.67 | -0.084 ± 0.061 | 11 |
| 10 | K Anjali Sarvani | UP Warriorz | 14 | -0.76 ± 0.43 | -0.054 ± 0.031 | 7 |


Rank agreement with wickets (Spearman): 0.18.

### Women's T20Is between full members

Same win chances as the all-teams table; only matches where both sides are full members count.

Matches scored: 279 of 280 (since 2023; 1 left out: too few similar past matches). Look-up history: t20i_w.

**Batters, 2023-26** (minimum 15 matches; 100 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Hayley Matthews | West Indies | 47 | +4.87 ± 2.56 | +0.104 ± 0.055 | 2034 |
| 2 | Shafali Verma | India | 59 | +4.34 ± 2.13 | +0.074 ± 0.036 | 1850 |
| 3 | Laura Wolvaardt | South Africa | 60 | +3.95 ± 2.20 | +0.066 ± 0.037 | 2188 |
| 4 | Beth Mooney | Australia | 46 | +3.53 ± 2.05 | +0.077 ± 0.044 | 1688 |
| 5 | Smriti Mandhana | India | 61 | +3.07 ± 1.73 | +0.050 ± 0.028 | 2101 |
| 6 | DN Wyatt | England | 43 | +2.75 ± 1.56 | +0.064 ± 0.036 | 1364 |
| 7 | Alyssa Healy | Australia | 24 | +2.47 ± 1.38 | +0.103 ± 0.058 | 754 |
| 8 | AC Jayangani | Sri Lanka | 49 | +2.16 ± 2.07 | +0.044 ± 0.042 | 1556 |
| 9 | Muneeba Ali | Pakistan | 55 | +2.08 ± 1.85 | +0.038 ± 0.034 | 1341 |
| 10 | Nat Sciver-Brunt | England | 33 | +2.08 ± 1.19 | +0.063 ± 0.036 | 1228 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Sobhana Mostary | Bangladesh | 40 | -2.18 ± 1.03 | -0.054 ± 0.026 | 724 |
| 2 | Nadine de Klerk | South Africa | 41 | -1.88 ± 1.57 | -0.046 ± 0.038 | 587 |
| 3 | Ritu Moni | Bangladesh | 32 | -1.70 ± 0.85 | -0.053 ± 0.027 | 268 |
| 4 | Shorna Akter | Bangladesh | 41 | -1.69 ± 1.00 | -0.041 ± 0.024 | 501 |
| 5 | Nida Dar | Pakistan | 31 | -1.57 ± 0.87 | -0.051 ± 0.028 | 488 |
| 6 | Brooke Halliday | New Zealand | 34 | -1.46 ± 0.80 | -0.043 ± 0.024 | 530 |
| 7 | Nigar Sultana | Bangladesh | 46 | -1.40 ± 2.23 | -0.030 ± 0.049 | 1101 |
| 8 | Sidra Ameen | Pakistan | 31 | -1.12 ± 1.12 | -0.036 ± 0.036 | 608 |
| 9 | Gull Feroza | Pakistan | 29 | -1.11 ± 0.75 | -0.038 ± 0.026 | 365 |
| 10 | Modester Mupachikwa | Zimbabwe | 16 | -1.06 ± 0.79 | -0.066 ± 0.050 | 223 |


Rank agreement with runs (Spearman): 0.56.

**Bowlers, 2023-26** (minimum 15 matches; 87 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Annabel Sutherland | Australia | 39 | +1.62 ± 1.35 | +0.042 ± 0.035 | 44 |
| 2 | Linsey Smith | England | 24 | +1.58 ± 1.66 | +0.066 ± 0.069 | 21 |
| 3 | Nashra Sandhu | Pakistan | 50 | +1.56 ± 2.13 | +0.031 ± 0.043 | 52 |
| 4 | Rabeya Khan | Bangladesh | 39 | +1.34 ± 1.47 | +0.034 ± 0.038 | 35 |
| 5 | Orla Prendergast | Ireland | 30 | +1.24 ± 1.89 | +0.041 ± 0.063 | 40 |
| 6 | Deepti Sharma | India | 65 | +1.13 ± 2.15 | +0.017 ± 0.033 | 91 |
| 7 | Suzie Bates | New Zealand | 16 | +1.08 ± 1.67 | +0.068 ± 0.104 | 7 |
| 8 | Sophie Ecclestone | England | 43 | +1.04 ± 1.87 | +0.024 ± 0.043 | 64 |
| 9 | Alana King | Australia | 15 | +0.86 ± 0.76 | +0.057 ± 0.050 | 17 |
| 10 | Sarah Glenn | England | 27 | +0.84 ± 1.27 | +0.031 ± 0.047 | 41 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Nadine de Klerk | South Africa | 52 | -2.41 ± 2.30 | -0.046 ± 0.044 | 34 |
| 2 | Fatima Sana | Pakistan | 41 | -1.74 ± 1.84 | -0.042 ± 0.045 | 51 |
| 3 | Arundhati Reddy | India | 28 | -1.60 ± 1.37 | -0.057 ± 0.049 | 30 |
| 4 | Sophie Devine | New Zealand | 29 | -1.57 ± 0.95 | -0.054 ± 0.033 | 18 |
| 5 | Chinelle Henry | West Indies | 33 | -1.55 ± 1.00 | -0.047 ± 0.030 | 21 |
| 6 | Nomvelo Sibanda | Zimbabwe | 22 | -1.50 ± 0.54 | -0.068 ± 0.025 | 8 |
| 7 | Rosemary Mair | New Zealand | 30 | -1.33 ± 1.26 | -0.044 ± 0.042 | 19 |
| 8 | Ayabonga Khaka | South Africa | 42 | -1.27 ± 2.13 | -0.030 ± 0.051 | 40 |
| 9 | Diana Baig | Pakistan | 20 | -1.22 ± 1.26 | -0.061 ± 0.063 | 13 |
| 10 | Shreyanka Patil | India | 22 | -1.12 ± 1.29 | -0.051 ± 0.059 | 32 |


Rank agreement with wickets (Spearman): 0.31.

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
| Competition | Batting: opener | Batting: top order | Batting: middle order | Batting: finisher | Bowling: powerplay | Bowling: middle | Bowling: death |
|---|---|---|---|---|---|---|---|
| Men's T20Is between full members | +0.13 | -0.02 | -0.05 | -0.11 | -0.06 | -0.02 | -0.02 |
| IPL | +0.14 | +0.04 | -0.01 | -0.14 | -0.09 | -0.06 | -0.03 |
| WPL | +0.16 | +0.12 | +0.07 | +0.02 | -0.12 | -0.07 | -0.27 |
| Women's T20Is between full members | +0.13 | -0.04 | -0.04 | -0.11 | -0.08 | -0.03 | -0.05 |

**Players whose verdict changes** (2023-26, main competitions; all periods in `outputs/verdict_changes.csv`):

| Competition | Role | Player | Plays as | Raw total | Role-adjusted | Raw verdict | Role-adjusted verdict |
|---|---|---|---|---|---|---|---|
| IPL | bat | Aiden Markram | middle order | -0.97 ± 1.20 | -1.55 ± 1.12 | within margin | clearly negative |
| IPL | bat | Hardik Pandya | middle order | -1.43 ± 1.21 | -1.17 ± 1.22 | clearly negative | within margin |
| IPL | bat | Rahul Tripathi | top order | -0.74 ± 0.89 | -0.92 ± 0.88 | within margin | clearly negative |
| IPL | bat | Sherfane Rutherford | middle order | -0.91 ± 0.83 | -0.83 ± 0.84 | clearly negative | within margin |
| IPL | bat | Mayank Agarwal | opener | -0.42 ± 0.74 | -0.79 ± 0.74 | within margin | clearly negative |
| IPL | bat | Quinton de Kock | opener | -0.09 ± 0.58 | -0.78 ± 0.44 | within margin | clearly negative |
| IPL | bat | Jofra Archer | finisher | -0.72 ± 0.71 | -0.58 ± 0.68 | clearly negative | within margin |
| IPL | bat | David Warner | opener | +0.21 ± 0.44 | -0.54 ± 0.46 | within margin | clearly negative |
| IPL | bat | Shahbaz Ahmed | finisher | -0.43 ± 0.38 | -0.15 ± 0.41 | clearly negative | within margin |
| IPL | bat | Mitch Marsh | opener | +1.37 ± 1.26 | +0.31 ± 1.15 | clearly positive | within margin |
| IPL | bat | Yashasvi Jaiswal | opener | +2.38 ± 1.54 | +0.54 ± 1.36 | clearly positive | within margin |
| IPL | bat | Sai Sudharsan | opener | +2.39 ± 1.60 | +0.67 ± 1.44 | clearly positive | within margin |
| IPL | bat | Shubman Gill | opener | +3.14 ± 2.19 | +0.71 ± 1.98 | clearly positive | within margin |
| IPL | bat | Abhishek Sharma | opener | +1.97 ± 1.92 | +0.75 ± 1.73 | clearly positive | within margin |
| IPL | bat | Virat Kohli | opener | +3.42 ± 1.93 | +0.80 ± 1.76 | clearly positive | within margin |
| IPL | bat | Tim David | finisher | +1.43 ± 1.66 | +1.97 ± 1.68 | within margin | clearly positive |
| IPL | bowl | Sam Curran | mostly powerplay | -2.13 ± 1.88 | -1.76 ± 1.88 | clearly negative | within margin |
| IPL | bowl | Shahbaz Ahmed | mostly middle | -1.59 ± 1.49 | -1.41 ± 1.49 | clearly negative | within margin |
| IPL | bowl | Marcus Stoinis | mostly middle | -1.54 ± 1.46 | -1.37 ± 1.45 | clearly negative | within margin |
| IPL | bowl | Shardul Thakur | mostly middle | -1.53 ± 1.51 | -1.14 ± 1.51 | clearly negative | within margin |
| IPL | bowl | Thangarasu Natarajan | mostly death | -1.42 ± 1.33 | -0.97 ± 1.33 | clearly negative | within margin |
| IPL | bowl | Lockie Ferguson | mostly middle | -1.07 ± 0.89 | -0.87 ± 0.89 | clearly negative | within margin |
| IPL | bowl | Vijaykumar Vyshak | mostly middle | -1.14 ± 0.97 | -0.82 ± 0.98 | clearly negative | within margin |
| IPL | bowl | Anrich Nortje | mostly death | -0.72 ± 0.63 | -0.48 ± 0.63 | clearly negative | within margin |
| IPL | bowl | Matheesha Pathirana | mostly death | +1.28 ± 1.43 | +1.60 ± 1.43 | within margin | clearly positive |
| IPL | bowl | Jasprit Bumrah | mostly powerplay | +1.42 ± 1.70 | +1.95 ± 1.69 | within margin | clearly positive |
| IPL | bowl | Mohammed Siraj | mostly powerplay | +1.11 ± 1.82 | +2.11 ± 1.83 | within margin | clearly positive |
| IPL | bowl | Sunil Narine | mostly middle | +1.75 ± 1.88 | +2.44 ± 1.89 | within margin | clearly positive |
| Men's T20Is between full members | bat | Ryan Burl | middle order | -1.32 ± 1.10 | -0.93 ± 1.09 | clearly negative | within margin |
| Men's T20Is between full members | bat | T Marumani | opener | -0.48 ± 0.68 | -0.91 ± 0.70 | within margin | clearly negative |
| Men's T20Is between full members | bat | Axar Patel | finisher | -1.24 ± 1.17 | -0.80 ± 1.18 | clearly negative | within margin |
| Men's T20Is between full members | bat | T Musekiwa | finisher | -0.88 ± 0.77 | -0.71 ± 0.76 | clearly negative | within margin |
| Men's T20Is between full members | bat | Usman Khan | middle order | -0.84 ± 0.65 | -0.63 ± 0.69 | clearly negative | within margin |
| Men's T20Is between full members | bat | C Campher | middle order | -0.72 ± 0.68 | -0.57 ± 0.68 | clearly negative | within margin |
| Men's T20Is between full members | bat | Wanindu Hasaranga | finisher | -0.76 ± 0.61 | -0.53 ± 0.65 | clearly negative | within margin |
| Men's T20Is between full members | bat | B Evans | finisher | -0.51 ± 0.40 | -0.34 ± 0.38 | clearly negative | within margin |
| Men's T20Is between full members | bat | Sahibzada Farhan | opener | +1.40 ± 1.31 | +0.37 ± 1.12 | clearly positive | within margin |
| Men's T20Is between full members | bat | Yashasvi Jaiswal | opener | +0.86 ± 0.69 | +0.45 ± 0.56 | clearly positive | within margin |
| Men's T20Is between full members | bat | Finn Allen | opener | +1.45 ± 0.99 | +0.70 ± 0.86 | clearly positive | within margin |
| Men's T20Is between full members | bat | Travis Head | opener | +1.51 ± 1.18 | +0.98 ± 1.08 | clearly positive | within margin |
| Men's T20Is between full members | bat | Tim Seifert | opener | +1.95 ± 1.64 | +0.99 ± 1.46 | clearly positive | within margin |
| Men's T20Is between full members | bat | Shivam Dube | finisher | +0.62 ± 0.90 | +1.05 ± 0.94 | within margin | clearly positive |
| Men's T20Is between full members | bat | Dewald Brevis | middle order | +0.91 ± 1.05 | +1.12 ± 1.09 | within margin | clearly positive |
| Men's T20Is between full members | bat | Philip Salt | opener | +2.69 ± 1.81 | +1.47 ± 1.60 | clearly positive | within margin |
| Men's T20Is between full members | bat | Rovman Powell | middle order | +0.88 ± 1.48 | +1.56 ± 1.53 | within margin | clearly positive |
| Men's T20Is between full members | bat | Mitch Marsh | opener | +3.08 ± 2.83 | +2.41 ± 2.71 | clearly positive | within margin |
| Men's T20Is between full members | bowl | Shadab Khan | mostly middle | -1.26 ± 1.18 | -1.17 ± 1.18 | clearly negative | within margin |
| Men's T20Is between full members | bowl | Aiden Markram | mostly middle | -0.71 ± 0.70 | -0.65 ± 0.69 | clearly negative | within margin |
| Men's T20Is between full members | bowl | Mahedi Hasan | mostly middle | +1.49 ± 1.72 | +1.74 ± 1.73 | within margin | clearly positive |
| Men's T20Is between full members | bowl | Mustafizur Rahman | mostly death | +1.63 ± 1.66 | +1.84 ± 1.65 | within margin | clearly positive |
| Women's T20Is between full members | bat | RMVD Gunaratne | opener | -0.95 ± 1.07 | -1.58 ± 1.00 | within margin | clearly negative |
| Women's T20Is between full members | bat | Tazmin Brits | opener | +0.13 ± 1.44 | -1.49 ± 1.26 | within margin | clearly negative |
| Women's T20Is between full members | bat | Nadine de Klerk | finisher | -1.88 ± 1.57 | -1.42 ± 1.60 | clearly negative | within margin |
| Women's T20Is between full members | bat | K Ndlovu | opener | -0.72 ± 0.91 | -1.30 ± 0.93 | within margin | clearly negative |
| Women's T20Is between full members | bat | GWHM Perera | middle order | -0.71 ± 0.78 | -0.93 ± 0.77 | within margin | clearly negative |
| Women's T20Is between full members | bat | GE Plimmer | opener | -0.31 ± 1.01 | -0.93 ± 0.85 | within margin | clearly negative |
| Women's T20Is between full members | bat | Shawaal Zulfiqar | opener | -0.35 ± 0.80 | -0.89 ± 0.76 | within margin | clearly negative |
| Women's T20Is between full members | bat | Shamima Sultana | opener | -0.48 ± 0.63 | -0.82 ± 0.66 | within margin | clearly negative |
| Women's T20Is between full members | bat | AC Jayangani | opener | +2.16 ± 2.07 | +0.56 ± 1.90 | clearly positive | within margin |
| Women's T20Is between full members | bat | Smriti Mandhana | opener | +3.07 ± 1.73 | +0.95 ± 1.50 | clearly positive | within margin |
| Women's T20Is between full members | bat | SIR Dunkley | opener | +1.63 ± 1.31 | +0.97 ± 1.17 | clearly positive | within margin |
| Women's T20Is between full members | bat | Muneeba Ali | opener | +2.08 ± 1.85 | +1.05 ± 1.69 | clearly positive | within margin |
| Women's T20Is between full members | bat | Georgia Wareham | finisher | +0.99 ± 1.17 | +1.19 ± 1.19 | within margin | clearly positive |
| Women's T20Is between full members | bat | Sophie Ecclestone | finisher | +1.27 ± 1.33 | +1.44 ± 1.32 | within margin | clearly positive |
| Women's T20Is between full members | bat | Beth Mooney | opener | +3.53 ± 2.05 | +1.79 ± 1.84 | clearly positive | within margin |
| Women's T20Is between full members | bat | Heather Knight | middle order | +1.53 ± 1.72 | +1.89 ± 1.75 | within margin | clearly positive |
| Women's T20Is between full members | bat | Orla Prendergast | top order | +1.65 ± 1.70 | +2.04 ± 1.74 | within margin | clearly positive |
| Women's T20Is between full members | bowl | Nadine de Klerk | mostly middle | -2.41 ± 2.30 | -2.01 ± 2.31 | clearly negative | within margin |
| Women's T20Is between full members | bowl | Arundhati Reddy | mostly middle | -1.60 ± 1.37 | -1.29 ± 1.37 | clearly negative | within margin |
| Women's T20Is between full members | bowl | Rosemary Mair | mostly powerplay | -1.33 ± 1.26 | -0.93 ± 1.26 | clearly negative | within margin |
| Women's T20Is between full members | bowl | Kranti Goud | mostly powerplay | -0.56 ± 0.53 | -0.31 ± 0.53 | clearly negative | within margin |
| Women's T20Is between full members | bowl | Rabeya Khan | mostly middle | +1.34 ± 1.47 | +1.68 ± 1.48 | within margin | clearly positive |
| Women's T20Is between full members | bowl | Linsey Smith | mostly powerplay | +1.58 ± 1.66 | +1.92 ± 1.67 | within margin | clearly positive |
| WPL | bat | Phoebe Litchfield | top order | -0.44 ± 0.69 | -0.76 ± 0.62 | within margin | clearly negative |
| WPL | bat | Annabel Sutherland | middle order | -0.49 ± 0.50 | -0.57 ± 0.49 | within margin | clearly negative |
| WPL | bat | Meg Lanning | opener | +1.92 ± 1.41 | +0.43 ± 1.27 | clearly positive | within margin |
| WPL | bat | Shafali Verma | opener | +1.80 ± 1.01 | +0.65 ± 0.87 | clearly positive | within margin |
| WPL | bat | Beth Mooney | opener | +1.76 ± 1.38 | +0.79 ± 1.16 | clearly positive | within margin |
| WPL | bat | Harmanpreet Kaur | middle order | +2.59 ± 2.42 | +2.02 ± 2.36 | clearly positive | within margin |
| WPL | bowl | Ashleigh Gardner | mostly middle | -1.83 ± 1.62 | -1.02 ± 1.62 | clearly negative | within margin |
| WPL | bowl | Renuka Singh | mostly powerplay | -1.72 ± 1.48 | -0.99 ± 1.47 | clearly negative | within margin |
| WPL | bowl | Kranti Goud | mostly powerplay | -0.99 ± 0.73 | -0.71 ± 0.74 | clearly negative | within margin |
| WPL | bowl | Deandra Dottin | mostly powerplay | -0.92 ± 0.67 | -0.56 ± 0.65 | clearly negative | within margin |
| WPL | bowl | Rajeshwari Gayakwad | mostly middle | -0.99 ± 0.91 | -0.42 ± 0.94 | clearly negative | within margin |
| WPL | bowl | Arundhati Reddy | mostly middle | -1.00 ± 0.94 | -0.40 ± 0.95 | clearly negative | within margin |
| WPL | bowl | Marizanne Kapp | mostly powerplay | +0.70 ± 1.59 | +1.64 ± 1.59 | within margin | clearly positive |

Reading: openers lose most of their raw lead (as a group they carry a positive average), so several big-name openers go
from "clearly positive" to "within margin" while some openers who looked neutral turn clearly negative against other
openers. Bowlers move less. This turns the earlier opener hypothesis into a measured role effect; whether early runs are
*worth more* or openers simply bat in more open games is still a hypothesis.

## 6. Surprises against runs and wickets

Batting swing tracks runs fairly well; bowling swing barely tracks wickets (Spearman rank agreement in the tables above).
Wickets ignore what the bowler conceded and when; swing counts both, and wickets at 2/150 matter less than at 120/7.
Biggest gaps (2023-26):
- Men's T20Is between full members: **Ish Sodhi** (New Zealand) is 23 of 119 on swing but 111 on runs (118 runs, +0.78 wins).
- Men's T20Is between full members: **Akeal Hosein** (West Indies) is 30 of 119 on swing but 108 on runs (172 runs, +0.66 wins).
- Men's T20Is between full members: **Richard Ngarava** (Zimbabwe) is 46 of 119 on swing but 118 on runs (59 runs, +0.28 wins).
- Men's T20Is between full members: **Towhid Hridoy** (Bangladesh) is 101 of 119 on swing but 18 on runs (1146 runs, -0.55 wins).
- Men's T20Is between full members: **Ryan Burl** (Zimbabwe) is 118 of 119 on swing but 37 on runs (788 runs, -1.32 wins).
- Men's T20Is between full members: **Sikandar Raza** (Zimbabwe) is 104 of 119 on swing but 25 on runs (1055 runs, -0.70 wins).
- Men's T20Is between full members: **Abhishek Sharma** (India) is 26 of 90 on swing but 83 on wickets (12 wickets, +0.17 wins).
- Men's T20Is between full members: **Rachin Ravindra** (New Zealand) is 22 of 90 on swing but 78 on wickets (17 wickets, +0.29 wins).
- Men's T20Is between full members: **Brian Bennett** (Zimbabwe) is 35 of 90 on swing but 89 on wickets (7 wickets, +0.06 wins).
- Men's T20Is between full members: **Romario Shepherd** (West Indies) is 88 of 90 on swing but 11 on wickets (54 wickets, -1.39 wins).
- Men's T20Is between full members: **Haris Rauf** (Pakistan) is 81 of 90 on swing but 13 on wickets (52 wickets, -0.92 wins).
- Men's T20Is between full members: **Jason Holder** (West Indies) is 80 of 90 on swing but 17 on wickets (49 wickets, -0.91 wins).
- IPL: **Ashutosh Sharma** (Delhi Capitals) is 20 of 100 on swing but 63 on runs (564 runs, +1.20 wins).
- IPL: **Dinesh Karthik** (Royal Challengers Bengaluru) is 29 of 100 on swing but 71 on runs (466 runs, +0.64 wins).
- IPL: **Sameer Rizvi** (Delhi Capitals) is 33 of 100 on swing but 75 on runs (424 runs, +0.53 wins).
- IPL: **Aiden Markram** (Lucknow Super Giants) is 96 of 100 on swing but 28 on runs (1144 runs, -0.97 wins).
- IPL: **Ayush Badoni** (Lucknow Super Giants) is 97 of 100 on swing but 35 on runs (1017 runs, -1.01 wins).
- IPL: **Hardik Pandya** (Mumbai Indians) is 99 of 100 on swing but 37 on runs (992 runs, -1.43 wins).
- IPL: **Will Jacks** (Mumbai Indians) is 37 of 84 on swing but 80 on wickets (10 wickets, -0.19 wins).
- IPL: **Nithish Kumar Reddy** (Sunrisers Hyderabad) is 35 of 84 on swing but 76 on wickets (13 wickets, -0.18 wins).
- IPL: **Moeen Ali** (Chennai Super Kings) is 29 of 84 on swing but 70 on wickets (17 wickets, +0.02 wins).
- IPL: **Arshdeep Singh** (Punjab Kings) is 76 of 84 on swing but 2 on wickets (71 wickets, -1.32 wins).
- IPL: **Noor Ahmad** (Chennai Super Kings) is 62 of 84 on swing but 7 on wickets (61 wickets, -0.87 wins).
- IPL: **Mitchell Starc** (Delhi Capitals) is 75 of 84 on swing but 24 on wickets (42 wickets, -1.28 wins).
- WPL: **Shikha Pandey** (Delhi Capitals) is 15 of 48 on swing but 43 on runs (120 runs, +0.65 wins).
- WPL: **Arundhati Reddy** (Delhi Capitals) is 25 of 48 on swing but 48 on runs (94 runs, +0.19 wins).
- WPL: **Radha Yadav** (Royal Challengers Bengaluru) is 16 of 48 on swing but 38 on runs (188 runs, +0.64 wins).
- WPL: **Deepti Sharma** (UP Warriorz) is 48 of 48 on swing but 16 on runs (638 runs, -1.23 wins).
- WPL: **Amelia Kerr** (Mumbai Indians) is 40 of 48 on swing but 17 on runs (511 runs, -0.48 wins).
- WPL: **Phoebe Litchfield** (Gujarat Giants) is 39 of 48 on swing but 19 on runs (442 runs, -0.44 wins).
- WPL: **Pooja Vastrakar** (Mumbai Indians) is 8 of 42 on swing but 39 on wickets (7 wickets, +0.17 wins).
- WPL: **Sanskriti Gupta** (Mumbai Indians) is 10 of 42 on swing but 41 on wickets (5 wickets, +0.11 wins).
- WPL: **Sophie Molineux** (Royal Challengers Bengaluru) is 3 of 42 on swing but 33 on wickets (12 wickets, +0.47 wins).
- WPL: **Nat Sciver-Brunt** (Mumbai Indians) is 40 of 42 on swing but 4 on wickets (40 wickets, -1.83 wins).
- WPL: **Ashleigh Gardner** (Gujarat Giants) is 41 of 42 on swing but 9 on wickets (31 wickets, -1.83 wins).
- WPL: **Deepti Sharma** (UP Warriorz) is 29 of 42 on swing but 7 on wickets (34 wickets, -0.66 wins).
- Women's T20Is between full members: **Sophie Ecclestone** (England) is 18 of 100 on swing but 84 on runs (203 runs, +1.27 wins).
- Women's T20Is between full members: **Sinalo Jafta** (South Africa) is 33 of 100 on swing but 99 on runs (114 runs, +0.51 wins).
- Women's T20Is between full members: **EMKNH Senavirathna** (Sri Lanka) is 30 of 100 on swing but 94 on runs (135 runs, +0.66 wins).
- Women's T20Is between full members: **Nigar Sultana** (Bangladesh) is 94 of 100 on swing but 19 on runs (1101 runs, -1.40 wins).
- Women's T20Is between full members: **Sobhana Mostary** (Bangladesh) is 100 of 100 on swing but 32 on runs (724 runs, -2.18 wins).
- Women's T20Is between full members: **Nadine de Klerk** (South Africa) is 99 of 100 on swing but 47 on runs (587 runs, -1.88 wins).
- Women's T20Is between full members: **Suzie Bates** (New Zealand) is 7 of 87 on swing but 86 on wickets (7 wickets, +1.08 wins).
- Women's T20Is between full members: **Shafali Verma** (India) is 19 of 87 on swing but 76 on wickets (11 wickets, +0.31 wins).
- Women's T20Is between full members: **Ellyse Perry** (Australia) is 13 of 87 on swing but 68 on wickets (14 wickets, +0.62 wins).
- Women's T20Is between full members: **Fatima Sana** (Pakistan) is 86 of 87 on swing but 13 on wickets (51 wickets, -1.74 wins).
- Women's T20Is between full members: **Nadine de Klerk** (South Africa) is 87 of 87 on swing but 29 on wickets (34 wickets, -2.41 wins).
- Women's T20Is between full members: **Ayabonga Khaka** (South Africa) is 80 of 87 on swing but 24 on wickets (40 wickets, -1.27 wins).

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
