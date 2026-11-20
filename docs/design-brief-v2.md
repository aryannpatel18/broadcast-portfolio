# Design brief v2: "Match-day Edition"

Status: approved by Aryan and rolled out across the site (20 Nov 2026). Replaces `design-brief.md`.

A fusion of the three previews:
- **B** (Match-day print) gives the page: masthead, kickers, generated headlines, columns, serif display.
- **C** (Data broadcast) gives the data components: black panels with clipped corners, mono tabular numbers, bar readouts, quick motion.
- **A** (Studio night) gives the look **inside 16:9 graphics only**, so graphics read as on-air against the paper page.

## Fonts (self-hosted, @fontsource)
| Role | Font | Use |
|---|---|---|
| Display | Playfair Display 900 (700 for smaller heads) | masthead, headlines, story titles |
| Kicker / label | Oswald 500/700, uppercase, +0.08em | kickers, column labels, ticker, buttons |
| Body | Source Serif 4 400/600 | reading text, captions |
| Numbers | JetBrains Mono 500/700, tabular | every number in panels, tables, ticker |
| Graphic display | Anton | big names and numbers inside 16:9 graphics only |

Type scale (rem): 0.75 / 0.875 / 1 / 1.25 / 1.5 / 2 / 3 / 4.5. Body 1.125 at line-height 1.6. Headlines line-height 0.95.

## Colour tokens
| Token | Light ("paper") | Dark ("studio") |
|---|---|---|
| `--bg` | #F6F1E7 off-white paper | #05070D near-black |
| `--ink` | #141414 | #F5F3EE |
| `--mute` | #5B5650 | #8B93A7 |
| `--rule` | #141414 | #2A3247 |
| `--key` (one per story: the key number) | #C8102E red | #E8B04B gold |
| `--panel` (data panels) | #0A0A0A | #0D1325 |
| `--panel-ink` | #FFFFFF | #F5F3EE |
| `--acc` (bars, small marks in panels) | #00C2A8 teal | #00C2A8 teal |

Graphics (16:9) always use the studio palette whatever the theme: #05070D to #111A33, gold numbers, team colours as
side stripes only, never on numbers. Theme: light default, toggle stored per viewer; `data-theme` on the root.

## Grid and spacing
- **12-column grid**, max width 1200px, gutter 24px (16px under 768px), side margin 16px on phones.
- Breakpoints: 375 (1 col), 768 (story = 12, panel below), 1024 (story 7 + panel 5), 1440 (same, centred).
- **Spacing scale (px): 4, 8, 12, 16, 24, 32, 48, 64.** Nothing else. Sections are 48 apart (32 on phones).
- No empty areas: every row fills its 12 columns; side columns that would be empty are given to the story, not left blank.

## Components
- **Masthead:** name in Playfair between a double rule (4px + 1px), kicker line with "Data through" on the right.
- **Ticker:** one line under the masthead, Oswald + mono numbers, latest results; scrolls only with motion allowed.
- **Story:** kicker (Oswald, red/gold) → generated headline (Playfair) → standfirst (serif) → data panel. Every story has a sample size.
- **Data panel:** black with a 14px clipped corner, teal edge, mono numbers, small caps labels, optional bar readouts.
- **Key number:** one per story, the biggest thing in the story, in `--key`.
- **Bar readout:** label / 12px bar / mono value; bar width relative to a stated max.
- **Graphic frame:** 16:9 from 768px up; on phones a taller frame where the two stat lines stack.
- **Section links:** 4px top rule, Playfair title, italic serif blurb.
- **Small-sample flag:** "small sample" in Oswald next to any n under 10.

## Motion
Under 400ms; ease cubic-bezier(.3,.9,.3,1). Panels slide 16px (280ms), bars grow (350ms), numbers fade in.
All off under `prefers-reduced-motion` or `?static`.

## Kept from the rules
Every name and number from the generated JSON; sample sizes shown; no gradient blobs, glassmorphism, emoji, purple or
drop shadows on the page (the studio gradient lives only inside graphics); no real channel's look.
