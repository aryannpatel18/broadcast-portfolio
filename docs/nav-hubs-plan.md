# Plan: grouped navigation + season hubs (/bbl, /wpl)

Status: **approved and rolled out 23 Nov 2026** (preview route removed). Fixes from review: colours confirmed; team graphic behind a button; 4 key players (2 bat, 2 bowl; swing else runs/wickets); cards show runs+SR or wickets+economy + swing; no "current page" link; smaller mobile masthead.
Same Match-day Edition system (docs/design-brief-v2.md): Oswald labels, Playfair headlines, black cut-corner data panels,
paper/studio themes, red/gold for the ONE key number. No new colours except team colours as stripes and chips.

## 1. Top navigation

| Group | Pages (one-line description from `lib/pages.js`) |
|---|---|
| Match Centre | Upcoming packs, Pre-match notes, Live notes |
| Leagues | BBL\|16, WPL 2027, India home season (`/upcoming?for=india`, Upcoming filtered) |
| Analysis | Match Swingers, Turning Points, Captain's Call, Stat Storylines |
| Graphics | Graphics package (single link, no dropdown) |
| About | single link |
| Contact | highlighted button, right-hand end |

- **Desktop:** one row under the masthead; each group is a button opening a dropdown panel (black data panel, cut corner)
  listing its pages with the one-line blurb. Opens on click and on hover; closes on Esc, outside click or route change.
- **Sticky:** the nav row sticks to the top on scroll (masthead and ticker scroll away). Group of the current page shows
  the red/gold underline; the current page in its dropdown is marked.
- **Keyboard:** groups are buttons with `aria-expanded`/`aria-controls`; Enter/Space/ArrowDown opens and focuses the first
  link; Arrow Up/Down moves between links; Esc closes and returns focus; Tab moves on normally.
- **Mobile (< 768px):** the row becomes "Menu" + Contact. Menu opens a full-screen sheet with the same groups as headed
  lists (blurbs included), close button, Esc, focus trapped while open, body scroll locked.
- `lib/pages.js` gets a `group` field; the nav is built from it, so routes and the Home index stay one list.
- India home season needs an `?for=india` filter on /upcoming (small change, part of roll-out).

## 2. Season hubs (/bbl and /wpl share one structure: `components/hub/*`)

1. **Hero:** countdown to Match 1 (date from `data/fixtures.csv`, counted in the viewer's clock), headline story with its
   key number, quick links (Teams, Players, Match 1 pack, Fixtures).
2. **Sticky sub-nav:** Overview · Teams · Players · Venues · Fixtures · Stats · Method (anchor links; current section
   highlighted as you scroll; scrolls sideways on mobile).
3. **Teams:** chip picker (each chip carries a team-colour stripe). Section: colour stripe on the left edge, 2-line summary,
   key players (top 3 squad players by role-adjusted swing / death / boundary denial), phase numbers v league (bar readout),
   record lines, team-card graphic with Export PNG; full squad behind "More".
4. **Players:** cards (name, team chip, role, 3 key numbers, verdict tag). 8 cards per tab (Batters / Bowlers / Death /
   Boundary denial); full tables behind "See all".
5. **Venues:** one card per ground: matches, par (avg first innings), batting first v chasing, pace/spin share where bowler
   types are known (coverage tag otherwise). BBL adds Chepauk; WPL Kotambi and Wankhede (Wankhede: WPL matches in the data
   if any, otherwise men's T20 record labelled as such).
6. **Fixtures:** every confirmed fixture in `fixtures.csv` for the season; each links to its pack if published, "draft:
   coming" otherwise.
7. **Stats:** BBL Power Surge / WPL v IPL gap lead graphic, derbies/rivalries, unique stats strip.
8. **Method:** collapsed `<details>` by default.

Copy rule: every paragraph 1-2 lines; detail in "More" (`<details>`). No two full tables in a row.

## 3. Team colours (new file `data/team_colours.csv`, to confirm)

Used ONLY as stripes and chips (CLAUDE.md design rule). Values are proposed from each club's public kit colours and are
**not sourced yet**: Aryan to confirm or replace. Hobart Hurricanes and Melbourne Renegades/Stars use purple/red/green in
their kits; purple appears only as a 4px stripe, never as a page colour.

## 4. Roll-out order (after approval)

1. Nav on every page (Layout) + `/upcoming?for=india`. 2. BBL hub rebuilt on the shared components. 3. WPL hub (adds
Kotambi/Wankhede venue cards and WPL fixtures). 4. Screenshots 375/768/1440 x both themes, console, reduced motion; commit.
Old /bbl and /wpl content is kept (moved into the hub sections), nothing deleted.
