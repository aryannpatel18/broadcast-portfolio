# Plan: whole-site reorganisation (for Aryan's review, 24 Nov 2026)

Data: refresh run 24 Nov: **0 matches added; data through 2026-11-02**. Cricsheet's zips were last modified 3 Nov 2026
(checked against the live headers), so there is nothing newer to download yet.

Nothing below is built. Same Match-day Edition design system, same accuracy rules (CLAUDE.md).

## 1. Sitemap

```
/                                   Home (lead story, next packs, latest results, search)
/search?q=                          Site-wide search results (players, teams, matches, competitions)

MATCHES
/matches/upcoming                   Packs for every confirmed fixture (filters: competition, team, ?for=india)   [was /upcoming]
/matches/upcoming/:slug             Notes pack                                                                    [was /packs/:slug]
/matches/results                    Results index (filter: competition, season, team, format)
/matches/:id                        Match result page (Cricsheet id = ESPNcricinfo id), 2025 on
/matches/live                       Live notes (sample match)                                                     [was /live]
/matches/pre-match                  Pre-match notes (sample)                                                       [was /pre-match]

COMPETITIONS  (one shared hub template)
/competitions                       Index of the 8 hubs
/competitions/india-men             format tabs: Tests / ODIs / T20Is (?format=)
/competitions/india-women           format tabs: ODIs / T20Is (Tests: 3 since 2025, shown with a small-sample tag)
/competitions/australia-men         format tabs: Tests / ODIs / T20Is
/competitions/ipl | wpl | bbl | sa20 | ilt20
    sections: Overview · Teams (or Squad & opponents for national hubs) · Players · Venues · Fixtures · Results · Stats · Method
    team deep link: /competitions/ipl?team=mumbai-indians#teams                                                 [/bbl, /wpl redirect here]

PLAYERS
/players                            Search + browse (by team / competition)
/players/:id-:slug                  Profile (Cricsheet registry id + name slug)

ANALYSIS
/analysis/swingers | turning-points | captains-call | storylines                                                [old paths redirect]

/graphics   /about   /contact (button)
```

Every old URL gets a client-side redirect (`/bbl`, `/wpl`, `/upcoming?for=india`, `/packs/:slug`, `/swingers` ...), so
shared links keep working.

## 2. Page count estimate

| Page type | Count | Basis |
|---|---|---|
| Fixed pages (home, indexes, analysis, graphics, about, contact, search) | ~16 | |
| Competition hubs | 8 | India men, India women, Australia men, IPL, WPL, BBL, SA20, ILT20 |
| Notes packs (published) | ~110 now | 120 official fixtures in fixtures.csv minus 10 with TBD teams; grows each refresh |
| Match result pages | **3,039** | every match in the data dated 2025-01-01 on, all 17 competitions |
| Player profiles | **6,306** | everyone who batted or bowled in the data since 2023 (4,864 if since 2025) |
| **Total** | **~9,500** | |

Result pages by competition (2025 on): men's T20Is 1,069, women's T20Is 814, men's ODIs 218, IPL 148, women's ODIs 142,
BBL 69, CPL 70, ILT20 68, Hundred men 68 / women 67, MLC 67, SA20 64, men's Tests 63, WBBL 50, WPL 44, WCPL 15, women's Tests 3.

## 3. Shared hub template (`components/hub/*`, data `hub_<key>.json`)

One component set, one export (`scripts/export_hubs.py`) driven by a config list (competition keys, formats, team filter,
phase scheme, squad source, colours). BBL and WPL become config entries; their league-specific blocks (Power Surge,
WPL v IPL gap, Chepauk, Delhi Capitals storyline, overseas / newly capped / uncapped tables) plug in as **Stats extras**,
so all current content is kept.

- **Hero:** countdown to the next confirmed fixture (fixtures.csv), headline story (best clear fact, as on Home), quick links.
- **Teams:** league hubs = team picker as now; national hubs = "Squad & opponents" (players used since 2025, record v each opponent).
- **Players:** cards (runs+SR / wickets+econ + swing where it exists) -> link to each player's profile.
- **Venues:** cards for grounds hosting upcoming fixtures, others under More (current rules: 80% bowler-type tag).
- **Fixtures / Results:** upcoming (pack status) and the latest results (links to result pages).
- **Stats:** phase table v league, rivalries, unique-stats strip + the hub's extras. **Method** collapsed.
- New hubs (India men/women, Australia men, IPL, SA20, ILT20) need squads: from the latest XIs in the data (labelled
  "players used since 2025", not "squad"), unless an official squad list is added to data/ with a source.

## 4. Match result pages (`/matches/:id`)

| Block | T20 (incl. Hundred) | ODI | Test |
|---|---|---|---|
| Result, toss, venue, player of the match (from Cricsheet info) | yes | yes | yes |
| Scorecard summary: top 3 batters + top 3 bowlers per innings | yes | yes | yes (all 4 innings) |
| Worm (cumulative runs by over) | yes | yes | no (runs per session isn't in the data) |
| Win-chance line + turning point + top 3 swingers | **IPL, WPL, full-member T20Is only** (the competitions with a look-up) | no | no |
| Phase table | yes | yes (1-10, 11-40, 41-50) | no |
| Unique facts (records set in the match: highest score at the ground, best figures v this team, milestones from career_totals.csv) | yes | yes | yes |
| Coverage tag, sample sizes, data-through, ESPNcricinfo link | yes | yes | yes |

Other T20 leagues and associate T20Is get everything except the win-chance blocks (no calibrated look-up for them);
the page says so. Matches in `source_gaps.csv` show the scorecard with a "Cricsheet's ball data disagrees with its own
result" tag and no derived stats.

## 5. Player profiles (`/players/:id-:slug`)

- Full name (player_names.csv; scorecard name as fallback, flagged), teams, latest match.
- **By format** (Tests / ODIs / T20Is / each league separately, never added together): matches, runs, balls, SR, average,
  50s/100s; wickets, balls, economy, average, best. Each row labelled "in the data since <first season>, N innings"
  (never "career"); official career totals from career_totals.csv where we have them, shown beside it.
- Recent form: last 10 innings / bowling spells with match links.
- Key matchups: best and worst v bowlers / batters (minimum 30 balls), bowler-type split where types are known (coverage %).
- Swing (role-adjusted) where the player is in Match Swingers; captain's-call and turning-point mentions.
- Coverage tags per format (Afghanistan matches withheld; unchecked periods).

## 6. Packs: auto-publish rule (change to the current rule, needs your OK)

Today a pack is published only when listed in `published_packs.csv`. Proposed:
- **Auto-checked** badge: fixture `official` (with source URL), both teams known (no TBD), ground mapped in grounds.csv,
  pipeline + validate passed, every fact carries a coverage tag, gap-coverage exact counts dropped, milestones only from
  career_totals.csv. All of these are already enforced by the build; failing any one keeps the pack a draft with the reason shown.
- **Verified** badge: `verified = yes` in published_packs.csv (your hand check), as now.
- **Provisional** fixtures stay unpublished.
- **Conflicts with two earlier decisions** (please confirm): WPL Match 1 was to stay a draft until squads, captains,
  coverage audit and top facts were checked; the BBL Match 1 row carries "CHECK: confirm venue". Under the new rule both
  would publish as "auto-checked". Option: a `hold` column in published_packs.csv to keep specific packs back.

## 7. Navigation, search, breadcrumbs

- **Mega-menu (desktop):** Matches, Competitions, Players, Analysis, Graphics, About + Contact button; each group a panel
  with one-line descriptions (Competitions panel lists the 8 hubs with their next fixture; Players panel has the search box).
  Keyboard model as now. **Mobile:** grouped full-screen menu with the search box at the top.
- **Search:** one compact index (`public/data/search.json`: ~6.3k players, ~3k matches, ~60 teams, 8 hubs; ~400-600 KB,
  gzip ~120 KB) loaded on first focus of the search box; prefix + token match on full name, scorecard name and aliases;
  grouped results; `/` focuses search.
- **Breadcrumbs** on every page (e.g. Competitions › IPL › Mumbai Indians; Matches › Results › IPL 2026 › Match 14).

## 8. Performance

- Entity data is **not bundled**: per-match, per-player and per-pack JSON in `public/data/{matches,players,packs}/<id>.json`,
  fetched when the page opens (cached by the browser; .htaccess sets long cache headers with a version query from meta.json).
- Every route is a lazy chunk (React.lazy + Suspense); graphics templates load only on pages that use them; turning lines
  stay lazy as now.
- Hubs get one JSON each (~100-300 KB). Results index and player browse are paginated from small index files.
- Budget: initial JS < 200 KB gzip; any page's data < 300 KB; Lighthouse performance 90+ on mobile for Home, a hub, a match,
  a player.
- Exports become incremental: match pages are written only for new or changed match ids (hash in a manifest); player
  profiles rebuild each refresh (6.3k small files, est. 2-4 min).
- Size estimate on disk: matches ~3k x 20 KB = 60 MB, players ~6.3k x 8 KB = 50 MB; fine for Hostinger, never in the bundle.
- No HTML prerender for entity pages (SPA fallback via .htaccess as now); prerender only the fixed pages and hubs if you want
  link previews (optional).

## 9. Build order (each step: build -> screenshots -> your review -> commit)

1. Shared hub template + exports; BBL and WPL moved onto it (no content lost) + redirects.
2. Navigation (mega-menu, mobile menu), breadcrumbs, lazy routes, URL moves.
3. Match result pages + results index (T20 first, then ODI/Test).
4. Player profiles + search index + /players.
5. New hubs: India men, India women, Australia men, IPL, SA20, ILT20.
6. Auto-publish packs with badges (after your answer in section 6).
7. Performance pass (budgets above), full screenshot set, commit.

## 10. Decisions for you

1. Player profiles: everyone since 2023 (6,306) or since 2025 (4,864)?
2. Result pages: all 3,039 (incl. 1,069 men's / 814 women's T20Is, mostly associates), or full members + leagues only?
3. Auto-publish: OK to override the WPL Match 1 draft rule and the BBL venue CHECK, or add a `hold` column?
4. National-hub "squads": "players used since 2025" from the data, or will you supply official squad lists?
