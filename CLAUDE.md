# Cricket broadcast portfolio

## Goal
Portfolio site for **Aryan Patel** (former Baroda U-14 cricketer), aimed at **broadcasters (JioStar, Sony), production companies and stats teams**.
It shows that Aryan can produce on-air numbers: graphics, storylines, pre-match notes and live notes, all built from ball-by-ball data.

This is the sister of the performance site (`F:\Portfolio\cricket-portfolio`, aimed at franchises). **Never modify anything in that folder.**
Its accuracy rules were copied here (see Data rules). The look is deliberately different; the quality bar is the same.

**Accuracy is the top priority.** Aryan's earlier Cricsheet site had wrong stats.

## Status (19 Nov 2026)
- **Plan approved.** Data stage built: `refresh.py`, `data/pipeline.py`, `data/validate.py` run end to end.
  13,769 matches, 17 competitions, 11,105 players, **data through 2026-11-02**. Git repo initialised, nothing committed.
- **Sample match (confirmed by Aryan, 19 Nov 2026):** New Zealand v India, 5th T20I, Seddon Park, Hamilton, 1 Nov 2026
  (id 1539436). Used for the pre-match notes pack and live-match notes.
- **Waiting on Aryan:** check the 3 scorecards printed by validate.py on ESPNcricinfo (see CHECK_MATCHES in validate.py);
  confirm the two name fixes in `data/name_fixes.csv` (Aqib Ilyas / Aaqib Sulehri is the less certain one).
- **Site scaffold built (19 Nov 2026):** `site/` Vite 6 + React + Tailwind 4 + react-router. Header score bug ("data through"),
  theme toggle, nav, footer ticker (latest 12 matches), Home hero from `sampleMatch.json`, placeholder pages for the rest.
  Exports: `site/scripts/export_meta.py` via `data.mjs` (`npm run data`); `npm run refresh` runs refresh.py. `.htaccess` in public/.
  Dev server config in `.claude/launch.json` ("site"). Checked at desktop and 375px: no console errors, no horizontal scroll.
- **Notes generator (20 Nov 2026):** `make_packs.py` + `packs/` (sections.py, facts.py = unique stats engine, data.py);
  last step of refresh.py. Inputs: `data/fixtures.csv` (official/provisional, source per row), `grounds.csv`
  (fixture ground -> every Cricsheet spelling), `captains.csv`, `bowler_types.csv` (copied from the performance site,
  extended with sourced rows; ~58 bowlers still missing), `career_totals.csv`, `published_packs.csv`.
  Site: `/upcoming`, `/packs/:slug` (printable notes, Did you know strip). Only packs that are official AND listed in
  published_packs.csv go into `site/src/data/packs/`; the rest are drafts in `data/packs_draft/` (not bundled).
- **CAREER TOTALS RULE (Aryan, 20 Nov 2026):** Cricsheet misses matches (older ones, Afghanistan, and others), so its
  totals are too low (Gill ODI -760 runs, Rohit -363, Kohli -196: `analysis/career_check/compare.py`). Milestones come
  ONLY from `data/career_totals.csv` (official figure at its as-of date + later matches in the data, both shown).
  Any Cricsheet average/total is labelled with its period ("in the data since 2008, 302 innings"), never "career" or
  "overall". Fact scope reads "in ODIs (data since 2002)". Streak facts can be broken by missing matches: "to verify".
- **COVERAGE RULE (Aryan, 20 Nov 2026):** `analysis/coverage/audit.py` -> `data/coverage_gaps.csv`. Official match lists
  in `data/official_matches.csv` (Wikipedia, partial: India Sep 2025-Nov 2026; Australia and Sri Lanka a few tours;
  "List of <team> ... matches" pages don't exist). Numbering gaps since 2023 (all teams): ODI 58, Test 8, T20I 934 men /
  308 women. Every real gap found so far is an Afghanistan match (withheld by Cricsheet) or abandoned without a ball.
  Each fact gets coverage = clear / gap / unchecked (`packs/data.py: coverage`). Exact counts (streaks, droughts,
  "not beaten since", milestones) are DROPPED on a gap; records/averages are kept and marked "may be incomplete";
  "unchecked" is shown on the page.
- **Verify:** `analysis/verify/<slug>.md` per published pack (every milestone and fact, Cricinfo link). A pack shows
  "Verified by Aryan" only when `verified` = yes in `data/published_packs.csv`.
- **Bowler types (scope set by Aryan, 20 Nov 2026):** only teams in the 3 published packs + the next 10 India men/women
  fixtures, to 90%+ of balls. URLs must come from a search (exact URL), never built from names. 394 rows now.
  Done (90%+): ODI India 91%, ODI Sri Lanka 96%, T20I India 99%, Test Australia 91%. Still short: T20I Sri Lanka 84%,
  Test India 73%, Test New Zealand 61%, ODI women India 69% / South Africa 89%, Test women India 28% / SA 25%.
  Remaining bowlers for this scope: `analysis/coverage/outputs/type_needs_scoped.csv`.
  **All other teams (BBL, SA20, ILT20, other internationals) are left for later**; their pace v spin stays "partial".
- **Print:** checked by printing with headless Edge (`--print-to-pdf`): Test pack = 5 A4 pages.
- **Live notes page (/live, 20 Nov 2026):** `analysis/live_notes/analysis.py` -> overs.json -> `site/scripts/export_live.py`
  -> `src/data/live.json`. Scrubber, score bug, lower-third note per over, worm v par, chase look-up line.
  ON-AIR RULE (Aryan): no line may depend on an unchecked career count; use series/match context or career_totals.csv.
  Chase line wording: "Teams in this spot have won W of N chases (P%)." Headline par = full-member T20Is since 2019.
- **Graphics package (/graphics, 20 Nov 2026):** 11 templates, 15 graphics (`site/scripts/export_graphics.py` ->
  `src/data/graphics.json`; components `Stage.jsx` + `graphics.jsx`). 1920x1080 stage, footer with source, data-through,
  sample, coverage. "All T20" line = T20Is + leagues; **The Hundred left out** (said in the footer). Export PNG in the
  browser (html-to-image; fonts are self-hosted via @fontsource so they embed) + backup `node scripts/export_png.mjs`
  (headless Edge; needs `npx vite preview --port 4173` and SITE_URL=http://localhost:4173; writes site/exports/, git-ignored).
- **Match-day Edition rolled out (20 Nov 2026)** across Home, Upcoming, packs, Live, Graphics, placeholders; /preview routes removed.
- **Match Swingers (/swingers, 21 Nov 2026):** `analysis/match_swingers/` analysis.py (win chance = smoothed look-up of
  past matches before the scored month; 5-year window, IPL 3; WPL look-up = WPL+WBBL; full-member T20Is have their own
  look-up) -> roles.py (role-adjusted: bowlers v same phase mix, batters v same batting position) -> report.py /
  write_findings.py -> findings.md. Site: `scripts/export_swingers.py` -> `swingers.json` -> `pages/Swingers.jsx`
  (+ `SwingerCard` in graphics.jsx). RULES (Aryan, 21 Nov): run outs and other non-bowler dismissals, byes, leg-byes and
  penalties = "team / not credited" (shown); T20Is default to full members, all teams a toggle; WPL "indicative: 4
  seasons, smaller sample than the IPL" (Aryan, 22 Nov); "clearly positive/negative" ONLY beyond the role-adjusted 95% margin; reasons for gaps stay hypotheses.
  Lead story (21 Nov) = biggest POSITIVE gap (swing rank above runs/wickets rank), clearly positive only, from IPL, WPL
  or India players in full-member T20Is; negative verdicts never headline.
  LOOK-UP FIX (21 Nov): rare states never widen the runs window; the chase window narrows in the last 15 balls; any
  wickets / wider balls-left only as fallbacks; unwinnable chases = 0; every table row made monotone in runs (PAV).
- **Turning points (/turning-points, 21 Nov 2026):** `scripts/export_turning.py` -> `turning.json` + lazy
  `turning_lines.json`; biggest ball per match (IPL, WPL, full-member T20Is, 2023-26); `TurningPoint` graphic;
  adds `h2h.last_turning` to packs (T20 only) and `meta.turning` to live.json. Names: `analysis/names/add_wiki_names.py`
  (Wikipedia team T20I lists, unique initial+surname match); 14 still unsure (listed there).
- **TURNING POINTS v3 (Aryan, 1 Dec 2026):** `analysis/turning_points/moments.py` (+ `wbbl_lookup.py`) -> `site/scripts/turning_common.py`
  (all text) -> `export_turning.py` (turning.json = featured rows only; every match in `public/data/turning/index.json` + one win line
  per match `public/data/turning/<id>.json`). Moment = wicket / 15+ over / tight over <=4 / 2+ boundaries in an over, either innings,
  batting side 25-75% before, not the 1st innings' last over nor the chase's last 2 overs. Ranked by its OWN swing (just before v just
  after), 10+ pts, and must last (12 legal balls later no more than half given back); both numbers shown. "The finish" = biggest ball
  of the chase's last 2 overs when 10-90% entering them (own box, never the turning point); no moment = "decided early" (first ball
  after which the chance stays outside 10-90%). Major = IPL, WPL (indicative), BBL, WBBL, T20Is between full members; associate
  T20Is under "All matches". Lead = biggest of 2026 for India/Australia/England men, IPL, WPL, BBL; ranked top 10 below; tabs per
  competition; per-phase leaders (BBL Power Surge = own phase from bbl_powerplays.csv; WBBL surge not in the data -> middle).
  BBL look-up = analysis/bbl_preview/swingers.py; WBBL look-up built the same way (calibration in findings.md).
- **Captain's Call (/captains-call, 21 Nov 2026):** `analysis/captains_call/` analysis.py (options per over from the
  XI, league-relative phase records + batter v bowler/type + bowler v batting hand, shrunk; expected over -> win chance via
  the Match Swingers look-up; last over valued properly) -> calls.py -> write_findings.py. Site: `scripts/export_captains.py`
  -> `captains.json` + `captains/<id>.json` (lazy, compact) -> `pages/Captains.jsx` + `CaptainsCall` graphic.
  RULES (Aryan, 21 Nov): data's call only with 60+ balls in the phase (else "little data in this phase"); shown only if
  gap > margin AND >= 2 pts, else "close call: either choice is reasonable"; agreement per team; EXPECTED VALUES ONLY on
  every output. Batting hand: `data/batting_hand.csv` from the hackathon players file (`data/external/`, copied read-only)
  via `analysis/names/batting_hand.py` (namelib rules executed from source, nothing written to cricket-portfolio).
- **BBL|16 (/bbl, 21 Nov 2026):** `analysis/bbl_preview/` analysis.py -> swingers.py -> extra.py (squad status from
  `data/bbl16_squads.csv`, cricket.com.au full squads; Chepauk venue + squad players there) -> write_findings.py.
  `packs/bbl.py` BBL phases (PP 1-4, Power Surge from Cricsheet JSON powerplays, middle, death 17-20); refresh.py downloads
  `bbl_json` into data/raw_json/bbl and builds `processed/bbl_powerplays.csv`. Site: `scripts/export_bbl.py` -> `bbl.json`
  -> `pages/Bbl.jsx` + `PowerSurgeCard`, `TeamCard` graphics. RULES (Aryan): players-to-watch only from current squads
  (others "not in a current squad"); death bowlers 60+ balls; Match 1 pack published (Chepauk).
- **WPL 2027 (/wpl, 22 Nov 2026):** `analysis/wpl_preview/` squads.py (official 2027 squads PDF -> `data/wpl27_squads.csv`,
  text in `data/external/wpl27_squads_pdf.txt`) -> analysis.py (reads Match Swingers roles.csv: rerun that first) ->
  write_findings.py. Site: `scripts/export_wpl.py` -> `wpl.json` -> `pages/Wpl.jsx` + `PhaseGapCard` graphic; `TeamCard` takes
  `comp`/`P` (phases)/`foot`. Match 1 RCB v MI, Kotambi Stadium, Vadodara (ground confirmed by Aryan, 22 Nov), 14 Jan 2027.
  RULES (Aryan): WPL v men's IPL only side by side, never one stat; swing "indicative"; Match 1 pack stays a DRAFT (not in
  published_packs.csv) until squads, captains, coverage audit and top facts are checked. RCB "Bangalore" -> "Bengaluru"
  rename for the WPL in competitions.py. WPL names: `analysis/names/add_wpl_names.py`.
- **Stat Storylines (/storylines, 22 Nov 2026):** `analysis/storylines/analysis.py` reads ONLY the generated site JSON (+ deliveries
  for matchup dismissals) -> outputs/stories.json + findings.md. `scripts/export_storylines.py` (in data.mjs, before
  export_display) reruns it each refresh -> `storylines.json`. 11 stories (approved order; Smith v Jadeja #11), audience tag
  australia/india/wpl, filter `/storylines?for=...`. Milestones read from the CURRENT pack each refresh, show "as of", hidden once
  passed or gone. "To verify" stories keep the tag until every line is ticked in `analysis/verify/storylines.md` (rewritten
  each refresh, ticks kept; scorecard = espncricinfo.com/ci/engine/match/<id>.html).
- **Site reorganisation (24 Nov 2026, plan approved: `docs/site-ia-plan.md`).** Stage 1 done: URLs moved (`/matches/upcoming[/:slug]`,
  `/matches/live`, `/competitions/{bbl,wpl}`, `/analysis/{swingers,turning-points,captains-call,storylines}`; old URLs redirect via
  `REDIRECTS` in `lib/pages.js`), mega-menu (`NavV2.jsx`, groups + blurbs from pages.js; groups/pages marked `soon` hidden),
  breadcrumbs (`Crumbs.jsx`, `useCrumb()` for dynamic pages), every route a lazy chunk, Home no longer bundles packs
  (`home.json` carries the lead pack's parts). Decisions (Aryan): players since 2023, full members + major leagues; results =
  full members + leagues + associates only v a full member; national hubs = "players used since 2025" (official squads override).
- **Stage 2 (hubs):** `scripts/export_hubs.py` (config HUBS) -> `public/data/hubs/<key>.json` (fetched, not bundled) +
  `src/data/hubs.json` index. One template: `pages/Hub.jsx` (`HubTemplate`, `useHub`); sections Overview, Teams, Players,
  Venues, Fixtures, Results, Stats, Method. National hubs (India men/women, Australia men) by format since 2025; leagues
  (IPL, SA20, ILT20) computed; BBL and WPL are instances that pass their own hero + sections as slots (bbl.json/wpl.json).
  Venue cards on national hubs = that format's home fixtures only.
- **Stage 3 (results):** `scripts/export_matches.py` -> `public/data/matches/<id>.json` + `index.json` (incremental: `_manifest.json`
  hashes; bump VERSION to rewrite all). Scope: 2025 on, all our leagues, internationals with a full member (12 ICC full
  members in FULL). Win chance / turning point / swingers only for IPL, WPL, full-member T20Is. Ground-record facts need 5+
  earlier matches at the ground. Pages: `/matches/results` (filters comp/season/team, 40 a page), `/matches/:id` (Match.jsx).
- **Stage 4 (players + search):** `scripts/export_players.py` -> `public/data/players/<id>.json` (1,863: batted/bowled since 2023
  for a full-member team or in our leagues) + `public/data/search.json` (players, teams, matches, competitions). Rows per
  competition, "since <season>", coverage tag; official totals from career_totals.csv beside them; matchups per format family
  (T20 = T20Is + leagues labelled, Hundred out; ODI; Test), 30+ balls. UI: `/players` + `/search` (Search.jsx), `/players/:id`
  (Player.jsx), `SearchBox` in the nav ("/" focuses) and mobile menu (`lib/search.js`, index loaded on first use).
- **PACKS AUTO-PUBLISH (Aryan, 24 Nov 2026):** `make_packs.py auto_checks()`: official + source URL + teams known + ground in
  grounds.csv + no CHECK note + coverage tag on every fact + no exact count on a gap + milestones from career_totals.csv.
  Pass -> published, badge "auto-checked"; `verified` = yes -> "verified"; `hold` = yes in published_packs.csv keeps it back.
  Provisional fixtures never publish. make_packs runs WITHOUT `-I` (imports the local packs/ module).
- **Recently added (24 Nov 2026):** refresh.py also downloads Cricsheet's `recently_added_30_csv2.zip`; matches are sorted into
  our competitions (internationals by gender + match type; leagues by event name from each competition's own files),
  deduped by match id, others listed as skipped.
- **Declutter (24 Nov 2026, `docs/declutter-brief.md`, rolled out site-wide):** slim sticky bar (wordmark hidden on Home;
  masthead + ticker ONLY on Home; "data through" in the footer); coverage = ONE dot per fact (`components/Dot.jsx`:
  green Checked = clear and not to verify; amber Check before air = gap, or clear + to verify; grey Not checked), `Cov` now
  renders a dot; one "How to read" `Legend` per page; caveats behind (i) (`Fact`, `Note`, `Caveat`, print open); no badges in
  lists/cards (pack status once, in its header: "Checked automatically" / "Verified by hand"); one black panel per section;
  max 3 cards a row; body text max 65ch. CAREER-PERIOD RULE (Aryan): fact text keeps a short grey "since <year>" right after
  the scope (`lib/facts.js splitFact`), innings counts etc. behind (i). Short headlines (~8 words) from the fact text by kind
  (`headlineOf`), full sentence underneath, wherever a fact is a headline. Template: label, headline, one sentence, content.
- **Polish (24 Nov 2026):** Upcoming by tournament (tabs in `?for=`, only tabs with fixtures; "All" = next fixture per
  tournament, then series cards) via `components/Series.jsx` (also every hub's Fixtures; provisional rows marked).
  Packs index carries `venue` (short) + `venueFull`; pack heading = "T1 v T2, match" + "short ground · dates" (full name
  behind (i), printed). `fmtDate` uses non-breaking spaces (dates never wrap); `fmtRange`. Match charts have labelled axes;
  win-line over ticks come from the export (`win.ticks`, every delivery counted). Match pages link "What the notes said
  before the match" when a published pack's fixture became that match (`pack` in the match JSON).
- **DATA GAP GUARD + recent results (25 Nov 2026, Aryan):** Cricsheet stopped at 2 Nov. `data/update_recent.py` ->
  `data/recent_results.csv` (Wikipedia raw text; key = Cricinfo match id = Cricsheet id; `check` empty = margin agrees with the
  totals and, for internationals, with the season page; failing rows are never used). `packs/recent.py`: rows drop out by
  themselves once Cricsheet has the match; `gap()` per team AND competition. With a gap: facts the missing matches could change are
  dropped, milestones hidden unless `career_totals.csv gap_checked_to` covers it, banner (`components/DataGap.jsx`,
  `datagap.json` from export_gap.py) on packs, Home, Next up, hubs, players; notes on form / h2h / venue / matchups. Form, h2h,
  series score, result streaks and results pages ("Scorecard summary; ball-by-ball data pending") use the supplement; balls never.
  Wikipedia prints only each innings' top batter/bowler, so milestones are NEVER totals + those scores: `data/update_career.py`
  re-reads the infobox and moves a row only if its match count includes every match since. Both run in refresh.py.
- **Series graphics sets + Home hero (25 Nov 2026):** `data/star_players.csv` (proposed by `analysis/star_players/propose.py`,
  approved by Aryan; re-runs keep answers) + `data/featured_series.csv` (priority: 1 = Home hero and first tab) ->
  `scripts/export_series.py` -> `series.json` (before export_home; display names applied) -> Graphics tabs (`?series=`), Home.
  A series drops out after its last fixture; add a row + approved stars for a new one. Rules: approved stars only; packs' minimum
  balls; leagues = all T20, one gender, no Hundred; gap guard hides form cards / matchups (listed under "Held back");
  "limited availability" (in Australia's latest Test squad, matched by player id) never in a team lead or the star matchup.
  12-column grids use gap-x-3 on mobile (11 x 32px is wider than a phone).
- **Studio Sheet redesign (8 Dec 2026, Aryan approved a 6-pass plan).** Pass 1 done: no "checked automatically" / "verified by
  hand" labels anywhere (pack `badge` field removed from make_packs + export_prematch); `Dot` renders ONLY the amber "Check before
  air" flag (ok/no render nothing); no "How to read" legend. The 24-hour pitch appears on Contact and in About's call-to-action only.
- **Passes 2-5 + story-first (8 Dec 2026):** "Studio Sheet" REPLACES the Match-day Edition look below. Type: Anton (`.big`,
  headline numbers), Inter Tight (UI, headings, tables; `.num` = tabular), Source Serif 4 only for long prose (`.prose-serif`);
  Playfair/Oswald/JetBrains removed. Tokens in index.css: light #F7F7F5 page / white cards, accent red #C8102E, data blue #2459D6;
  dark #07090F / #10141F cards, gold #E8B04B, blue #4C8DFF; neutral partner `--acc-2` (validated with the dataviz script).
  `.data-panel`/`.card` = card with hairline + 3px top bar; only the 16:9 stage is dark (`.monitor` frame). Components:
  `components/stats.jsx` (StatTable for EVERY table, StatCard, CompareBars, GroupBars, LowerThird, WinLine + sideLine, StoryArc),
  `components/arcs.jsx` (story blocks). Data: `scripts/export_stories.py` -> `stories.json` (in data.mjs after export_storylines):
  Home hero = Turning Points lead; stories = Swingers lead, Captain's Call lead, Turning Points #1 of the top 10; analysis pages
  (Swingers, Turning, Captains, Storylines) open with The question / What the data shows / The moment / Use it on air.
- **Layout system + Home rebuild + Matchups (8 Dec 2026):** `.wrap` (1200 content, 20/32px sides), `.page`, `.sec` (56/96px),
  `.card-pad`, `.eyebrow`/`.page-title`/`.page-intro`, `.fit .big` (numbers scale to their card), `Strip` with arrows.
  `data/marquee_players.csv` (41 curated names -> ids) drives big moments, matchups and Home examples first.
  `site/scripts/h2h_common.py` = ONE verdict rule for every H2H (series + matchups). `export_matchups.py` ->
  `public/data/matchups.json` -> `/analysis/matchups` + Home tabs (Ind-Aus, Ind-Eng, Ind-Pak, Ashes, IPL, WPL, BBL; min balls
  T20 30 / ODI 40 / Test 60; current top-7 batters and full-workload bowlers; honest "short" note under 4). Home = intro + 3 proof
  stats + featured H2H, matchups, big moments (12 max, marquee, capped per competition), 3 stories, upcoming packs, contact.
- **Showcase + face-off cards + contact pill (9 Dec 2026):** Home hero = `components/Showcase.jsx` carousel of 4 studio graphics
  (stories.json `showcase`: FaceOff H2H, TurningPoint moment, SwingerCard, PackPreview of the BBL opener), small name line, one-line
  proof strip. Matchup lists use `components/MatchupCard.jsx` (face-off card + `MatchupModal` with the full H2HCard). Contact band
  removed: `ContactBand.jsx` = floating pill + popup on every page. Matchups use matches since 2022. Big moments are titled by the
  player who MADE them (batter for runs, bowler for a wicket/tight over), marquee makers only. Full names: `packs/display.py`
  adds Cricsheet register full names (data/external/cricsheet_register_names.csv) for initials-only scorecard names.
  TURNING POINTS rule 7 (moments.py): first-innings moments starting 8+ down, or reading <2% / >98%, are not scored (thin look-up).
- **Story hero (9 Dec 2026, Aryan):** Home hero = `components/HeroStories.jsx`, 4 full-screen stories (stories.json `heroStories`:
  Turning Point, Big moment, Match Swingers, Captain's Call; different marquee players), 8 s auto-advance. The 16:9 showcase moved
  to "Broadcast graphics" after Big moments; under 640px it shows stacked native cards. Team colours: `data/team_colours.csv`
  now has "intl" (12 national sides) and "ipl" rows; `h2h_common.colour_pair` (clash -> second team's secondary). Every matchup
  uses matches since 2022 (series sets too). Name overrides for players missing from the register: `data/name_overrides.csv`.
  Contact pill fades out while a control sits under it.
- **Hero v3 + menu + footer (8 Dec 2026, Aryan):** hero stories = most recent marquee stories where the player's side WON
  (export_stories `won_for`, windows 90/180/365/730 days; Captain's Call needed 730: Apr 2025); Big moments strip winning side,
  newest first. Menu = `MENU` in lib/pages.js (Analysis, Broadcast, Competitions, Matches, Players, My work, About; items may have
  `href` + `tag`), rendered by NavV2 and the footer site map (Layout.jsx: about line, Work with me, site map, Cricsheet + data date).
- **WIN-CHANCE SHRINKAGE (Aryan, 8 Dec 2026):** `lookup()` in match_swingers/analysis.py pulls each figure toward a broad
  reading of the same state (runs +-15, same wickets/balls) with K_BROAD=30 past matches' weight, and that toward the comp
  average (K_BASE=10); WIN_SHRINK=0 = old look-up. Audit: `analysis/win_model/audit.py <before_dir>` -> findings.md (thin
  states, calibration before/after). Every eval run writes `eval_<comp>.parquet`. Rerun order: analysis.py, bbl_preview/swingers.py,
  turning_points/wbbl_lookup.py, roles/report/write_findings, moments.py, captains_call (analysis, calls), wpl_preview, `npm run data`.
- **Live notes v2 (8 Dec 2026):** `analysis/live_notes/analysis.py <id> <comp>` (any T20; typed cards: stats, matchup,
  milestone, partnership, projected, chase; ball chips) driven by `scripts/export_live.py` (MATCHES list, win chance from
  public/data/turning/<id>.json p[n_del], turning card) -> public/data/live/<id>.json + live.json (sample) + liveIndex.json
  (picker, `home` = Home mini replay). Runs after export_turning. Page: replay 1x/2x/4x, timeline markers; Home `LiveMini`.
- **Refresh to 16 Dec 2026 + Home changes (17 Dec 2026, branch `redesign-navy-gold`):** after `refresh.py`, rerun the win-chance models (order in
  WIN-CHANCE SHRINKAGE above, then bbl_preview analysis/extra/write_findings and wpl_preview analysis/write_findings), then
  `refresh.py --offline`. BBL preview "last season" = last FINISHED season. `export_matches.py` hashes the win-chance figures, so
  re-scored matches are rewritten. Initials badges removed; names in the Home carousels link to profiles (`PlayerName.jsx`,
  `export_player_links.py` -> playerLinks.json, runs last). Hero = new turning points since HERO_FROM (15+ pts, winning side, no marquee
  filter, 3 at most) + the fixed Bumrah Captain's Call (HERO_CALL) in export_stories.py: move HERO_FROM on at the next refresh.
  Runs in a hero headline are the batter's own (`own_share`). `/analysis/turning-points?match=<id>` opens that match.
  Home order: hero, Live notes, Big moments, Best matchups, Broadcast graphics, Stat packs.
- **Next:** pages one at a time, each analysis -> findings -> review first. Suggested order: Pre-match notes, Live notes,
  Graphics package, Storylines, WPL, About/Contact.

## Folder structure
```
refresh.py              one command: download -> pipeline -> validate -> export; prints what's new
data/
  .venv/                Python 3.12 venv (pandas, pyarrow, requests)
  competitions.py       one list: competition key, Cricsheet zip, gender, format, season rule, team renames
  raw/<comp>/           extracted Cricsheet csv2 files (<id>.csv + <id>_info.csv); git-ignored
  zips/                 downloaded zips + cache.json (ETag/Last-Modified); git-ignored
  manifest.json         match ids + latest date per competition from the last refresh (for "what's new")
  pipeline.py           raw -> processed; every accuracy rule commented [RULE n]; hard checks fail the build
  validate.py           cross-checks every limited-overs result + prints the 3 check scorecards
  check_names.py        lists ball-file names with no registry id (to fill name_fixes.csv)
  name_fixes.csv        reviewed spelling fixes: ball-file name -> registry name, with evidence
  over_exceptions.csv   reviewed source overs with 2+ extra legal balls (kept as recorded)
  source_gaps_reviewed.csv  reviewed matches where Cricsheet's ball data disagrees with its own result
  processed/            matches, deliveries_<comp>, super_overs, players (.parquet); summary.json;
                        source_gaps.csv, unresolved_names.csv, validate_output.txt; git-ignored
analysis/<piece>/       analysis.py, findings.md, outputs/*.csv (one folder per storyline / notes pack)
site/                   React + Vite + Tailwind v4 (static)
  scripts/              export_*.py -> src/data/*.json; data.mjs runs them all
  src/data/             generated JSON; never edit by hand (meta.json holds "data through")
  public/graphics/      graphics exported from F:\cricket-analyst (see Graphics slot)
  public/.htaccess      Hostinger: SPA fallback, caching, 404
```

## Commands (`npm run refresh` comes with the site)
- `data\.venv\Scripts\python refresh.py` (or `npm run refresh` in `site/`) from the project root: downloads the latest zips,
  rebuilds processed data, runs validate.py (stops on any failed check), re-exports the site JSON, then prints per competition:
  matches added, new match list, latest match date, and the overall "data through" date. It never builds or deploys the site.
- `refresh.py --offline`: skip the download, rebuild from what's in `data/raw/`.
- `site/`: `npm run dev` (http://localhost:5173), `npm run build` (vite build + prerender one HTML per route), output `site/dist/` -> Hostinger `public_html/`.

## Data source
Cricsheet csv2 ("Ashwin" format) zips from https://cricsheet.org/downloads/ (`<base>_csv2.zip`; `_male`/`_female` variants).
Competitions: IPL `ipl`, WPL `wpl`, T20Is `t20s_male` / `t20s_female`, ODIs `odis_male` / `odis_female`, Tests `tests_male` / `tests_female`,
BBL `bbl`, WBBL `wbb`, SA20 `sat`, The Hundred `hnd_male` / `hnd_female`, CPL `cpl`, WCPL `wcl`, MLC `mlc`, ILT20 `ilt`.
- Cricsheet withholds Afghanistan matches (and the APL). Say so on the site wherever international totals appear.
- Cricsheet coverage of older matches is incomplete, so **career totals are "in Cricsheet data", never "career"**, unless checked against an official record.
  Milestone notes must say this.
- Downloaded files are untrusted: extract each zip into its own fresh folder; run Python that reads them with `-I`.

## Data rules (copied from cricket-portfolio/data/pipeline.py, extended for all formats)
- **[RULE 1] Balls faced:** no-balls count as balls faced; wides don't (Law 17, ESPNcricinfo).
- **[RULE 2] Batter runs:** `runs_off_bat` only. Wides, byes, leg-byes, no-ball penalty and penalty runs are never batter runs.
- **[RULE 3] Bowler runs conceded:** off the bat + all wide runs + the no-ball penalty. Byes, leg-byes and penalty runs are not the bowler's.
- **[RULE 4] Legal balls only** for overs and economy. Real 7-ball overs (umpire miscounts) are warned about, not "fixed"; 8+ legal balls = parsing bug, build fails.
- **[RULE 5] Super overs excluded** by default (kept in `super_overs.parquet`). In limited-overs matches they are innings > 2.
  **Not in Tests or other multi-day matches**, which have innings 3 and 4: the super-over flag is `innings > 2 AND match_type not in (Test, MDM)`.
- **[RULE 6] Wickets:** run outs, retired hurt/out/not out, obstructing the field, timed out and handled the ball are not bowler wickets.
  Retired hurt and retired not out are not wickets at all.
- **[RULE 7] One player ID everywhere:** players keyed on the Cricsheet registry id across seasons **and competitions**; display name = latest name used.
- **Ball strings** are read as text ("0.10" is the 10th delivery, not 0.1).
- **Totals check:** runs_off_bat + all extras = total runs on every ball; at most 10 wickets per innings. The build fails, it doesn't write bad data.
- **Never mix** men's and women's numbers, or formats (T20 / ODI / Test), in one stat. Franchise leagues and T20Is can be combined only when labelled.
- **Competition is part of every team key.** Same-named teams in different leagues are different teams. Franchise renames per league in `competitions.py`.
- **Seasons:** single-year leagues (IPL, WPL, Hundred, MLC, CPL) use match year; cross-year leagues (BBL, WBBL, SA20, ILT20) and internationals keep Cricsheet's label (e.g. 2025/26).
- **Phases:** T20 = powerplay 1-6, middle 7-15, death 16-20. ODI = 1-10, 11-40, 41-50. The Hundred: Cricsheet stores it as
  20 "overs" of 5 balls (`balls_per_over` = 5 in the info file), so phases are sets 1-5 (powerplay, first 25 balls), 6-15, 16-20 (last 25).
  Overs are displayed as sets.balls with the match's own balls_per_over. Tests have no phases.
- **Chase targets** come from the match info (`target_runs`, `target_overs`), so D/L and reduced-overs matches are right.
- **[RULE 7] in practice:** names are matched to ids **within each match's registry** (the old pipeline used one global
  name->id map, which breaks when two players share a scorecard name across competitions). A few ball files spell a player
  differently from the registry: reviewed fixes live in `name_fixes.csv`. Names still unmatched get a provisional id
  `unreg:<comp>:<name>` (never a guessed identity), are listed in `processed/unresolved_names.csv` and printed each refresh
  (now: 7 associate women's T20I players).
- **Hard checks (pipeline.py):** extras components = extras; super-over innings found = those listed in the info file;
  at most one extra legal ball per over (2+ only if in `over_exceptions.csv`); at most 10 wickets per innings; no missing ids;
  no match id in two competitions.
- **Cross-checks (validate.py)** on every limited-overs match: target = innings-1 total + 1 (full-length chases without D/L),
  run margins, wicket margins. 346 reduced chases have no D/L method in Cricsheet, so their target isn't checked.
  18 matches disagree because of Cricsheet's own ball data (reviewed, `source_gaps_reviewed.csv`). Every mismatch goes to
  `processed/source_gaps.csv`; **exports leave those matches out of team-total and result stats.** A refresh stops if a
  check match mismatches or more than 10 new mismatches appear at once.
- **Validated** against ESPNcricinfo (by Aryan, pending): NZ v India 5th T20I 1 Nov 2026 (1539436), IPL 2026 final
  GT v RCB (1535465), SA v Aus 3rd Test Cape Town Oct 2026 (1525661). validate.py prints them with Cricinfo links.
  ESPNcricinfo blocks automated access (403): Aryan checks by hand. Don't try to get around it.

## Working rules
- **Every number on the site comes from data**, via the export scripts and generated JSON. Never type a stat by hand, including in copy.
  Text that quotes a number is generated from the JSON (template strings), so it changes when the data does.
- **"Data through <latest match date>"** is shown on every page (footer and Home), from `src/data/meta.json`.
- **Sample sizes next to every number.** Small samples are flagged.
- **Check claims against the data before writing them.**
- **Each piece:** analysis -> findings.md -> **stop for Aryan's review** -> then build the page. Same for design: brief first, then build.
- **After site changes:** test at 375px, the console and reduced motion; send desktop and mobile screenshots.
- **No broadcaster footage, stills, logos or score-bug look-alikes of a real channel** on the public site.

## Graphics slot (from F:\cricket-analyst)
- Pitch maps, beehives and wagon wheels exported from Aryan's tagging tool go in `site/public/graphics/<slug>.(svg|png)` with an entry in
  `site/src/data/graphics.json` (title, match, date, balls tagged, source = "tagged by Aryan from video", alt text).
- **Plots only:** drawn from the tags, never a video frame or thumbnail (the source videos are broadcast footage).
- Line/length/shot data is Aryan's own tagging, not Cricsheet: labelled as such, with the number of balls tagged.
- Until exports exist, the slot shows an empty labelled frame ("Graphic from tagged video: coming"), never a fake plot.

## Design: "Match-day Edition" (brief v2 approved by Aryan, 20 Nov 2026: `docs/design-brief-v2.md` is the spec)
Replaces the first "on air" brief (`docs/design-brief.md`, kept for history).
- Page = sports-newspaper: masthead (Playfair Display 900 name, double rules, "Broadcast stats & graphics · former Baroda
  U-14 cricketer", Contact link, "Data through"), ticker under the masthead, nav, generated headlines, Oswald kickers,
  Source Serif 4 body, JetBrains Mono tabular numbers. Strict 12-column grid (max 1200px), spacing 4/8/12/16/24/32/48/64.
- Data components: black panels with a clipped corner and teal edge (`.data-panel .cut`), bar readouts, quick motion
  (<400ms; off under reduced motion or `?static`).
- Light (default) = paper #F6F1E7, ink #141414, red #C8102E for the ONE key number per story. Dark = studio #05070D,
  gold #E8B04B. Tokens in `src/index.css`; `?theme=light|dark` overrides for screenshots.
- 16:9 graphics always use the studio look in both themes: near-black gradient, Anton, gold key numbers, team colours
  only as stripes (`Stage.jsx`, `graphics.jsx`).
- Coverage shown with ONE small tag (`components/Cov.jsx`): clear / may be incomplete / not checked.
- Banned: gradient blobs on the page, glassmorphism, emoji, icon-in-circle grids, purple, drop shadows, generic copy,
  any real channel's look. **Exception (Aryan, 23 Nov 2026):** purple is allowed for team identity only (Hobart Hurricanes,
  UP Warriorz) as stripes and chips.
- **Team colours:** `data/team_colours.csv` (BBL + WPL; confirmed by Aryan 23 Nov 2026), used ONLY as stripes and chips
  (`components/hub.jsx` Stripe/TeamChip), never as page or panel colours.
- **Navigation (23 Nov 2026):** grouped, sticky (`components/NavV2.jsx`, groups from `lib/pages.js`): Match Centre, Leagues
  (BBL|16, WPL 2027, India home season = `/upcoming?for=india`), Analysis, Graphics, About, Contact button. Keyboard:
  Enter/Space/ArrowDown open, arrows move, Esc closes. Mobile: full-screen grouped menu. Plan: `docs/nav-hubs-plan.md`.
- **Season hubs (/bbl, /wpl):** shared `components/hub.jsx`; sections Overview, Teams, Players, Venues, Fixtures, Stats,
  Method (sticky sub-nav). Paragraphs 1-2 lines, detail in "More" (`<details>`); Method collapsed. Data via
  `site/scripts/hub_common.py` (plain player numbers, key players = 2 batters + 2 bowlers by main skill, ranked by swing else
  runs/wickets; venue cards with renamed grounds merged via grounds.csv; fixtures with pack status; colours). Wankhede has no
  WPL match: its cards are women's T20Is and men's IPL, labelled. Venue cards: full cards only for grounds hosting this
  season's fixtures, others under "More"; "may be incomplete" only under 80% bowler-type coverage (footnote). WPL 2027:
  all 22 fixtures from the official schedule PDF (read with pdftotext; text in data/external/wpl27_schedule_pdf.txt). Women's bowler types not in the data: spin share blank.
- Home (`pages/Home.jsx`, data `home.json` from `scripts/export_home.py`): lead = next published pack that has a fact
  with coverage "clear" (headline from its best clear fact; flagged facts below with their tag), matchup card with every
  dismissal and SR v this bowler v all bowlers of that style, live-notes sample with run rate v par.
- Screenshots: `site/scripts/shots.ps1` (6 pages x 375/768/1440 x both themes -> site/exports/shots/).

## Display names (20 Nov 2026)
- **known_as (26 Nov 2026):** `player_names.csv` known_as + known_as_source (blank = full_name). Everything shown uses it; the formal
  name is behind (i) on profiles (`formal`) and searchable. New known_as values reach already displayed files on the next
  export_display (`display.stamp()`). `node scripts/test_png_download.mjs` = real Export PNG download test (needs preview on 4173).
- Home "Next notes packs" = next published pack of each featured series.
- `packs/display.py` runs last (`scripts/export_display.py` in `npm run data`): every generated string gets full player
  names from `data/player_names.csv` (sourced: Cricinfo profile URL per row; scorecard name is the fallback) and short
  ground names from `data/grounds.csv` `short_name` (full name kept in `fixture.venue_full` and "Matched on" notes).
  Files are marked `_display` and never processed twice; make_packs.py rebuilds packs fresh each refresh.
- `analysis/names/needed.py` lists every player named in published packs + graphics and whether a full name exists.
  All sourced (Z Khan = Zaheer Khan added 20 Nov). "Kuldeep" is a different player (Portugal T20Is 2022-23): the
  needed.py hit was a false match inside "Kuldeep Singh Yadav"; Kuldeep Yadav already has his own scorecard name.
  Display replacement is text-only, so scorecard names shared by two registry players (A Mishra, RK Singh, Rashid
  Khan, Abdul Samad, Arshad Khan, Mohsin Khan) are NOT expanded; they show as scorecard names.
