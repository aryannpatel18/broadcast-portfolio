import { Link, useSearchParams } from "react-router-dom";
import index from "../data/packs/index.json";
import meta from "../data/meta.json";
import { fmtDate } from "../lib/format.js";

// Packs are built for every fixture; only official (confirmed) fixtures are published.
// ?for=india = India's home season: fixtures listed with India as the home side ("India v ..."), any format or gender.
const FILTERS = { india: { label: "India home season", test: (p) => p.teams.startsWith("India v") } };

export default function Upcoming() {
  const [q, setQ] = useSearchParams();
  const f = FILTERS[q.get("for")] ? q.get("for") : null;
  const pool = f ? index.filter(FILTERS[f].test) : index;
  const today = new Date().toISOString().slice(0, 10);
  const published = pool.filter((p) => p.published);
  const waiting = pool.filter((p) => !p.published && p.date >= today).length; // provisional or awaiting review
  const upcoming = published.filter((p) => p.date >= today);
  const past = published.filter((p) => p.date < today);

  const bySeries = {};
  for (const p of upcoming) (bySeries[p.series] ||= []).push(p);
  const series = Object.entries(bySeries)
    .map(([name, ps]) => [name, ps.sort((a, b) => a.date.localeCompare(b.date))])
    .sort((a, b) => a[1][0].date.localeCompare(b[1][0].date));

  return (
    <section className="mx-auto max-w-[1200px] px-4 pt-12">
      <h1 className="head text-[2.6rem] md:text-[4rem] anim-rise">{f ? FILTERS[f].label : "Upcoming"}</h1>
      <div className="flex flex-wrap gap-2 mt-4" role="group" aria-label="Filter fixtures">
        {[[null, "All fixtures"], ...Object.entries(FILTERS).map(([k, v]) => [k, v.label])].map(([k, l]) => (
          <button key={l} aria-pressed={f === k} onClick={() => setQ(k ? { for: k } : {}, { replace: true })}
            className={`display text-xs px-3 py-2 border ${f === k ? "bg-panel text-panel-ink border-acc" : "border-rule"}`}>{l}</button>))}
      </div>
      <p className="mt-4 text-lg max-w-2xl">
        A notes pack for every confirmed fixture: head to head, form, venue, matchups and the unusual facts worth saying on air.
        Built from data through {fmtDate(meta.dataThrough)}; rebuilt on every refresh.
      </p>
      {waiting > 0 && (
        <p className="mt-2 text-steel">{waiting} more packs are built for provisional fixtures and will appear once the fixtures are confirmed.</p>
      )}
      <p className="mt-2 text-[14px]"><span className="cov cov-unchecked">auto-checked</span> every automated check passed, coverage tags on every fact · <span className="cov cov-clear">verified</span> checked by hand against ESPNcricinfo.</p>

      {series.map(([name, ps]) => (
        <div key={name} className="mt-10">
          <h2 className="display text-2xl sm:text-3xl border-b border-rule pb-2">{name}</h2>
          <ul>
            {ps.map((p) => (
              <li key={p.slug} className="border-b border-rule">
                <Link to={`/matches/upcoming/${p.slug}`} className="group flex flex-wrap items-baseline gap-x-5 gap-y-1 py-3">
                  <span className="num text-lg w-28 shrink-0">{fmtDate(p.date)}</span>
                  <span className="display text-xl group-hover:text-live">{p.teams}</span>
                  <span className="text-steel">{p.match}</span>
                  <span className={`cov ${p.badge === "verified" ? "cov-clear" : "cov-unchecked"}`}>{p.badge}</span>
                </Link>
              </li>
            ))}
          </ul>
        </div>
      ))}
      {!series.length && <p className="mt-8 text-steel">No confirmed fixtures with packs yet.</p>}

      {past.length > 0 && (
        <div className="mt-14">
          <h2 className="display text-2xl text-steel">Past packs (samples)</h2>
          <ul className="mt-2">
            {past.map((p) => (
              <li key={p.slug}><Link className="underline" to={`/matches/upcoming/${p.slug}`}>{fmtDate(p.date)} · {p.teams}, {p.match}</Link></li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}
