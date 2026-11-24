# Declutter brief (24 Nov 2026)

Goal: the site reads like a clean sports page, not a data dump. **Nothing is removed, only moved.** Every number
still comes from the generated JSON; coverage is still on every fact (now as a dot); periods, sample sizes and
method notes are one tap away.

Pilot on 3 pages: Home (`/`), Pre-match notes (`/matches/pre-match`), one pack
(`/matches/upcoming/2027-01-21-india-v-australia-1st-test`). Stop for review, then roll out.

## 1. Header: two layers at most
- **Layer 1, slim bar (every page, sticky):** wordmark "Aryan Patel" left, grouped menu centre, search icon and
  Contact right. Theme toggle becomes a small icon button in the bar. Search icon opens the existing search box
  as a drop-down ("/" still focuses it). Mobile: wordmark, search icon, Menu.
- **Layer 2:** breadcrumbs, small, under the bar (not on Home).
- **Home only:** the big masthead (name, double rules, strapline) and the results ticker, under the bar.
- "Data through <date>" moves to the footer (it's already there; it leaves the header). Home keeps it once, in its
  masthead strapline, because it's the front page.
- This is one shared component, so it changes on every page at once. All other pilot changes stay on the 3 pages.

## 2. Tags become one dot
| Dot | Means | Rule (from the existing coverage field) |
|---|---|---|
| green | **Checked** | coverage `clear` and not marked "to verify" |
| amber | **Check before air** | coverage `gap` (may be incomplete), or `clear` but marked "to verify" |
| grey | **Not checked** | coverage `unchecked` |

- 8px dot after the fact. Hover/focus tooltip and screen-reader text say the meaning in plain words plus the
  reason (the existing coverage note).
- One **"How to read"** legend per page: one line with the three dots, near the first facts.
- Pack status (auto-checked / verified) is shown **once**, in the pack header, in plain words: "Checked
  automatically" or "Verified by hand against ESPNcricinfo". No badges in lists or cards.

## 3. Caveats behind (i)
- Each fact gets a small (i) button. It opens a short details line under the fact: period ("Tests in the data
  since 2001"), sample ("197 balls"), why the dot has its colour, "to verify" where set.
- Section notes ("Matched on...", "balls faced exclude wides", squad sources, "no fact cleared yet") move into an
  (i) on the section heading, or into a **Method** block at the foot of the page.
- Fact text drops the period wording, done in the page layer only (the pack JSON keeps the full text, so print
  and verify files are unchanged):
  - "... in Tests (data since 2001)." becomes "... in Tests."
  - "... against 58.54 in all ODIs in the data since 2008 (302 innings)." becomes "... against 58.54 in all ODIs."
    with "(i): ODIs in the data since 2008, 302 innings. Not a career figure."

**Rule to confirm (career totals rule, 20 Nov):** that rule says any Cricsheet average is labelled with its
period. With this change the label sits one tap away instead of in the sentence. I've kept the dot amber or grey
on these facts (none is "Checked"), and the (i) says "not a career figure". If you want the period to stay
visible, the fallback is a short grey suffix ("since 2008") with no other wording.

## 4. Layout
- Max 3 cards per row (the Pre-match "Next up" row goes 4 → 2x2 on desktop, 1 on mobile).
- Section spacing 64px desktop / 48px mobile (was 40/32).
- Body text max 65ch per line (`max-w-[65ch]`); tables and graphics keep the full width.
- At most one black panel per section. In packs, "Did you know" stays the one black panel; the turning-point box
  becomes a plain bordered note.

## 5. Page template
Every page: **label** (kicker), **headline**, **one sentence**, then content. Extra intro paragraphs go to Method or
get cut to that one sentence.

## 6. Words
- "Checked", "Check before air", "Not checked". No "auto-checked", "coverage clear", "may be incomplete" in body copy.
- No "in the data since" in fact text (it lives in the (i) details).
- Producer words: "Last meeting", "Top fact", "Open the notes".

## Not changing
Data, exports, which facts are chosen, verify files, print layout (print still shows the full fact text and notes:
(i) details print open).
