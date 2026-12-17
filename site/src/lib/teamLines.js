// Line colours for two teams on the navy page (match run chart). Team colours: data/team_colours.csv, which are darkened for
// white text, so a line uses the same lighter version as the Home stories (index.css .hero-slide: 55% team colour, 45% white).
// Second team with no colour, or too close to the first to tell apart = broadcast gold.
import COLOURS from "../data/teamColours.json" with { type: "json" };

export const GOLD = "#F2B33D";
const PLAIN = "#F3F1EA";      // first team without a colour: the page's text colour
const MIN_DIFF = 43;          // CIE Lab distance; below this, muted pairs (India blue, Australia green) blur as thin lines

const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const lighten = (h) => `#${rgb(h).map((v) => Math.round(v * 0.55 + 255 * 0.45).toString(16).padStart(2, "0")).join("")}`;
function lab(h) {
  const [r, g, b] = rgb(h).map((v) => { const c = v / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; });
  const f = (t) => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116);
  const x = f((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047), y = f(0.2126 * r + 0.7152 * g + 0.0722 * b), z = f((0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883);
  return [116 * y - 16, 500 * (x - y), 200 * (y - z)];
}
export const diff = (a, b) => Math.hypot(...lab(a).map((v, i) => v - lab(b)[i]));

const teamColour = (comp, team) => COLOURS[comp === "wbbl" ? "bbl" : comp]?.[team] || COLOURS.intl[team];

export function lineColours(comp, a, b) {
  const ca = teamColour(comp, a), cb = teamColour(comp, b);
  const first = ca ? lighten(ca) : PLAIN;
  const second = cb ? lighten(cb) : GOLD;
  const d = diff(first, second);
  return [first, d < MIN_DIFF && diff(first, GOLD) > d ? GOLD : second];   // gold only where it is the clearer of the two
}
