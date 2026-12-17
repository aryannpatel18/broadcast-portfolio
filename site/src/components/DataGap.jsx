// Data gap banner (Aryan, 25 Nov 2026; split 17 Dec 2026): matches that aren't in our ball-by-ball data. Two cases, by match date:
//   dated after the data-through date       -> "India have played 2 matches (2 ODIs) since our data ends (16 Dec 2026)"
//   dated on or before it, but not in there -> "1 match not yet in our data: 10 Nov 2026 v New Zealand (ODI)"
// Data: src/data/datagap.json (scripts/export_gap.py); renders nothing once Cricsheet catches up.
import gap from "../data/datagap.json";
import { fmtDate } from "../lib/format.js";
import { Dot, Note } from "./Dot.jsx";

const FMT = { test: "Test", odi: "ODI", t20i: "T20I" };
export const INTL = /^(test|odi|t20i)_[mw]$/;
export const teamGap = (comp, team) => gap.by[comp]?.[team] || { n: 0, covered: 0, pending: 0, list: [] };
const family = (comp) => (INTL.test(comp) ? ["test", "odi", "t20i"].map((f) => `${f}_${comp.slice(-1)}`) : [comp]);
const plural = (n, w) => `${n} ${w}${n === 1 ? "" : w === "match" ? "es" : "s"}`;
const fmtOf = (comp) => (INTL.test(comp) ? FMT[comp.split("_")[0]] : null);

// "1 match not yet in our data: 10 Nov 2026 v New Zealand (ODI)"
function missingText(ms, who) {
  if (!ms.length) return null;
  return `${plural(ms.length, "match")} not yet in our data: ${ms.map((m) => `${fmtDate(m.date)} ${who(m)}${fmtOf(m.comp) ? ` (${fmtOf(m.comp)})` : ""}`).join(", ")}`;
}

function teamMatches(comps, team) {
  const all = comps.flatMap((c) => teamGap(c, team).list.map((m) => ({ ...m, comp: c }))).sort((a, b) => (a.date < b.date ? -1 : 1));
  return { later: all.filter((m) => m.later), missing: all.filter((m) => !m.later) };
}

// One team's message over the given competitions. named = put the team in front of the missing-match text (pages with two teams).
function teamText(comps, team, named) {
  const { later, missing } = teamMatches(comps, team);
  const parts = [];
  if (missing.length) parts.push(`${named ? `${team}: ` : ""}${missingText(missing, (m) => `v ${m.team1 === team ? m.team2 : m.team1}`)}`);
  if (later.length) {
    const by = comps.map((c) => [c, later.filter((m) => m.comp === c).length]).filter(([, n]) => n);
    const split = INTL.test(comps[0]) ? ` (${by.map(([c, n]) => plural(n, fmtOf(c))).join(", ")})` : "";
    parts.push(`${team} have played ${plural(later.length, "match")}${split} since our data ends (${fmtDate(gap.through)})`);
  }
  return parts.length ? parts.join("; ") : null;
}

// One section's note: same competition only. kind "results" = form / head to head (scorecards can fill it); "balls" = can't.
export function gapNote(comp, teams, kind) {
  const hit = teams.map((t) => [t, teamGap(comp, t)]).filter(([, g]) => g.n);
  if (!hit.length) return null;
  return hit.map(([t, g]) => `${teamText([comp], t, teams.length > 1)}; ${
    kind === "results" && !g.pending ? "results included from published scorecards." : "may be out of date."}`).join(" ");
}

export function GapLine({ comp, teams, kind }) {
  const t = gapNote(comp, teams, kind);
  return t ? <p className="text-[13px] text-steel mt-2 max-w-[65ch]">{t}</p> : null;
}

// comps: the page's competitions (one is enough for a national team: all its formats are counted).
export default function DataGap({ teams, comp, className = "" }) {
  const lines = teams.map((t) => teamText(family(comp), t, teams.length > 1)).filter(Boolean);
  if (!lines.length) return null;
  const later = teams.some((t) => teamMatches(family(comp), t).later.length);
  return (
    <div role="note" className={`border-l-[4px] pl-3 py-2 text-[14px] max-w-[65ch] ${className}`} style={{ borderColor: "var(--dot-warn)" }}>
      <span className="display text-[12px] mr-2">Data gap</span>
      {lines.join("; ")}.<Dot k="warn" why={later ? "ball-by-ball data is behind" : "ball-by-ball data is missing for this"} />
      <Note label="What the gap means">Cricsheet hasn't published ball-by-ball data for these matches. Results come from published scorecards where we have them; phases, matchups and swing {later ? `stop at ${fmtDate(gap.through)}` : "don't include them"}. Milestones and facts the missing matches could change are hidden.</Note>
    </div>
  );
}

export function LeagueGap({ comp, className = "" }) {
  const g = gap.comps[comp];
  if (!g?.n) return null;
  const later = g.list.filter((m) => m.later);
  const text = [missingText(g.list.filter((m) => !m.later), (m) => `${m.team1} v ${m.team2}`),
    later.length ? `${plural(later.length, "match")} played since our data ends (${fmtDate(gap.through)})` : null].filter(Boolean).join("; ");
  return (
    <div role="note" className={`border-l-[4px] pl-3 py-2 text-[14px] max-w-[65ch] ${className}`} style={{ borderColor: "var(--dot-warn)" }}>
      <span className="display text-[12px] mr-2">Data gap</span>
      {text}. Results may be listed; player and phase numbers don't include them.
    </div>
  );
}
