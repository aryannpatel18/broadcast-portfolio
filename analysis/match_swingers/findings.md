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
  wicket away counts a little less (runs on a bell curve 5 runs wide, balls left up to 3 either side, a wicket apart counts
  half, two apart 15%). Rare states (e.g. 250-plus IPL totals) use a three-times-wider spread before being called thin.
- Ties count as half a win (a super over is a coin flip); no-results, D/L and reduced-overs matches are left out.
- No model is fitted: it is a weighted count of past results, with the number of past matches behind every figure kept
  (median per look-up: Men's T20Is 924, IPL 168, WPL 215, Women's T20Is 521, Men's T20Is between full members 268, Women's T20Is between full members 199).

**Why not "the nearest 25 matches"?** That was the first version (it is what the live notes do once per over). Ball by
ball it was too jumpy: about a third of dot balls *raised* the batting side's chance, and a six in the 3rd over could move
India from 24% to 51% in the sample match. Counting nearby states with smooth weights fixed that: dot balls now raise the
batting side's chance on Men's T20Is 1.5%, IPL 10.4%, WPL 7.1%, Women's T20Is 2.4%, Men's T20Is between full members 7.7%, Women's T20Is between full members 4.4% of balls
(the rest is leftover look-up noise, highest in the IPL where the 3-year history is smallest).

**History per competition.**
| Scored | Look-up built from | Matches scored (2023-26) | Left out (thin) |
|---|---|---|---|
| Men's T20Is | t20i_m | 1852 | 16 |
| IPL | ipl | 268 | 13 |
| WPL | wpl, wbbl | 86 | 2 |
| Women's T20Is | t20i_w | 1304 | 13 |
| Men's T20Is between full members | t20i_m | 299 | 6 |
| Women's T20Is between full members | t20i_w | 267 | 4 |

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
| Men's T20Is | 1855 | -60.15 | +83.11 |
| IPL | 179 | -5.57 | +12.78 |
| WPL | 78 | -2.15 | +3.34 |
| Women's T20Is | 2283 | -80.36 | +57.61 |
| Men's T20Is between full members | 208 | -6.85 | +12.53 |
| Women's T20Is between full members | 313 | -10.33 | +13.58 |

## 2. Calibration: when the look-up says 70%, do sides win about 70%?

Every ball in the scored matches, grouped by the win chance shown before it. "Matches" = distinct matches in the group
(balls within a match are not independent, so read the match count as the sample).

| Look-up said | Men's T20Is | IPL | WPL | Women's T20Is | Men's T20Is between full members | Women's T20Is between full members |
|---|---|---|---|---|---|---|
| 0-9% | won 2% (said 3%; 1132 matches) | won 7% (said 4%; 151 matches) | won 9% (said 4%; 48 matches) | won 2% (said 2%; 828 matches) | won 4% (said 2%; 171 matches) | won 3% (said 2%; 175 matches) |
| 10-19% | won 12% (said 15%; 1327 matches) | won 21% (said 15%; 196 matches) | won 22% (said 15%; 65 matches) | won 15% (said 15%; 918 matches) | won 18% (said 15%; 226 matches) | won 16% (said 15%; 199 matches) |
| 20-29% | won 23% (said 25%; 1524 matches) | won 23% (said 25%; 224 matches) | won 28% (said 25%; 71 matches) | won 25% (said 25%; 955 matches) | won 27% (said 26%; 267 matches) | won 26% (said 25%; 216 matches) |
| 30-39% | won 30% (said 35%; 1543 matches) | won 33% (said 35%; 247 matches) | won 40% (said 35%; 72 matches) | won 35% (said 35%; 1024 matches) | won 33% (said 35%; 269 matches) | won 34% (said 35%; 221 matches) |
| 40-49% | won 45% (said 46%; 1852 matches) | won 43% (said 46%; 267 matches) | won 47% (said 46%; 83 matches) | won 44% (said 45%; 1126 matches) | won 45% (said 46%; 296 matches) | won 43% (said 46%; 267 matches) |
| 50-59% | won 55% (said 55%; 1580 matches) | won 51% (said 54%; 260 matches) | won 47% (said 55%; 82 matches) | won 55% (said 54%; 1299 matches) | won 55% (said 55%; 287 matches) | won 51% (said 55%; 235 matches) |
| 60-69% | won 68% (said 65%; 1423 matches) | won 63% (said 65%; 244 matches) | won 53% (said 65%; 76 matches) | won 63% (said 65%; 1048 matches) | won 65% (said 65%; 261 matches) | won 60% (said 65%; 214 matches) |
| 70-79% | won 77% (said 75%; 1369 matches) | won 73% (said 75%; 246 matches) | won 69% (said 75%; 76 matches) | won 74% (said 75%; 978 matches) | won 70% (said 75%; 265 matches) | won 74% (said 75%; 215 matches) |
| 80-89% | won 85% (said 85%; 1148 matches) | won 80% (said 85%; 229 matches) | won 78% (said 85%; 71 matches) | won 86% (said 85%; 866 matches) | won 83% (said 85%; 226 matches) | won 85% (said 85%; 213 matches) |
| 90-99% | won 98% (said 97%; 1025 matches) | won 92% (said 96%; 169 matches) | won 95% (said 97%; 59 matches) | won 97% (said 97%; 843 matches) | won 95% (said 97%; 179 matches) | won 96% (said 97%; 200 matches) |

Overall accuracy (Brier score, lower is better; a 50-50 guess scores about 0.25):
Men's T20Is 0.1576 (coin flip 0.2471), IPL 0.1891 (coin flip 0.2481), WPL 0.1875 (coin flip 0.2469), Women's T20Is 0.1553 (coin flip 0.2487), Men's T20Is between full members 0.1789 (coin flip 0.2473), Women's T20Is between full members 0.1584 (coin flip 0.249).

- **Men's and women's T20Is**: close to the line everywhere (within about 3 points), with the most matches behind them.
- **IPL**: slightly over-confident for the side ahead (said 80-89%, won 80%).
  Small enough for rankings; on air I would round to "about four in five".
- **WPL**: the weakest. Middle bands miss by up to 11
  points with only 83 matches: treat WPL win chances as rough, and WPL rankings as indicative.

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
| Men's T20Is (full members) | batters | 117 | 6 | 11 |
| Men's T20Is (full members) | bowlers | 89 | 5 | 8 |
| IPL | batters | 98 | 8 | 4 |
| IPL | bowlers | 84 | 2 | 7 |
| WPL | batters | 48 | 7 | 2 |
| WPL | bowlers | 42 | 0 | 6 |
| Women's T20Is (full members) | batters | 93 | 13 | 16 |
| Women's T20Is (full members) | bowlers | 82 | 3 | 8 |

Men's and women's T20Is are shown **between full members** (the 12 teams the live notes use), because the all-teams lists
are led by associate players in mismatched games. Full-member matches use their own look-up (past full-member matches
only): scored with the all-teams look-up, women's full-member bowlers came out 37 clearly negative and 1 clearly positive, a level bias from associate
scoring. All-teams lists and 2026-only lists
are in `outputs/tables.md`. Team = the team a player swung most balls for.

### Men's T20Is between full members

Same win chances as the all-teams table; only matches where both sides are full members count.

Matches scored: 299 of 305 (since 2023; 6 left out: too few similar past matches). Look-up history: t20i_m.

**Batters, 2023-26** (minimum 15 matches; 117 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Abhishek Sharma | India | 56 | +4.22 ± 1.98 | +0.075 ± 0.035 | 1971 |
| 2 | Mitchell Marsh | Australia | 30 | +2.21 ± 2.27 | +0.074 ± 0.076 | 1041 |
| 3 | Tim David | Australia | 33 | +2.07 ± 2.09 | +0.063 ± 0.063 | 862 |
| 4 | Philip Salt | England | 36 | +1.98 ± 1.82 | +0.055 ± 0.050 | 1528 |
| 5 | Tim Seifert | New Zealand | 40 | +1.87 ± 1.62 | +0.047 ± 0.041 | 1420 |
| 6 | Travis Head | Australia | 24 | +1.83 ± 1.37 | +0.076 ± 0.057 | 752 |
| 7 | Harry Brook | England | 35 | +1.48 ± 2.46 | +0.042 ± 0.070 | 1212 |
| 8 | Sahibzada Farhan | Pakistan | 34 | +1.47 ± 1.37 | +0.043 ± 0.040 | 1197 |
| 9 | Suryakumar Yadav | India | 55 | +1.41 ± 2.16 | +0.026 ± 0.039 | 1624 |
| 10 | Quinton de Kock | South Africa | 22 | +1.35 ± 1.49 | +0.062 ± 0.068 | 751 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Axar Patel | India | 43 | -1.66 ± 1.54 | -0.039 ± 0.036 | 601 |
| 2 | RL Chase | West Indies | 37 | -1.54 ± 1.15 | -0.042 ± 0.031 | 726 |
| 3 | RP Burl | Zimbabwe | 38 | -1.47 ± 1.19 | -0.039 ± 0.031 | 788 |
| 4 | W Madhevere | Zimbabwe | 22 | -1.31 ± 0.40 | -0.060 ± 0.018 | 313 |
| 5 | Kamindu Mendis | Sri Lanka | 36 | -1.14 ± 1.60 | -0.032 ± 0.045 | 693 |
| 6 | Maheesh Theekshana | Sri Lanka | 27 | -1.12 ± 0.83 | -0.041 ± 0.031 | 116 |
| 7 | Rishad Hossain | Bangladesh | 25 | -1.11 ± 0.74 | -0.044 ± 0.030 | 209 |
| 8 | D Myers | Zimbabwe | 19 | -1.02 ± 0.55 | -0.054 ± 0.029 | 380 |
| 9 | T Musekiwa | Zimbabwe | 19 | -0.98 ± 1.00 | -0.052 ± 0.053 | 189 |
| 10 | Agha Salman | Pakistan | 35 | -0.97 ± 1.27 | -0.028 ± 0.036 | 736 |


Rank agreement with runs (Spearman): 0.48.

**Bowlers, 2023-26** (minimum 15 matches; 89 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Varun Chakravarthy | India | 33 | +2.40 ± 1.62 | +0.073 ± 0.049 | 65 |
| 2 | Jasprit Bumrah | India | 29 | +2.35 ± 1.39 | +0.081 ± 0.048 | 47 |
| 3 | Mustafizur Rahman | Bangladesh | 30 | +1.88 ± 1.66 | +0.063 ± 0.055 | 39 |
| 4 | Mahedi Hasan | Bangladesh | 28 | +1.84 ± 1.93 | +0.066 ± 0.069 | 45 |
| 5 | Wanindu Hasaranga | Sri Lanka | 39 | +1.79 ± 1.45 | +0.046 ± 0.037 | 70 |
| 6 | G Motie | West Indies | 38 | +1.73 ± 1.75 | +0.046 ± 0.046 | 44 |
| 7 | Axar Patel | India | 58 | +1.43 ± 2.02 | +0.025 ± 0.035 | 67 |
| 8 | AU Rashid | England | 45 | +1.30 ± 1.51 | +0.029 ± 0.034 | 68 |
| 9 | Kuldeep Singh Yadav | India | 24 | +1.14 ± 1.68 | +0.047 ± 0.070 | 46 |
| 10 | Abrar Ahmed | Pakistan | 32 | +1.07 ± 1.38 | +0.033 ± 0.043 | 41 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Romario Shepherd | West Indies | 52 | -2.35 ± 2.15 | -0.045 ± 0.041 | 54 |
| 2 | S Joseph | West Indies | 23 | -1.67 ± 1.51 | -0.072 ± 0.066 | 33 |
| 3 | Sam Curran | England | 30 | -1.58 ± 1.16 | -0.053 ± 0.039 | 25 |
| 4 | Haris Rauf | Pakistan | 28 | -1.33 ± 1.91 | -0.048 ± 0.068 | 52 |
| 5 | Marcus Stoinis | Australia | 19 | -1.32 ± 1.28 | -0.070 ± 0.067 | 23 |
| 6 | BJ McCarthy | Ireland | 15 | -1.31 ± 1.66 | -0.087 ± 0.111 | 17 |
| 7 | Dilshan Madushanka | Sri Lanka | 16 | -1.25 ± 1.06 | -0.078 ± 0.066 | 14 |
| 8 | C Campher | Ireland | 16 | -1.07 ± 0.68 | -0.067 ± 0.042 | 5 |
| 9 | L Ngidi | South Africa | 25 | -1.02 ± 1.75 | -0.041 ± 0.070 | 25 |
| 10 | Adam Milne | New Zealand | 21 | -1.00 ± 1.42 | -0.048 ± 0.068 | 35 |


Rank agreement with wickets (Spearman): 0.28.

### IPL

Matches scored: 268 of 281 (since 2023; 13 left out: too few similar past matches). Look-up history: ipl.

**Batters, 2023-26** (minimum 15 matches; 98 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Shubman Gill | Gujarat Titans | 56 | +3.61 ± 2.52 | +0.064 ± 0.045 | 2698 |
| 2 | Virat Kohli | Royal Challengers Bengaluru | 54 | +3.38 ± 2.13 | +0.063 ± 0.039 | 2712 |
| 3 | Vaibhav Suryavanshi | Rajasthan Royals | 22 | +3.17 ± 1.70 | +0.144 ± 0.077 | 1028 |
| 4 | Yashasvi Bhupendra Jaiswal | Rajasthan Royals | 56 | +3.02 ± 1.87 | +0.054 ± 0.033 | 2046 |
| 5 | Philip Salt | Royal Challengers Bengaluru | 36 | +2.63 ± 1.45 | +0.073 ± 0.040 | 1258 |
| 6 | Heinrich Klaasen | Sunrisers Hyderabad | 49 | +2.45 ± 1.92 | +0.050 ± 0.039 | 2038 |
| 7 | Sai Sudharsan | Gujarat Titans | 48 | +2.45 ± 1.64 | +0.051 ± 0.034 | 2370 |
| 8 | Priyansh Arya | Punjab Kings | 28 | +2.37 ± 1.68 | +0.085 ± 0.060 | 909 |
| 9 | Shreyas Iyer | Punjab Kings | 39 | +2.07 ± 2.40 | +0.053 ± 0.061 | 1453 |
| 10 | Nicholas Pooran | Lucknow Super Giants | 54 | +1.73 ± 2.46 | +0.032 ± 0.045 | 1615 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | Axar Patel | Delhi Capitals | 42 | -1.24 ± 1.43 | -0.030 ± 0.034 | 954 |
| 2 | Hardik Pandya | Mumbai Indians | 44 | -1.20 ± 1.43 | -0.027 ± 0.033 | 992 |
| 3 | Deepak Jagbir Hooda | Lucknow Super Giants | 25 | -1.06 ± 0.61 | -0.042 ± 0.024 | 260 |
| 4 | MS Dhoni | Chennai Super Kings | 35 | -1.04 ± 1.31 | -0.030 ± 0.037 | 461 |
| 5 | Aiden Markram | Lucknow Super Giants | 44 | -1.03 ± 1.36 | -0.023 ± 0.031 | 1144 |
| 6 | Shubham Dubey | Rajasthan Royals | 16 | -1.00 ± 1.49 | -0.062 ± 0.093 | 220 |
| 7 | Jofra Archer | Rajasthan Royals | 18 | -0.99 ± 0.67 | -0.055 ± 0.037 | 131 |
| 8 | Ayush Badoni | Lucknow Super Giants | 43 | -0.89 ± 1.12 | -0.021 ± 0.026 | 1017 |
| 9 | Abdul Samad | Sunrisers Hyderabad | 37 | -0.89 ± 1.90 | -0.024 ± 0.051 | 631 |
| 10 | Bhuvneshwar Kumar | Sunrisers Hyderabad | 19 | -0.89 ± 1.11 | -0.047 ± 0.058 | 113 |


Rank agreement with runs (Spearman): 0.61.

**Bowlers, 2023-26** (minimum 15 matches; 84 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Jasprit Bumrah | Mumbai Indians | 33 | +2.28 ± 2.11 | +0.069 ± 0.064 | 42 |
| 2 | Varun Chakravarthy | Kolkata Knight Riders | 46 | +2.04 ± 2.71 | +0.044 ± 0.059 | 69 |
| 3 | Bhuvneshwar Kumar | Royal Challengers Bengaluru | 53 | +1.92 ± 2.73 | +0.036 ± 0.052 | 72 |
| 4 | Krunal Pandya | Royal Challengers Bengaluru | 49 | +1.91 ± 1.85 | +0.039 ± 0.038 | 46 |
| 5 | Sunil Narine | Kolkata Knight Riders | 47 | +1.41 ± 2.61 | +0.030 ± 0.055 | 55 |
| 6 | Kuldeep Singh Yadav | Delhi Capitals | 46 | +1.37 ± 2.74 | +0.030 ± 0.060 | 51 |
| 7 | Matheesha Pathirana | Chennai Super Kings | 29 | +1.20 ± 1.31 | +0.041 ± 0.045 | 45 |
| 8 | Josh Hazlewood | Royal Challengers Bengaluru | 24 | +1.15 ± 1.88 | +0.048 ± 0.078 | 40 |
| 9 | Jofra Archer | Rajasthan Royals | 31 | +1.03 ± 1.72 | +0.033 ± 0.056 | 38 |
| 10 | Harshit Rana | Kolkata Knight Riders | 26 | +1.03 ± 2.04 | +0.040 ± 0.078 | 39 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | Yash Dayal | Royal Challengers Bengaluru | 32 | -2.25 ± 2.88 | -0.070 ± 0.090 | 30 |
| 2 | Arshad Khan | Gujarat Titans | 24 | -1.93 ± 1.35 | -0.081 ± 0.056 | 18 |
| 3 | Marcus Stoinis | Punjab Kings | 24 | -1.68 ± 1.64 | -0.070 ± 0.068 | 12 |
| 4 | Shahbaz Ahmed | Sunrisers Hyderabad | 24 | -1.67 ± 1.65 | -0.069 ± 0.069 | 14 |
| 5 | Sam Curran | Punjab Kings | 29 | -1.67 ± 1.78 | -0.057 ± 0.061 | 27 |
| 6 | Akash Madhwal | Mumbai Indians | 17 | -1.58 ± 1.39 | -0.093 ± 0.081 | 23 |
| 7 | Marco Jansen | Punjab Kings | 35 | -1.57 ± 2.07 | -0.045 ± 0.059 | 36 |
| 8 | Shardul Thakur | Lucknow Super Giants | 33 | -1.55 ± 1.52 | -0.047 ± 0.046 | 37 |
| 9 | Mitchell Starc | Delhi Capitals | 27 | -1.51 ± 2.03 | -0.056 ± 0.075 | 42 |
| 10 | Aiden Markram | Lucknow Super Giants | 18 | -1.38 ± 0.80 | -0.077 ± 0.045 | 5 |


Rank agreement with wickets (Spearman): 0.38.

### WPL

Matches scored: 86 of 88 (since 2023; 2 left out: too few similar past matches). Look-up history: wpl, wbbl.

**Batters, 2023-26** (minimum 10 matches; 48 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | NR Sciver-Brunt | Mumbai Indians | 35 | +3.46 ± 1.91 | +0.099 ± 0.055 | 1348 |
| 2 | GM Harris | UP Warriorz | 30 | +3.01 ± 2.21 | +0.100 ± 0.074 | 818 |
| 3 | H Kaur | Mumbai Indians | 33 | +2.82 ± 2.46 | +0.085 ± 0.075 | 1193 |
| 4 | Shafali Verma | Delhi Capitals | 36 | +2.10 ± 1.11 | +0.058 ± 0.031 | 1124 |
| 5 | MM Lanning | Delhi Capitals | 34 | +1.82 ± 1.47 | +0.053 ± 0.043 | 1200 |
| 6 | Smriti Mandhana | Royal Challengers Bengaluru | 34 | +1.69 ± 1.78 | +0.050 ± 0.052 | 1023 |
| 7 | BL Mooney | Gujarat Giants | 26 | +1.53 ± 1.45 | +0.059 ± 0.056 | 780 |
| 8 | RM Ghosh | Royal Challengers Bangalore | 31 | +1.39 ± 1.65 | +0.045 ± 0.053 | 814 |
| 9 | SFM Devine | Royal Challengers Bangalore | 26 | +1.34 ± 1.74 | +0.051 ± 0.067 | 645 |
| 10 | A Gardner | Gujarat Giants | 33 | +1.12 ± 1.74 | +0.034 ± 0.053 | 811 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | DB Sharma | UP Warriorz | 31 | -1.05 ± 1.19 | -0.034 ± 0.038 | 638 |
| 2 | S Sehrawat | UP Warriorz | 26 | -0.89 ± 0.66 | -0.034 ± 0.025 | 307 |
| 3 | Simran Shaikh | UP Warriorz | 14 | -0.85 ± 0.43 | -0.061 ± 0.031 | 115 |
| 4 | AC Kerr | Mumbai Indians | 28 | -0.78 ± 1.17 | -0.028 ± 0.042 | 511 |
| 5 | S Rana | Delhi Capitals | 13 | -0.69 ± 1.22 | -0.053 ± 0.094 | 136 |
| 6 | D Hemalatha | Gujarat Giants | 22 | -0.66 ± 0.99 | -0.030 ± 0.045 | 304 |
| 7 | P Vastrakar | Mumbai Indians | 10 | -0.55 ± 0.74 | -0.055 ± 0.074 | 126 |
| 8 | Marizanne Kapp | Delhi Capitals | 26 | -0.37 ± 1.39 | -0.014 ± 0.053 | 411 |
| 9 | P Litchfield | Gujarat Giants | 20 | -0.33 ± 0.81 | -0.016 ± 0.041 | 442 |
| 10 | SR Patil | Royal Challengers Bangalore | 15 | -0.26 ± 0.76 | -0.017 ± 0.050 | 109 |


Rank agreement with runs (Spearman): 0.57.

**Bowlers, 2023-26** (minimum 10 matches; 42 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | SFM Devine | Gujarat Giants | 22 | +1.27 ± 2.25 | +0.058 ± 0.102 | 26 |
| 2 | G Wareham | Royal Challengers Bengaluru | 27 | +0.70 ± 1.66 | +0.026 ± 0.061 | 27 |
| 3 | HK Matthews | Mumbai Indians | 33 | +0.41 ± 1.71 | +0.012 ± 0.052 | 46 |
| 4 | KJ Garth | Royal Challengers Bengaluru | 15 | +0.38 ± 1.20 | +0.025 ± 0.080 | 19 |
| 5 | S Molineux | Royal Challengers Bangalore | 10 | +0.35 ± 1.30 | +0.035 ± 0.130 | 12 |
| 6 | S Asha | Royal Challengers Bangalore | 22 | +0.31 ± 1.87 | +0.014 ± 0.085 | 20 |
| 7 | Marizanne Kapp | Delhi Capitals | 33 | +0.26 ± 1.87 | +0.008 ± 0.057 | 38 |
| 8 | S Ecclestone | UP Warriorz | 33 | +0.24 ± 1.40 | +0.007 ± 0.042 | 43 |
| 9 | JL Jonassen | Delhi Capitals | 23 | +0.20 ± 1.18 | +0.009 ± 0.051 | 33 |
| 10 | RP Yadav | Delhi Capitals | 26 | +0.15 ± 0.79 | +0.006 ± 0.031 | 16 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | S Rana | Gujarat Giants | 25 | -2.14 ± 1.66 | -0.085 ± 0.066 | 13 |
| 2 | NR Sciver-Brunt | Mumbai Indians | 35 | -2.11 ± 2.30 | -0.060 ± 0.066 | 40 |
| 3 | A Gardner | Gujarat Giants | 33 | -2.03 ± 1.32 | -0.061 ± 0.040 | 31 |
| 4 | Renuka Singh | Royal Challengers Bangalore | 31 | -1.67 ± 1.70 | -0.054 ± 0.055 | 20 |
| 5 | RS Gayakwad | UP Warriorz | 24 | -1.45 ± 1.02 | -0.060 ± 0.043 | 24 |
| 6 | A Sutherland | Delhi Capitals | 16 | -1.43 ± 1.60 | -0.090 ± 0.100 | 13 |
| 7 | K Goud | UP Warriorz | 16 | -1.17 ± 0.75 | -0.073 ± 0.047 | 9 |
| 8 | K Anjali Sarvani | UP Warriorz | 14 | -1.02 ± 0.52 | -0.073 ± 0.037 | 7 |
| 9 | DJS Dottin | Gujarat Giants | 11 | -0.98 ± 0.78 | -0.089 ± 0.071 | 11 |
| 10 | TP Kanwar | Gujarat Giants | 30 | -0.86 ± 1.20 | -0.029 ± 0.040 | 23 |


Rank agreement with wickets (Spearman): 0.24.

### Women's T20Is between full members

Same win chances as the all-teams table; only matches where both sides are full members count.

Matches scored: 267 of 271 (since 2023; 4 left out: too few similar past matches). Look-up history: t20i_w.

**Batters, 2023-26** (minimum 15 matches; 93 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | HK Matthews | West Indies | 45 | +4.62 ± 2.69 | +0.103 ± 0.060 | 2034 |
| 2 | Shafali Verma | India | 59 | +4.25 ± 2.39 | +0.072 ± 0.041 | 1850 |
| 3 | L Wolvaardt | South Africa | 60 | +4.07 ± 2.46 | +0.068 ± 0.041 | 2188 |
| 4 | BL Mooney | Australia | 45 | +3.38 ± 2.20 | +0.075 ± 0.049 | 1688 |
| 5 | Smriti Mandhana | India | 61 | +3.27 ± 1.83 | +0.054 ± 0.030 | 2101 |
| 6 | DN Wyatt | England | 43 | +3.26 ± 1.75 | +0.076 ± 0.041 | 1364 |
| 7 | AJ Healy | Australia | 23 | +2.65 ± 1.45 | +0.115 ± 0.063 | 754 |
| 8 | Muneeba Ali | Pakistan | 50 | +2.24 ± 1.84 | +0.045 ± 0.037 | 1238 |
| 9 | SFM Devine | New Zealand | 38 | +2.12 ± 2.61 | +0.056 ± 0.069 | 866 |
| 10 | AC Jayangani | Sri Lanka | 49 | +2.09 ± 2.24 | +0.043 ± 0.046 | 1556 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Runs |
|---|---|---|---|---|---|---|
| 1 | S Mostary | Bangladesh | 38 | -2.29 ± 1.06 | -0.060 ± 0.028 | 718 |
| 2 | N de Klerk | South Africa | 41 | -2.07 ± 1.77 | -0.050 ± 0.043 | 587 |
| 3 | Shorna Akter | Bangladesh | 39 | -1.84 ± 1.17 | -0.047 ± 0.030 | 480 |
| 4 | Nigar Sultana | Bangladesh | 44 | -1.69 ± 2.23 | -0.038 ± 0.051 | 1074 |
| 5 | BM Halliday | New Zealand | 33 | -1.50 ± 0.82 | -0.045 ± 0.025 | 530 |
| 6 | Nida Dar | Pakistan | 30 | -1.48 ± 0.95 | -0.049 ± 0.032 | 488 |
| 7 | Ritu Moni | Bangladesh | 31 | -1.38 ± 1.02 | -0.045 ± 0.033 | 266 |
| 8 | RMVD Gunaratne | Sri Lanka | 39 | -1.19 ± 1.17 | -0.030 ± 0.030 | 551 |
| 9 | Gull Feroza | Pakistan | 28 | -1.04 ± 0.77 | -0.037 ± 0.027 | 365 |
| 10 | Sidra Ameen | Pakistan | 30 | -1.01 ± 1.16 | -0.034 ± 0.039 | 608 |


Rank agreement with runs (Spearman): 0.56.

**Bowlers, 2023-26** (minimum 15 matches; 82 qualify). Best 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | LCN Smith | England | 24 | +1.71 ± 1.70 | +0.071 ± 0.071 | 21 |
| 2 | Rabeya Khan | Bangladesh | 36 | +1.52 ± 1.53 | +0.042 ± 0.043 | 32 |
| 3 | A Sutherland | Australia | 38 | +1.32 ± 1.44 | +0.035 ± 0.038 | 44 |
| 4 | O Prendergast | Ireland | 30 | +1.31 ± 1.99 | +0.044 ± 0.066 | 40 |
| 5 | SW Bates | New Zealand | 16 | +1.23 ± 1.63 | +0.077 ± 0.102 | 7 |
| 6 | Nashra Sandhu | Pakistan | 45 | +1.19 ± 2.16 | +0.027 ± 0.048 | 46 |
| 7 | DB Sharma | India | 65 | +1.11 ± 2.20 | +0.017 ± 0.034 | 91 |
| 8 | S Ecclestone | England | 43 | +1.06 ± 1.87 | +0.025 ± 0.044 | 64 |
| 9 | S Glenn | England | 27 | +0.90 ± 1.46 | +0.033 ± 0.054 | 41 |
| 10 | A King | Australia | 15 | +0.89 ± 0.84 | +0.059 ± 0.056 | 17 |


Worst 10:

| # | Player | Team | Matches | Total swing (wins) | Per match | Wickets |
|---|---|---|---|---|---|---|
| 1 | N de Klerk | South Africa | 52 | -2.67 ± 2.41 | -0.051 ± 0.046 | 34 |
| 2 | Fatima Sana | Pakistan | 40 | -2.01 ± 2.01 | -0.050 ± 0.050 | 51 |
| 3 | SFM Devine | New Zealand | 29 | -1.71 ± 0.95 | -0.059 ± 0.033 | 18 |
| 4 | CA Henry | West Indies | 32 | -1.70 ± 1.04 | -0.053 ± 0.033 | 21 |
| 5 | A Reddy | India | 28 | -1.60 ± 1.39 | -0.057 ± 0.049 | 30 |
| 6 | N Sibanda | Zimbabwe | 19 | -1.46 ± 0.56 | -0.077 ± 0.029 | 7 |
| 7 | Tuba Hassan | Pakistan | 28 | -1.14 ± 1.16 | -0.041 ± 0.041 | 15 |
| 8 | CL Tryon | South Africa | 46 | -1.13 ± 1.38 | -0.025 ± 0.030 | 24 |
| 9 | M Klaas | South Africa | 24 | -1.07 ± 1.11 | -0.045 ± 0.046 | 22 |
| 10 | RA Mair | New Zealand | 29 | -1.05 ± 1.58 | -0.036 ± 0.054 | 19 |


Rank agreement with wickets (Spearman): 0.23.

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
| Men's T20Is between full members | +0.12 | -0.01 | -0.06 | -0.12 | -0.06 | -0.02 | -0.01 |
| IPL | +0.15 | +0.02 | -0.01 | -0.14 | -0.09 | -0.05 | -0.05 |
| WPL | +0.17 | +0.13 | +0.07 | +0.01 | -0.12 | -0.07 | -0.30 |
| Women's T20Is between full members | +0.14 | -0.05 | -0.05 | -0.10 | -0.09 | -0.03 | -0.08 |

**Players whose verdict changes** (2023-26, main competitions; all periods in `outputs/verdict_changes.csv`):

| Competition | Role | Player | Plays as | Raw total | Role-adjusted | Raw verdict | Role-adjusted verdict |
|---|---|---|---|---|---|---|---|
| IPL | bat | Aiden Markram | middle order | -1.03 ± 1.36 | -1.61 ± 1.28 | within margin | clearly negative |
| IPL | bat | Quinton de Kock | opener | -0.13 ± 0.64 | -0.86 ± 0.52 | within margin | clearly negative |
| IPL | bat | Devon Conway | opener | +0.02 ± 0.96 | -0.85 ± 0.81 | within margin | clearly negative |
| IPL | bat | Mitchell Santner | finisher | -0.47 ± 0.41 | -0.35 ± 0.40 | clearly negative | within margin |
| IPL | bat | Shahbaz Ahmed | finisher | -0.46 ± 0.41 | -0.17 ± 0.45 | clearly negative | within margin |
| IPL | bat | Virat Kohli | opener | +3.38 ± 2.13 | +0.74 ± 1.96 | clearly positive | within margin |
| IPL | bat | Sai Sudharsan | opener | +2.45 ± 1.64 | +0.75 ± 1.53 | clearly positive | within margin |
| IPL | bat | Shubman Gill | opener | +3.61 ± 2.52 | +1.08 ± 2.32 | clearly positive | within margin |
| IPL | bat | Yashasvi Bhupendra Jaiswal | opener | +3.02 ± 1.87 | +1.09 ± 1.71 | clearly positive | within margin |
| IPL | bowl | Marcus Stoinis | mostly middle | -1.68 ± 1.64 | -1.51 ± 1.63 | clearly negative | within margin |
| IPL | bowl | Shahbaz Ahmed | mostly middle | -1.67 ± 1.65 | -1.49 ± 1.66 | clearly negative | within margin |
| IPL | bowl | Akash Madhwal | mostly death | -1.58 ± 1.39 | -1.36 ± 1.38 | clearly negative | within margin |
| IPL | bowl | Shardul Thakur | mostly middle | -1.55 ± 1.52 | -1.12 ± 1.52 | clearly negative | within margin |
| IPL | bowl | Matheesha Pathirana | mostly death | +1.20 ± 1.31 | +1.56 ± 1.31 | within margin | clearly positive |
| IPL | bowl | Mohammed Siraj | mostly powerplay | +0.99 ± 2.03 | +2.07 ± 2.04 | within margin | clearly positive |
| IPL | bowl | Bhuvneshwar Kumar | mostly powerplay | +1.92 ± 2.73 | +2.85 ± 2.74 | within margin | clearly positive |
| Men's T20Is between full members | bat | Axar Patel | finisher | -1.66 ± 1.54 | -1.19 ± 1.56 | clearly negative | within margin |
| Men's T20Is between full members | bat | BJ Bennett | opener | -0.21 ± 1.17 | -1.07 ± 1.01 | within margin | clearly negative |
| Men's T20Is between full members | bat | RP Burl | middle order | -1.47 ± 1.19 | -1.05 ± 1.19 | clearly negative | within margin |
| Men's T20Is between full members | bat | T Marumani | opener | -0.52 ± 0.72 | -0.92 ± 0.74 | within margin | clearly negative |
| Men's T20Is between full members | bat | C Campher | middle order | -0.84 ± 0.70 | -0.68 ± 0.71 | clearly negative | within margin |
| Men's T20Is between full members | bat | Usman Khan | middle order | -0.88 ± 0.78 | -0.66 ± 0.82 | clearly negative | within margin |
| Men's T20Is between full members | bat | B Evans | finisher | -0.58 ± 0.39 | -0.39 ± 0.41 | clearly negative | within margin |
| Men's T20Is between full members | bat | Sahibzada Farhan | opener | +1.47 ± 1.37 | +0.46 ± 1.20 | clearly positive | within margin |
| Men's T20Is between full members | bat | Yashasvi Bhupendra Jaiswal | opener | +0.89 ± 0.67 | +0.49 ± 0.58 | clearly positive | within margin |
| Men's T20Is between full members | bat | Tim Seifert | opener | +1.87 ± 1.62 | +0.92 ± 1.45 | clearly positive | within margin |
| Men's T20Is between full members | bat | Philip Salt | opener | +1.98 ± 1.82 | +0.95 ± 1.69 | clearly positive | within margin |
| Men's T20Is between full members | bat | Dewald Brevis | middle order | +1.00 ± 1.05 | +1.22 ± 1.09 | within margin | clearly positive |
| Men's T20Is between full members | bat | Rovman Powell | middle order | +1.04 ± 1.64 | +1.81 ± 1.70 | within margin | clearly positive |
| Men's T20Is between full members | bat | Tim David | middle order | +2.07 ± 2.09 | +2.46 ± 2.13 | within margin | clearly positive |
| Men's T20Is between full members | bowl | Romario Shepherd | mostly middle | -2.35 ± 2.15 | -2.06 ± 2.15 | clearly negative | within margin |
| Men's T20Is between full members | bowl | S Joseph | mostly death | -1.67 ± 1.51 | -1.51 ± 1.52 | clearly negative | within margin |
| Men's T20Is between full members | bowl | Marcus Stoinis | mostly middle | -1.32 ± 1.28 | -1.20 ± 1.28 | clearly negative | within margin |
| Men's T20Is between full members | bowl | Aiden Markram | mostly middle | -0.77 ± 0.74 | -0.70 ± 0.74 | clearly negative | within margin |
| Men's T20Is between full members | bowl | LH Ferguson | mostly powerplay | +0.92 ± 0.97 | +1.08 ± 0.97 | within margin | clearly positive |
| Men's T20Is between full members | bowl | AU Rashid | mostly middle | +1.30 ± 1.51 | +1.53 ± 1.51 | within margin | clearly positive |
| Men's T20Is between full members | bowl | G Motie | mostly middle | +1.73 ± 1.75 | +1.92 ± 1.75 | within margin | clearly positive |
| Men's T20Is between full members | bowl | Mahedi Hasan | mostly middle | +1.84 ± 1.93 | +2.10 ± 1.94 | within margin | clearly positive |
| Women's T20Is between full members | bat | T Brits | opener | +0.07 ± 1.58 | -1.64 ± 1.40 | within margin | clearly negative |
| Women's T20Is between full members | bat | N de Klerk | finisher | -2.07 ± 1.77 | -1.63 ± 1.79 | clearly negative | within margin |
| Women's T20Is between full members | bat | Sidra Ameen | opener | -1.01 ± 1.16 | -1.47 ± 1.03 | within margin | clearly negative |
| Women's T20Is between full members | bat | K Ndlovu | opener | -0.87 ± 0.99 | -1.38 ± 1.02 | within margin | clearly negative |
| Women's T20Is between full members | bat | GE Plimmer | opener | -0.40 ± 1.06 | -1.05 ± 0.89 | within margin | clearly negative |
| Women's T20Is between full members | bat | Shamima Sultana | opener | -0.54 ± 0.66 | -0.90 ± 0.70 | within margin | clearly negative |
| Women's T20Is between full members | bat | Tuba Hassan | finisher | -0.54 ± 0.51 | -0.39 ± 0.53 | clearly negative | within margin |
| Women's T20Is between full members | bat | Fahima Khatun | finisher | -0.33 ± 0.25 | -0.23 ± 0.26 | clearly negative | within margin |
| Women's T20Is between full members | bat | Rabeya Khan | finisher | -0.33 ± 0.32 | -0.18 ± 0.33 | clearly negative | within margin |
| Women's T20Is between full members | bat | J Glasgow | finisher | -0.36 ± 0.25 | -0.17 ± 0.28 | clearly negative | within margin |
| Women's T20Is between full members | bat | SIR Dunkley | opener | +1.64 ± 1.31 | +0.94 ± 1.18 | clearly positive | within margin |
| Women's T20Is between full members | bat | Smriti Mandhana | opener | +3.27 ± 1.83 | +1.03 ± 1.63 | clearly positive | within margin |
| Women's T20Is between full members | bat | Muneeba Ali | opener | +2.24 ± 1.84 | +1.11 ± 1.69 | clearly positive | within margin |
| Women's T20Is between full members | bat | BL Mooney | opener | +3.38 ± 2.20 | +1.55 ± 2.00 | clearly positive | within margin |
| Women's T20Is between full members | bat | L Wolvaardt | opener | +4.07 ± 2.46 | +2.11 ± 2.29 | clearly positive | within margin |
| Women's T20Is between full members | bowl | N de Klerk | mostly middle | -2.67 ± 2.41 | -2.16 ± 2.42 | clearly negative | within margin |
| Women's T20Is between full members | bowl | Fatima Sana | mostly powerplay | -2.01 ± 2.01 | -1.38 ± 2.01 | clearly negative | within margin |
| Women's T20Is between full members | bowl | A Reddy | mostly middle | -1.60 ± 1.39 | -1.24 ± 1.38 | clearly negative | within margin |
| Women's T20Is between full members | bowl | A Dercksen | mostly middle | -0.92 ± 0.79 | -0.73 ± 0.79 | clearly negative | within margin |
| Women's T20Is between full members | bowl | K Goud | mostly powerplay | -0.61 ± 0.58 | -0.33 ± 0.58 | clearly negative | within margin |
| Women's T20Is between full members | bowl | A Sutherland | mostly middle | +1.32 ± 1.44 | +1.75 ± 1.45 | within margin | clearly positive |
| Women's T20Is between full members | bowl | Rabeya Khan | mostly middle | +1.52 ± 1.53 | +1.88 ± 1.54 | within margin | clearly positive |
| WPL | bat | DB Sharma | finisher | -1.05 ± 1.19 | -1.48 ± 1.10 | within margin | clearly negative |
| WPL | bat | MM Lanning | opener | +1.82 ± 1.47 | +0.22 ± 1.32 | clearly positive | within margin |
| WPL | bat | BL Mooney | opener | +1.53 ± 1.45 | +0.49 ± 1.21 | clearly positive | within margin |
| WPL | bat | Shafali Verma | opener | +2.10 ± 1.11 | +0.87 ± 0.96 | clearly positive | within margin |
| WPL | bat | H Kaur | middle order | +2.82 ± 2.46 | +2.22 ± 2.39 | clearly positive | within margin |
| WPL | bowl | A Gardner | mostly middle | -2.03 ± 1.32 | -1.17 ± 1.32 | clearly negative | within margin |
| WPL | bowl | RS Gayakwad | mostly middle | -1.45 ± 1.02 | -0.86 ± 1.06 | clearly negative | within margin |
| WPL | bowl | DJS Dottin | mostly powerplay | -0.98 ± 0.78 | -0.60 ± 0.76 | clearly negative | within margin |

Reading: openers lose most of their raw lead (as a group they carry a positive average), so several big-name openers go
from "clearly positive" to "within margin" while some openers who looked neutral turn clearly negative against other
openers. Bowlers move less. This turns the earlier opener hypothesis into a measured role effect; whether early runs are
*worth more* or openers simply bat in more open games is still a hypothesis.

## 6. Surprises against runs and wickets

Batting swing tracks runs fairly well; bowling swing barely tracks wickets (Spearman rank agreement in the tables above).
Wickets ignore what the bowler conceded and when; swing counts both, and wickets at 2/150 matter less than at 120/7.
Biggest gaps (2023-26):
- Men's T20Is between full members: **AJ Hosein** (West Indies) is 27 of 117 on swing but 109 on runs (172 runs, +0.70 wins).
- Men's T20Is between full members: **R Ngarava** (Zimbabwe) is 39 of 117 on swing but 117 on runs (59 runs, +0.41 wins).
- Men's T20Is between full members: **Arshdeep Singh** (India) is 45 of 117 on swing but 116 on runs (105 runs, +0.31 wins).
- Men's T20Is between full members: **RP Burl** (Zimbabwe) is 115 of 117 on swing but 37 on runs (788 runs, -1.47 wins).
- Men's T20Is between full members: **Sikandar Raza** (Zimbabwe) is 100 of 117 on swing but 24 on runs (1055 runs, -0.64 wins).
- Men's T20Is between full members: **Glenn Phillips** (New Zealand) is 94 of 117 on swing but 19 on runs (1130 runs, -0.53 wins).
- Men's T20Is between full members: **Rachin Ravindra** (New Zealand) is 25 of 89 on swing but 77 on wickets (17 wickets, +0.25 wins).
- Men's T20Is between full members: **Nasum Ahmed** (Bangladesh) is 34 of 89 on swing but 85 on wickets (10 wickets, +0.06 wins).
- Men's T20Is between full members: **BJ Bennett** (Zimbabwe) is 41 of 89 on swing but 88 on wickets (7 wickets, +0.01 wins).
- Men's T20Is between full members: **Romario Shepherd** (West Indies) is 89 of 89 on swing but 11 on wickets (54 wickets, -2.35 wins).
- Men's T20Is between full members: **Arshdeep Singh** (India) is 75 of 89 on swing but 1 on wickets (96 wickets, -0.86 wins).
- Men's T20Is between full members: **Haris Rauf** (Pakistan) is 86 of 89 on swing but 13 on wickets (52 wickets, -1.33 wins).
- IPL: **Kuldeep Singh Yadav** (Delhi Capitals) is 44 of 98 on swing but 97 on runs (105 runs, +0.20 wins).
- IPL: **Ashutosh Sharma** (Delhi Capitals) is 11 of 98 on swing but 63 on runs (564 runs, +1.60 wins).
- IPL: **Rachin Ravindra** (Chennai Super Kings) is 32 of 98 on swing but 78 on runs (413 runs, +0.52 wins).
- IPL: **Aiden Markram** (Lucknow Super Giants) is 94 of 98 on swing but 28 on runs (1144 runs, -1.03 wins).
- IPL: **Hardik Pandya** (Mumbai Indians) is 97 of 98 on swing but 37 on runs (992 runs, -1.20 wins).
- IPL: **Axar Patel** (Delhi Capitals) is 98 of 98 on swing but 40 on runs (954 runs, -1.24 wins).
- IPL: **Will Jacks** (Mumbai Indians) is 38 of 84 on swing but 80 on wickets (10 wickets, -0.13 wins).
- IPL: **Nithish Kumar Reddy** (Sunrisers Hyderabad) is 35 of 84 on swing but 76 on wickets (13 wickets, -0.09 wins).
- IPL: **Vipraj Nigam** (Delhi Capitals) is 36 of 84 on swing but 76 on wickets (13 wickets, -0.11 wins).
- IPL: **Arshdeep Singh** (Punjab Kings) is 73 of 84 on swing but 2 on wickets (71 wickets, -1.30 wins).
- IPL: **Rm Bishnoi** (Lucknow Super Giants) is 69 of 84 on swing but 16 on wickets (46 wickets, -1.17 wins).
- IPL: **Noor Ahmad** (Chennai Super Kings) is 59 of 84 on swing but 7 on wickets (61 wickets, -0.64 wins).
- WPL: **S Pandey** (Delhi Capitals) is 14 of 48 on swing but 43 on runs (120 runs, +0.74 wins).
- WPL: **A Reddy** (Delhi Capitals) is 21 of 48 on swing but 48 on runs (94 runs, +0.33 wins).
- WPL: **JL Jonassen** (Delhi Capitals) is 12 of 48 on swing but 32 on runs (295 runs, +0.96 wins).
- WPL: **DB Sharma** (UP Warriorz) is 48 of 48 on swing but 16 on runs (638 runs, -1.05 wins).
- WPL: **AC Kerr** (Mumbai Indians) is 45 of 48 on swing but 17 on runs (511 runs, -0.78 wins).
- WPL: **P Litchfield** (Gujarat Giants) is 40 of 48 on swing but 19 on runs (442 runs, -0.33 wins).
- WPL: **S Gupta** (Mumbai Indians) is 11 of 42 on swing but 41 on wickets (5 wickets, +0.14 wins).
- WPL: **S Molineux** (Royal Challengers Bangalore) is 5 of 42 on swing but 33 on wickets (12 wickets, +0.35 wins).
- WPL: **P Vastrakar** (Mumbai Indians) is 15 of 42 on swing but 39 on wickets (7 wickets, +0.07 wins).
- WPL: **NR Sciver-Brunt** (Mumbai Indians) is 41 of 42 on swing but 4 on wickets (40 wickets, -2.11 wins).
- WPL: **A Gardner** (Gujarat Giants) is 40 of 42 on swing but 9 on wickets (31 wickets, -2.03 wins).
- WPL: **DB Sharma** (UP Warriorz) is 30 of 42 on swing but 7 on wickets (34 wickets, -0.69 wins).
- Women's T20Is between full members: **S Ecclestone** (England) is 29 of 93 on swing but 81 on runs (203 runs, +0.55 wins).
- Women's T20Is between full members: **Nashra Sandhu** (Pakistan) is 47 of 93 on swing but 93 on runs (55 runs, +0.00 wins).
- Women's T20Is between full members: **G Wareham** (Australia) is 26 of 93 on swing but 69 on runs (329 runs, +0.72 wins).
- Women's T20Is between full members: **Nigar Sultana** (Bangladesh) is 90 of 93 on swing but 20 on runs (1074 runs, -1.69 wins).
- Women's T20Is between full members: **H Kaur** (India) is 69 of 93 on swing but 8 on runs (1514 runs, -0.48 wins).
- Women's T20Is between full members: **S Mostary** (Bangladesh) is 93 of 93 on swing but 33 on runs (718 runs, -2.29 wins).
- Women's T20Is between full members: **SW Bates** (New Zealand) is 5 of 82 on swing but 81 on wickets (7 wickets, +1.23 wins).
- Women's T20Is between full members: **EA Perry** (Australia) is 11 of 82 on swing but 66 on wickets (14 wickets, +0.75 wins).
- Women's T20Is between full members: **S Luus** (South Africa) is 27 of 82 on swing but 79 on wickets (8 wickets, +0.09 wins).
- Women's T20Is between full members: **Fatima Sana** (Pakistan) is 81 of 82 on swing but 11 on wickets (51 wickets, -2.01 wins).
- Women's T20Is between full members: **WK Dilhari** (Sri Lanka) is 68 of 82 on swing but 12 on wickets (48 wickets, -0.94 wins).
- Women's T20Is between full members: **N de Klerk** (South Africa) is 82 of 82 on swing but 28 on wickets (34 wickets, -2.67 wins).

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
3. WPL: kept, labelled "indicative (2 seasons)".
4. Clearly positive / negative on the site only beyond the role-adjusted margin; hypotheses stay labelled.
