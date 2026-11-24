// Fixtures grouped by series/tournament (Upcoming and every hub's Fixtures section; Aryan, 24 Nov 2026).
// Row shape: { date, endDate?, t1, t2, match, venue (short), venueFull?, series, slug, hasPack, comp? }.
// Each card: name, date range, number of matches, the next 3 rows, "Show all N" to expand. Dates never wrap.
import { useState } from "react";
import { Link } from "react-router-dom";
import { fmtDate, fmtRange } from "../lib/format.js";
import { TeamChip } from "./hub.jsx";

export function groupSeries(rows) {
  const by = new Map();
  for (const r of rows) { if (!by.has(r.series)) by.set(r.series, []); by.get(r.series).push(r); }
  return [...by.entries()].map(([name, rs]) => {
    rs.sort((a, b) => a.date.localeCompare(b.date) || String(a.match).localeCompare(String(b.match), undefined, { numeric: true }));
    return { name, rows: rs, from: rs[0].date, to: rs.reduce((m, r) => ((r.endDate || r.date) > m ? r.endDate || r.date : m), rs[0].date) };
  }).sort((a, b) => a.from.localeCompare(b.from));
}

export function FixtureRow({ r, colours, showSeries = false }) {
  const teams = colours
    ? <span className="flex flex-wrap items-center gap-x-2 gap-y-1"><TeamChip team={r.t1} c={colours[r.t1]} /><span className="text-steel text-[12px]">v</span><TeamChip team={r.t2} c={colours[r.t2]} /></span>
    : <span className="display text-[16px]">{r.t1} <span className="text-steel">v</span> {r.t2}</span>;
  const body = (
    <>
      <span className="num text-[14px] whitespace-nowrap">{fmtDate(r.date)}</span>
      <span className="min-w-0">
        {teams}
        <span className="block text-[13px] text-steel mt-0.5">
          {showSeries ? `${r.series} · ` : ""}{r.match} · <span title={r.venueFull && r.venueFull !== r.venue ? r.venueFull : undefined}>{r.venue}</span>
        </span>
      </span>
      <span className="text-right text-[12px] whitespace-nowrap">{r.hasPack ? <span className="display underline">Notes →</span> : <span className="text-steel">{r.provisional ? "Provisional" : "No pack yet"}</span>}</span>
    </>
  );
  const cls = "grid grid-cols-[auto_1fr_auto] gap-x-4 items-baseline py-2.5 border-t border-rule";
  return r.hasPack ? <Link to={`/matches/upcoming/${r.slug}`} className={`${cls} hover:text-live`}>{body}</Link> : <div className={cls}>{body}</div>;
}

export function SeriesCard({ s, colours, show = 3 }) {
  const [all, setAll] = useState(false);
  const list = all ? s.rows : s.rows.slice(0, show);
  return (
    <section className="border-t-[3px] border-ink pt-3" aria-label={s.name}>
      <h3 className="display text-xl leading-tight">{s.name}</h3>
      <p className="text-[13px] text-steel mt-0.5"><span className="num">{fmtRange(s.from, s.to)}</span> · {s.rows.length} {s.rows.length === 1 ? "match" : "matches"}</p>
      <div className="mt-2">{list.map((r) => <FixtureRow key={r.slug} r={r} colours={colours} />)}</div>
      {s.rows.length > show && (
        <button onClick={() => setAll(!all)} aria-expanded={all} className="display text-[12px] mt-2 border border-rule px-3 py-1.5 hover:text-live">
          {all ? "Show fewer" : `Show all ${s.rows.length}`}
        </button>)}
    </section>
  );
}

export function SeriesCards({ rows, colours, show = 3 }) {
  const ss = groupSeries(rows);
  if (!ss.length) return <p className="mt-4 text-steel">No confirmed fixtures ahead.</p>;
  return <div className="grid grid-cols-1 lg:grid-cols-2 gap-x-10 gap-y-12 mt-6">{ss.map((s) => <SeriesCard key={s.name} s={s} colours={colours} show={show} />)}</div>;
}
