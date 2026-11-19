# Plan: notes-pack generator + unique stats engine

Status: plan for Aryan's review (19 Nov 2026). Nothing built except a prototype of the stats engine
(`analysis/unique_stats/prototype.py`) and the draft `data/fixtures.csv`.
Replaces the one-off `analysis/pre_match/` pack; that NZ v India pack becomes the first "past pack" sample.

## 1. Fixtures: `data/fixtures.csv` (draft written, 56 rows, 19 Nov 2026 to 15 Feb 2027)
Columns: date, end_date, format, gender, competition, team1, team2, venue, city, series, match_no, status, source_url, notes.
- **status = official** (23 rows): on the board's own page (BCCI, Cricket Australia).
- **status = unconfirmed** (33 rows): Wikipedia's season page only. Includes NZ v India Tests, SA v England, Bangladesh in SA,
  India Women in South Africa, Australia Women in Sri Lanka, Bangladesh Women in NZ, England Women in Sri Lanka.
- **Conflicts flagged in `notes`:** India Women ODI venues in South Africa (Wikipedia vs Cricinfo listing disagree on all three);
  India v Sri Lanka 1st ODI moved from Delhi to Visakhapatnam (BCCI, 5 Nov).
- **Not included (not announced or not found on official pages):** WPL 2027, IPL 2027 (only unofficial dates around
  10-14 Mar), BBL/SA20/ILT20 2026-27 fixtures (not researched in this pass), India v NZ ODIs/T20Is still to come (dates unclear).
  I'd add BBL/SA20/ILT20 next from cricket.com.au / sa20.co.za / ilt20.ae if you want leagues in the first batch.
- **You check dates.** The generator skips rows with `status = cancelled` and prints "unconfirmed" on those packs.

## 2. Generator: `python make_packs.py` (also the last step of refresh.py)
- For every fixture from today onwards (and keeps past packs), builds `site/src/data/packs/<slug>.json` + an index.
- **As of = data through date.** Packs are rebuilt on each refresh, so series form and streaks update between matches.
- **Squads:** each team's XI from its most recent match in the same competition/format; `data/squads/<slug>.csv` overrides
  (player name + Cricsheet id resolved by name search, ambiguous names stop the build).
- **Venue matching:** a `data/venue_aliases.csv` (fixture venue -> Cricsheet venue strings: "Brisbane Cricket Ground" =
  "The Gabba", "Barsapara" = "Assam CA Stadium" etc.). A fixture venue with no alias and no data says "no matches here in data".

### Sections (format-aware)
| Section | T20 / leagues | ODI | Test |
|---|---|---|---|
| Head to head, last-5 form, series so far + leaders | yes | yes | yes |
| Captains' records (as captain needs a captains file: Cricsheet has no captain field) | file | file | file |
| Milestones within reach, marked "to verify" | yes | yes | yes |
| Phases | PP 1-6 / 7-15 / 16-20 | 1-10 / 11-40 / 41-50 | - |
| Venue | toss decisions + results, chasing record, avg 1st inns | par score (avg 1st inns, recent 5 yrs), chasing record | 1st-innings avg, 4th-innings record (highest chase, results), batting first vs second |
| Matchups (opposing squads, min balls) | yes | yes | yes (min 60 balls) |
| Pace vs spin | runs/SR v pace and spin | yes | wickets by innings, pace vs spin |
- **Pace/spin needs a bowler-type file** (Cricsheet has none). Plan: `data/bowler_types.csv` keyed on player id, seeded from
  the performance site's file (IPL bowlers, sourced) and extended for each pack's squads with a source per row; unknown types
  are left out and counted ("type unknown: 2 bowlers").
- **Captains' records** need `data/captains.csv` (match_id, team, captain), built from Cricinfo/Wikipedia by hand or skipped
  until available. I suggest we start with the current captains of the fixture teams only.
- Every number carries its sample size; every pack shows "data through <date>".

## 3. Unique stats engine: `analysis/unique_stats/engine.py`
Detectors (each with a minimum sample, all within the fixture's competition/format and gender):
- **Streaks:** team wins/losses, toss wins/losses (team; captain once captains.csv exists), consecutive chases won,
  unbeaten/winless runs vs this opponent and at this venue, a player's consecutive 50+ / 3-wicket hauls.
- **Droughts:** balls/innings without being out to pace or spin (needs bowler types), balls since a regular bowler conceded a six,
  matches since a team won batting first at the venue.
- **Firsts/onlys:** first meeting at the venue, highest chase ever at the venue, longest gap since a team's last win here.
- **Head to head:** bowler with most dismissals of a batter; batter never out to a bowler (min balls).
- **Near-misses:** streaks that end or extend in this match (phrased "can extend to N").

Rules:
1. Computed twice: the detector, then an independent re-check function on the raw deliveries; mismatch = fact dropped and logged.
2. **Never rounded or stretched:** streak lengths are exact; "only/never" claims scoped to the data ("in ODIs in Cricsheet data").
3. **Labels:** every streak and only/never fact shows "in Cricsheet data" and "to verify" until you tick it in
   `data/verified_facts.csv` (fact id + your note), which removes "to verify" on later builds while the fact still holds.
4. **Ranking = rarity**, not size: score = how unlikely the fact is against a base rate (e.g. a 6-toss streak ~ 1 in 64;
   a 4-dismissal matchup vs the league dismissal rate for those balls), times a small "on-air value" weight per type.
5. **Filters from the prototype:** bowlers must be regulars (e.g. 10+ overs in the last 10 matches) for droughts; venue
   records need 4+ matches; women's packs use "her" (pronoun from the fixture's gender).
6. Top 5-8 per pack, each a one-line on-air sentence plus sample size. Fewer if fewer pass; never padded.

### Prototype output: India v Sri Lanka, 1st ODI, Visakhapatnam, 13 Dec 2026
Squads from each team's last ODI (India 3 Oct, Sri Lanka 31 Oct). Data through 2 Nov 2026. All "in Cricsheet data, to verify".
1. Mohammed Siraj has dismissed Kusal Mendis 4 times in ODIs, in 64 balls.
2. Mohammed Siraj has dismissed Avishka Fernando 4 times in ODIs, in 56 balls.
3. Kuldeep Yadav has never dismissed Avishka Fernando in ODIs: 20 runs off 33 balls.
4. The highest successful ODI chase at this venue is 292 (11 ODIs here).
5. Sri Lanka have lost both their ODIs in Visakhapatnam (2 ODIs). *Would be cut by the 4-match venue rule.*
6. India have won the toss in their last 3 ODIs. *Weak (1 in 8): would rank low under the rarity score.*
7. Virat Kohli has bowled 136 ODI deliveries since last conceding a six. *Would be cut: part-time bowler.*
What it shows: the matchup facts are the strongest; the real engine needs the rarity score and regular-bowler filter, and
more detectors (chases, 50+ runs, venue gaps, pace/spin) to reach 5-8 good facts per pack.

## 4. Site
- `/upcoming`: packs grouped by series, newest first; status chip (official / unconfirmed); past packs in a "Samples" list.
- `/packs/<slug>`: printable notes sheet (A4 print stylesheet) + on-air graphics; "Did you know" strip for the unique stats,
  each with sample size and "to verify" label.
- Packs are JSON per fixture, lazy-loaded so the first load stays small; one prerendered HTML per pack for link previews.

## 5. refresh.py
Order becomes: download -> pipeline -> validate -> **make_packs** -> site export -> report (report adds "packs built: N,
fixtures skipped: M (reason)").

## Build order (each stops for your review)
1. venue_aliases + squads resolution + make_packs skeleton with the "All" sections; check on 2 fixtures (one Test, one ODI).
2. Format sections (T20, ODI, Test).
3. Unique stats engine with rarity scoring; review 3 packs' facts.
4. bowler_types extension (pace/spin sections and droughts).
5. Site pages.

## Decisions for you
1. OK to include `unconfirmed` (Wikipedia-only) fixtures, labelled, or official-only?
2. Add BBL / SA20 / ILT20 fixtures to the first batch?
3. Captains' records: build captains.csv by hand for current captains, or leave the section out for now?
4. Bowler types: OK to extend the type file with sourced rows (Cricinfo/Wikipedia profile per bowler)?
