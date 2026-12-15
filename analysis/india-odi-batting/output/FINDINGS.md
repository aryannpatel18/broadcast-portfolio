# India's ODI batting: too dependent on Rohit, Kohli and Gill?

Men's ODIs, 1 Jan 2025 to 13 Dec 2026, from Cricsheet JSON (`odis_male_json.zip`, downloaded 13 Dec 2026; latest match 12 Dec 2026).
Scripts: `load.py` builds the ball table, `analysis.py` writes `chapter1.json`, `chapter1b.json`, `chapter2.json`, `chapter3.json`, `chapter4.json` and `tables.txt` (every table in full).

**Scope**

- **India:** 24 innings after exclusions. All samples here are small.
- **Comparison sides:** Australia 22, England 29, South Africa 24, New Zealand 30, Pakistan 25, Sri Lanka 24, West Indies 19, Bangladesh 22.
- **Afghanistan:** 0. Cricsheet withholds every Afghanistan match, so they are missing from every ranking.

**Cricsheet names:** `RG Sharma` (Rohit), `V Kohli`, `Shubman Gill`. Gill is not the same player as Canada's `M Gill`.

**India v Sri Lanka, 1st ODI, Visakhapatnam, 13 Dec 2026: MISSING - add manually.** It isn't in the download, and nothing in this file includes it.

**Cross-check:** innings totals from the JSON were compared with the site's validated csv2 pipeline. All 472 innings found in both agree exactly; the other 12 are associate matches from 9-12 Dec that the csv2 data doesn't have yet.

Small samples (under 5) are flagged with **(s)**.

---

## 1. Top stats per chapter

### Chapter 1: after they go (58 dismissals: Rohit 23, Kohli 19, Gill 16)
- **Momentum drop** means the run rate fell by 1.5 or more, or 2+ wickets fell, in the next 30 legal balls. It followed **22 of 58** dismissals (37.9%):
  - Rohit: 9 of 23 (39.1%)
  - Kohli: 8 of 19 (42.1%)
  - Gill: 5 of 16 (31.2%)
- **Run rate in the 30 balls before → after:** 5.95 → 5.54 on average (−0.41).
- **Wickets in the next 30 balls:** 0.62 on average.
- **By position, all ten sides:** India's positions 1-3 led to a drop 34.9% of the time (63 dismissals). That is the **lowest of the 9 sides with data** (rank 1 of 9). The others range from Australia 38.5% to Pakistan 48.6%.
- **By stage:** India ranks 1st of 9 in overs 1-10, 4th of 9 in overs 11-20, 7th of 9 in overs 21-30, and 3rd of 7 in overs 31-40. Overs 41-50 can't be ranked: too few dismissals for any side.
- **Batting first v chasing:** 41.7% drop rate batting first (24 dismissals) v 35.3% chasing (34).
- **Won v lost:** 45.5% in matches India lost (22) v 33.3% in wins (36). Wickets in the next 30 balls averaged 1.00 in defeats and 0.39 in wins.

### Chapter 1B: overs 41-50 (India: 20 innings reached over 41 with wickets in hand)
- **India overall:** 58.2 runs a time, 8.17 an over, 2.20 wickets, 33.1% dots, 16.7% boundaries. That ranks **4th of 9 on run rate.**
- **Batting first only** (fairer, because won chases stop early): India 67.7 runs at 8.00 an over (n 9), **5th of 9**.
  - England lead with 85.4 at 9.83 (n 16), with West Indies and New Zealand close behind.
  - The gap to the top three is **about 17 runs** in the last 10 overs.
- **With Rohit, Kohli or Gill batting at the start of over 41:** 9.04 an over, 1.88 wickets (n 8).
- **Without any of them:** 7.72 an over, 2.42 wickets (n 12).
- **A set batter (30+) in at over 41:** 8.53 an over (n 16). **No set batter:** 7.23 (n 4, **(s)**).
- **India's innings with under 60 runs or 5+ wickets in overs 41-50:** 10. Most are won chases that ended early. The real failures:
  - 16 Jul 2026 v England, Cardiff, batting first: 210/7 after 40 overs → 23 runs off 24 balls, all out 233, lost.
  - 12 Feb 2025 v England, Ahmedabad: 6 wickets, but 81 runs.
  - 19 Jul 2026 v England, Lord's chase: 5 wickets.
  - 15 Nov 2026 v New Zealand, Mount Maunganui: 26 runs from 183/8.

### Chapter 2: when the last of the top 3 goes
- **Too thin to rank:** India have 3-5 innings per stage, and **every side has fewer than 5 "fair" innings per stage.** "Fair" means batting first, or a chase that ran its course. Won chases that ended early make the projection meaningless; they are flagged `gap_fair=false`.
- **Top 3 not all out:** 7 of 24 India innings. India won all 7.
- **Average gap (actual total minus projected total), fair innings only:**

  | Last top-3 wicket fell in | Average gap | Innings |
  |---|---|---|
  | Overs 1-10 | +10.7 | 3 **(s)** |
  | Overs 21-30 | +44.3 | 3 **(s)** |
  | Overs 31-40 | −8.3 | 3 **(s)** |
  | Overs 41-50 | +5.3 | 3 **(s)** |

  India's middle and lower order usually **beat** the projection.
- **Worst gaps:**
  - −48: Cardiff, 2026. Kohli out at 178/4 in over 32, all out 233 with 36 balls unused.
  - −24: Indore, Jan 2026 chase.
- **Best gap:** +65 v West Indies, New Chandigarh, 2026 (141/3 in over 25 → 351).

### Chapter 3: top-order failure (top 3 together under 60, or 2+ of them out for under 20)
- **How often it happens:** India 7 of 24 innings (29%), the lowest share among the 9 sides. Australia 10/22, England 12/29, New Zealand 15/30, Pakistan 14/25.
- **What a failure costs:** team total 239 v 298 otherwise; win rate 57.1% v 70.6%.
- **Middle-order runs in failures:** positions 4-5 average 100.7 (strike rate 91.9); positions 6-7 add 44.1 (SR 86.1). Middle + lower-middle = 144.9 a failure innings, **3rd of 9** (South Africa 165.9, New Zealand 149.6).
- **Rescue rate** (250+ batting first, or won chasing): **57.1% (4 of 7), 3rd of 9**, behind New Zealand 80.0% and South Africa 62.5%. Australia 20.0%, Bangladesh 23.1%.
- **50+ from positions 4-8:**

  | Batter | 50+ scores | Innings at 4-8 | In failure innings |
  |---|---|---|---|
  | Shreyas Iyer | 6 | 17 | 3 |
  | KL Rahul | 4 | 16 | 1 |
  | Axar Patel | 2 | 14 | 2 |
  | Ruturaj Gaikwad | 2 | 5 | 1 |
  | Washington Sundar | 1 | 7 | 1 |

### Chapter 4: the tail (positions 8-11)
- **Tail runs per innings:** India **13.8 (9th of 9)**; the others range from New Zealand 14.3 to West Indies 29.7.
- **Tail share of team total:** **4.9% (9th of 9)**.
- **Tail strike rate:** **103.1 (1st of 9)**. Few runs, but quick.
- **Runs added after the 7th wicket:** 30.6 (**7th of 9**; Pakistan 43.5, England 39.1). India lost a 7th wicket in only 11 of 24 innings, the fewest of any side.
- **Last 5 wickets added under 40:** 1 of India's 5 all-out innings (20.0%, **9th of 9**). That is 1 innings out of 5 **(s)**, so the ranking means little.

---

## 2. Chapter 1 tables

### Stage table, all three combined
"Average total" is batting first only.

| Stage | Dismissals | Drops | Drop % | Run rate before → after | Wickets in next 30 | Average total | Win % |
|---|---|---|---|---|---|---|---|
| 1 (overs 1-10) | 24 | 8 | 33.3 | 4.67 → 4.63 | 0.71 | 278.5 | 58.3 |
| 2 (11-20) | 11 | 5 | 45.5 | 6.36 → 4.84 | 0.45 | 289.2 | 72.7 |
| 3 (21-30) | 11 | 4 | 36.4 | 6.53 → 6.00 | 0.27 | 312.0 | 63.6 |
| 4 (31-40) | 8 | 4 | 50.0 | 7.02 → 6.51 | 1.00 | 315.7 | 62.5 |
| 5 (41-50) | 4 **(s)** | 1 | 25.0 | 8.80 → 9.76 | 0.75 | 349.0 | 50.0 |
| Early (1-20) | 35 | 13 | 37.1 | 5.20 → 4.70 | 0.63 | 281.2 | 62.9 |
| Middle (21-35) | 15 | 6 | 40.0 | 6.83 → 6.16 | 0.47 | 306.2 | 66.7 |
| Late (36-50) | 8 | 3 | 37.5 | 7.60 → 8.09 | 0.88 | 353.5 | 50.0 |

Per-player stage tables are in `tables.txt` and `chapter1.json` (`by_stage`, `by_group`). Most of their cells are under 5.

Kohli out in overs 31-40 is 4 of 4 drops **(s)**: run rate 7.60 → 5.20, 1.5 wickets in the next 30 balls. That is the sharpest player line, but there are only 4 cases.

### Match list: every momentum drop, worst run-rate fall first
\* = fewer than 30 balls in a window (innings start or end).

| Date | v | Out | Score | Over | Score at | Run rate before → after | Wickets next 30 | Total | Result |
|---|---|---|---|---|---|---|---|---|---|
| 20 Feb 2025 | Bangladesh | Rohit | 41 (36) | 9.5 | 69/1 | 9.20 → 3.00 | 0 | 231 | won |
| 30 Sep 2026 | West Indies | Kohli | 29 (19) | 32.1 | 320/2 | 11.40 → 7.60 | 0 | 406 | won |
| 3 Oct 2026 | West Indies | Rohit | 92 (85) | 24.4 | 141/3 | 8.80 → 5.00 | 1 | 351 | lost |
| 9 Feb 2025 | England | Rohit | 119 (90) | 29.4 | 220/3 | 8.60 → 5.00 | 0 | 308 | won |
| 9 Feb 2025 | England | Gill | 60 (52) | 16.4 | 136/1 | 9.00 → 5.60 | 1 | 308 | won |
| 30 Nov 2025 | South Africa | Rohit | 57 (51) | 21.2 | 161/2 | 7.60 → 4.40 | 0 | 349 | won |
| 3 Dec 2025 | South Africa | Rohit | 14 (8) | 4.5 | 40/1 | 8.28* → 5.20 | 1 | 358 | lost |
| 16 Jul 2026 | England | Kohli | 65 (66) | 31.4 | 178/4 | 6.20 → 3.20 | 3 | 233 | lost |
| 9 Feb 2025 | England | Kohli | 5 (8) | 19.3 | 150/2 | 8.20 → 5.40 | 0 | 308 | won |
| 2 Mar 2025 | New Zealand | Kohli | 11 (14) | 6.4 | 30/3 | 4.60 → 2.00 | 0 | 249 | won |
| 6 Dec 2025 | South Africa | Rohit | 75 (73) | 25.5 | 155/1 | 9.00 → 6.40 | 0 | 271 | won |
| 14 Jan 2026 | New Zealand | Gill | 56 (53) | 16.5 | 99/2 | 6.00 → 3.40 | 1 | 284 | lost |
| 16 Jul 2026 | England | Rohit | 26 (47) | 17.5 | 104/2 | 5.40 → 3.00 | 1 | 233 | lost |
| 18 Jan 2026 | New Zealand | Gill | 23 (18) | 6.4 | 45/2 | 7.20 → 5.00 | 1 | 296 | lost |
| 9 Mar 2025 | New Zealand | Gill | 31 (50) | 18.4 | 105/1 | 5.20 → 3.20 | 1 | 254 | won |
| 2 Mar 2025 | New Zealand | Gill | 2 (7) | 2.5 | 15/1 | 5.29* → 3.40 | 2 | 249 | won |
| 3 Dec 2025 | South Africa | Kohli | 102 (93) | 39.1 | 284/4 | 6.80 → 5.20 | 1 | 358 | lost |
| 11 Jan 2026 | New Zealand | Kohli | 93 (91) | 39.1 | 234/3 | 6.00 → 4.80 | 2 | 306 | won |
| 15 Nov 2026 | New Zealand | Rohit | 7 (13) | 5.3 | 23/1 | 4.60 → 3.80 | 2 | 209 | won |
| 19 Jul 2026 | England | Kohli | 74 (60) | 45.2 | 315/5 | 9.00 → 9.64* | 2 | 360 | lost |
| 13 Nov 2026 | New Zealand | Rohit | 0 (1) | 0.1 | 0/1 | 0.00* → 1.80 | 2 | 89 | lost |
| 13 Nov 2026 | New Zealand | Kohli | 0 (4) | 0.5 | 0/2 | 0.00* → 1.80 | 2 | 89 | lost |

### Worst 5: draft captions
Ranked by run-rate fall, with each wicket in the next 30 balls weighted as 1.5 runs an over.

1. **Kohli, Cardiff, 16 Jul 2026.** Out for 65 off 66 at 178/4 in the 32nd over, batting first. India scored 16 off the next 30 balls and lost 3 wickets. They were all out for 233 with six overs unused, and lost.
2. **Rohit, Dubai, 20 Feb 2025 (v Bangladesh).** Out for 41 off 36 at 69/1 in the 10th over of the chase. The rate fell from 9.2 to 3.0 over the next 30 balls with no wicket lost: a deliberate slowdown, and India won comfortably. *This is a slowdown, not a collapse. Don't use it as a "dependence" example.*
3. **Rohit, New Chandigarh, 3 Oct 2026 (v West Indies).** Out for 92 off 85 at 141/3 in the 25th over. The rate fell from 8.8 to 5.0 for the next 30 balls. India still made 351/7 (KL Rahul 129) and lost.
4. **Gill, Cuttack, 9 Feb 2025 (v England).** Out for 60 off 52 at 136/1 in the 17th over of a 305 chase. The rate fell from 9.0 to 5.6, but Rohit's 119 carried India home.
5. **Gill, Dubai, 2 Mar 2025 (v New Zealand).** Out for 2 at 15/1 in the 3rd over. Two more wickets fell in the next 30 balls (30/3), and Iyer's 79 rebuilt the innings to 249/9. India won.

---

## 3. Verdicts (updated after the refinements, 13 Dec 2026)

The claim being tested: India's batting is too dependent on Rohit, Kohli and Gill. First-pass numbers sit next to the new ones in "Refinements" below.

| Chapter | Verdict | Why (refined numbers) |
|---|---|---|
| 1: after they go | **NOT SUPPORT** (overall) / **PARTLY** in overs 11-20 | With controlled chase finishes removed, a momentum drop follows 37.0% of their dismissals (46). India's top-3 positions drop 33.3% of the time (51), still the **lowest of 9 sides**. But in overs 11-20 it is 57.1% (n 7), **8th of 9**, and 60.0% in overs 31-40 (n 5), 6th of 7. |
| 1B: last 10 overs | **PARTLY SUPPORT** | With one of the three in at over 41: 9.04 an over v 7.72 without (n 8 v 12). Batting first with 4-5 down at 40 overs, India go at 8.27 (n 6), **5th of 9**, 17.1 runs an innings behind West Indies (n 4). India never reached over 41 batting first with 3 or fewer down (0 of 9). |
| 2: last top-3 wicket | **NOT SUPPORT (not enough data)** | Unchanged: 3 fair innings or fewer per stage. |
| 3: top-order failure | **NOT SUPPORT** | Unchanged: fails least often (7 of 24), rescue rate 3rd of 9. |
| 4: tail | **NOT SUPPORT** that the tail is the weakest | When the tail bats, it makes 20.8 runs (8th of 9, n 16) but scores fastest (103.1 per 100 balls, 1st) and faces fewest balls (20.1, 9th). It is under-used, not weak. Runs after the 7th wicket: 30.6 (n 11), 7th of 9. **Positions 6-7 are weaker:** 41.4 runs an innings batted (n 20), 8th of 9. |

**Overall:** the data still does **not** back "too dependent on the big three". The finish costs India about **12 runs an innings batting first** (n 9). That is real, but far short of 60. The bigger pattern sits before the finish: India reach over 40 with 4+ down every time, and 6-7 score little.

## 4. Better headlines
- "India's missing runs come at the end, not after the stars go." This is chapters 1B + 4: about 17 runs short of the top finishers in overs 41-50 batting first, and the lowest tail share.
- "Take out Rohit, Kohli or Gill and India stall less than anyone": the lowest top-3 momentum-drop rate of 9 sides.
- "When the top three fail, five different players have made 50": 8 fifties from positions 4-8 in India's 7 failure innings (Iyer 3, Axar 2, Sundar, Gaikwad and Rahul 1 each).

## 5. Data problems
1. **Afghanistan has 0 matches: confirmed absent, not a filter.** No file in the download names a team containing "Afghan" (text search of all 2,643 files and a check of every `info.teams`). The zip's own README.txt says 162 ODIs were withheld for featuring Afghanistan men or the APL (cricsheet.org/withheld-matches). Rankings are of 9 sides.
2. **13 Dec 2026 Visakhapatnam ODI: MISSING - add manually** (scorecard from Aryan).
3. **India innings left out for reduced overs:**
   - Perth, 19 Oct 2025: 136/9, 26 overs.
   - 4 Nov 2026 chase: 143/5, target in 32 overs.
   - 7 Nov 2026 chase: 113/7, 26 overs.

   47 innings were left out across all sides (`tables.txt`, SANITY).
4. **No results:** 4 associate innings left out. India's 10 Nov 2026 no-result v New Zealand is not in Cricsheet at all, so it was never in scope.
5. **Short windows:** dismissals in the first 5 overs or near the end have fewer than 30 balls before or after. They are flagged `short_window`. Both 13 Nov 2026 ducks count as drops through the 2-wicket rule only.
6. **"Projected" in Chapter 2 isn't fair for won chases**, which stop early. Those are flagged and left out of the gaps.
7. **"Momentum drop" counts deliberate slowdowns too.** Example: Rohit out at 69/1 in the 10th over v Bangladesh, chasing 229. A falling rate without wickets isn't always damage.
8. **All India samples are small.** 24 innings over two years: per-player and per-stage cells are mostly under 10.

---

## 6. Refinements (13 Dec 2026)
Script: `refine.py` (reruns `analysis.py`, then adds these). Full tables: `refinements.txt`, `refinements.json`.

### R1. Afghanistan
Genuinely absent from the download; see Data problems 1. No name variant and no filter dropped them. All comparisons stay at 9 sides.

### R2. Fairer tail metrics (positions 8-11, and 6-7)
"Batted" means at least one ball faced by that group.

| Team | Tail innings batted | Tail runs per innings batted | Tail runs per 100 balls | Tail balls per innings batted | Runs after 7th wicket (n) | 6-7 runs per innings batted (n) | 6-7 SR |
|---|---|---|---|---|---|---|---|
| India | 16 of 24 | 20.8 | **103.1** | 20.1 | 30.6 (11) | 41.4 (20) | 94.9 |
| Australia | 19 of 22 | 31.6 | 69.9 | 45.2 | 29.5 (18) | 51.5 (20) | 92.7 |
| England | 23 of 29 | 36.8 | 91.4 | 40.3 | 39.1 (21) | 46.2 (26) | 95.8 |
| South Africa | 18 of 24 | 28.2 | 90.6 | 31.2 | 33.5 (15) | 50.6 (20) | 116.3 |
| New Zealand | 21 of 30 | 20.4 | 73.3 | 27.8 | 35.8 (17) | 50.1 (28) | 98.6 |
| Pakistan | 18 of 25 | 40.2 | 88.8 | 45.3 | 43.5 (17) | 53.2 (23) | 89.3 |
| Sri Lanka | 20 of 24 | 25.4 | 74.6 | 34.1 | 33.7 (18) | 52.8 (23) | 98.1 |
| West Indies | 17 of 19 | 33.2 | 83.7 | 39.7 | 34.5 (15) | 37.8 (18) | 87.7 |
| Bangladesh | 17 of 22 | 23.1 | 83.3 | 27.8 | 27.5 (17) | 46.0 (20) | 77.8 |

**India's rank (1 = highest)**

| Measure | Rank |
|---|---|
| Tail runs per innings batted | 8th of 9 |
| Tail runs per 100 balls | **1st** |
| Tail balls per innings batted | 9th |
| Runs after the 7th wicket | 7th |
| Positions 6-7 runs per innings batted | 8th |
| Positions 6-7 strike rate | 5th |

**Does "India's tail is the weakest" still hold? No.** The low totals come from volume: India's tail faces about 20 balls when it bats, against 40-45 for England, Australia and Pakistan. Per ball it scores the fastest of the 9. Runs after the 7th wicket are below average (7th), but from only 11 innings. The weaker group is **positions 6-7**: 41.4 an innings, 8th of 9, ahead of only West Indies.

### R3. Momentum drop without controlled chase finishes
**The rule:** in a chase, a dismissal is left out when, at that moment, the required rate was under 5.0 an over or fewer than 30 runs were needed.

**12 of 58 dismissals were left out:**

| Date | v | Batter | Score | At | Over | Needed | Req. rate | Was a "drop" |
|---|---|---|---|---|---|---|---|---|
| 6 Feb 2025 | England | Gill | 87 (96) | 235/6 | 36.2 | 14 | 1.02 | no |
| 9 Feb 2025 | England | Rohit | 119 (90) | 220/3 | 29.4 | 85 | 4.18 | yes |
| 20 Feb 2025 | Bangladesh | Rohit | 41 (36) | 69/1 | 9.5 | 160 | 3.98 | yes |
| 20 Feb 2025 | Bangladesh | Kohli | 22 (38) | 112/2 | 22.4 | 117 | 4.28 | no |
| 23 Feb 2025 | Pakistan | Rohit | 20 (15) | 31/1 | 4.6 | 211 | 4.69 | no |
| 23 Feb 2025 | Pakistan | Gill | 46 (52) | 100/2 | 17.3 | 142 | 4.37 | no |
| 9 Mar 2025 | New Zealand | Gill | 31 (50) | 105/1 | 18.4 | 147 | 4.69 | yes |
| 9 Mar 2025 | New Zealand | Kohli | 1 (2) | 106/2 | 19.1 | 146 | 4.74 | no |
| 25 Oct 2025 | Australia | Gill | 24 (26) | 69/1 | 10.2 | 168 | 4.24 | no |
| 6 Dec 2025 | South Africa | Rohit | 75 (73) | 155/1 | 25.5 | 116 | 4.80 | yes |
| 27 Sep 2026 | West Indies | Gill | 110 (108) | 225/2 | 33.6 | 71 | 4.44 | no |
| 30 Sep 2026 | West Indies | Kohli | 29 (19) | 320/2 | 32.1 | 86 | 4.82 | yes |

**Old v new, India's big three**

| | Old n | Old drop % | New n | New drop % | New run rate before → after | New wickets in next 30 |
|---|---|---|---|---|---|---|
| Rohit | 23 | 39.1 | 19 | 31.6 | 5.80 → 5.72 | 0.68 |
| Gill | 16 | 31.2 | 11 | 36.4 | 5.83 → 5.42 | 0.82 |
| Kohli | 19 | 42.1 | 16 | 43.8 | 5.59 → 5.64 | 0.75 |
| All three | 58 | 37.9 | 46 | 37.0 | 5.74 → 5.62 | 0.74 |
| Stage 1 (overs 1-10) | 24 | 33.3 | 22 | 31.8 | 4.39 → 4.62 | 0.77 |
| Stage 2 (11-20) | 11 | 45.5 | 7 | **57.1** | 6.94 → 5.26 | 0.57 |
| Stage 3 (21-30) | 11 | 36.4 | 8 | 25.0 | 6.30 → 6.30 | 0.25 |
| Stage 4 (31-40) | 8 | 50.0 | 5 | **60.0** | 6.60 → 6.12 | 1.60 |
| Stage 5 (41-50) | 4 **(s)** | 25.0 | 4 **(s)** | 25.0 | 8.80 → 9.76 | 0.75 |

**Old v new, positions 1-3, all teams**
India's rank uses 1 = the lowest drop %. Stage ranks only count teams with 5+ dismissals in that stage.

| Team | Old drop % (n) | New drop % (n) | Left out |
|---|---|---|---|
| India | 34.9 (63) | **33.3 (51)** | 12 |
| Australia | 38.5 (65) | 39.7 (58) | 7 |
| England | 46.3 (82) | 48.1 (77) | 5 |
| South Africa | 43.9 (66) | 45.6 (57) | 9 |
| New Zealand | 41.4 (87) | 40.4 (57) | 30 |
| Pakistan | 48.6 (74) | 49.1 (55) | 19 |
| Sri Lanka | 41.4 (70) | 39.4 (66) | 4 |
| West Indies | 42.9 (56) | 41.7 (48) | 8 |
| Bangladesh | 39.1 (64) | 33.3 (48) | 16 |

**India's rank, old → new**

| | Old | New |
|---|---|---|
| Overall | 1st of 9 | 1st of 9 (level with Bangladesh at 33.3) |
| Overs 1-10 | 1st of 9 | 1st of 9 |
| Overs 11-20 | 4th of 9 | **8th of 9** |
| Overs 21-30 | 7th of 9 | 3rd of 8 |
| Overs 31-40 | 4th of 7 | 6th of 7 |

In overs 31-40 India (50.0%) were tied with South Africa and New Zealand. The first pass gave tied teams the shared best rank (3rd of 7); this table breaks ties by order (4th).

**Does it change the verdict?** Only in part. Overall India still stall least. The weak spot is losing one of the three in overs 11-20, but those are 7 dismissals.

### R4. Overs 41-50 batting first, by wickets lost at 40 overs
Teams with 3+ innings in a split are ranked. Rates are runs per over; dot and boundary percentages are per legal ball.

| Team | 0-3 down: n, runs, rate | 4-5 down: n, runs, rate, wickets, dot %, boundary % | 6+ down: n, runs, rate |
|---|---|---|---|
| India | **0 innings** | 6, 82.7, 8.27, 3.17, 26.9, 13.9 | 3, 37.7, 6.99 |
| England | 5, 123.8, 12.38 | 5, 97.6, 9.79, 3.80, 26.1, 19.4 | 6, 43.3, 6.64 |
| West Indies | 2 (s), 110.0, 11.00 | 4, 91.5, **9.98**, 4.00, 33.2, 22.7 | 1 (s) |
| South Africa | 3, 88.0, 8.80 | 7, 91.7, 9.28, 3.71, 31.8, 17.8 | 2 (s) |
| New Zealand | 3, 107.0, 10.70 | 8, 83.8, 8.39, 2.88, 28.8, 14.2 | 3, 63.3, 6.63 |
| Sri Lanka | 4, 83.0, 8.30 | 6, 79.0, 7.97, 2.67, 28.3, 13.2 | 4, 32.2, 5.30 |
| Pakistan | 0 | 5, 76.0, 7.76, 4.00, 34.4, 14.3 | 1 (s) |
| Australia | 2 (s), 113.5, 11.35 | 3, 67.7, 6.77, 4.00, 40.6, 8.9 | 4, 22.8, 4.07 |
| Bangladesh | 3, 72.7, 7.27 | 6, 66.8, 6.82, 4.83, 37.7, 11.0 | 3, 61.3, **7.12** |

**India's rank in each split**
- **0-3 down:** no innings. India never reached over 41 batting first with 3 or fewer down.
- **4-5 down:** **5th of 9.**
- **6+ down:** 2nd of 6.

**Extra runs if India matched the best side in the same split**
- **4-5 down:** West Indies' 9.98 an over (n 4) is worth **+17.1 runs an innings** to India (n 6, 8.27 now).
- **6+ down:** Bangladesh's 7.12 is worth +0.7 (n 3).
- **Across all 9 India batting-first innings: +11.6 runs an innings.**
- Measured against England in 4-5 down (9.79, n 5), the gain would be about 15 runs.

**India batters in overs 41-50**
All India innings in scope, batting first and chasing. A dot here is 0 off the bat; boundary % is 4s and 6s per ball.

| Batter | Runs | Balls | SR | Dot % | Boundary % |
|---|---|---|---|---|---|
| KL Rahul | 370 | 251 | 147.4 | 25.5 | 15.9 |
| Hardik Pandya | 110 | 86 | 127.9 | **50.0** | 18.6 |
| Ravindra Jadeja | 92 | 79 | 116.5 | 29.1 | 11.4 |
| Harshit Rana | 101 | 70 | 144.3 | 35.7 | 18.6 |
| Virat Kohli | 100 | 66 | 151.5 | 28.8 | 16.7 |
| Axar Patel | 59 | 60 | 98.3 | 33.3 | 10.0 |
| Washington Sundar | 48 | 45 | 106.7 | 26.7 | 8.9 |
| Shubman Gill | 41 | 33 | 124.2 | 42.4 | 18.2 |

The rest faced under 30 balls each (`refinements.txt`).

---

## 7. "It's not who gets out, it's how India finish": the 6 strongest stats

1. **SUPPORTS: India stall least when a top-3 batter goes.** With controlled chase finishes removed, India's positions 1-3 lead to a momentum drop 33.3% of the time (n 51 dismissals). That is the lowest of 9 sides, level with Bangladesh; England are at 48.1% and Pakistan at 49.1%.
2. **CHALLENGES: one of the big three in at the finish matters.** At the start of over 41, overs 41-50 go at 9.04 an over with Rohit, Kohli or Gill batting and 7.72 without them (n 8 v 12 innings). So "who" does matter, at the end.
3. **CHALLENGES: losing them in overs 11-20 hurts.** That is a 57.1% drop rate (n 7), 8th of 9. The run rate falls from 6.94 to 5.26.
4. **SUPPORTS: India finish below the best.** Batting first with 4-5 down at 40 overs, India score 82.7 runs at 8.27 an over (n 6), 5th of 9. Matching the best split rate is worth +11.6 runs an innings across all 9 batting-first innings.
5. **HONEST LIMIT: the finish explains about 12 runs, not 60.** A "340 that should have been 400" story needs most of its gap from elsewhere. India have also never reached over 41 batting first with 3 or fewer down (0 of 9; England 5 of 16). The finish is shaped by wickets lost before it.
6. **REFRAMES THE TAIL: it isn't the problem; 6-7 is.** India's tail scores fastest per ball (103.1 per 100 balls, 1st of 9, n 16 innings) but bats least. Positions 6-7 make 41.4 an innings (8th of 9, n 20).

**Net:** the headline half-holds. "It's not who gets out" holds overall but not in overs 11-20 or at the finish. "How India finish" is real but small (about 12 runs). A more accurate version: **"India don't collapse; they just never get to the last 10 overs with wickets in hand."** All 9 batting-first innings reached over 41 with 4+ down.
