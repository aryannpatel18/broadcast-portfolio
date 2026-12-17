# BBL|16 (2026-27) season preview: findings (for Aryan's review)

Analysis only: no page yet. Data through 2026-12-16; last BBL season in the data: 2025/26. Code: `analysis.py`,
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
- A surge is recorded in 95.5% of innings since 2020/21 (the rest ended early or weren't recorded).
- Surge start overs (541 complete two-over surges): over 11: 78, over 12: 36, over 13: 65, over 14: 68, over 15: 96, over 16: 90, over 17: 77, over 18: 23, over 19: 8. None started in the 20th over and a handful before the
  11th (likely reduced-overs matches); this fits "from the 11th over", and suggests it can't start in the last over (to confirm).

**BBL phases used everywhere (never the standard T20 ones):** powerplay 1-4; Power Surge = the two overs taken; middle = 5-16
outside the surge; death = 17-20 outside the surge. Phase stats use 2020/21 onwards. The notes-pack generator now uses these
phases for BBL fixtures too.

**Coverage** (matches per season in the data; not checked against an official list, so totals carry a "not checked" tag):

| Season | Matches in data | Finals | No result |
|---|---|---|---|
| 2020/21 | 61 | 5 | 1 |
| 2021/22 | 60 | 5 | 0 |
| 2022/23 | 61 | 5 | 1 |
| 2023/24 | 41 | 4 | 2 |
| 2024/25 | 42 | 4 | 1 |
| 2025/26 | 44 | 4 | 1 |
| 2026/27 | 3 | 0 | 0 |

## 2. Team by team (2025/26)

Champions: **Perth Scorchers** (final 2026-01-25). Squads = players who appeared for each team in 2025/26; to
be replaced with official BBL|16 squads.

| Team | P | W | L | NR | Batting first W/P | Chasing W/P | 3 seasons bat first | 3 seasons chasing |
|---|---|---|---|---|---|---|---|---|
| Perth Scorchers (champions) | 12 | 9 | 3 | 0 | 6/9 | 3/3 | 10/20 | 9/13 |
| Hobart Hurricanes | 12 | 7 | 4 | 1 | 2/3 | 5/9 | 6/13 | 14/20 |
| Sydney Sixers | 13 | 7 | 5 | 1 | 2/7 | 5/6 | 7/15 | 13/20 |
| Melbourne Stars | 11 | 6 | 5 | 0 | 0/4 | 6/7 | 3/14 | 12/18 |
| Brisbane Heat | 10 | 5 | 5 | 0 | 2/5 | 3/5 | 9/16 | 8/14 |
| Adelaide Strikers | 10 | 4 | 6 | 0 | 1/3 | 3/7 | 4/14 | 9/17 |
| Melbourne Renegades | 10 | 3 | 7 | 0 | 1/7 | 2/3 | 1/15 | 8/14 |
| Sydney Thunder | 10 | 2 | 8 | 0 | 1/6 | 1/4 | 5/20 | 5/11 |

**Batting run rate by BBL phase, 2025/26** (runs an over; league average in the last row):

| Team | Powerplay | Surge | Middle | Death |
|---|---|---|---|---|
| Perth Scorchers | 9.02 | 14.74 | 8.70 | 9.41 |
| Hobart Hurricanes | 9.70 | 13.00 | 8.06 | 8.88 |
| Sydney Sixers | 7.65 | 12.00 | 7.97 | 8.79 |
| Melbourne Stars | 9.39 | 10.12 | 7.71 | 10.68 |
| Brisbane Heat | 8.75 | 10.75 | 8.49 | 9.45 |
| Adelaide Strikers | 8.22 | 10.29 | 7.13 | 7.53 |
| Melbourne Renegades | 8.95 | 10.35 | 7.18 | 8.80 |
| Sydney Thunder | 8.80 | 11.50 | 7.68 | 9.77 |
| League | 8.79 | 11.60 | 7.89 | 9.09 |

**Bowling: runs conceded an over by phase, 2025/26:**

| Team | Powerplay | Surge | Middle | Death |
|---|---|---|---|---|
| Perth Scorchers | 8.71 | 8.96 | 7.99 | 8.52 |
| Hobart Hurricanes | 8.69 | 11.65 | 8.31 | 9.19 |
| Sydney Sixers | 8.44 | 11.43 | 7.10 | 8.27 |
| Melbourne Stars | 7.73 | 10.68 | 7.26 | 8.37 |
| Brisbane Heat | 8.78 | 13.02 | 8.65 | 10.17 |
| Adelaide Strikers | 9.00 | 10.49 | 7.13 | 8.39 |
| Melbourne Renegades | 8.68 | 13.57 | 8.30 | 10.78 |
| Sydney Thunder | 10.55 | 13.80 | 8.58 | 9.54 |

**Home grounds** (the team's most-played ground over 2023/24-2025/26; Cricsheet has no home flag):

| Team | Most-played ground (3 seasons) | Team there W/P | All matches there | Avg 1st innings | Batting first won |
|---|---|---|---|---|---|
| Perth Scorchers | Perth Stadium | 11/17 | 17 | 155.6 | 6/17 |
| Hobart Hurricanes | Bellerive Oval, Hobart | 13/17 | 17 | 167.8 | 6/17 |
| Sydney Sixers | Sydney Cricket Ground | 8/15 | 15 | 152.9 | 6/13 |
| Melbourne Stars | Melbourne Cricket Ground | 6/12 | 12 | 149.0 | 3/12 |
| Brisbane Heat | Brisbane Cricket Ground | 10/14 | 14 | 180.4 | 5/14 |
| Adelaide Strikers | Adelaide Oval | 8/14 | 14 | 174.9 | 5/14 |
| Melbourne Renegades | Marvel Stadium, Melbourne | 4/11 | 11 | 165.3 | 2/11 |
| Sydney Thunder | ENGIE Stadium, Sydney | 4/8 | 8 | 173.4 | 5/8 |

## 3. Power Surge study (2020/21 onwards)

What happens around the surge (complete two-over surges; the overs before and after in the same innings):

| Over (relative to surge) | Runs an over | Wickets an over | Overs |
|---|---|---|---|
| 2 overs before | 7.53 | 0.34 | 570 |
| 1 over before | 7.79 | 0.19 | 570 |
| Surge over 1 | 11.16 | 0.44 | 570 |
| Surge over 2 | 10.53 | 0.44 | 555 |
| 1 over after | 8.59 | 0.51 | 529 |
| 2 overs after | 9.14 | 0.48 | 482 |

- Scoring jumps by about 3 runs an over in the surge, and wickets fall more than twice as fast as in the over before it.
  The overs after stay quicker than the overs before (a set batter or a looser field), with even more wickets.

**Does timing matter?** By when the surge was taken:

| Surge started | Innings | Surge runs an over | Wickets in the surge | Score at 10 overs | Runs from over 11 |
|---|---|---|---|---|---|
| overs 11-13 | 179 | 11.26 | 0.85 | 76.5 | 83.6 |
| 14-15 | 164 | 10.76 | 0.86 | 75.3 | 85.2 |
| 16-17 | 167 | 10.30 | 0.92 | 75.4 | 82.3 |
| 18-19 | 31 | 11.85 | 1.06 | 79.8 | 85.8 |

- Teams surging later had about the same score at 10 overs; runs from over 11 to the end differ by only a few runs across
  buckets, so on these numbers **timing barely changes the total** (descriptive only: teams choose when, so it isn't a test).
  Late surges (18-19) are rare (31 innings).
- First innings: surge 11.18 an over, 0.84 wickets, median start over 15 (294 innings).
  Chasing: 10.45 an over, 0.95 wickets, median start 14 (247).

**By team** (average runs from their two surge overs):

| Team | Surges (since 2020/21) | Median start over | Surge runs (avg, 2 overs) | Surge wickets (avg) | 2025/26: runs | 2025/26: start |
|---|---|---|---|---|---|---|
| Perth Scorchers | 67 | 15 | 25.1 | 0.60 | 29.6 | 14 |
| Hobart Hurricanes | 71 | 14 | 22.8 | 1.13 | 26.2 | 12 |
| Brisbane Heat | 70 | 15 | 22.4 | 0.81 | 21.1 | 15 |
| Sydney Thunder | 65 | 15 | 21.9 | 0.88 | 23.0 | 14 |
| Sydney Sixers | 71 | 15 | 21.5 | 0.89 | 22.5 | 15 |
| Adelaide Strikers | 69 | 14 | 20.7 | 0.91 | 20.4 | 13 |
| Melbourne Stars | 64 | 14 | 19.6 | 0.94 | 19.4 | 16 |
| Melbourne Renegades | 64 | 14 | 19.2 | 0.95 | 20.7 | 16 |

## 4. Players to watch

**Squads:** official BBL|16 lists from cricket.com.au's "Full squads" page (updated 19 Nov 2026), saved as
`data/bbl16_squads.csv`. A player is linked to a squad by his full name, or by initials + surname when unique across all
squads (a written-out first name must match exactly). "BBL|16" = his team this season; "not in a current squad" = not on
any list (e.g. retired, unsigned). Tom Rogers is listed by both Melbourne clubs on that page, so stays unresolved. Player
tables below show only players in a current squad where marked "squad players".

**Match Swingers on the BBL** (same method as /swingers: a BBL-only look-up of past results, role-adjusted with BBL phases).
Scored 152 of 152 matches since Jan 2023; accuracy 0.1863 (coin flip 0.25).
History window: I tested 3, 5 and 8 seasons; 8 scored best and was best calibrated at the extremes, so the 2020 format change
matters less than having more history.

| Look-up said | Sides won | Matches |
|---|---|---|
| 5% | 4% | 68 |
| 15% | 17% | 103 |
| 25% | 22% | 115 |
| 35% | 33% | 132 |
| 46% | 40% | 152 |
| 55% | 49% | 139 |
| 65% | 62% | 131 |
| 75% | 72% | 129 |
| 85% | 87% | 114 |
| 95% | 96% | 86 |

Calibration is a little over-confident at the extremes (when it says 97%, sides won 96%), close in the middle.

Batters, 2023/24-2025/26 (15+ matches), best role-adjusted, squad players:

| Player | Team then | BBL|16 | Role | M | Role-adjusted (wins) | Verdict |
|---|---|---|---|---|---|---|
| Mitch Owen | Hobart Hurricanes | Hobart Hurricanes | opener | 23 | +1.56 ± 1.34 | clearly positive |
| Matt Renshaw | Brisbane Heat | Brisbane Heat | middle order | 26 | +1.06 ± 1.00 | clearly positive |
| Tim David | Hobart Hurricanes | Hobart Hurricanes | middle order | 20 | +1.04 ± 1.61 | within margin |
| Max Bryant | Brisbane Heat | Brisbane Heat | middle order | 23 | +0.89 ± 1.82 | within margin |
| Ben McDermott | Hobart Hurricanes | Hobart Hurricanes | middle order | 25 | +0.80 ± 1.33 | within margin |

Bowlers, 2023/24-2025/26, squad players:

| Player | Team then | BBL|16 | Role | M | Role-adjusted (wins) | Verdict |
|---|---|---|---|---|---|---|
| Peter Siddle | Melbourne Stars | Melbourne Stars | mostly middle | 21 | +1.50 ± 0.82 | clearly positive |
| Spencer Johnson | Brisbane Heat | Brisbane Heat | mostly middle | 15 | +1.32 ± 1.20 | clearly positive |
| Cooper Connolly | Perth Scorchers | Perth Scorchers | mostly middle | 26 | +0.88 ± 0.90 | within margin |
| Matthew Kuhnemann | Brisbane Heat | Brisbane Heat | mostly middle | 25 | +0.87 ± 1.35 | within margin |
| Todd Murphy | Sydney Sixers | Melbourne Stars | mostly middle | 16 | +0.82 ± 0.83 | within margin |

Last season (2025/26, 6+ matches), batters then bowlers, squad players:

| Player | Team then | BBL|16 | Role | M | Role-adjusted (wins) | Verdict |
|---|---|---|---|---|---|---|
| Ollie Peake | Melbourne Renegades | Melbourne Renegades | middle order | 6 | +0.61 ± 1.31 | within margin |
| Marcus Stoinis | Melbourne Stars | Melbourne Stars | middle order | 7 | +0.58 ± 0.46 | clearly positive |
| Joel Davies | Sydney Sixers | Sydney Sixers | finisher | 8 | +0.53 ± 0.61 | within margin |
| Aaron Hardie | Perth Scorchers | Perth Scorchers | middle order | 11 | +0.44 ± 0.80 | within margin |
| Ashton Turner | Perth Scorchers | Perth Scorchers | middle order | 11 | +0.42 ± 0.96 | within margin |

| Player | Team then | BBL|16 | Role | M | Role-adjusted (wins) | Verdict |
|---|---|---|---|---|---|---|
| Mahli Beardman | Perth Scorchers | Perth Scorchers | mostly middle | 10 | +0.85 ± 0.55 | clearly positive |
| Peter Siddle | Melbourne Stars | Melbourne Stars | mostly middle | 10 | +0.69 ± 0.49 | clearly positive |
| Jamie Overton | Adelaide Strikers | Melbourne Stars | mostly middle | 9 | +0.65 ± 1.06 | within margin |
| Jack Edwards | Sydney Sixers | Sydney Sixers | mostly middle | 11 | +0.59 ± 0.64 | within margin |
| Joel Paris | Perth Scorchers | Perth Scorchers | mostly powerplay | 6 | +0.44 ± 0.86 | within margin |

**Death bowlers** (overs 17-20 outside the surge, 2023/24-2025/26, 60+ death balls, best economy first; league death economy
8.92; samples are small: 60 balls = 10 overs):

| Bowler | Team then | BBL|16 | Death balls | Economy | Wickets an over | Runs saved an over v league |
|---|---|---|---|---|---|---|
| Adam Zampa | Melbourne Renegades | Hobart Hurricanes | 68 | 6.53 | 0.88 | +2.39 |
| Haris Rauf | Melbourne Stars | Adelaide Strikers | 64 | 7.22 | 1.22 | +1.70 |
| David Payne | Adelaide Strikers | not in a current squad | 76 | 7.50 | 0.63 | +1.42 |
| Ben Dwarshuis | Sydney Sixers | Sydney Sixers | 136 | 8.07 | 0.66 | +0.84 |
| Jamie Overton | Adelaide Strikers | Melbourne Stars | 114 | 8.16 | 0.53 | +0.76 |
| Tom Rogers | Melbourne Renegades | Melbourne Renegades | 63 | 8.19 | 0.48 | +0.73 |
| Jhye Richardson | Perth Scorchers | Perth Scorchers | 64 | 8.53 | 0.56 | +0.39 |
| Daniel Sams | Sydney Thunder | Sydney Thunder | 89 | 8.56 | 0.81 | +0.36 |
| Spencer Johnson | Brisbane Heat | Brisbane Heat | 78 | 8.92 | 0.54 | -0.01 |
| Chris Jordan | Hobart Hurricanes | Sydney Sixers | 143 | 8.94 | 0.34 | -0.02 |
| Jack Edwards | Sydney Sixers | Sydney Sixers | 116 | 9.31 | 0.62 | -0.39 |
| Peter Siddle | Melbourne Stars | Melbourne Stars | 101 | 9.33 | 0.65 | -0.41 |
| Marcus Stoinis | Melbourne Stars | Melbourne Stars | 62 | 9.39 | 0.39 | -0.47 |
| Lloyd Pope | Adelaide Strikers | Adelaide Strikers | 72 | 9.50 | 0.83 | -0.58 |
| Riley Meredith | Hobart Hurricanes | Hobart Hurricanes | 120 | 9.60 | 0.55 | -0.68 |
| Nathan Ellis | Hobart Hurricanes | Hobart Hurricanes | 127 | 10.02 | 0.61 | -1.10 |
| Sean Abbott | Sydney Sixers | Sydney Sixers | 105 | 10.06 | 0.46 | -1.14 |
| Andrew Tye | Perth Scorchers | not in a current squad | 106 | 10.08 | 0.51 | -1.16 |
| Xavier Bartlett | Brisbane Heat | Brisbane Heat | 146 | 10.60 | 0.74 | -1.69 |
| Jason Behrendorff | Perth Scorchers | Melbourne Renegades | 91 | 10.62 | 0.40 | -1.70 |
| Paul Walter | Brisbane Heat | not in a current squad | 72 | 10.92 | 0.50 | -2.00 |
| Will Sutherland | Melbourne Renegades | Melbourne Renegades | 71 | 11.66 | 0.42 | -2.74 |

**Best boundary denial** (boundary % conceded v the league's boundary % for the phases he bowled, 240+ balls, ± 95%):

| Bowler | Team then | BBL|16 | Balls | Boundary % | Expected % (his phases) | Boundaries denied per 100 balls |
|---|---|---|---|---|---|---|
| Joel Davies | Sydney Sixers | Sydney Sixers | 240 | 7.9 | 13.3 | +5.4 ± 4.3 |
| Nikhil Chaudhary | Hobart Hurricanes | Hobart Hurricanes | 294 | 9.9 | 14.1 | +4.3 ± 4.0 |
| Nathan Ellis | Hobart Hurricanes | Hobart Hurricanes | 631 | 15.4 | 19.3 | +4.0 ± 3.1 |
| Matthew Kuhnemann | Brisbane Heat | Brisbane Heat | 611 | 10.5 | 13.6 | +3.2 ± 2.7 |
| Adam Zampa | Melbourne Renegades | Hobart Hurricanes | 480 | 11.7 | 14.6 | +3.0 ± 3.2 |
| Cameron Boyce | Adelaide Strikers | not in a current squad | 413 | 10.4 | 13.2 | +2.8 ± 3.3 |
| Tanveer Sangha | Sydney Thunder | Sydney Thunder | 474 | 10.5 | 13.1 | +2.6 ± 3.0 |
| Cooper Connolly | Perth Scorchers | Perth Scorchers | 420 | 11.7 | 14.2 | +2.5 ± 3.3 |
| Glenn Maxwell | Melbourne Stars | Melbourne Stars | 264 | 14.4 | 16.8 | +2.4 ± 4.5 |
| David Payne | Adelaide Strikers | not in a current squad | 334 | 18.3 | 20.6 | +2.3 ± 4.3 |

**Overseas players** in 2025/26 squads (24 players whose T20I team isn't Australia), their records elsewhere since Jan 2024:

| Player | BBL team then | BBL|16 | Country (T20Is) | Other leagues and T20Is since Jan 2024 (30+ balls faced / 60+ bowled) |
|---|---|---|---|---|
| Harry Manenti | Adelaide Strikers | not in a current squad | Italy | T20Is: 316 runs (SR 111); 15 wkts (econ 6.6) |
| Rehan Ahmed | Hobart Hurricanes | not in a current squad | England | ILT20: 81 runs (SR 133); 2 wkts (econ 10.2); T20Is: 6 wkts (econ 9.5) |
| Haris Rauf | Melbourne Stars | Adelaide Strikers | Pakistan | MLC: 86 runs (SR 88); 31 wkts (econ 8.9); T20Is: 42 runs (SR 74); 46 wkts (econ 9.0) |
| Zaman Khan | Brisbane Heat | not in a current squad | Pakistan | MLC: 4 wkts (econ 7.2); T20Is: 3 wkts (econ 8.8) |
| Hasan Ali | Adelaide Strikers | not in a current squad | Pakistan | T20Is: 12 wkts (econ 11.3) |
| Mohammad Rizwan | Melbourne Renegades | not in a current squad | Pakistan | CPL: 227 runs (SR 128); T20Is: 617 runs (SR 117) |
| Shaheen Shah Afridi | Brisbane Heat | not in a current squad | Pakistan | ILT20: 46 runs (SR 153); 6 wkts (econ 8.7); T20Is: 295 runs (SR 129); 69 wkts (econ 8.2) |
| Tim Seifert | Melbourne Renegades | Sydney Sixers | New Zealand | ILT20: 407 runs (SR 139); CPL: 831 runs (SR 160); MLC: 493 runs (SR 142); T20Is: 1189 runs (SR 157) |
| Rishad Hossain | Hobart Hurricanes | not in a current squad | Bangladesh | T20Is: 215 runs (SR 126); 69 wkts (econ 8.4) |
| Jamie Overton | Adelaide Strikers | Melbourne Stars | England | IPL: 151 runs (SR 162); 14 wkts (econ 9.8); ILT20: 108 runs (SR 137); 10 wkts (econ 8.4); T20Is: 113 runs (SR 112); 41 wkts (econ 8.3) |
| Luke Wood | Adelaide Strikers | not in a current squad | England | ILT20: 8 wkts (econ 8.8); T20Is: 11 wkts (econ 8.7) |
| David Willey | Sydney Thunder | not in a current squad | England | ILT20: 192 runs (SR 103); 24 wkts (econ 7.6) |
| Babar Azam | Sydney Sixers | not in a current squad | Pakistan | ILT20: 225 runs (SR 124); T20Is: 1111 runs (SR 127) |
| Reece Topley | Sydney Thunder | not in a current squad | England | IPL: 4 wkts (econ 11.6); SA20: 13 wkts (econ 8.4); T20Is: 5 wkts (econ 8.7) |
| Shadab Khan | Sydney Thunder | not in a current squad | Pakistan | ILT20: 166 runs (SR 126); 14 wkts (econ 7.8); CPL: 132 runs (SR 228); 11 wkts (econ 4.9); T20Is: 440 runs (SR 152); 21 wkts (econ 8.7) |
| Tabraiz Shamsi | Adelaide Strikers | not in a current squad | South Africa | SA20: 13 wkts (econ 8.2); ILT20: 14 wkts (econ 7.3); CPL: 22 wkts (econ 7.8); T20Is: 8 wkts (econ 8.1) |
| Ben Manenti | Sydney Sixers | Melbourne Renegades | Italy | T20Is: 179 runs (SR 153); 7 wkts (econ 6.9) |
| Colin Munro | Brisbane Heat | not in a current squad | New Zealand | ILT20: 304 runs (SR 115); CPL: 736 runs (SR 144); MLC: 438 runs (SR 127) |
| Finn Allen | Perth Scorchers | Melbourne Stars | New Zealand | IPL: 349 runs (SR 214); ILT20: 512 runs (SR 163); MLC: 829 runs (SR 193); T20Is: 1016 runs (SR 184) |
| Sam Billings | Sydney Thunder | Sydney Thunder | England | ILT20: 532 runs (SR 134); CPL: 129 runs (SR 113) |
| Tom Curran | Melbourne Stars | Brisbane Heat | England | ILT20: 227 runs (SR 138); 14 wkts (econ 8.2) |
| Sam Curran | Sydney Sixers | not in a current squad | England | IPL: 384 runs (SR 127); 17 wkts (econ 10.4); SA20: 157 runs (SR 129); 6 wkts (econ 10.0); ILT20: 808 runs (SR 134); 18 wkts (econ 8.5); T20Is: 599 runs (SR 139); 31 wkts (econ 9.4) |
| Chris Jordan | Hobart Hurricanes | Sydney Sixers | England | ILT20: 127 runs (SR 126); 28 wkts (econ 8.6); CPL: 43 runs (SR 116); 6 wkts (econ 9.0); T20Is: 12 wkts (econ 9.1) |

## 5. Unique stats (BBL)

**Derbies:**

- **Sydney Sixers v Sydney Thunder**: 29 matches since 2012: Sydney Sixers 19, Sydney Thunder 7, 3 no result; 1 final since 2015/16 (earlier seasons have no match numbers to tell finals apart). Current run: Sydney Sixers 2. Highest total: 232/5 by Sydney Thunder (2021). Last meeting: 16 Jan 2026: Sydney Sixers won by 5 wickets.
- **Melbourne Stars v Melbourne Renegades**: 29 matches since 2012: Melbourne Stars 18, Melbourne Renegades 11, 0 no result; 1 final since 2015/16 (earlier seasons have no match numbers to tell finals apart). Current run: Melbourne Stars 1. Highest total: 208/7 by Melbourne Stars (2013). Last meeting: 10 Jan 2026: Melbourne Stars won by 8 wickets.

**Current runs** (results at the end of 2025/26, all matches incl. finals; no-results skipped):

- Adelaide Strikers: 2 wins
- Brisbane Heat: 2 defeats
- Hobart Hurricanes: 1 defeat
- Melbourne Renegades: 5 defeats
- Melbourne Stars: 2 defeats
- Perth Scorchers: 6 wins
- Sydney Sixers: 1 win
- Sydney Thunder: 2 defeats

**Titles in the data** (winner of each season's last match; data since 2011/12; coverage not checked):

- Perth Scorchers: 6 titles in the data (2013/14, 2014/15, 2016/17, 2021/22, 2022/23, 2025/26); last 2025/26, 0 seasons ago
- Sydney Sixers: 3 titles in the data (2011/12, 2019/20, 2020/21); last 2020/21, 5 seasons ago
- Brisbane Heat: 2 titles in the data (2012/13, 2023/24); last 2023/24, 2 seasons ago
- Adelaide Strikers: 1 title in the data (2017/18); last 2017/18, 8 seasons ago
- Hobart Hurricanes: 1 title in the data (2024/25); last 2024/25, 1 season ago
- Melbourne Renegades: 1 title in the data (2018/19); last 2018/19, 7 seasons ago
- Sydney Thunder: 1 title in the data (2015/16); last 2015/16, 10 seasons ago
- Melbourne Stars: 0 titles in the data

**Ground records since 2020/21** (10+ matches):

| Ground | Matches (since 2020/21) | Avg 1st inns | Batting first won | Highest | Highest chase | Lowest defended |
|---|---|---|---|---|---|---|
| Adelaide Oval | 38 | 169.8 | 19/38 | 251/5 Adelaide Strikers | 230 Adelaide Strikers | 149 Adelaide Strikers |
| Bellerive Oval, Hobart | 34 | 165.9 | 17/34 | 229/3 Perth Scorchers | 187 Hobart Hurricanes | 114 Hobart Hurricanes |
| Melbourne Cricket Ground | 34 | 159.0 | 14/34 | 273/2 Melbourne Stars | 182 Sydney Sixers | 141 Melbourne Renegades |
| Marvel Stadium, Melbourne | 32 | 168.1 | 14/32 | 219/7 Perth Scorchers | 199 Melbourne Renegades | 153 Melbourne Renegades |
| Perth Stadium | 32 | 158.8 | 13/32 | 212/5 Perth Scorchers | 201 Sydney Sixers | 147 Perth Scorchers |
| Brisbane Cricket Ground | 31 | 175.8 | 16/31 | 258/2 Brisbane Heat | 258 Brisbane Heat | 132 Brisbane Heat |
| Sydney Cricket Ground | 28 | 157.6 | 14/26 | 220/3 Sydney Sixers | 198 Sydney Sixers | 137 Sydney Sixers |
| Manuka Oval, Canberra | 24 | 167.7 | 9/24 | 223/3 Adelaide Strikers | 183 Sydney Thunder | 151 Brisbane Heat |
| Sydney Showground Stadium | 11 | 152.8 | 5/10 | 203/5 Brisbane Heat | 155 Melbourne Stars | 139 Adelaide Strikers |
| Metricon Stadium, Carrara | 10 | 153.8 | 3/10 | 194/9 Sydney Sixers | 194 Sydney Sixers | 115 Brisbane Heat |

## 6. Opening fixture pack: Melbourne Renegades v Perth Scorchers, Match 1, 2026-12-12

- Venue: Chepauk, Chennai, Chennai (official fixture; Aryan confirmed Chennai). **No BBL match in the data has been played
  there**: all 665 BBL matches since 2011/12 were in 17 cities (, Adelaide, Albury, Alice Springs, Brisbane, Cairns, Canberra, Carrara, Chennai, Coffs Harbour, Geelong, Hobart, Launceston, Melbourne, Moe, Perth, Sydney).
- Head to head: 6-17 (Perth Scorchers lead) in 24 matches since 2011;
  last meeting 2026-01-15: Perth Scorchers won by 50 runs.
- Phases, each team's last 10 matches (run rate, wickets), BBL phases:

| Team (last 10 matches) | Side | Powerplay (1-4) | Middle (5-16) | Power Surge (2 overs) | Death (17-20) |
|---|---|---|---|---|---|
| Melbourne Renegades | batting | 8.95 (11w) | 7.18 (35w) | 10.35 (5w) | 8.8 (25w) |
| Melbourne Renegades | bowling | 8.68 (9w) | 8.3 (28w) | 13.57 (7w) | 10.78 (13w) |
| Perth Scorchers | batting | 8.82 (8w) | 8.06 (33w) | 14.62 (3w) | 9.07 (21w) |
| Perth Scorchers | bowling | 8.4 (13w) | 7.12 (42w) | 8.5 (15w) | 8.39 (16w) |

**Chepauk, the first BBL match in India.** None of the BBL matches in the data was played in India (cities listed above). What the ground's
men's T20 record says (IPL + men's T20Is; standard T20 phases, as these are IPL/T20I matches, not BBL):

| | IPL + men's T20Is, 2008-2026 | since 2023 |
|---|---|---|
| Matches | 106 | 37 |
| Average first innings | 167.3 | 176.1 |
| Chasing side won | 49 of 104 | 22 of 37 |
| Spin share of balls | 43.5% | 40.5% |
| Spin share of wickets | 40.9% | 37.2% |
| Run rate: powerplay / middle / death | 8.24 / 7.55 / 9.6 | 9.17 / 7.9 / 10.12 |

Bowler type known for 66.6% of balls overall and 95.5% since 2023, so read
the older spin shares as partial. Par for a first innings on recent form: about 176 (37 matches).

Renegades and Scorchers squad players at Chepauk (any T20 in the data):

| Player | BBL|16 | Matches there | Batting | Bowling |
|---|---|---|---|---|
| Jonny Bairstow | Melbourne Renegades | 7 | 257 off 181, out 6 | – |
| Mustafizur Rahman | Melbourne Renegades | 6 | – | 11 for 173 in 22.2 overs |
| Jason Behrendorff | Melbourne Renegades | 1 | – | 0 for 21 in 3.0 overs |
| Jake Fraser-McGurk | Melbourne Renegades | 1 | 0 off 5, out 1 | – |
| Mitchell Marsh | Perth Scorchers | 3 | 17 off 18, out 3 | 5 for 53 in 7.0 overs |
| Cooper Connolly | Perth Scorchers | 1 | 36 off 22, out 1 | – |

- Did you know (unique-stats engine):
- Perth Scorchers have won their last 5 matches in the BBL (data since 2011). (175 matches; coverage: unchecked)
- Josh Brown has faced 55 balls of pace in a row without being out to it, scoring 101 in the BBL (data since 2011). (229 balls v pace (known types only); coverage: unchecked)
- The highest total in Melbourne Renegades v Perth Scorchers matches in the BBL (data since 2011) is 219/7 by Perth Scorchers (2026). (24 meetings; coverage: unchecked)
- The highest individual score in Melbourne Renegades v Perth Scorchers matches in the BBL (data since 2011) is 105 off 60 by Michael Klinger (2014). (24 meetings; coverage: unchecked)

The full pack is built (`data/packs_draft/2026-12-12-melbourne-renegades-v-perth-scorchers-match-1.json`); it goes on the site once you add it to published_packs.csv.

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
