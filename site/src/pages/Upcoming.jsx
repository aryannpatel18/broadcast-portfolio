import { Link, useSearchParams } from "react-router-dom";
import index from "../data/packs/index.json";
import meta from "../data/meta.json";
import { fixtureState, fmtDate } from "../lib/format.js";
import { Caveat } from "../components/Dot.jsx";

// Packs are built for every fixture; only official (confirmed) fixtures are published.
// ?for=india = India's home season: fixtures listed with India as the home side ("India v ..."), any format or gender.
const FILTERS = { india: { label: "India home season", test: (p) => p.teams.startsWith("India v") } };

export default function Upcoming() {
  const [q, setQ] = useSearchParams();
  const f = FILTERS[q.get("for")] ? q.get("for") : null;
  const pool = f ? index.filter(FILTERS[f].test) : index;
  const published = pool.filter((p) => p.published);
  const waiting = pool.filter((p) => !p.published && fixtureState(p) === "upcoming").length; // provisional or awaiting review
  const upcoming = published.filter((p) => fixtureState(p) === "upcoming");
  // Played fixtures leave Upcoming: in Results once the match is in the data; until then hidden ("awaiting data").
  const played = pool.filter((p) => fixtureState(p) === "result");
  const awaiting = pool.filter((p) => fixtureState(p) === "awaiting" && p.status === "official").length;

  const bySeries = {};
  for (const p of upcoming) (bySeries[p.series] ||= []).push(p);
  const series = Object.entries(bySeries)
    .map(([name, ps]) => [name, ps.sort((a, b) => a.date.localeCompare(b.date))])
    .sort((a, b) => a[1][0].date.localeCompare(b[1][0].date));

  return (
    <section className="mx-auto max-w-[1200px] px-4 pt-8">
      <div className="display text-sm text-live">Upcoming</div>
      <h1 className="head text-[2.6rem] md:text-[4rem] mt-2 anim-rise">{f ? FILTERS[f].label : "Notes packs for every fixture"}</h1>
      <p className="mt-3 text-lg max-w-[65ch]">Head to head, form, venue, matchups and the facts worth saying on air, for every confirmed fixture.</p>
      <div className="flex flex-wrap gap-2 mt-6" role="group" aria-label="Filter fixtures">
        {[[null, "All fixtures"], ...Object.entries(FILTERS).map(([k, v]) => [k, v.label])].map(([k, l]) => (
          <button key={l} aria-pressed={f === k} onClick={() => setQ(k ? { for: k } : {}, { replace: true })}
            className={`display text-xs px-3 py-2 border ${f === k ? "bg-panel text-panel-ink border-acc" : "border-rule"}`}>{l}</button>))}
      </div>
      <Caveat className="mt-4" label="How packs are checked">
        Built from data through {fmtDate(meta.dataThrough)} and rebuilt on every refresh. A pack is published when its fixture is official
        and every automated check passes ("Checked automatically"); "Verified by hand" means every line was ticked against ESPNcricinfo.
        {waiting > 0 ? ` ${waiting} more packs are built for provisional fixtures and appear once the fixtures are confirmed.` : ""}
      </Caveat>

      {series.map(([name, ps]) => (
        <div key={name} className="mt-14 md:mt-16">
          <h2 className="display text-2xl sm:text-3xl border-b border-rule pb-2">{name}</h2>
          <ul>
            {ps.map((p) => (
              <li key={p.slug} className="border-b border-rule">
                <Link to={`/matches/upcoming/${p.slug}`} className="group flex flex-wrap items-baseline gap-x-5 gap-y-1 py-3">
                  <span className="num text-lg w-28 shrink-0">{fmtDate(p.date)}</span>
                  <span className="display text-xl group-hover:text-live">{p.teams}</span>
                  <span className="text-steel">{p.match}</span>
                </Link>
              </li>
            ))}
          </ul>
        </div>
      ))}
      {!series.length && <p className="mt-8 text-steel">No confirmed fixtures with packs yet.</p>}

      {played.length > 0 && (
        <div className="mt-14">
          <h2 className="display text-2xl text-steel">Played: now in Results</h2>
          <ul className="mt-2">
            {played.map((p) => (
              <li key={p.slug}><Link className="underline" to={`/matches/${p.resultId}`}>{fmtDate(p.date)} · {p.teams}, {p.match}</Link>
                {p.published ? <> · <Link className="underline text-steel" to={`/matches/upcoming/${p.slug}`}>pre-match pack (sample)</Link></> : null}</li>
            ))}
          </ul>
        </div>
      )}
      {awaiting > 0 && <p className="mt-6 text-[14px] text-steel">{awaiting} played {awaiting === 1 ? "fixture is" : "fixtures are"} awaiting data: {awaiting === 1 ? "it moves" : "they move"} to <Link className="underline" to="/matches/results">Results</Link> once Cricsheet adds {awaiting === 1 ? "it" : "them"}.</p>}
    </section>
  );
}
