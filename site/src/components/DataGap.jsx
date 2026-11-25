// Data gap banner (Aryan, 25 Nov 2026): how many matches each team has played since Cricsheet's ball-by-ball data ends.
// Data: src/data/datagap.json (scripts/export_gap.py); renders nothing once Cricsheet catches up.
import gap from "../data/datagap.json";
import { fmtDate } from "../lib/format.js";
import { Dot, Note } from "./Dot.jsx";

const FMT = { test: "Test", odi: "ODI", t20i: "T20I" };
export const INTL = /^(test|odi|t20i)_[mw]$/;
export const teamGap = (comp, team) => gap.by[comp]?.[team] || { n: 0, covered: 0, pending: 0 };
const family = (comp) => (INTL.test(comp) ? ["test", "odi", "t20i"].map((f) => `${f}_${comp.slice(-1)}`) : [comp]);
const plural = (n, w) => `${n} ${w}${n === 1 ? "" : w === "match" ? "es" : "s"}`;

// "India have played 6 matches (5 ODIs, 1 Test)" for every format of that team, or one league.
export function gapText(comp, team) {
  const by = family(comp).map((c) => [c, teamGap(c, team).n]).filter(([, n]) => n);
  const total = by.reduce((s, [, n]) => s + n, 0);
  if (!total) return null;
  const split = INTL.test(comp) ? ` (${by.map(([c, n]) => plural(n, FMT[c.split("_")[0]])).join(", ")})` : "";
  return `${team} have played ${plural(total, "match")}${split}`;
}

// One section's note: same competition only. kind "results" = form / head to head (scorecards can fill it); "balls" = can't.
export function gapNote(comp, teams, kind) {
  const hit = teams.map((t) => [t, teamGap(comp, t)]).filter(([, g]) => g.n);
  if (!hit.length) return null;
  return hit.map(([t, g]) => `${t} have played ${plural(g.n, "match")} since our data ends (${fmtDate(gap.through)}); ${
    kind === "results" && !g.pending ? "results included from published scorecards." : "may be out of date."}`).join(" ");
}

export function GapLine({ comp, teams, kind }) {
  const t = gapNote(comp, teams, kind);
  return t ? <p className="text-[13px] text-steel mt-2 max-w-[65ch]">{t}</p> : null;
}

// comps: the page's competitions (one is enough for a national team: all its formats are counted).
export default function DataGap({ teams, comp, className = "" }) {
  const lines = teams.map((t) => gapText(comp, t)).filter(Boolean);
  if (!lines.length) return null;
  return (
    <div role="note" className={`border-l-[4px] pl-3 py-1.5 text-[14px] max-w-[65ch] ${className}`} style={{ borderColor: "var(--dot-warn)" }}>
      <span className="display text-[12px] mr-2">Data gap</span>
      {lines.join("; ")} since our data ends ({fmtDate(gap.through)}).<Dot k="warn" why="ball-by-ball data is behind" />
      <Note label="What the gap means">Cricsheet hasn't published ball-by-ball data for these matches. Results come from published scorecards where we have them; phases, matchups and swing stop at {fmtDate(gap.through)}. Milestones and facts the missing matches could change are hidden.</Note>
    </div>
  );
}

export function LeagueGap({ comp, className = "" }) {
  const g = gap.comps[comp];
  if (!g?.n) return null;
  return (
    <div role="note" className={`border-l-[4px] pl-3 py-1.5 text-[14px] max-w-[65ch] ${className}`} style={{ borderColor: "var(--dot-warn)" }}>
      <span className="display text-[12px] mr-2">Data gap</span>
      {plural(g.n, "match")} played since our data ends ({fmtDate(gap.through)}). Results may be listed; player and phase numbers don't include them.
    </div>
  );
}
