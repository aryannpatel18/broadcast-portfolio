# Graphics package: plan (for Aryan's review, 20 Nov 2026)

Nothing built yet. Page: `/graphics`. Every graphic is a template filled from generated JSON
(`site/scripts/export_graphics.py` -> `src/data/graphics/*.json`); no number is typed. Example captions below quote
numbers already produced by the pipeline (pre-match pack, live notes, published packs) and will be regenerated, not copied.

## Shared rules for every graphic
- **Frame:** a fixed 1920x1080 stage (16:9), scaled down to fit the screen. Same "on air" tokens: studio navy, bone panel,
  one --live accent, Barlow Condensed straps, slanted strap ends, tabular figures.
- **Footer strap on every graphic (always visible, also in the PNG):** "Cricsheet ball-by-ball · data through <date> ·
  <sample> · <coverage>". Coverage is the same three-way label as the packs: clear / may be incomplete / not checked.
  Anything from Aryan's own tagging says "tagged by Aryan from video, N balls".
- **No career counts from the data on a graphic** (on-air rule). Career numbers only from `career_totals.csv`
  ("official to <date>, to verify"); everything else names its scope ("T20Is in the data since 2005", "this series").
- **Export PNG (1920x1080):** button under each graphic. Renders the stage at full size in the browser with
  `html-to-image` (fonts embedded, so the PNG matches the screen) and downloads `<template>-<slug>.png`.
  Checked by exporting each sample and opening the file; fallback if a browser mangles fonts: a headless Edge
  screenshot script (`site/scripts/export_png.mjs`) that writes the same PNGs from the command line.
- **Light/dark:** the stage always uses the on-air dark look (it's a TV graphic); the page around it follows the theme.
- **Mobile:** stage scales to width; buttons stay below it; no sideways scroll.
- **Motion:** strap wipe and number roll-up on first view (<400ms, off under reduced motion / `?static`); the PNG is
  always the final frame.

## The 10 templates
| # | Template | Data | Sample | Coverage marking | Example caption |
|---|---|---|---|---|---|
| 1 | **Matchup card** (bowler v batter) | Ball-by-ball: balls faced (no wides), runs, dismissals credited to the bowler, SR, dot %. Two lines: **T20Is** and **all T20 in the data** (T20Is + the leagues we hold), each labelled with its competitions and first year | Men: Santner v Samson (from the NZ v India pack). Women/WPL: Kapp v Mandhana (WPL line + women's all-T20 line) | pair coverage (matches between the two teams/sides); league lines "not checked" | "Santner v Samson: 4 dismissals in 43 balls in all T20 in the data (30 in T20Is)." |
| 2 | **Player form strip** | Last 10 innings (batter) or spells (bowler) in one format: score/balls or figures per match, opponent, date; totals underneath | Glenn Phillips, last 10 T20I innings to 31 Oct 2026 | team coverage for the window; India/NZ T20I window is checked from Sep 2025 | "Phillips, last 10 T20I innings: 422 runs off 242 balls." |
| 3 | **Phase comparison** | Each team's last 10 matches in the format: run rate + wickets by phase (T20 1-6/7-15/16-20, ODI 1-10/11-40/41-50), batting and bowling | India v Sri Lanka, 1st T20I pack | team coverage for the 10-match window | "Powerplay run rate, last 10 T20Is: India v Sri Lanka" (numbers from the pack) |
| 4 | **Venue card** | Matches at the ground (all spellings via grounds.csv), batting first v chasing, toss, average 1st innings, recent par, highest total/chase; source-gap matches left out | Seddon Park (T20I); Vidarbha CA Stadium, Nagpur (Test version: 1st-inns avg, 4th-inns record) | venue period vs checked lists (mostly "not checked") | "Seddon Park T20Is: batting first has won 8 of 13 results." |
| 5 | **Head-to-head card** | Results since the data starts, last 5 meetings, top run-scorer and wicket-taker in those meetings (scope stated) | India v Sri Lanka ODIs | pair coverage | "India v Sri Lanka ODIs since 2003: India 59, Sri Lanka 25, 6 other (90)." |
| 6 | **Chase meter** | Live-notes chase look-up: won/total of similar past chases, by over; the current over highlighted; method in small print | NZ v India 5th T20I, over 12 | "par" label (a count over many matches, with n) | "Teams in this spot have won 51 of 70 chases (73%)." |
| 7 | **Worm + Manhattan** | Live-notes overs: cumulative runs v par (worm); runs per over with wickets marked (Manhattan); toggle between them | NZ v India 5th T20I | match data (complete) | "India 191/8, New Zealand 195/3 in 18 overs." |
| 8 | **"Did you know" strap** | One unique-stats fact as a lower third: text, sample, scope, coverage, "to verify" until ticked | Border-Gavaskar 1st Test pack, top fact | the fact's own coverage (shown) | "Jadeja has dismissed Cummins 9 times in Tests (data since 2001), in 197 balls." |
| 9 | **Series leaders board** | Runs (balls, SR) and wickets (economy) in the series so far; top 5 each; as of a chosen date | India tour of NZ T20Is before game 5 | series coverage (clear for this series) | "Series leaders: Phillips 276 runs (SR 189), Santner 9 wickets (econ 6.73)." |
| 10 | **Video-tool slot** | Pitch map, beehive, wagon wheel from `F:\cricket-analyst` tags (`site/public/graphics/` + `graphics.json`) | Empty labelled frames until exports exist | "tagged by Aryan from video, N balls" | "Graphic from tagged video: coming." |

## Data and export work
- `export_graphics.py` builds one JSON per graphic from the existing pipeline/packs/live outputs, so each graphic has
  the same numbers as the page it came from. New computation only for: the all-T20 matchup line (men: T20I + IPL, BBL,
  SA20, CPL, MLC, ILT20, Hundred*; women: T20I + WPL, WBBL, WCPL, Hundred*), form strip, Manhattan.
  *The Hundred is 100-ball: kept OUT of the all-T20 line by default (different format); say so on the card.
- Every graphic JSON carries `dataThrough`, `sample`, `coverage`, `scope`, so the footer is generated.
- `graphics.json` registry: id, template, title, source pack/match, PNG file name.

## Page layout (/graphics)
Grid of the 10 templates (one per row on mobile). Each: title strap, the 16:9 stage, caption line, "Export PNG",
"What this uses" (data + sample + coverage in small print). Templates 1 and 8 get a small picker (men's/WPL matchup;
fact 1-8 of a published pack).

## Build order (each step reviewed)
1. Stage + footer + PNG export on two templates (Matchup card, Did you know) -> check PNGs.
2. Templates 2-7, 9.
3. Video-tool slot (empty frames) and the /graphics page.
4. Test 375px, both themes, console, PNG files opened; screenshots; commit.

## Questions for you
1. The Hundred in the "all T20" matchup line: leave out (proposed) or include with a label?
2. PNG export in the browser (proposed) or command-line only?
3. Any template you want swapped (e.g. a "milestone watch" card from career_totals.csv instead of #9)?
