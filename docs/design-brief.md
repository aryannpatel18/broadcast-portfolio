# Design brief: "On Air" (broadcast site)

Status: draft for Aryan's review (19 Nov 2026). Nothing built until approved.

## Idea in one line
The site looks like a broadcast graphics package rather than a website: straps, score bugs, lower thirds and full-frame
graphics, each filled with real data and each with an analyst's explanation underneath.

## How it differs from the performance site
| | Performance site | Broadcast site |
|---|---|---|
| Mood | calm, editorial | loud, punchy, on-air |
| Type | IBM Plex, light weights | heavy condensed caps for display |
| Layout | open grid, 1px rules, few boxes | solid colour panels, slanted cuts, 16:9 frames |
| Colour | ink + verdict colours | studio navy + bone white + one hot accent |
| Motion | quiet fades | graphic wipes and number roll-ups |

## Type (Google Fonts)
- **Display:** Barlow Condensed 800/900, uppercase, tight tracking: straps, headlines, big numbers.
- **Reading:** Barlow 400/500: body text, notes.
- **Numbers:** Barlow Condensed with `tabular-nums` for all stats, so columns line up and roll-ups don't jitter.
- At most 2 sizes per section; a big number is the only exception.

## Colour tokens
| Token | Dark (default) | Light | Use |
|---|---|---|---|
| `--studio` | #0B1426 deep navy | #F4F1EA | page background |
| `--panel` | #F4F1EA bone | #0B1426 | graphic panels (inverted on light) |
| `--ink` | #F4F1EA | #0B1426 | text |
| `--live` | #FF4B1F signal orange | #D93A10 | the single accent: straps, live marker, key number |
| `--steel` | #8A97AD | #5A6578 | secondary text, rules |
- Team colours: chips and stripes only, never on a number (same rule as the performance site).
- No green/yellow/red verdict system here: broadcast graphics state facts, with sample sizes.
- Contrast checked to WCAG AA in both themes before build.

## Signature shapes
1. **Strap:** a full-width bar with a 12° slanted right end (CSS `clip-path`), title in display caps, a thin `--live` edge.
2. **Score bug:** compact team / score / overs block, used for "data through" in the header and as the live-notes header.
3. **Lower third:** player name strap + 3 numbers (e.g. runs, balls, SR) with the sample-size line underneath.
4. **16:9 frame:** every graphic in the Graphics package can be viewed in a 1920x1080 frame (scaled), as it would go to air.
5. **Ticker:** one line along the Home footer listing the latest matches in the data (from `summary.json`).

## Mock (Home hero, sample match; numbers from validate.py)
```
┌──────────────────────────────────────────────────────────────┐
│ ▌DATA THROUGH 02 NOV 2026                       [NZ v IND]   │  <- score bug
│                                                              │
│  ARYAN PATEL                                                 │
│  ON-AIR NUMBERS, FROM BALL ONE.                              │
│                                                              │
│ ███ 5TH T20I · HAMILTON ████████████████████████████████◤    │  <- strap
│  ┌────────────────────────────────────────────┐              │
│  │ TL SEIFERT        93   50 balls   SR 186.00 │ <- lower third
│  └────────────────────────────────────────────┘              │
│  NZ 195/3 (18) beat IND 191/8 by 7 wickets                   │
└──────────────────────────────────────────────────────────────┘
```

## Motion
- Strap wipe from left 220ms, lower third slides up 180ms, numbers roll up 350ms (always land on the final value).
- Everything under 400ms; all off under reduced motion or `?static`.

## Mobile (375px)
- Straps keep their slant; text wraps to two lines, never shrinks below 16px.
- 16:9 frames scale to the screen width; tables become stacked rows.
- Score bug stays pinned in the header.

## Banned (same as the performance site)
Gradient blobs, glassmorphism, emoji or pictographic symbols, icon-in-circle card grids, purple, drop shadows,
generic hero copy, any real channel's logo, score bug or graphics style copied.

## Decisions for Aryan
1. Accent: signal orange (proposed) or another single colour?
2. Dark by default with a light toggle (proposed), or dark only?
3. Hero line: "On-air numbers, from ball one." or your own words?
