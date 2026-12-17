// One registry of pages (docs/site-ia-plan.md): feeds the routes, the mega-menu, breadcrumbs and redirects.
// group = menu group; parent = breadcrumb parent path. Blurbs are the one-line descriptions shown in the menu.
export const GROUPS = [
  { id: "matches", label: "Matches", path: "/matches/upcoming" },
  { id: "competitions", label: "Competitions", path: "/competitions", index: true },
  { id: "players", label: "Players", path: "/players" },
  { id: "analysis", label: "Analysis", path: "/analysis", index: true },
  { id: "graphics", label: "Graphics", path: "/graphics" },
  { id: "stories", label: "Stories", path: "/stories" },
  { id: "about", label: "About", path: "/about" },
];

export const PAGES = [
  { path: "/", title: "Home", nav: false },
  { path: "/matches/upcoming", title: "Upcoming", group: "matches", blurb: "A stat pack for every confirmed fixture: head to head, form, venue, matchups, facts." },
  { path: "/matches/results", title: "Results", group: "matches", blurb: "A page for every match in the data from 2025: scorecard, worm, win chance, turning point." },
  { path: "/matches/live", title: "Live notes", group: "matches", blurb: "The sample match replayed ball by ball, with the notes as they would be written." },
  { path: "/matches/pre-match", title: "Pre-match notes", group: "matches", blurb: "A commentator's pack for every fixture: what is inside, the next ones up, a printable sample." },
  { path: "/competitions", title: "All competitions", group: "competitions", blurb: "Season hubs: teams, players, venues, fixtures, results and stats." },
  { path: "/competitions/india-men", title: "India men", group: "competitions", parent: "/competitions", blurb: "Tests, ODIs and T20Is: record since 2025 by opponent, players, home grounds, fixtures." },
  { path: "/competitions/india-women", title: "India women", group: "competitions", parent: "/competitions", blurb: "ODIs, T20Is and Tests: record since 2025, players, fixtures and results." },
  { path: "/competitions/australia-men", title: "Australia men", group: "competitions", parent: "/competitions", blurb: "Tests, ODIs and T20Is: record since 2025, players, home grounds, fixtures." },
  { path: "/competitions/ipl", title: "IPL", group: "competitions", parent: "/competitions", blurb: "Ten teams' last season in phases, key players, grounds, results and records." },
  { path: "/competitions/bbl", title: "BBL|16", group: "competitions", parent: "/competitions", blurb: "Big Bash 2026-27: the Power Surge, eight teams, Match 1 in Chennai." },
  { path: "/competitions/wpl", title: "WPL 2027", group: "competitions", parent: "/competitions", blurb: "Women's Premier League: the gap to the IPL at the death, five teams, every 2027 fixture." },
  { path: "/competitions/sa20", title: "SA20", group: "competitions", parent: "/competitions", blurb: "Season 5 fixtures with packs, six teams in phases, key players and grounds." },
  { path: "/competitions/ilt20", title: "ILT20", group: "competitions", parent: "/competitions", blurb: "Season 5 fixtures with packs, six teams in phases, key players and grounds." },
  { path: "/players", title: "Players", group: "players", blurb: "Search any player: numbers by competition, recent form, matchups, swing." },
  { path: "/search", title: "Search", nav: false, blurb: "Players, teams, matches and competitions." },
  { path: "/analysis", title: "All analysis", group: "analysis", nav: false, blurb: "Models and stories built from ball-by-ball data." },
  { path: "/analysis/matchups", title: "Matchups", group: "analysis", parent: "/analysis", blurb: "Bowler v batter rivalries: India v Australia, England and Pakistan, the Ashes, IPL, WPL, BBL." },
  { path: "/analysis/swingers", title: "Match Swingers", group: "analysis", parent: "/analysis", blurb: "How many wins each batter and bowler swung, against players in the same role." },
  { path: "/analysis/turning-points", title: "Turning Points", group: "analysis", parent: "/analysis", blurb: "The moment in each match that moved the win chance most, and held." },
  { path: "/analysis/captains-call", title: "Captain's Call", group: "analysis", parent: "/analysis", blurb: "Before every over, the bowler the data favoured v the captain's choice." },
  { path: "/analysis/storylines", title: "Stat Storylines", group: "analysis", parent: "/analysis", blurb: "On-air stories for the BBL, the WPL and India's home season, each with a graphic." },
  { path: "/graphics", title: "Graphics package", group: "graphics", blurb: "On-air templates filled with real data, each in a 16:9 frame." },
  { path: "/stories", title: "Stories", group: "stories", blurb: "Data stories from ball-by-ball records, with broadcast-ready graphics." },
  { path: "/stories/india-middle-order-gear", title: "India's middle order shifts down a gear", group: "stories", parent: "/stories", nav: false, blurb: "India's top three score faster than the batters who follow them." },
  { path: "/about", title: "About", group: "about", blurb: "Cricket analyst, former Baroda U-14 cricketer: what I do and what I can deliver this week." },
  { path: "/contact", title: "Contact", nav: false, blurb: "Tell me the fixture and I'll send a sample stat pack within 24 hours." },
];

// Old URLs -> new (client-side redirects keep shared links working). Query strings are kept.
export const REDIRECTS = {
  "/upcoming": "/matches/upcoming", "/live": "/matches/live", "/pre-match": "/matches/pre-match",
  "/swingers": "/analysis/swingers", "/turning-points": "/analysis/turning-points", "/captains-call": "/analysis/captains-call",
  "/storylines": "/analysis/storylines", "/bbl": "/competitions/bbl", "/wpl": "/competitions/wpl",
};

export const byPath = Object.fromEntries(PAGES.map((p) => [p.path, p]));
export const inGroup = (id) => PAGES.filter((p) => p.group === id && p.nav !== false);

// The menu (mega-menu, mobile menu, footer site map). Separate from GROUPS, which drive breadcrumbs.
// An item has a path (in-site) or href (outside site), a one-line blurb, and an optional tag.
import { PERFORMANCE_URL } from "./contact.js";
const pg = (path, o = {}) => ({ ...byPath[path], ...o });
// Five groups so the bar fits on one line from 1024px up (redesign, Dec 2026): Broadcast first, since that is what
// broadcasters hire for; Stories sits under Analysis, Competitions under Matches, My work under About.
export const MENU = [
  { id: "broadcast", label: "Broadcast", items: [
    pg("/matches/upcoming", { title: "Stat packs", blurb: "Pre-match notes for every confirmed fixture: head to head, form, venue, matchups, facts." }),
    pg("/matches/live", { title: "Live match notes" }), pg("/graphics"), pg("/matches/pre-match") ] },
  { id: "analysis", label: "Analysis", items: [
    pg("/analysis/turning-points"), pg("/analysis/swingers"), pg("/analysis/captains-call"), pg("/analysis/matchups"),
    { path: "/#big-moments", title: "Big moments", blurb: "The overs and wickets that moved the win chance most, made by marquee players on the winning side." },
    pg("/analysis/storylines"), pg("/stories") ] },
  { id: "matches", label: "Matches", items: [pg("/matches/results"), ...inGroup("competitions")] },
  { id: "players", label: "Players", items: [pg("/players")] },
  { id: "about", label: "About", items: [pg("/about"), pg("/contact", { nav: true }),
    { href: PERFORMANCE_URL, title: "Performance analysis portfolio", tag: "coming soon", blurb: "The sister site for franchises: player and team performance work." },
    { path: "/contact", title: "Video analysis tool", tag: "demo on request", blurb: "Pitch maps, beehives and wagon wheels tagged from video." } ] },
];
