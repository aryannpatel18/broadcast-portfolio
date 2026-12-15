# India's middle order (4-7) in men's ODIs: does it keep failing?

**Story tested:** "India's middle and lower-middle order keep failing, when the top order scores AND when it doesn't, and that's where India lose momentum and matches. Recent examples: the South Africa and West Indies series."

**Scope**
- **Matches:** men's ODIs, 1 Jan 2025 to 12 Dec 2026, from Cricsheet JSON. The 13 Dec Visakhapatnam ODI isn't in Cricsheet and is left out of everything.
- **Script:** `middle_order.py`, which reruns `analysis.py` for the scope. Outputs: `part1.json` to `part5.json` and `tables.txt` (every table in full).
- **Innings per side:** India 24, Australia 22, England 29, South Africa 24, New Zealand 30, Pakistan 25, Sri Lanka 24, West Indies 19, Bangladesh 22. Afghanistan is absent from Cricsheet.
- **Positions:** top 1-3, middle 4-5, lower-middle 6-7, tail 8-11. The **block** is 4-7.
- **Batting order:** first appearance at the crease.
- **Groups by top-3 runs:** fires 150+, average 60-149, fails under 60.
- **Small samples:** under 5 are flagged **(s)**. Rankings only include sides with 3+ innings in a group (5+ for handovers).

---

## 1. Verdict table

| Part | Verdict | Key number (n) |
|---|---|---|
| 1: middle block by top-order scenario | **PARTLY SUPPORT** | India's 4-7 lag **only when the top three fire.** Top 3 made 150+ (n 12): 74.9 runs an innings batted, 7th of 8, strike rate 99.5 (6th of 8); 4-7 made under 50 in 41.7% of innings (7th of 8). Top 3 made 60-149 (n 9): 147.1, **1st of 9**. Top 3 made under 60 (n 3 **(s)**): 131.3, 4th of 9. So "in ALL three groups" does **not** hold. |
| 2: the handover (momentum) | **NOT SUPPORT** for momentum; **PARTLY** for scoring speed | India lose momentum at the handover in 3 of 7 measurable innings (42.9%), **2nd-least of 9**. But India's 4-7 score slower than their top three (5.68 v 6.09 runs off the bat per 6 balls). Only Australia and Bangladesh also have their 4-7 slower than their top three. |
| 5: India's defeats | **NOT SUPPORT** | Of 8 defeats, **1** is a middle-order failure: Lord's, Jul 2026. The rest: 3 bowling/defence (358, 351 and 284 not defended), 3 mixed, 1 top-order failure. |

The series named in the story don't back it either (Part 4):
- **v South Africa:** 4-7 averaged 103.0 an innings, the same as India's overall 102.8.
- **v West Indies:** 4-7 made 225 in the one defeat. In the two wins they barely batted, because the top three did it all.

## 2. Strongest stats for this story

1. **SUPPORTS:** when the top three make 150+, India's 4-7 add **74.9 runs an innings, 7th of 8** (n 12). England add 124.9, West Indies 119.6.
2. **SUPPORTS:** in those same innings, India's 4-7 made **under 50 combined 41.7% of the time** (5 of 12), 7th of 8. England, West Indies, Sri Lanka and Australia: 0%.
3. **SUPPORTS:** India's 4-7 score **slower than India's top three: 94.7 v 101.4 runs per 100 balls** (all 24 innings). For six of the nine sides, 4-7 score faster than the top three. India's 4-7 are 4th of 9 on scoring rate.
4. **SUPPORTS (narrow):** positions 6-7 are the weak pair when the top three make 60-149: **36.4 runs an innings, 9th of 9** (n 9).
5. **CHALLENGES:** when the top three make 60-149, India's 4-7 are **the best of 9: 147.1 runs an innings, average 49.0, under 50 in 0 of 9 innings.** Iyer and Rahul carry it: Rahul has 397 runs at 125.6 in those innings.
6. **CHALLENGES:** India's momentum-loss rate at the handover is **42.9% (3 of 7), 2nd-least of 9.** South Africa 72.7% (n 11), Bangladesh 66.7% (n 9). India's handover sample is tiny: in 10 of 24 innings the #4 was in before over 10, and in 5 more it was a comfortable chase.
7. **CHALLENGES:** **1 of India's 8 defeats** was a middle-order failure: v England at Lord's, 19 Jul 2026. India were 260/2 chasing; 4-7 made 28 off 26 and 5 wickets fell in the next 60 balls. Three defeats came after India **made 284, 351 and 358 batting first.**
8. **CHALLENGES the named examples:** in the West Indies defeat (New Chandigarh, 3 Oct 2026), India were 4/2 and 4-7 made **225 off 193**: Rahul 129* (87), Gaikwad 57. In the South Africa defeat (Raipur, 3 Dec 2025), 4-7 made **196 off 161**: Gaikwad 105, Rahul 66*.

## 3. Part 4: India v South Africa and West Indies, every ODI in the window

**What the columns mean**
- **Handover** = the first moment a #4+ batter is at the crease, counted only after the top order has batted 10+ overs.
- **Run rate** = all runs per over: the 30 balls before the handover → the 60 balls from it.
- **"Early entry"** = the #4 came in before over 10, so there is no handover by this definition.
- **Not counted** = a chase where, at the handover, the required rate was under 5.0 or fewer than 30 runs were needed.
- **\*** = not out.

### v South Africa (3 ODIs, Nov-Dec 2025, India home)

| Date | Venue | Bat | Result | Top 3 | 4-7 | Tail | Total | Handover | Run rate | Wkts next 60 | Positions 4-7 | Loss? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 30 Nov 2025 | Ranchi | 1st | won | 210 | 113 | 3 | 349/8 | 161/2 after 21.2 ov | 7.6 → 4.2 | 2 | Gaikwad 8 (14), Sundar 13 (19), Rahul 60 (56), Jadeja 32 (20) | **YES** |
| 3 Dec 2025 | Raipur | 1st | lost | 138 | 196 | 0 | 358/5 | early entry (62/2 after 9.4) | – | – | Gaikwad 105 (83), Rahul 66* (43), Sundar 1 (8), Jadeja 24* (27) | n/a |
| 6 Dec 2025 | Visakhapatnam | 2nd | won | 256 | 0 | 0 | 271/1 | #4 never batted | – | – | – | n/a |

Captions:
- **Ranchi.** Jaiswal, Rohit and Kohli made 210 between them. Gaikwad walked in at 161/2 in the 22nd over. The rate fell from 7.6 to 4.2 an over over the next 10 overs, and Gaikwad and Sundar both went. Rahul's 60 off 56 and a late surge got India to 349, and they won.
- **Raipur.** Gaikwad's 105 and Rahul's 66* off 43 took India to 358/5, the middle order's best day of the series, and South Africa still chased it down.
- **Visakhapatnam.** India won by 9 wickets; the middle order never had to bat.

**Series summary:** 4-7 averaged 103.0 an innings v India's overall 102.8. There was 1 momentum loss in 1 measurable handover (India overall: 3 of 7, 42.9%). The one defeat came with the middle order at its best.

### v West Indies (3 ODIs, Sep-Oct 2026, India home)

| Date | Venue | Bat | Result | Top 3 | 4-7 | Tail | Total | Handover | Run rate | Wkts next 60 | Positions 4-7 | Loss? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 27 Sep 2026 | Thiruvananthapuram | 2nd | won | 281 | 13 | 0 | 300/2 | 225/2 after 34.0 ov | 6.4 → 9.8 | 0 | Gaikwad 13* (19) | n/a (71 needed at 4.44) |
| 30 Sep 2026 | Guwahati | 2nd | won | 353 | 31 | 0 | 406/2 | 320/2 after 32.1 ov | 11.4 → 6.9 | 0 | Gaikwad 31* (37) | n/a (86 needed at 4.82) |
| 3 Oct 2026 | New Chandigarh | 1st | lost | 93 | 225 | 25 | 351/7 | early entry (4/2 after 2.4) | – | – | Gaikwad 57 (69), Rahul 129* (87), Naman Dhir 30 (21), Nithish Kumar Reddy 9 (16) | n/a |

Captions:
- **Thiruvananthapuram.** The top three made 281 of India's 300. Gaikwad came in with 71 needed from 16 overs and saw it home: 13* off 19.
- **Guwahati.** Gill's 203 took India to 320/2 in the 33rd over. With the chase all but done the rate eased from 11.4 to 6.9, and Gaikwad finished on 31*.
- **New Chandigarh.** India were 4/2 in the 3rd over. Rahul's 129* off 87 with Gaikwad's 57 and Rohit's 92 rebuilt them to 351/7, and West Indies still chased it.

**Series summary:** 4-7 averaged 89.7 an innings v India's overall 102.8. That is low only because two wins needed almost nothing from them. There were 0 momentum losses (0 measurable handovers). The defeat came with 4-7 making 225.

## 4. Part 3: every India batter at positions 4-7
Sorted by innings at 4-7. Average = runs / times out. **(s)** = under 5 innings.

| Batter | Pos | Inns | Runs | Avg | SR | Dot % | Bnd % | 50s | <15 |
|---|---|---|---|---|---|---|---|---|---|
| Shreyas Iyer | 4,5 | 17 | 668 | 39.3 | 88.1 | 47.4 | 9.2 | 6 | 4 |
| KL Rahul | 5,6 | 16 | 613 | 68.1 | 116.5 | 34.6 | 11.8 | 4 | 6 |
| Axar Patel | 5,6,7 | 14 | 386 | 35.1 | 87.5 | 48.1 | 9.5 | 2 | 5 |
| Hardik Pandya | 5,6,7 | 7 | 135 | 22.5 | 118.4 | 48.2 | 15.8 | 0 | 3 |
| Ruturaj Gaikwad | 4 | 5 | 214 | 71.3 | 96.4 | 43.2 | 9.5 | 2 | 2 |
| Ravindra Jadeja | 5,6,7 | 5 | 99 | 24.8 | 88.4 | 35.7 | 5.4 | 0 | 2 |
| Washington Sundar | 5,6,7 | 5 | 80 | 20.0 | 73.4 | 51.4 | 5.5 | 1 | 4 |
| Ishan Kishan (s) | 4,5,6 | 4 | 88 | 22.0 | 67.2 | 62.6 | 7.6 | 0 | 2 |
| Nithish Kumar Reddy (s) | 6,7 | 3 | 82 | 27.3 | 87.2 | 38.3 | 5.3 | 1 | 1 |
| Naman Dhir (s) | 6,7 | 3 | 73 | 24.3 | 96.1 | 55.3 | 11.8 | 0 | 0 |
| Harshit Rana (s) | 7 | 1 | 29 | 29.0 | 126.1 | 39.1 | 13.0 | 0 | 0 |

**By top-order group** (innings, runs, average, strike rate)

| Batter | Top fires (150+) | Top average (60-149) | Top fails (<60) |
|---|---|---|---|
| Shreyas Iyer | 7, 245, 35.0, 96.1 | 7, 322, 46.0, 85.2 | 3 (s), 101, 33.7, 80.8 |
| KL Rahul | 7, 193, 38.6, 106.6 | 8, 397, 132.3, 125.6 | 1 (s), 23, 23.0, 79.3 |
| Axar Patel | 5, 67, 22.3, 90.5 | 6, 210, 42.0, 97.7 | 3 (s), 109, 36.3, 71.7 |
| Hardik Pandya | 3 (s), 35, 11.7, 166.7 | 3 (s), 55, 27.5, 114.6 | 1 (s), 45, 45.0, 100.0 |
| Ruturaj Gaikwad | 3 (s), 52, 52.0, 74.3 | 2 (s), 162, 81.0, 106.6 | – |
| Ravindra Jadeja | 3 (s), 48, 16.0, 117.1 | 2 (s), 51, 51.0, 71.8 | – |
| Washington Sundar | 1 (s), 13, 13.0, 68.4 | 4 (s), 67, 22.3, 74.4 | – |
| Ishan Kishan | 1 (s), 14, 14.0, 116.7 | 1 (s), 1, 1.0, 12.5 | 2 (s), 73, 36.5, 65.8 |
| Nithish Kumar Reddy | 1 (s), 53, 53.0, 93.0 | 2 (s), 29, 14.5, 78.4 | – |
| Naman Dhir | – | 1 (s), 30, 30.0, 142.9 | 2 (s), 43, 21.5, 78.2 |
| Harshit Rana | 1 (s), 29, 29.0, 126.1 | – | – |

**What the player data suggests:** 4-7 are two reliable batters (Iyer, Rahul), with the third (Axar) solid but slow. Around them is a rotating group, none with more than 7 innings. Pandya, Jadeja and Sundar average 20-25 at 4-7. Nobody in the window has made 4-7 their own at positions 6-7.

## 5. Part 5: India's 8 defeats

**Verdict rules, applied in this order**
1. **Top-order failure** = top 3 under 60.
2. **Middle-order failure** = 4-7 under 60, or a momentum loss at the handover with 4-7 under 100.
3. **Both 1 and 2** = mixed.
4. **Bowling/defence** = batting first with 280+, and neither of the above.
5. **Mixed** = anything else (a sub-280 total batting first, or a chase lost with neither failing).

| Date | v | Bat | Total | Top 3 | 4-7 | Tail | Handover | Run rate | W60 | Loss? | Verdict | Reason |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 23 Oct 2025 | Australia, Adelaide | 1st | 264/9 | 82 | 128 | 45 | early (17/2, 6.5) | – | – | n/a | mixed | Under 280; neither the top 3 nor 4-7 under 60 |
| 3 Dec 2025 | South Africa, Raipur | 1st | 358/5 | 138 | 196 | 0 | early (62/2, 9.4) | – | – | n/a | bowling/defence | 358 not defended |
| 14 Jan 2026 | New Zealand, Rajkot | 1st | 284/7 | 103 | 167 | 4 | 99/2 after 16.5 | 6.0 → 3.0 | 2 | YES | bowling/defence | Momentum loss, but 4-7 still made 167 and 284 wasn't defended |
| 18 Jan 2026 | New Zealand, Indore | 2nd | 296/10 | 158 | 69 | 61 | early (45/2, 6.4) | – | – | n/a | mixed | Chasing 338, lost by 41 runs; 4-7 made 69 |
| 16 Jul 2026 | England, Cardiff | 1st | 233/10 | 122 | 70 | 27 | 104/2 after 17.5 | 5.4 → 5.0 | 1 | NO | mixed | All out 233 with 36 balls unused; 4-7 made 70 |
| 19 Jul 2026 | England, Lord's | 2nd | 360/7 | 289 | 28 | 33 | 260/2 after 38.4 | 7.4 → 8.6 | 5 | YES | **middle-order failure** | 260/2 chasing; 4-7 made 28 off 26 and 5 wickets fell in 60 balls |
| 3 Oct 2026 | West Indies, New Chandigarh | 1st | 351/7 | 93 | 225 | 25 | early (4/2, 2.4) | – | – | n/a | bowling/defence | 4-7 made 225; 351 not defended |
| 13 Nov 2026 | New Zealand, Mount Maunganui | 2nd | 89/10 | 5 | 69 | 8 | early (0/2, 0.5) | – | – | n/a | top-order failure | 0/2 in the 1st over; 4-7 made 69 of 89 |

**Counts:** middle-order failure 1, top-order failure 1, bowling/defence 3, mixed 3.

**Borderline cases:**
- **Cardiff:** 4-7 made 70, so it is "mixed". At under 60 it would have been a middle-order failure.
- **Indore:** 4-7 made 69 (mixed). Its #4 came in early (45/2), so no handover was measured.

## 6. Suggested headline the data backs
**"When India's top three fire, the middle order stalls."**

- With 150+ from the top three, India's 4-7 add 74.9 runs an innings (7th of 8) at a strike rate of 99.5 (6th of 8).
- They make under 50 combined in 5 of 12 such innings.
- India's 4-7 also score slower than India's own top three, which is true of only three of the nine sides.

It is **not** a "keeps failing" story: with an ordinary top-order day, India's 4-7 are the best of 9, and only 1 of 8 defeats was theirs.

An alternative, if the angle is defeats: **"Three of India's eight defeats came after scoring 284, 351 and 358 batting first."** All three were at home: Raipur (Dec 2025), Rajkot (Jan 2026) and New Chandigarh (Oct 2026). The runs were there, and the defence wasn't. That is a bowling story, and it needs the bowling numbers before air.

## 7. Data problems and exclusions
1. **13 Dec 2026 Visakhapatnam ODI:** not in Cricsheet; left out of all stats.
2. **Afghanistan:** absent from the download. Cricsheet's README says 162 ODIs were withheld for featuring Afghanistan men or the APL.
3. **Reduced-overs innings left out (these 9 sides):** 23. India's are Perth, 19 Oct 2025, and two chases in New Zealand, 4 Nov and 7 Nov 2026. The full list is in `tables.txt` (SANITY). **No-results:** none involving these 9 sides in the window.
4. **The handover is thin.** It needs the top order to bat 10+ overs before #4 walks in. Of India's 24 innings:
   - 10 are "early entry" and 2 never needed a #4.
   - Of the 12 handovers, 5 were comfortable chases and left out.
   - That leaves **7 measurable.** Every side's "top fails" group has 0-2 measurable handovers, so Part 2 can't be split by top-order group with any confidence.
5. **"Runs per innings batted" depends on balls available.** When the top three make 150+, 4-7 bat for less time, so runs are naturally lower for every side. **Strike rate and dot % are the fairer comparison in that group.** India are 6th of 8 on strike rate there, which still supports the headline.
6. **"Top fails" for India is n 3 (s).** Chapter 3's top-order-failure group (n 7) used a different definition (under 60 combined OR two of the top 3 out for under 20).
7. **Part 5 verdicts are rule-based, and the 60-run cut-offs are a choice.** The borderline cases are named above.
8. **Names are Cricsheet scorecard names, expanded here by hand for readability.** The site's display layer would do this.

## 8. Sanity check: two Part 4 matches, step by step

**India v South Africa, Ranchi, 30 Nov 2025 (Cricsheet 1479573), batting first**
- **Batting order:** 1 Jaiswal, 2 Rohit, 3 Kohli, 4 Gaikwad, 5 Sundar, 6 Rahul, 7 Jadeja, 8 Harshit Rana, 9 Arshdeep, 10 Kuldeep.
- **Handover:** the first delivery with Gaikwad (#4) at the crease is legal ball 129, the 2nd ball of over 22. India were 161/2 after 21.2 overs, so the top order had batted well past 10 overs.
- **Before:** legal balls 99-128 (overs 17.3-21.2): 38 runs off 30 = **7.6 an over**.
- **After:** legal balls 129-188 (overs 21.3-31.2): 42 runs off 60 = **4.2 an over**. Gaikwad and Sundar fell; 203/4 after 31.2 overs.
- **Result:** the rate fell 3.4, beyond the 1.5 cut-off, and 2 wickets fell, so this is a momentum loss on both counts. **YES.**
- **Check on Cricinfo:** the score at the fall of the 2nd wicket (161/2 at 21.2), and Sundar out at 200/4 (legal ball 183, 30.3 overs).

**India v West Indies, Thiruvananthapuram, 27 Sep 2026 (Cricsheet 1529227), chasing**
- **Batting order:** 1 Rohit, 2 Gill, 3 Kohli, 4 Gaikwad.
- **Handover:** Gaikwad first at the crease on legal ball 205, the 1st ball of over 35. India were 225/2 after 34.0 overs.
- **Required:** the target is 296, so 71 were needed off 96 balls, a rate of 4.44. That is under 5.0, so this is a controlled chase and is **not counted** for momentum.
- **Before:** legal balls 175-204 (overs 29.1-34.0): 32 off 30 = 6.4 an over.
- **After:** legal balls 205-250: 75 off 46 = 9.78 an over, no wickets. The chase ended at 300/2 in 41.4 overs, so the window is only 46 balls.
- **Check on Cricinfo:** 225/2 at the fall of the 2nd wicket in the 34th over, and the winning runs at 41.4.
