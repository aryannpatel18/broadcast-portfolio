# Pre-match notes pack: findings (for Aryan's review)

**Match:** New Zealand v India, 5th T20I, Seddon Park, Hamilton, 1 Nov 2026 (Cricsheet / Cricinfo id 1539436).
**No hindsight:** every number uses only matches played before 1 Nov 2026. The only thing taken from the match itself is
the two playing XIs (a real notes pack would use the announced squads; the page will say so).
**Source:** `analysis.py` -> `outputs/notes.json` + CSVs. Numbers below are copied from those outputs for this review; the page
reads the JSON, nothing typed.

## 1. Series so far: India lead 3-1
| Game | Venue | Scores | Result | Top bat | Top bowl |
|---|---|---|---|---|---|
| 1 | Hagley Oval | NZ 225/4, Ind 230/6 (19.4) | India by 4 wkts | Phillips 82 (40) | Bracewell 2-37 |
| 2 | Hagley Oval | NZ 180/5, Ind 181/6 (19.5) | India by 4 wkts | Phillips 70 (43) | Santner 4-21 |
| 3 | Wellington | NZ 198/3, Ind 199/4 (13.2) | India by 6 wkts | Abhishek Sharma 113 (38) | Jamieson 2-45 |
| 4 | Eden Park | NZ 259/7, Ind 172/9 | NZ by 87 runs | Phillips 107 (49) | Duffy 4-23 |

**Talking points**
- **Glenn Phillips:** 276 runs in 4 innings off 146 balls (SR 189.04), 17 sixes. Next best: Abhishek Sharma, 196 off 86 (SR 227.91), 16 sixes.
- **Mitchell Santner:** 9 wickets at an economy of 6.73 in a series where no other bowler with 3+ wickets went under 9.
- India chased in all three wins.

## 2. Head to head (T20Is, in Cricsheet data since 2007)
35 matches: India 22, New Zealand 12, 1 other (tie/no result). India won 4 of the last 5.

## 3. Form (last 10 T20Is)
- **India:** 6 W, 3 L, 1 NR (includes a 2-2 series in the West Indies with one washout).
- **New Zealand:** 4 W, 6 L.

## 4. Venue: Seddon Park, Hamilton (14 T20Is)
- 13 results: batting first won 8, chasing won 5. Average first-innings score 179.6.
- Highest: New Zealand 212 (10 Feb 2019).
- New Zealand there: 11 wins in 14. India: 1 win in 2.
- Matched on venue name "Seddon Park, Hamilton" (only spelling in the data); matches with source gaps excluded.

## 5. Milestones within reach: REMOVED (20 Nov 2026)
Cricsheet career totals miss older matches, so these were not safe. Milestones now come only from official
career totals (`data/career_totals.csv`). Original text kept below for the record.
- **Varun Chakaravarthy:** 74 wickets, 1 short of 75.
- **Daryl Mitchell:** 1,979 runs, 21 short of 2,000.
- Rule: next multiple of 500 runs (within 75) or 25 wickets (within 3). **Caveat on the page:** "in Cricsheet data"; I'd ask
  you to confirm both against Cricinfo career totals before calling them milestones on air.

## 6. Key matchups (opposing XIs, 12+ balls, men's T20Is + IPL/BBL/SA20/CPL/MLC/ILT20)
| Batter | v Bowler | Balls | Runs | Outs | SR |
|---|---|---|---|---|---|
| Shreyas Iyer | Santner | 69 | 76 | 3 | 110.14 |
| Daryl Mitchell | Arshdeep | 58 | 106 | 3 | 182.76 |
| Tim Seifert | Bhuvneshwar | 51 | 62 | 2 | 121.57 |
| Abhishek Sharma | Duffy | 51 | 113 | 2 | 221.57 |
| Sanju Samson | Santner | 43 | 34 | **4** | 79.07 |
| Glenn Phillips | Nithish Reddy | 38 | 86 | 1 | 226.32 |
- **Strongest note:** Santner v Samson, 4 dismissals in 43 balls at a strike rate of 79. Also Santner v Iyer (3 outs in 69, SR 110).
- 43 pairs in all with 12+ balls. Small samples: every matchup shows its balls; under 30 balls is labelled "small sample".

## 7. Recent form (last 10 T20I innings each), standouts
- Phillips 422 runs off 242 (SR 174.38); Abhishek Sharma 402 off 194 (SR 207.22); Finn Allen 345 off 177 (SR 194.92).
- Varun 14 wickets, Santner 14 (economy 6.38), Tickner 14.

## Checks done
- Series filter bug found and fixed: earlier tours have the same event name; now same event within 30 days.
- Matchup T20I-only balls fixed to count balls faced (wides out).
- Appearances = matches batted or bowled in (a player who only fielded isn't counted): labelled that way.

## Page proposal (/pre-match)
Laid out as a commentator's notes sheet, printable to A4 (print stylesheet), with on-air graphics for the top items:
1. Strap + match header; "notes as of 31 Oct 2026" stamp.
2. Series graphic (4 game tiles) + series leaders lower thirds (Phillips, Santner).
3. Head to head and form strips (W/L blocks).
4. Venue card.
5. Milestone watch (with the Cricsheet caveat).
6. Matchup table, strongest first, small samples marked.
7. XI sheets: one row per player (T20I numbers in data + last 10).

## Questions for you
1. Happy with the matchup pool (T20Is + 6 leagues) or T20Is only?
2. Milestones: keep them, given the "in Cricsheet data" caveat, once you've checked Cricinfo?
3. Anything a commentator would want here that's missing (e.g. toss record at the venue, powerplay/death splits in the series)?
