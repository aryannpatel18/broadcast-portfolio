# Live-match notes: findings (for Aryan's review)

## Update 20 Nov 2026 (Aryan's answers applied; page built at /live)
- Chase line on air: "Teams in this spot have won W of N chases (P%)."; method in small print under it.
- Headline par = full-member par (644 matches); ground par second, with its sample.
- New note types: boundaries v series average at the same over (series innings that reached that over), dot % in the
  current spell v the bowler's series dot %, official milestones from data/career_totals.csv only (official total at
  an as-of date BEFORE the match + data matches after it; "to verify").
- NOT added: "spell v his career economy (official totals only)". career_totals.csv holds matches/runs/wickets, not
  runs conceded or balls bowled, so there is no official economy to compare with. Needs two more columns per bowler.
- ON-AIR RULE applied: no line depends on an unchecked career count. Milne's note is now "4-19: the best figures of the
  series (previous best 4-21)"; six notes are series-context ("first six he has conceded in 30 balls this series").
- No official milestone was crossed in this match (only rows with an as-of date before 1 Nov count).
- Every over's note now: 22 series/match notes (coverage clear), 16 par / chase lines. None unchecked-career.

The original findings follow for the record (some wording below is superseded by the update above).

**Match:** New Zealand v India, 5th T20I, Seddon Park, Hamilton, 1 Nov 2026 (id 1539436). Data through 2 Nov 2026.
**Script:** `analysis.py` -> `outputs/overs.json` (all 38 overs, every candidate note kept) and `outputs/overs.csv`.

## No hindsight
Each over's numbers use only (a) the 3,648 men's T20Is in the data played before 1 Nov 2026 (last one 30 Oct 2026),
and (b) the balls of this match up to the end of that over. Nothing later is read. Series facts use games 1-4.

## Par: method (no fitted model)
- **1st innings:** average score at the end of the same over in past T20Is
  (a) at this ground (14 first innings; source-gap matches left out), and
  (b) men's T20Is between full members since 2019 (644 matches), shown alongside for a bigger sample.
- **2nd innings, "chase look-up":** past full-member T20I chases since 2019 (604 with no D/L or reduced overs)
  that stood at the same over, needing within +-8 runs of today's target and with wickets lost within +-1.
  The note gives how many such chases there were and how many were won. If fewer than 25 match, the window widens
  to +-16 runs and says so. It's a plain count of what happened before, not a prediction.
- Also kept: average score at this over in successful chases at this ground (small sample, shown with its n).

## Per-over note: how one is chosen
Every candidate is computed, then the highest-priority one is shown (the rest stay in the JSON):
1. Result (chase complete) 2. Fastest fifty of the series 3. A bowler's first six conceded after 60+ balls without one
4. A bowler's 4-wicket haul / best figures in the data 5. 50 / 100 partnerships with the series best for that wicket
6. Other fifties 7. Powerplay v series average 8. Required rate 12+ 9. Fallback: par comparison or chase look-up.
Career-type notes say "in the data since <year>" (Cricsheet coverage), never "career".

## Coverage marking (same rules as the packs)
- Series facts (games 1-4 of this series): **clear** (India's official T20I list covers Sep 2025-Nov 2026; no gaps).
- Venue par and chase look-up: **unchecked** (their periods start before the checked official lists).
- Player "in the data since" facts: **unchecked** for the same reason; streaks would be dropped on a known gap.

## 10 sample over notes (as they'd be fed to commentary)
| Over | Score | Note | Sample | Coverage |
|---|---|---|---|---|
| 1st inns, 2 | IND 5/1 | India 5/1 after 2: 10 behind the average at this ground (14.8). | 14 first innings here | unchecked |
| 1st inns, 6 | IND 50/2 | Powerplay: 50/2, against an average of 68.8 in the 8 powerplays of this series so far. | 8 innings | clear |
| 1st inns, 8 | IND 72/2 | 50 partnership for the 3rd wicket off 25 balls. The best 3rd-wicket stand in the series before today was 59. | 4 series games | clear |
| 1st inns, 10 | IND 111/2 | India 111/2 after 10: 27 ahead of the average at this ground (84.3). | 14 first innings here | unchecked |
| 1st inns, 12 | IND 123/4 | SS Iyer reaches 50 off 22 balls. | this match | clear |
| 1st inns, 20 | IND 191/8 | AF Milne takes his 4th 4-wicket haul in T20Is (in the data since 2010): 4-19 off 4 overs. | T20Is in the data since 2010 | unchecked |
| 2nd inns, 1 | NZ 6/0 | Of 83 full-member T20I chases since 2019 in a similar spot (over 1, needing 178-194, 0-1 down), 23 were won (27.7%). | 83 chases | unchecked |
| 2nd inns, 6 | NZ 59/1 | 50 partnership for the 2nd wicket off 27 balls. The best 2nd-wicket stand in the series before today was 86. | 4 series games | clear |
| 2nd inns, 12 | NZ 120/2 | Of 70 full-member T20I chases since 2019 in a similar spot (over 12, needing 64-80, 1-3 down), 51 were won (72.9%). | 70 chases | unchecked |
| 2nd inns, 18 | NZ 195/3 | New Zealand win with 12 balls to spare: 195/3 chasing 192. | this match | clear |

All 38 overs are in `outputs/overs.json`; 7 overs carry an event note (fifties, partnerships, powerplay, haul,
result); the rest fall back to par or the chase look-up.

## Checks done
- No-hindsight check: history ends 30 Oct 2026; all live state is cumulative within the match.
- Milne's 4-19 is not flagged as a "best" because his best in the data is 5-26 (checked).
- No six-drought note fired: no bowler in this match had gone 60+ balls without conceding a six (largest: Varun, 11).
- Chase look-up window at over 18 originally went negative once the chase was complete; now the over says the result.
- Iyer's 22-ball fifty is not "fastest of the series": a faster one exists in games 1-4.

## Open points / questions for you
1. Chase look-up wording: "X of N similar chases were won" is honest but long on air. Shorter version
   "History says 73% (70 chases)"? Your call on tone.
2. Venue par rests on 14 innings. Keep it as the headline par with the full-member figure second, or swap?
3. More note types I can add before building the page: boundary count v series average at the same over,
   bowler's dot-ball % this spell v his series average, milestone watch (official totals only, "to verify").
4. Page proposal (/live): an over-by-over scrubber with a score bug, par line chart (venue + full-member), the chase
   look-up as a bar, and the note as a lower-third strap per over.
