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
  (median per look-up: Men's T20Is 919, IPL 159, WPL 206, Women's T20Is 519, Men's T20Is between full members 262, Women's T20Is between full members 194).

**Why not "the nearest 25 matches"?** That was the first version (it is what the live notes do once per over). Ball by
ball it was too jumpy: about a third of dot balls *raised* the batting side's chance, and a six in the 3rd over could move
India from 24% to 51% in the sample match. Counting nearby states with smooth weights fixed that: dot balls now raise the
batting side's chance on Men's T20Is 0.9%, IPL 6.8%, WPL 5.0%, Women's T20Is 1.7%, Men's T20Is between full members 5.7%, Women's T20Is between full members 2.7% of balls
(the rest is leftover look-up noise, highest in the IPL where the 3-year history is smallest).

**History per competition.**
| Scored | Look-up built from | Matches scored (2023-26) | Left out (thin) |
|---|---|---|---|
| Men's T20Is | t20i_m | 1863 | 5 |
| IPL | ipl | 277 | 4 |
| WPL | wpl, wbbl | 86 | 2 |
| Women's T20Is | t20i_w | 1316 | 1 |
| Men's T20Is between full members | t20i_m | 303 | 2 |
| Women's T20Is between full members | t20i_w | 270 | 1 |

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
| Men's T20Is | 1866 | -58.77 | +84.13 |
| IPL | 185 | -5.34 | +13.32 |
| WPL | 78 | -2.15 | +3.36 |
| Women's T20Is | 2306 | -77.64 | +57.76 |
| Men's T20Is between full members | 209 | -6.41 | +12.96 |
| Women's T20Is between full members | 319 | -9.83 | +13.83 |

## 2. Calibration: when the look-up says 70%, do sides win about 70%?

Every ball in the scored matches, grouped by the win chance shown before it. "Matches" = distinct matches in the group
(balls within a match are not independent, so read the match count as the sample).

| Look-up said | Men's T20Is | IPL | WPL | Women's T20Is | Men's T20Is between full members | Women's T20Is between full members |
|---|---|---|---|---|---|---|
| 0-9% | won 2% (said 3%; 1182 matches) | won 6% (said 3%; 158 matches) | won 9% (said 3%; 51 matches) | won 2% (said 2%; 857 matches) | won 4% (said 2%; 175 matches) | won 3% (said 3%; 181 matches) |
| 10-19% | won 13% (said 15%; 1328 matches) | won 22% (said 15%; 194 matches) | won 21% (said 15%; 62 matches) | won 15% (said 15%; 908 matches) | won 18% (said 15%; 217 matches) | won 16% (said 15%; 189 matches) |
| 20-29% | won 23% (said 25%; 1515 matches) | won 22% (said 25%; 225 matches) | won 29% (said 25%; 70 matches) | won 24% (said 25%; 955 matches) | won 26% (said 26%; 259 matches) | won 28% (said 25%; 206 matches) |
| 30-39% | won 30% (said 35%; 1541 matches) | won 34% (said 35%; 240 matches) | won 41% (said 35%; 71 matches) | won 35% (said 35%; 1021 matches) | won 33% (said 35%; 264 matches) | won 34% (said 35%; 219 matches) |
| 40-49% | won 45% (said 46%; 1863 matches) | won 43% (said 46%; 274 matches) | won 46% (said 46%; 86 matches) | won 44% (said 45%; 1126 matches) | won 45% (said 46%; 299 matches) | won 43% (said 46%; 270 matches) |
| 50-59% | won 56% (said 55%; 1587 matches) | won 51% (said 54%; 263 matches) | won 46% (said 55%; 82 matches) | won 55% (said 54%; 1310 matches) | won 55% (said 55%; 290 matches) | won 52% (said 55%; 238 matches) |
| 60-69% | won 68% (said 65%; 1436 matches) | won 63% (said 65%; 249 matches) | won 54% (said 65%; 76 matches) | won 63% (said 65%; 1060 matches) | won 65% (said 65%; 256 matches) | won 60% (said 65%; 216 matches) |
| 70-79% | won 77% (said 75%; 1375 matches) | won 72% (said 75%; 245 matches) | won 66% (said 74%; 72 matches) | won 74% (said 75%; 984 matches) | won 71% (said 75%; 266 matches) | won 73% (said 75%; 217 matches) |
| 80-89% | won 85% (said 85%; 1163 matches) | won 80% (said 85%; 226 matches) | won 79% (said 85%; 70 matches) | won 86% (said 85%; 879 matches) | won 86% (said 85%; 216 matches) | won 85% (said 85%; 209 matches) |
| 90-99% | won 98% (said 97%; 1086 matches) | won 91% (said 96%; 178 matches) | won 95% (said 97%; 67 matches) | won 96% (said 97%; 891 matches) | won 96% (said 97%; 184 matches) | won 96% (said 97%; 207 matches) |

Overall accuracy (Brier score, lower is better; a 50-50 guess scores about 0.25):
Men's T20Is 0.1569 (coin flip 0.2471), IPL 0.1871 (coin flip 0.2481), WPL 0.1874 (coin flip 0.2469), Women's T20Is 0.1545 (coin flip 0.2487), Men's T20Is between full members 0.1755 (coin flip 0.2474), Women's T20Is between full members 0.1578 (coin flip 0.249).

- **Men's and women's T20Is**: close to the line everywhere (within about 3 points), with the most matches behind them.
- **IPL**: slightly over-confident for the side ahead (said 80-89%, won 80%).
  Small enough for rankings; on air I would round to "about four in five".
- **WPL**: the weakest. Middle bands miss by up to 11
  points with only 86 matches: treat WPL win chances as rough, and WPL rankings as indicative.

## 3. Sample match: New Zealand v India, 5th T20I, 1 Nov 2026

The three biggest single balls (what Turning Point will use):
- 2nd innings, ball 8.3: DJ Mitchell v CV Varun, wicket (caught); New Zealand 59% -> 44% (-16 points)
- 1st innings, ball 19.6: Arshdeep Singh v AF Milne, 1 off the bat; India 57% -> 70% (+14 points)
- 2nd innings, ball 8.3: DJ Mitchell v CV Varun, wicket (caught); New Zealand 40% -> 29% (-11 points)
- 2nd innings, ball 10.5: TL Seifert v Abhishek Sharma, 6 off the bat; New Zealand 38% -> 48% (+9 points)
- 2nd innings, ball 6.6: DJ Mitchell v CV Varun, 6 off the bat; New Zealand 27% -> 36% (+9 points)
- 1st innings, ball 19.2: Nithish Kumar Reddy v AF Milne, wicket (caught); India 62% -> 54% (-8 points)

## 4. Players, 2023-26

Totals are in wins with a 95% margin (from the spread of the player's per-match swings). **Most margins are as wide as
the totals**: only a few players are clearly above or below zero.

| Competition | Role | Qualify | Clearly positive | Clearly negative |
|---|---|---|---|---|
| Men's T20Is (full members) | batters | 117 | 7 | 12 |
| Men's T20Is (full members) | bowlers | 89 | 4 | 7 |
| IPL | batters | 100 | 9 | 5 |
| IPL | bowlers | 84 | 0 | 8 |
| WPL | batters | 48 | 8 | 3 |
| WPL | bowlers | 42 | 0 | 7 |
| Women's T20Is (full members) | batters | 94 | 13 | 13 |
| Women's T20Is (full members) | bowlers | 82 | 3 | 10 |

Men's and women's T20Is are shown **between full members** (the 12 teams the live notes use), because the all-teams lists
are led by associate players in mismatched games. Full-member matches use their own look-up (past full-member matches
only): scored with the all-teams look-up, women's full-member bowlers came out 37 clearly negative and 1 clearly positive, a level bias from associate
scoring. All-teams lists and 2026-only lists
are in `outputs/tables.md`. Team = the team a player swung most balls for.

### Men's T20Is between full members

Same win chances as the all-teams table; only matches where both sides are full members count.

Matches scored: 303 of 305 (since 2023; 2 left out: too few similar past matches). Look-up history: t20i_m.

**Batters, 2023-26** (minimum 15 matches; 117 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Abhishek Sharma | India | 58 | +4.56 ± 1.99 | +0.079 ± 0.034 | 1971 |
| 2 | Philip Salt | England | 38 | +2.70 ± 1.82 | +0.071 ± 0.048 | 1528 |
| 3 | Mitchell Marsh | Australia | 30 | +2.26 ± 2.29 | +0.075 ± 0.076 | 1041 |
| 4 | Harry Brook | England | 37 | +2.09 ± 2.72 | +0.057 ± 0.073 | 1212 |
| 5 | Travis Head | Australia | 24 | +1.89 ± 1.35 | +0.079 ± 0.056 | 752 |
| 6 | Tim Seifert | New Zealand | 40 | +1.89 ± 1.66 | +0.047 ± 0.041 | 1420 |
| 7 | Glenn Maxwell | Australia | 22 | +1.64 ± 3.07 | +0.075 ± 0.140 | 668 |
| 8 | Finn Allen | New Zealand | 31 | +1.60 ± 1.06 | +0.052 ± 0.034 | 1115 |
| 9 | Sahibzada Farhan | Pakistan | 34 | +1.48 ± 1.35 | +0.043 ± 0.040 | 1197 |
| 10 | Tim David | Australia | 33 | +1.29 ± 1.98 | +0.039 ± 0.060 | 862 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Axar Patel | India | 44 | -1.38 ± 1.14 | -0.031 ± 0.026 | 601 |
| 2 | Wessly Madhevere | Zimbabwe | 22 | -1.36 ± 0.35 | -0.062 ± 0.016 | 313 |
| 3 | Ryan Burl | Zimbabwe | 39 | -1.32 ± 1.10 | -0.034 ± 0.028 | 788 |
| 4 | Roston Chase | West Indies | 37 | -1.25 ± 1.08 | -0.034 ± 0.029 | 726 |
| 5 | Rishad Hossain | Bangladesh | 25 | -1.25 ± 0.75 | -0.050 ± 0.030 | 209 |
| 6 | Dion Myers | Zimbabwe | 20 | -1.20 ± 0.52 | -0.060 ± 0.026 | 380 |
| 7 | Maheesh Theekshana | Sri Lanka | 27 | -1.08 ± 0.88 | -0.040 ± 0.032 | 116 |
| 8 | Kamindu Mendis | Sri Lanka | 36 | -1.08 ± 1.58 | -0.030 ± 0.044 | 693 |
| 9 | T Musekiwa | Zimbabwe | 20 | -0.96 ± 0.59 | -0.048 ± 0.030 | 189 |
| 10 | KIC Asalanka | Sri Lanka | 37 | -0.96 ± 1.29 | -0.026 ± 0.035 | 780 |


Rank agreement with runs (Spearman): 0.53.

**Bowlers, 2023-26** (minimum 15 matches; 89 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Varun Chakravarthy | India | 35 | +2.33 ± 1.61 | +0.067 ± 0.046 | 65 |
| 2 | Jasprit Bumrah | India | 29 | +2.21 ± 1.40 | +0.076 ± 0.048 | 47 |
| 3 | Wanindu Hasaranga | Sri Lanka | 39 | +1.96 ± 1.45 | +0.050 ± 0.037 | 70 |
| 4 | Gudakesh Motie | West Indies | 38 | +1.65 ± 1.74 | +0.043 ± 0.046 | 44 |
| 5 | Axar Patel | India | 59 | +1.63 ± 1.93 | +0.028 ± 0.033 | 67 |
| 6 | Mustafizur Rahman | Bangladesh | 30 | +1.59 ± 1.75 | +0.053 ± 0.058 | 39 |
| 7 | Mahedi Hasan | Bangladesh | 28 | +1.49 ± 1.74 | +0.053 ± 0.062 | 45 |
| 8 | Adil Rashid | England | 47 | +1.48 ± 1.48 | +0.031 ± 0.032 | 68 |
| 9 | Kuldeep Singh Yadav | India | 25 | +1.23 ± 1.63 | +0.049 ± 0.065 | 46 |
| 10 | Taskin Ahmed | Bangladesh | 30 | +0.91 ± 1.44 | +0.030 ± 0.048 | 51 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Romario Shepherd | West Indies | 51 | -1.84 ± 2.11 | -0.036 ± 0.041 | 54 |
| 2 | Shamar Joseph | West Indies | 23 | -1.76 ± 1.36 | -0.077 ± 0.059 | 33 |
| 3 | Sam Curran | England | 31 | -1.37 ± 1.06 | -0.044 ± 0.034 | 25 |
| 4 | Marcus Stoinis | Australia | 19 | -1.31 ± 1.13 | -0.069 ± 0.059 | 23 |
| 5 | BJ McCarthy | Ireland | 15 | -1.17 ± 1.61 | -0.078 ± 0.107 | 17 |
| 6 | C Campher | Ireland | 16 | -1.17 ± 0.71 | -0.073 ± 0.044 | 5 |
| 7 | Dilshan Madushanka | Sri Lanka | 16 | -1.16 ± 1.05 | -0.073 ± 0.065 | 14 |
| 8 | Haris Rauf | Pakistan | 29 | -1.15 ± 1.93 | -0.040 ± 0.067 | 52 |
| 9 | Lungi Ngidi | South Africa | 25 | -1.06 ± 1.62 | -0.042 ± 0.065 | 25 |
| 10 | Shadab Khan | Pakistan | 27 | -0.93 ± 1.28 | -0.035 ± 0.047 | 19 |


Rank agreement with wickets (Spearman): 0.29.

### IPL

Matches scored: 277 of 281 (since 2023; 4 left out: too few similar past matches). Look-up history: ipl.

**Batters, 2023-26** (minimum 15 matches; 100 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Virat Kohli | Royal Challengers Bengaluru | 58 | +3.32 ± 2.07 | +0.057 ± 0.036 | 2712 |
| 2 | Shubman Gill | Gujarat Titans | 58 | +3.31 ± 2.34 | +0.057 ± 0.040 | 2698 |
| 3 | Vaibhav Suryavanshi | Rajasthan Royals | 22 | +3.10 ± 1.69 | +0.141 ± 0.077 | 1028 |
| 4 | Philip Salt | Royal Challengers Bengaluru | 38 | +2.50 ± 1.54 | +0.066 ± 0.040 | 1258 |
| 5 | Priyansh Arya | Punjab Kings | 28 | +2.38 ± 1.63 | +0.085 ± 0.058 | 909 |
| 6 | Abhishek Sharma | Sunrisers Hyderabad | 52 | +2.34 ± 2.21 | +0.045 ± 0.042 | 1712 |
| 7 | Sai Sudharsan | Gujarat Titans | 50 | +2.19 ± 1.62 | +0.044 ± 0.032 | 2370 |
| 8 | Yashasvi Bhupendra Jaiswal | Rajasthan Royals | 58 | +1.97 ± 1.54 | +0.034 ± 0.027 | 2046 |
| 9 | Shreyas Iyer | Punjab Kings | 41 | +1.87 ± 2.38 | +0.046 ± 0.058 | 1453 |
| 10 | Heinrich Klaasen | Sunrisers Hyderabad | 51 | +1.82 ± 2.15 | +0.036 ± 0.042 | 2038 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Deepak Jagbir Hooda | Lucknow Super Giants | 25 | -1.48 ± 1.10 | -0.059 ± 0.044 | 260 |
| 2 | Hardik Pandya | Mumbai Indians | 45 | -1.29 ± 1.33 | -0.029 ± 0.030 | 992 |
| 3 | Aiden Markram | Lucknow Super Giants | 45 | -1.17 ± 1.33 | -0.026 ± 0.030 | 1144 |
| 4 | Axar Patel | Delhi Capitals | 45 | -1.17 ± 1.26 | -0.026 ± 0.028 | 954 |
| 5 | Marco Jansen | Punjab Kings | 20 | -1.08 ± 1.20 | -0.054 ± 0.060 | 183 |
| 6 | Sherfane Rutherford | Gujarat Titans | 16 | -1.04 ± 0.73 | -0.065 ± 0.045 | 414 |
| 7 | Ayush Badoni | Lucknow Super Giants | 43 | -0.99 ± 1.09 | -0.023 ± 0.025 | 1017 |
| 8 | Pat Cummins | Sunrisers Hyderabad | 21 | -0.95 ± 1.19 | -0.045 ± 0.057 | 263 |
| 9 | Rahul Tripathi | Sunrisers Hyderabad | 24 | -0.81 ± 0.91 | -0.034 ± 0.038 | 493 |
| 10 | Shubham Dubey | Rajasthan Royals | 17 | -0.81 ± 1.45 | -0.048 ± 0.085 | 220 |


Rank agreement with runs (Spearman): 0.63.

**Bowlers, 2023-26** (minimum 15 matches; 84 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Varun Chakravarthy | Kolkata Knight Riders | 48 | +2.37 ± 3.30 | +0.049 ± 0.069 | 69 |
| 2 | Sunil Narine | Kolkata Knight Riders | 49 | +2.04 ± 2.24 | +0.042 ± 0.046 | 55 |
| 3 | Jasprit Bumrah | Mumbai Indians | 34 | +1.63 ± 1.82 | +0.048 ± 0.054 | 42 |
| 4 | Krunal Pandya | Royal Challengers Bengaluru | 51 | +1.57 ± 1.78 | +0.031 ± 0.035 | 46 |
| 5 | Josh Hazlewood | Royal Challengers Bengaluru | 26 | +1.52 ± 1.95 | +0.058 ± 0.075 | 40 |
| 6 | Bhuvneshwar Kumar | Royal Challengers Bengaluru | 56 | +1.48 ± 2.33 | +0.026 ± 0.042 | 72 |
| 7 | Kuldeep Singh Yadav | Delhi Capitals | 48 | +1.31 ± 2.21 | +0.027 ± 0.046 | 51 |
| 8 | Matheesha Pathirana | Chennai Super Kings | 29 | +1.16 ± 1.36 | +0.040 ± 0.047 | 45 |
| 9 | Mohammed Siraj | Gujarat Titans | 59 | +1.10 ± 1.98 | +0.019 ± 0.034 | 69 |
| 10 | Prasidh Krishna | Gujarat Titans | 26 | +0.80 ± 1.53 | +0.031 ± 0.059 | 41 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Yash Dayal | Royal Challengers Bengaluru | 33 | -2.44 ± 2.74 | -0.074 ± 0.083 | 30 |
| 2 | Sam Curran | Punjab Kings | 30 | -2.24 ± 2.02 | -0.075 ± 0.067 | 27 |
| 3 | Shardul Thakur | Lucknow Super Giants | 33 | -2.06 ± 1.65 | -0.062 ± 0.050 | 37 |
| 4 | Arshad Khan | Gujarat Titans | 24 | -1.83 ± 1.22 | -0.076 ± 0.051 | 18 |
| 5 | Mitchell Starc | Delhi Capitals | 28 | -1.75 ± 2.06 | -0.062 ± 0.074 | 42 |
| 6 | Marcus Stoinis | Punjab Kings | 24 | -1.67 ± 1.52 | -0.069 ± 0.063 | 12 |
| 7 | Akash Madhwal | Mumbai Indians | 17 | -1.38 ± 1.15 | -0.081 ± 0.068 | 23 |
| 8 | Vaibhav Arora | Kolkata Knight Riders | 34 | -1.31 ± 1.66 | -0.039 ± 0.049 | 44 |
| 9 | Sandeep Sharma | Rajasthan Royals | 37 | -1.30 ± 2.02 | -0.035 ± 0.055 | 37 |
| 10 | Deepak Chahar | Mumbai Indians | 36 | -1.28 ± 1.47 | -0.035 ± 0.041 | 37 |


Rank agreement with wickets (Spearman): 0.31.

### WPL

Matches scored: 86 of 88 (since 2023; 2 left out: too few similar past matches). Look-up history: wpl, wbbl.

**Batters, 2023-26** (minimum 10 matches; 48 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Nat Sciver-Brunt | Mumbai Indians | 35 | +3.17 ± 1.83 | +0.091 ± 0.052 | 1348 |
| 2 | Grace Harris | UP Warriorz | 30 | +3.09 ± 2.25 | +0.103 ± 0.075 | 818 |
| 3 | Harmanpreet Kaur | Mumbai Indians | 33 | +2.40 ± 2.39 | +0.073 ± 0.072 | 1193 |
| 4 | Shafali Verma | Delhi Capitals | 36 | +2.00 ± 1.07 | +0.056 ± 0.030 | 1124 |
| 5 | Beth Mooney | Gujarat Giants | 26 | +1.98 ± 1.49 | +0.076 ± 0.057 | 780 |
| 6 | Meg Lanning | Delhi Capitals | 34 | +1.92 ± 1.49 | +0.056 ± 0.044 | 1200 |
| 7 | Smriti Mandhana | Royal Challengers Bengaluru | 34 | +1.83 ± 1.71 | +0.054 ± 0.050 | 1023 |
| 8 | Sophie Devine | Royal Challengers Bengaluru | 26 | +1.37 ± 1.79 | +0.053 ± 0.069 | 645 |
| 9 | Ashleigh Gardner | Gujarat Giants | 33 | +1.10 ± 1.72 | +0.033 ± 0.052 | 811 |
| 10 | Jess Jonassen | Delhi Capitals | 18 | +0.98 ± 1.63 | +0.055 ± 0.091 | 295 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Deepti Sharma | UP Warriorz | 31 | -1.14 ± 1.09 | -0.037 ± 0.035 | 638 |
| 2 | Pooja Vastrakar | Mumbai Indians | 10 | -0.95 ± 1.15 | -0.095 ± 0.115 | 126 |
| 3 | S Rana | Delhi Capitals | 13 | -0.79 ± 0.86 | -0.061 ± 0.066 | 136 |
| 4 | Marizanne Kapp | Delhi Capitals | 26 | -0.76 ± 1.28 | -0.029 ± 0.049 | 411 |
| 5 | Simran Shaikh | UP Warriorz | 14 | -0.74 ± 0.44 | -0.053 ± 0.031 | 115 |
| 6 | Shweta Sehrawat | UP Warriorz | 26 | -0.73 ± 0.66 | -0.028 ± 0.025 | 307 |
| 7 | Dayalan Hemalatha | Gujarat Giants | 22 | -0.63 ± 0.86 | -0.029 ± 0.039 | 304 |
| 8 | Amelia Kerr | Mumbai Indians | 28 | -0.47 ± 1.03 | -0.017 ± 0.037 | 511 |
| 9 | Phoebe Litchfield | Gujarat Giants | 20 | -0.37 ± 0.74 | -0.018 ± 0.037 | 442 |
| 10 | Kiran Navgire | UP Warriorz | 30 | -0.22 ± 1.10 | -0.007 ± 0.037 | 435 |


Rank agreement with runs (Spearman): 0.56.

**Bowlers, 2023-26** (minimum 10 matches; 42 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Sophie Devine | Gujarat Giants | 22 | +1.39 ± 2.36 | +0.063 ± 0.107 | 26 |
| 2 | Hayley Matthews | Mumbai Indians | 33 | +0.67 ± 1.91 | +0.020 ± 0.058 | 46 |
| 3 | Marizanne Kapp | Delhi Capitals | 33 | +0.63 ± 1.75 | +0.019 ± 0.053 | 38 |
| 4 | Georgia Wareham | Royal Challengers Bengaluru | 27 | +0.57 ± 1.62 | +0.021 ± 0.060 | 27 |
| 5 | Sophie Molineux | Royal Challengers Bengaluru | 10 | +0.36 ± 1.37 | +0.036 ± 0.137 | 12 |
| 6 | Sophie Ecclestone | UP Warriorz | 33 | +0.27 ± 1.27 | +0.008 ± 0.039 | 43 |
| 7 | Asha Sobhana | Royal Challengers Bengaluru | 22 | +0.26 ± 1.72 | +0.012 ± 0.078 | 20 |
| 8 | Issy Wong | Mumbai Indians | 11 | +0.24 ± 0.74 | +0.022 ± 0.067 | 18 |
| 9 | Kim Garth | Royal Challengers Bengaluru | 15 | +0.11 ± 1.05 | +0.007 ± 0.070 | 19 |
| 10 | Sanskriti Gupta | Mumbai Indians | 11 | +0.11 ± 0.64 | +0.010 ± 0.059 | 5 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Nat Sciver-Brunt | Mumbai Indians | 35 | -2.23 ± 2.33 | -0.064 ± 0.067 | 40 |
| 2 | Ashleigh Gardner | Gujarat Giants | 33 | -2.10 ± 1.46 | -0.064 ± 0.044 | 31 |
| 3 | S Rana | Gujarat Giants | 25 | -2.08 ± 1.49 | -0.083 ± 0.060 | 13 |
| 4 | Renuka Singh | Royal Challengers Bengaluru | 31 | -1.93 ± 1.62 | -0.062 ± 0.052 | 20 |
| 5 | Annabel Sutherland | Delhi Capitals | 16 | -1.31 ± 1.81 | -0.082 ± 0.113 | 13 |
| 6 | Rajeshwari Gayakwad | UP Warriorz | 24 | -1.29 ± 0.95 | -0.054 ± 0.040 | 24 |
| 7 | Kranti Goud | UP Warriorz | 16 | -1.09 ± 0.76 | -0.068 ± 0.047 | 9 |
| 8 | Deandra Dottin | Gujarat Giants | 11 | -0.96 ± 0.78 | -0.088 ± 0.071 | 11 |
| 9 | K Anjali Sarvani | UP Warriorz | 14 | -0.89 ± 0.45 | -0.064 ± 0.032 | 7 |
| 10 | TM McGrath | UP Warriorz | 11 | -0.77 ± 0.80 | -0.070 ± 0.073 | 5 |


Rank agreement with wickets (Spearman): 0.22.

### Women's T20Is between full members

Same win chances as the all-teams table; only matches where both sides are full members count.

Matches scored: 270 of 271 (since 2023; 1 left out: too few similar past matches). Look-up history: t20i_w.

**Batters, 2023-26** (minimum 15 matches; 94 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Hayley Matthews | West Indies | 47 | +5.13 ± 2.66 | +0.109 ± 0.057 | 2034 |
| 2 | Shafali Verma | India | 59 | +4.66 ± 2.40 | +0.079 ± 0.041 | 1850 |
| 3 | Laura Wolvaardt | South Africa | 60 | +4.26 ± 2.46 | +0.071 ± 0.041 | 2188 |
| 4 | DN Wyatt | England | 43 | +3.46 ± 1.96 | +0.080 ± 0.046 | 1364 |
| 5 | Beth Mooney | Australia | 46 | +3.41 ± 2.17 | +0.074 ± 0.047 | 1688 |
| 6 | Smriti Mandhana | India | 61 | +3.24 ± 1.88 | +0.053 ± 0.031 | 2101 |
| 7 | Alyssa Healy | Australia | 24 | +2.61 ± 1.43 | +0.109 ± 0.060 | 754 |
| 8 | Muneeba Ali | Pakistan | 51 | +2.26 ± 1.84 | +0.044 ± 0.036 | 1238 |
| 9 | Nat Sciver-Brunt | England | 33 | +2.18 ± 1.30 | +0.066 ± 0.040 | 1228 |
| 10 | AC Jayangani | Sri Lanka | 49 | +2.08 ± 2.17 | +0.042 ± 0.044 | 1556 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Sobhana Mostary | Bangladesh | 39 | -2.34 ± 1.05 | -0.060 ± 0.027 | 718 |
| 2 | Shorna Akter | Bangladesh | 40 | -2.06 ± 1.04 | -0.051 ± 0.026 | 480 |
| 3 | Nadine de Klerk | South Africa | 41 | -1.75 ± 1.50 | -0.043 ± 0.036 | 587 |
| 4 | Nida Dar | Pakistan | 31 | -1.70 ± 0.94 | -0.055 ± 0.030 | 488 |
| 5 | Nigar Sultana | Bangladesh | 45 | -1.66 ± 2.30 | -0.037 ± 0.051 | 1074 |
| 6 | Brooke Halliday | New Zealand | 34 | -1.56 ± 0.81 | -0.046 ± 0.024 | 530 |
| 7 | Ritu Moni | Bangladesh | 31 | -1.52 ± 0.94 | -0.049 ± 0.030 | 266 |
| 8 | Sidra Ameen | Pakistan | 31 | -1.13 ± 1.17 | -0.036 ± 0.038 | 608 |
| 9 | Gull Feroza | Pakistan | 28 | -1.10 ± 0.78 | -0.039 ± 0.028 | 365 |
| 10 | RMVD Gunaratne | Sri Lanka | 39 | -1.03 ± 1.06 | -0.027 ± 0.027 | 551 |


Rank agreement with runs (Spearman): 0.57.

**Bowlers, 2023-26** (minimum 15 matches; 82 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Rabeya Khan | Bangladesh | 37 | +1.71 ± 1.48 | +0.046 ± 0.040 | 32 |
| 2 | Nashra Sandhu | Pakistan | 46 | +1.58 ± 2.24 | +0.034 ± 0.049 | 46 |
| 3 | Linsey Smith | England | 24 | +1.56 ± 1.67 | +0.065 ± 0.070 | 21 |
| 4 | Orla Prendergast | Ireland | 30 | +1.28 ± 2.07 | +0.043 ± 0.069 | 40 |
| 5 | Annabel Sutherland | Australia | 39 | +1.22 ± 1.32 | +0.031 ± 0.034 | 44 |
| 6 | Suzie Bates | New Zealand | 16 | +1.06 ± 1.74 | +0.066 ± 0.109 | 7 |
| 7 | Sarah Glenn | England | 27 | +1.01 ± 1.43 | +0.037 ± 0.053 | 41 |
| 8 | A King | Australia | 15 | +0.92 ± 0.78 | +0.061 ± 0.052 | 17 |
| 9 | Georgia Wareham | Australia | 43 | +0.84 ± 1.23 | +0.019 ± 0.029 | 48 |
| 10 | Ellyse Perry | Australia | 17 | +0.70 ± 0.64 | +0.041 ± 0.038 | 14 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Nadine de Klerk | South Africa | 52 | -2.62 ± 2.39 | -0.050 ± 0.046 | 34 |
| 2 | Fatima Sana | Pakistan | 41 | -2.04 ± 1.86 | -0.050 ± 0.045 | 51 |
| 3 | Sophie Devine | New Zealand | 29 | -1.66 ± 0.73 | -0.057 ± 0.025 | 18 |
| 4 | Arundhati Reddy | India | 28 | -1.57 ± 1.34 | -0.056 ± 0.048 | 30 |
| 5 | Nomvelo Sibanda | Zimbabwe | 19 | -1.54 ± 0.54 | -0.081 ± 0.028 | 7 |
| 6 | Rosemary Mair | New Zealand | 30 | -1.53 ± 1.36 | -0.051 ± 0.045 | 19 |
| 7 | Chinelle Henry | West Indies | 33 | -1.49 ± 1.13 | -0.045 ± 0.034 | 21 |
| 8 | BMSM Kumari | Sri Lanka | 39 | -1.16 ± 1.44 | -0.030 ± 0.037 | 37 |
| 9 | Tuba Hassan | Pakistan | 28 | -1.14 ± 1.07 | -0.041 ± 0.038 | 15 |
| 10 | Diana Baig | Pakistan | 20 | -0.98 ± 1.20 | -0.049 ± 0.060 | 13 |


Rank agreement with wickets (Spearman): 0.25.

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
| Men's T20Is between full members | +0.12 | -0.03 | -0.04 | -0.12 | -0.06 | -0.02 | -0.02 |
| IPL | +0.15 | +0.04 | -0.02 | -0.16 | -0.10 | -0.06 | -0.03 |
| WPL | +0.18 | +0.11 | +0.08 | +0.00 | -0.13 | -0.07 | -0.28 |
| Women's T20Is between full members | +0.15 | -0.05 | -0.04 | -0.12 | -0.09 | -0.03 | -0.06 |

**Players whose verdict changes** (2023-26, main competitions; all periods in `outputs/verdict_changes.csv`):

| Competition | Role | Player | Plays as | Raw total | Role-adjusted | Raw verdict | Role-adjusted verdict |
|---|---|---|---|---|---|---|---|
| IPL | bat | Aiden Markram | middle order | -1.17 ± 1.33 | -1.76 ± 1.24 | within margin | clearly negative |
| IPL | bat | Rahul Tripathi | top order | -0.81 ± 0.91 | -1.00 ± 0.91 | within margin | clearly negative |
| IPL | bat | Mayank Agarwal | opener | -0.57 ± 0.84 | -0.96 ± 0.84 | within margin | clearly negative |
| IPL | bat | Quinton de Kock | opener | -0.05 ± 0.63 | -0.81 ± 0.49 | within margin | clearly negative |
| IPL | bat | David Warner | opener | +0.21 ± 0.48 | -0.61 ± 0.54 | within margin | clearly negative |
| IPL | bat | Shahbaz Ahmed | finisher | -0.47 ± 0.39 | -0.14 ± 0.44 | clearly negative | within margin |
| IPL | bat | Yashasvi Bhupendra Jaiswal | opener | +1.97 ± 1.54 | -0.03 ± 1.39 | clearly positive | within margin |
| IPL | bat | Travis Head | opener | +1.37 ± 1.37 | +0.29 ± 1.25 | clearly positive | within margin |
| IPL | bat | Sai Sudharsan | opener | +2.19 ± 1.62 | +0.34 ± 1.45 | clearly positive | within margin |
| IPL | bat | Virat Kohli | opener | +3.32 ± 2.07 | +0.47 ± 1.89 | clearly positive | within margin |
| IPL | bat | Shubman Gill | opener | +3.31 ± 2.34 | +0.68 ± 2.10 | clearly positive | within margin |
| IPL | bat | Abhishek Sharma | opener | +2.34 ± 2.21 | +1.02 ± 1.99 | clearly positive | within margin |
| IPL | bat | Shashank Singh | finisher | +1.33 ± 1.92 | +2.03 ± 1.97 | within margin | clearly positive |
| IPL | bat | Heinrich Klaasen | middle order | +1.82 ± 2.15 | +2.31 ± 2.17 | within margin | clearly positive |
| IPL | bowl | Sam Curran | mostly powerplay | -2.24 ± 2.02 | -1.85 ± 2.02 | clearly negative | within margin |
| IPL | bowl | Shardul Thakur | mostly middle | -2.06 ± 1.65 | -1.64 ± 1.65 | clearly negative | within margin |
| IPL | bowl | Marcus Stoinis | mostly middle | -1.67 ± 1.52 | -1.49 ± 1.51 | clearly negative | within margin |
| IPL | bowl | LH Ferguson | mostly middle | -1.19 ± 1.17 | -0.99 ± 1.16 | clearly negative | within margin |
| IPL | bowl | Rasikh Salam | mostly middle | +0.74 ± 0.83 | +1.01 ± 0.84 | within margin | clearly positive |
| IPL | bowl | Matheesha Pathirana | mostly death | +1.16 ± 1.36 | +1.48 ± 1.36 | within margin | clearly positive |
| IPL | bowl | Jasprit Bumrah | mostly powerplay | +1.63 ± 1.82 | +2.19 ± 1.82 | within margin | clearly positive |
| IPL | bowl | Mohammed Siraj | mostly powerplay | +1.10 ± 1.98 | +2.19 ± 1.99 | within margin | clearly positive |
| IPL | bowl | Krunal Pandya | mostly middle | +1.57 ± 1.78 | +2.22 ± 1.80 | within margin | clearly positive |
| IPL | bowl | Bhuvneshwar Kumar | mostly powerplay | +1.48 ± 2.33 | +2.44 ± 2.33 | within margin | clearly positive |
| IPL | bowl | Sunil Narine | mostly middle | +2.04 ± 2.24 | +2.72 ± 2.25 | within margin | clearly positive |
| Men's T20Is between full members | bat | Roston Chase | middle order | -1.25 ± 1.08 | -1.00 ± 1.09 | clearly negative | within margin |
| Men's T20Is between full members | bat | T Marumani | opener | -0.57 ± 0.71 | -0.98 ± 0.73 | within margin | clearly negative |
| Men's T20Is between full members | bat | Brian Bennett | opener | -0.13 ± 1.04 | -0.98 ± 0.92 | within margin | clearly negative |
| Men's T20Is between full members | bat | Ryan Burl | middle order | -1.32 ± 1.10 | -0.93 ± 1.10 | clearly negative | within margin |
| Men's T20Is between full members | bat | Axar Patel | finisher | -1.38 ± 1.14 | -0.89 ± 1.15 | clearly negative | within margin |
| Men's T20Is between full members | bat | Maheesh Theekshana | finisher | -1.08 ± 0.88 | -0.86 ± 0.89 | clearly negative | within margin |
| Men's T20Is between full members | bat | Usman Khan | middle order | -0.95 ± 0.70 | -0.73 ± 0.75 | clearly negative | within margin |
| Men's T20Is between full members | bat | Wanindu Hasaranga | finisher | -0.79 ± 0.62 | -0.53 ± 0.67 | clearly negative | within margin |
| Men's T20Is between full members | bat | B Evans | finisher | -0.52 ± 0.34 | -0.32 ± 0.36 | clearly negative | within margin |
| Men's T20Is between full members | bat | Adil Rashid | finisher | +0.08 ± 0.16 | +0.18 ± 0.17 | within margin | clearly positive |
| Men's T20Is between full members | bat | Sahibzada Farhan | opener | +1.48 ± 1.35 | +0.47 ± 1.17 | clearly positive | within margin |
| Men's T20Is between full members | bat | Yashasvi Bhupendra Jaiswal | opener | +0.89 ± 0.78 | +0.49 ± 0.67 | clearly positive | within margin |
| Men's T20Is between full members | bat | Finn Allen | opener | +1.60 ± 1.06 | +0.86 ± 0.93 | clearly positive | within margin |
| Men's T20Is between full members | bat | Tim Seifert | opener | +1.89 ± 1.66 | +0.96 ± 1.47 | clearly positive | within margin |
| Men's T20Is between full members | bat | Dewald Brevis | middle order | +0.98 ± 1.13 | +1.18 ± 1.17 | within margin | clearly positive |
| Men's T20Is between full members | bat | Shivam Dube | finisher | +0.83 ± 0.97 | +1.30 ± 1.02 | within margin | clearly positive |
| Men's T20Is between full members | bat | Philip Salt | opener | +2.70 ± 1.82 | +1.56 ± 1.62 | clearly positive | within margin |
| Men's T20Is between full members | bowl | Dilshan Madushanka | mostly powerplay | -1.16 ± 1.05 | -1.02 ± 1.05 | clearly negative | within margin |
| Men's T20Is between full members | bowl | Adil Rashid | mostly middle | +1.48 ± 1.48 | +1.67 ± 1.49 | within margin | clearly positive |
| Men's T20Is between full members | bowl | Mustafizur Rahman | mostly death | +1.59 ± 1.75 | +1.79 ± 1.75 | within margin | clearly positive |
| Men's T20Is between full members | bowl | Gudakesh Motie | mostly middle | +1.65 ± 1.74 | +1.80 ± 1.74 | within margin | clearly positive |
| Men's T20Is between full members | bowl | Axar Patel | mostly middle | +1.63 ± 1.93 | +1.97 ± 1.94 | within margin | clearly positive |
| Women's T20Is between full members | bat | Tazmin Brits | opener | +0.01 ± 1.41 | -1.76 ± 1.23 | within margin | clearly negative |
| Women's T20Is between full members | bat | Sidra Ameen | opener | -1.13 ± 1.17 | -1.60 ± 1.03 | within margin | clearly negative |
| Women's T20Is between full members | bat | RMVD Gunaratne | opener | -1.03 ± 1.06 | -1.57 ± 1.03 | within margin | clearly negative |
| Women's T20Is between full members | bat | Nadine de Klerk | finisher | -1.75 ± 1.50 | -1.24 ± 1.53 | clearly negative | within margin |
| Women's T20Is between full members | bat | GE Plimmer | opener | -0.41 ± 1.02 | -1.09 ± 0.85 | within margin | clearly negative |
| Women's T20Is between full members | bat | Suzie Bates | opener | +0.25 ± 1.04 | -1.04 ± 0.93 | within margin | clearly negative |
| Women's T20Is between full members | bat | K Ndlovu | opener | -0.47 ± 0.90 | -0.99 ± 0.93 | within margin | clearly negative |
| Women's T20Is between full members | bat | Shamima Sultana | opener | -0.59 ± 0.63 | -0.97 ± 0.68 | within margin | clearly negative |
| Women's T20Is between full members | bat | GWHM Perera | middle order | -0.70 ± 0.78 | -0.84 ± 0.80 | within margin | clearly negative |
| Women's T20Is between full members | bat | S Gajnabi | middle order | -0.83 ± 0.81 | -0.69 ± 0.84 | clearly negative | within margin |
| Women's T20Is between full members | bat | Fahima Khatun | finisher | -0.50 ± 0.45 | -0.38 ± 0.46 | clearly negative | within margin |
| Women's T20Is between full members | bat | J Glasgow | finisher | -0.49 ± 0.31 | -0.26 ± 0.34 | clearly negative | within margin |
| Women's T20Is between full members | bat | SIR Dunkley | opener | +1.56 ± 1.31 | +0.83 ± 1.16 | clearly positive | within margin |
| Women's T20Is between full members | bat | Smriti Mandhana | opener | +3.24 ± 1.88 | +0.92 ± 1.64 | clearly positive | within margin |
| Women's T20Is between full members | bat | Muneeba Ali | opener | +2.26 ± 1.84 | +1.08 ± 1.68 | clearly positive | within margin |
| Women's T20Is between full members | bat | Beth Mooney | opener | +3.41 ± 2.17 | +1.50 ± 1.96 | clearly positive | within margin |
| Women's T20Is between full members | bat | Ellyse Perry | middle order | +1.30 ± 1.52 | +1.61 ± 1.53 | within margin | clearly positive |
| Women's T20Is between full members | bat | Orla Prendergast | top order | +1.72 ± 1.81 | +2.13 ± 1.85 | within margin | clearly positive |
| Women's T20Is between full members | bat | Laura Wolvaardt | opener | +4.26 ± 2.46 | +2.23 ± 2.29 | clearly positive | within margin |
| Women's T20Is between full members | bowl | Nadine de Klerk | mostly middle | -2.62 ± 2.39 | -2.16 ± 2.40 | clearly negative | within margin |
| Women's T20Is between full members | bowl | Fatima Sana | mostly powerplay | -2.04 ± 1.86 | -1.42 ± 1.86 | clearly negative | within margin |
| Women's T20Is between full members | bowl | Arundhati Reddy | mostly middle | -1.57 ± 1.34 | -1.23 ± 1.33 | clearly negative | within margin |
| Women's T20Is between full members | bowl | Rosemary Mair | mostly powerplay | -1.53 ± 1.36 | -1.08 ± 1.36 | clearly negative | within margin |
| Women's T20Is between full members | bowl | Chinelle Henry | mostly powerplay | -1.49 ± 1.13 | -1.06 ± 1.14 | clearly negative | within margin |
| Women's T20Is between full members | bowl | Tuba Hassan | mostly middle | -1.14 ± 1.07 | -0.96 ± 1.07 | clearly negative | within margin |
| Women's T20Is between full members | bowl | Amanjot Kaur | mostly middle | -0.66 ± 0.59 | -0.54 ± 0.59 | clearly negative | within margin |
| Women's T20Is between full members | bowl | Kranti Goud | mostly powerplay | -0.61 ± 0.54 | -0.33 ± 0.54 | clearly negative | within margin |
| Women's T20Is between full members | bowl | Sophie Molineux | mostly middle | +0.64 ± 0.72 | +0.92 ± 0.73 | within margin | clearly positive |
| Women's T20Is between full members | bowl | Annabel Sutherland | mostly middle | +1.22 ± 1.32 | +1.62 ± 1.33 | within margin | clearly positive |
| Women's T20Is between full members | bowl | Linsey Smith | mostly powerplay | +1.56 ± 1.67 | +1.93 ± 1.68 | within margin | clearly positive |
| WPL | bat | Yastika Bhatia | opener | -0.08 ± 0.85 | -0.85 ± 0.84 | within margin | clearly negative |
| WPL | bat | Dayalan Hemalatha | top order | -0.63 ± 0.86 | -0.84 ± 0.84 | within margin | clearly negative |
| WPL | bat | Phoebe Litchfield | top order | -0.37 ± 0.74 | -0.70 ± 0.66 | within margin | clearly negative |
| WPL | bat | Meg Lanning | opener | +1.92 ± 1.49 | +0.22 ± 1.32 | clearly positive | within margin |
| WPL | bat | Smriti Mandhana | opener | +1.83 ± 1.71 | +0.50 ± 1.50 | clearly positive | within margin |
| WPL | bat | Shafali Verma | opener | +2.00 ± 1.07 | +0.69 ± 0.92 | clearly positive | within margin |
| WPL | bat | Beth Mooney | opener | +1.98 ± 1.49 | +0.87 ± 1.24 | clearly positive | within margin |
| WPL | bat | Harmanpreet Kaur | middle order | +2.40 ± 2.39 | +1.72 ± 2.32 | clearly positive | within margin |
| WPL | bowl | Ashleigh Gardner | mostly middle | -2.10 ± 1.46 | -1.23 ± 1.45 | clearly negative | within margin |
| WPL | bowl | Renuka Singh | mostly powerplay | -1.93 ± 1.62 | -1.12 ± 1.62 | clearly negative | within margin |
| WPL | bowl | Rajeshwari Gayakwad | mostly middle | -1.29 ± 0.95 | -0.68 ± 0.98 | clearly negative | within margin |
| WPL | bowl | Deandra Dottin | mostly powerplay | -0.96 ± 0.78 | -0.57 ± 0.76 | clearly negative | within margin |
| WPL | bowl | Sophie Ecclestone | mostly middle | +0.27 ± 1.27 | +1.38 ± 1.27 | within margin | clearly positive |

Reading: openers lose most of their raw lead (as a group they carry a positive average), so several big-name openers go
from "clearly positive" to "within margin" while some openers who looked neutral turn clearly negative against other
openers. Bowlers move less. This turns the earlier opener hypothesis into a measured role effect; whether early runs are
*worth more* or openers simply bat in more open games is still a hypothesis.

## 6. Surprises against runs and wickets

Batting swing tracks runs fairly well; bowling swing barely tracks wickets (Spearman rank agreement in the tables above).
Wickets ignore what the bowler conceded and when; swing counts both, and wickets at 2/150 matter less than at 120/7.
Biggest gaps (2023-26):
- Men's T20Is between full members: **IS Sodhi** (New Zealand) is 40 of 117 on swing but 111 on runs (118 runs, +0.36 wins).
- Men's T20Is between full members: **R Ngarava** (Zimbabwe) is 50 of 117 on swing but 117 on runs (59 runs, +0.20 wins).
- Men's T20Is between full members: **Akeal Hosein** (West Indies) is 42 of 117 on swing but 108 on runs (172 runs, +0.35 wins).
- Men's T20Is between full members: **Sikandar Raza** (Zimbabwe) is 104 of 117 on swing but 24 on runs (1055 runs, -0.70 wins).
- Men's T20Is between full members: **Ryan Burl** (Zimbabwe) is 115 of 117 on swing but 37 on runs (788 runs, -1.32 wins).
- Men's T20Is between full members: **KIC Asalanka** (Sri Lanka) is 108 of 117 on swing but 38 on runs (780 runs, -0.96 wins).
- Men's T20Is between full members: **Brian Bennett** (Zimbabwe) is 32 of 89 on swing but 88 on wickets (7 wickets, +0.07 wins).
- Men's T20Is between full members: **Rachin Ravindra** (New Zealand) is 23 of 89 on swing but 77 on wickets (17 wickets, +0.30 wins).
- Men's T20Is between full members: **Nasum Ahmed** (Bangladesh) is 34 of 89 on swing but 85 on wickets (10 wickets, +0.03 wins).
- Men's T20Is between full members: **Romario Shepherd** (West Indies) is 89 of 89 on swing but 11 on wickets (54 wickets, -1.84 wins).
- Men's T20Is between full members: **Akeal Hosein** (West Indies) is 79 of 89 on swing but 8 on wickets (56 wickets, -0.87 wins).
- Men's T20Is between full members: **Haris Rauf** (Pakistan) is 82 of 89 on swing but 13 on wickets (52 wickets, -1.15 wins).
- IPL: **Ashutosh Sharma** (Delhi Capitals) is 15 of 100 on swing but 63 on runs (564 runs, +1.38 wins).
- IPL: **Aniket Verma** (Sunrisers Hyderabad) is 38 of 100 on swing but 83 on runs (315 runs, +0.26 wins).
- IPL: **Rachin Ravindra** (Chennai Super Kings) is 39 of 100 on swing but 78 on runs (413 runs, +0.25 wins).
- IPL: **Aiden Markram** (Lucknow Super Giants) is 98 of 100 on swing but 28 on runs (1144 runs, -1.17 wins).
- IPL: **Hardik Pandya** (Mumbai Indians) is 99 of 100 on swing but 37 on runs (992 runs, -1.29 wins).
- IPL: **Ayush Badoni** (Lucknow Super Giants) is 94 of 100 on swing but 35 on runs (1017 runs, -0.99 wins).
- IPL: **Nithish Kumar Reddy** (Sunrisers Hyderabad) is 32 of 84 on swing but 76 on wickets (13 wickets, +0.06 wins).
- IPL: **Mitchell Santner** (Mumbai Indians) is 18 of 84 on swing but 62 on wickets (20 wickets, +0.48 wins).
- IPL: **Rahul Chahar** (Punjab Kings) is 24 of 84 on swing but 68 on wickets (18 wickets, +0.17 wins).
- IPL: **Arshdeep Singh** (Punjab Kings) is 68 of 84 on swing but 2 on wickets (71 wickets, -0.95 wins).
- IPL: **Vaibhav Arora** (Kolkata Knight Riders) is 77 of 84 on swing but 20 on wickets (44 wickets, -1.31 wins).
- IPL: **Mitchell Starc** (Delhi Capitals) is 80 of 84 on swing but 24 on wickets (42 wickets, -1.75 wins).
- WPL: **Shikha Pandey** (Delhi Capitals) is 17 of 48 on swing but 43 on runs (120 runs, +0.67 wins).
- WPL: **Radha Yadav** (Royal Challengers Bengaluru) is 15 of 48 on swing but 38 on runs (188 runs, +0.78 wins).
- WPL: **Jess Jonassen** (Delhi Capitals) is 10 of 48 on swing but 32 on runs (295 runs, +0.98 wins).
- WPL: **Deepti Sharma** (UP Warriorz) is 48 of 48 on swing but 16 on runs (638 runs, -1.14 wins).
- WPL: **Amelia Kerr** (Mumbai Indians) is 41 of 48 on swing but 17 on runs (511 runs, -0.47 wins).
- WPL: **Harleen Deol** (Gujarat Giants) is 36 of 48 on swing but 14 on runs (649 runs, -0.12 wins).
- WPL: **Sanskriti Gupta** (Mumbai Indians) is 10 of 42 on swing but 41 on wickets (5 wickets, +0.11 wins).
- WPL: **Sophie Molineux** (Royal Challengers Bengaluru) is 5 of 42 on swing but 33 on wickets (12 wickets, +0.36 wins).
- WPL: **Pooja Vastrakar** (Mumbai Indians) is 12 of 42 on swing but 39 on wickets (7 wickets, +0.08 wins).
- WPL: **Nat Sciver-Brunt** (Mumbai Indians) is 42 of 42 on swing but 4 on wickets (40 wickets, -2.23 wins).
- WPL: **Ashleigh Gardner** (Gujarat Giants) is 41 of 42 on swing but 9 on wickets (31 wickets, -2.10 wins).
- WPL: **Deepti Sharma** (UP Warriorz) is 32 of 42 on swing but 7 on wickets (34 wickets, -0.73 wins).
- Women's T20Is between full members: **Sinalo Jafta** (South Africa) is 33 of 94 on swing but 92 on runs (114 runs, +0.42 wins).
- Women's T20Is between full members: **Sophie Ecclestone** (England) is 27 of 94 on swing but 81 on runs (203 runs, +0.67 wins).
- Women's T20Is between full members: **Nashra Sandhu** (Pakistan) is 50 of 94 on swing but 94 on runs (55 runs, -0.06 wins).
- Women's T20Is between full members: **Nigar Sultana** (Bangladesh) is 90 of 94 on swing but 20 on runs (1074 runs, -1.66 wins).
- Women's T20Is between full members: **Sobhana Mostary** (Bangladesh) is 94 of 94 on swing but 33 on runs (718 runs, -2.34 wins).
- Women's T20Is between full members: **Nadine de Klerk** (South Africa) is 92 of 94 on swing but 44 on runs (587 runs, -1.75 wins).
- Women's T20Is between full members: **Suzie Bates** (New Zealand) is 6 of 82 on swing but 81 on wickets (7 wickets, +1.06 wins).
- Women's T20Is between full members: **Ellyse Perry** (Australia) is 10 of 82 on swing but 66 on wickets (14 wickets, +0.70 wins).
- Women's T20Is between full members: **S Luus** (South Africa) is 28 of 82 on swing but 79 on wickets (8 wickets, -0.01 wins).
- Women's T20Is between full members: **Fatima Sana** (Pakistan) is 81 of 82 on swing but 11 on wickets (51 wickets, -2.04 wins).
- Women's T20Is between full members: **Amelia Kerr** (New Zealand) is 64 of 82 on swing but 6 on wickets (58 wickets, -0.78 wins).
- Women's T20Is between full members: **WK Dilhari** (Sri Lanka) is 68 of 82 on swing but 12 on wickets (48 wickets, -0.85 wins).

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
