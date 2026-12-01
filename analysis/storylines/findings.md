# Stat Storylines: shortlist (for Aryan's review)

Data through 2026-11-25. Every number is read from the site's generated JSON by `analysis.py`, so it is the same number as on the source page.
Ranking: surprise + relevance to upcoming fixtures (BBL|16, WPL 2027, India home season) + strength of evidence, each scored 1-3.
Surprise and relevance are my editorial calls (reason given); evidence follows the coverage tag: clear = 3, labelled model, may be incomplete or not checked = 2, unchecked/to verify = 1.

| # | Story | Surprise | Relevance | Evidence | Total | Coverage |
|---|---|---|---|---|---|---|
| 1 | Delhi Capitals: 4 finals, no title | 2 | 3 | 3 | **8** | clear |
| 2 | WPL v IPL: the gap is 2.24 an over in the powerplay, 0.58 at the death | 3 | 3 | 2 | **8** | not checked |
| 3 | Tilak Varma is 60 away from 2,000 T20I runs **(new)** | 1 | 3 | 3 | **7** | clear |
| 4 | The Power Surge: 7.8 to 11.2 runs an over, and wickets more than double | 2 | 3 | 2 | **7** | not checked |
| 5 | Washington Sundar: 55th for wickets, 11th for winning matches | 3 | 2 | 2 | **7** | may be incomplete |
| 6 | Jadeja has Cummins' number: 5 Test dismissals | 2 | 3 | 1 | **6** | unchecked, to verify |
| 7 | Siraj v Kusal Mendis: 4 dismissals, 23 runs **(new)** | 2 | 3 | 1 | **6** | unchecked, to verify |
| 8 | IPL spinners get the easier death overs: required rate 10.0 v 13.5 | 2 | 1 | 2 | **5** | not checked |
| 9 | Over 16, 51 needed off 30: the data's call was Jasprit Bumrah, not AM Ghazanfar | 2 | 1 | 2 | **5** | labelled model |
| 10 | The turning point of 2026: 24 off Kuldeep Yadav's over | 2 | 1 | 2 | **5** | labelled model |
| 11 | Jadeja v Steve Smith: 8 dismissals in 806 Test balls **(new)** | 2 | 3 | 1 | **6** | unchecked, to verify |

## 1. Delhi Capitals: 4 finals, no title

**On air (under 30 s):** "Delhi Capitals have reached 4 WPL finals in 4 seasons, and lost every one of them: 2 to Mumbai Indians, 2 to Royal Challengers Bengaluru. Nobody's been closer without winning."

- **Key numbers:** 2023 lost to Mumbai Indians; 2024 lost to Royal Challengers Bengaluru; 2025 lost to Mumbai Indians; 2026 lost to Royal Challengers Bengaluru
- **Sample:** every WPL final 2023-2026
- **Coverage:** `clear`: all four finals in the data; matches the official champions
- **Why it matters (producer):** WPL 2027 storyline that runs all season and pays off if they reach a fifth final.
- **Source page:** `/competitions/wpl` · **Graphic:** TeamCard (WPL) (Export PNG)
- **Scores:** surprise 2 (4 of 4 finals lost), relevance 3 (WPL 2027 (Jan-Feb)), evidence 3

## 2. WPL v IPL: the gap is 2.24 an over in the powerplay, 0.58 at the death

**On air (under 30 s):** "In the powerplay, the WPL scored 2.24 runs an over fewer than the men's IPL last season. By the death overs that gap is down to 0.58. The women's game finishes almost as hard as the men's."

- **Key numbers:** WPL 2026 7.86 / 10.21; IPL 10.1 / 10.79 (powerplay / death)
- **Sample:** WPL 2026 22 matches (1139 death balls); IPL 74 matches (3631 death balls)
- **Coverage:** `not checked`: two competitions compared side by side, never combined
- **Why it matters (producer):** WPL 2027 opens 14 Jan: a fresh angle on the women's game that isn't 'it's catching up' in general.
- **Source page:** `/competitions/wpl` · **Graphic:** PhaseGapCard (Export PNG)
- **Scores:** surprise 3 (death gap a quarter of the powerplay gap), relevance 3 (WPL 2027 (Jan)), evidence 2

## 3. Tilak Varma is 60 away from 2,000 T20I runs (new)

**On air (under 30 s):** "Tilak Varma needs 60 runs for 2,000 T20I runs. He could get there in the Sri Lanka series."

- **Key numbers:** 1,940 now: official total to 2026-11-02 (https://en.wikipedia.org/wiki/Tilak_Varma)
- **Sample:** official total, no later India T20Is in the data
- **Coverage:** `clear`: no missing matches in this period
- **Why it matters (producer):** Milestone watch for India v Sri Lanka T20Is: a ready-made on-screen counter.
- **Source page:** `/matches/upcoming/2026-12-22-india-v-sri-lanka-1st-t20i` · **Graphic:** Milestones (Export PNG)
- **Scores:** surprise 1 (a milestone, not a surprise), relevance 3 (India v Sri Lanka 1st T20I, 22 Dec), evidence 3

## 4. The Power Surge: 7.8 to 11.2 runs an over, and wickets more than double

**On air (under 30 s):** "In the over before the Power Surge, BBL sides score about 7.8. The first surge over goes for 11.2. But wickets jump too, from 0.19 to 0.44 an over. Two overs of fireworks, and they cost."

- **Key numbers:** runs an over 7.79 -> 11.16; wickets an over 0.189 -> 0.444
- **Sample:** 541 complete surges, BBL 2020/21-2025/26; 570 overs in the first surge over
- **Coverage:** `not checked`: no surge recorded in 4.4% of innings
- **Why it matters (producer):** BBL|16 starts 14 Dec: every match has a surge, so it's a graphic you can use every night.
- **Source page:** `/competitions/bbl` · **Graphic:** PowerSurgeCard (Export PNG)
- **Scores:** surprise 2 (the wicket cost is the less-known half), relevance 3 (BBL|16 (Dec-Jan)), evidence 2

## 5. Washington Sundar: 55th for wickets, 11th for winning matches

**On air (under 30 s):** "Washington Sundar doesn't top the wickets charts: he's 55th of 90 bowlers in Men's T20Is since 2023. But measure what his overs did to India's chances of winning and he jumps to 11th. He bowls the overs that hold a game."

- **Key numbers:** swing +1.01 wins ± 0.79 (role-adjusted, clearly positive); 25 wickets; 21 matches; rank 11 v 55 of 90
- **Sample:** 21 matches, 90 bowlers ranked, full members Men's T20Is 2023-26
- **Coverage:** `may be incomplete`: T20Is: Cricsheet withholds Afghanistan matches
- **Why it matters (producer):** India's home T20Is v Sri Lanka start 22 Dec: a reason to watch his overs, not his wickets column.
- **Source page:** `/analysis/swingers` · **Graphic:** SwingerCard (Match Swingers) (Export PNG)
- **Scores:** surprise 3 (44-place gap between wickets rank and swing rank), relevance 2 (India T20Is v Sri Lanka (Dec)), evidence 2

## 6. Jadeja has Cummins' number: 5 Test dismissals

**On air (under 30 s):** "Pat Cummins has dismissed Jasprit Bumrah 5 times in Tests, in 49 balls. That's a wicket roughly every 9 balls. When Cummins walks out in Nagpur, expect Jadeja to be on."

- **Key numbers:** Pat Cummins has dismissed Jasprit Bumrah 5 times in Tests (data since 2001), in 49 balls.
- **Sample:** 49 balls since 2018
- **Coverage:** `unchecked, to verify`: official match list checked only Oct 2025 to Aug 2026; check every dismissal on the scorecards before air
- **Why it matters (producer):** Border-Gavaskar 1st Test, Nagpur, 21 Jan 2027: the matchup to cut to when Cummins bats.
- **Source page:** `/matches/upcoming/2027-01-21-india-v-australia-1st-test` · **Graphic:** Matchup (Export PNG)
- **Scores:** surprise 2 (5 dismissals of one batter by one spinner), relevance 3 (India v Australia Tests (Jan)), evidence 1

## 7. Siraj v Kusal Mendis: 4 dismissals, 23 runs (new)

**On air (under 30 s):** "Kusal Mendis has faced Mohammed Siraj for 64 balls in ODIs. He's scored 23 runs off them, and been out 4 times. If Siraj has the new ball, this is the one to watch."

- **Key numbers:** 23 runs off 64 balls, 4 outs, SR 35.9
- **Sample:** 64 balls, ODIs (data since 2002)
- **Coverage:** `unchecked, to verify`: official match list checked only Oct 2025 to Oct 2026
- **Why it matters (producer):** India v Sri Lanka 1st ODI, 13 Dec: the most lopsided matchup in the pack.
- **Source page:** `/matches/upcoming/2026-12-13-india-v-sri-lanka-1st-odi` · **Graphic:** Matchup (Export PNG)
- **Scores:** surprise 2 (average 5.8 against one bowler), relevance 3 (India v Sri Lanka ODIs (Dec)), evidence 1

## 8. IPL spinners get the easier death overs: required rate 10.0 v 13.5

**On air (under 30 s):** "When IPL captains hand a spinner a death over in a chase, the batting side needs about 10 an over. Give it to a fast bowler and it's 13.5. So a spinner's good death figures partly come from the easier moments."

- **Key numbers:** median required rate 10.0 (spinners) v 13.5 (pace regulars); chase overs needing under 10: 49% v 33%
- **Sample:** IPL 2023-26 death overs: spinners 451 (226 in chases), pace regulars 1322 (585 in chases)
- **Coverage:** `not checked`: league matches in the data (IPL coverage not audited)
- **Why it matters (producer):** Stops the commentary box praising a spinner's death economy without context; in men's T20Is there's no such gap.
- **Source page:** `/analysis/captains-call` · **Graphic:** DidYouKnow card (graphics package) (Export PNG)
- **Scores:** surprise 2 (selection effect most viewers won't know), relevance 1 (IPL is not in the next three months; method story), evidence 2
- **Caveat:** Men's T20Is (full members): spinners 12.0 v pace 12.0: no difference.

## 9. Over 16, 51 needed off 30: the data's call was Jasprit Bumrah, not AM Ghazanfar

**On air (under 30 s):** "Mumbai Indians v Sunrisers Hyderabad, 51 needed off 30 balls. AM Ghazanfar got the over; it went for 19. On his death record the data would have gone to Jasprit Bumrah: about 14 points of win chance better, on expected values."

- **Key numbers:** expected -16.2 pts (AM Ghazanfar) v -2.2 (Jasprit Bumrah); gap 14.0 ± 5.0
- **Sample:** Jasprit Bumrah: death 8.4 runs and 0.50 wickets an over (456 balls); AM Ghazanfar: 9.8 and 0.44 (67 balls, outside the usual role for this over). These batters in this situation (required 10.2 an over, 7 wickets in hand): x1.34 runs v Jasprit Bumrah, x1.70 v AM Ghazanfar.
- **Coverage:** `labelled model`: expected values only; says nothing about what Bumrah would actually have done
- **Why it matters (producer):** A clean example of a broadcast 'what if' that stays honest: expected values, a margin, a stated reason.
- **Source page:** `/analysis/captains-call` · **Graphic:** CaptainsCall (Export PNG)
- **Scores:** surprise 2 (captain picked a bowler outside his usual role), relevance 1 (IPL 2026, not upcoming), evidence 2

## 10. The turning point of 2026: 24 off Kuldeep Yadav's over

**On air (under 30 s):** "India v West Indies, Men's T20I: West Indies 199/4, needing 51 off 24 balls. Then over 17: 24 runs off Kuldeep Yadav (1 four, 3 sixes; Shai Hope top scorer). Win chance before: 33%. After it: 76%, and 100% 9 balls later. The biggest swing of the year in our data."

- **Key numbers:** win chance 33% -> 76% (+43.9 pts; 100% 9 legal balls later)
- **Sample:** biggest of 11 2026 matches scored (IPL, full-member T20Is; WPL indicative, left out)
- **Coverage:** `labelled model`: win chance = look-up of past matches; the moment itself from the scorecard
- **Why it matters (producer):** End-of-year package piece; re-usable as a 'remember this' cold open.
- **Source page:** `/analysis/turning-points` · **Graphic:** TurningPoint (Export PNG)
- **Scores:** surprise 2 (big over, 33% to 76%), relevance 1 (2026 review, no upcoming fixture), evidence 2

## 11. Jadeja v Steve Smith: 8 dismissals in 806 Test balls (new)

**On air (under 30 s):** "Steve Smith has faced 806 balls from Ravindra Jadeja in Tests. He's scored 322 off them, at a strike rate of 40, and Jadeja has had him out 8 times. Smith survives, but he doesn't score."

- **Key numbers:** 322 runs off 806 balls, 8 outs, SR 40.0, average 40.2
- **Sample:** 806 balls, Tests (data since 2001)
- **Coverage:** `unchecked, to verify`: Test coverage audited only for part of this period; check every dismissal on the scorecards before air
- **Why it matters (producer):** Border-Gavaskar back-up to Jadeja v Cummins: the long duel, not the quick wicket.
- **Source page:** `/matches/upcoming/2027-01-21-india-v-australia-1st-test` · **Graphic:** Matchup (Export PNG)
- **Scores:** surprise 2 (strike rate 40 for a batter who usually scores freely), relevance 3 (India v Australia Tests (Jan)), evidence 1

## Notes and open questions

- **Spoken lines are approximate where they round** ("about 10 an over"); the graphic carries the exact figure.
- **To verify before air:** Jadeja v Cummins (9 dismissals) and Siraj v Kusal Mendis (4) are counts from ball-by-ball data in periods
  whose official match lists are only partly checked. Each needs the dismissals ticked off on scorecards (`analysis/verify/`).
- **Not used, and why:** Sri Lanka's T20I winless run v India (a streak, unchecked: can be broken by a missing match);
  Marnus Labuschagne needs 8 runs for 5,000 Test runs. (official total to 2026-10-01; Australia may play before 21 Jan, so it can go stale);
  Kohli at Visakhapatnam (coverage gap in that period).
- **Proposed alternatives:** Steve Smith v Jadeja in Tests (8 outs in 806 balls, SR 40; unchecked) as a Border-Gavaskar back-up;
  WPL toss trend (toss winners who bowled won 40 of 67, 60%) if a WPL slot needs a second story.
- **Low relevance, kept for strength:** the Captain's Call and the 2026 turning point are IPL stories with no fixture
  in the next three months; they rank low on relevance but are the site's cleanest examples of the method.
- **Graphics:** all reuse existing templates. The spinner story has no dedicated template; the DidYouKnow card fits.
