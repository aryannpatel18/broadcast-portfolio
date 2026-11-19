import { Link } from "react-router-dom";
import index from "../data/packs/index.json";
import meta from "../data/meta.json";
import { fmtDate } from "../lib/format.js";

// Packs are built for every fixture; only official (confirmed) fixtures are published.
export default function Upcoming() {
  const today = new Date().toISOString().slice(0, 10);
  const published = index.filter((p) => p.published);
  const waiting = index.filter((p) => !p.published && p.date >= today).length; // provisional or awaiting review
  const upcoming = published.filter((p) => p.date >= today);
  const past = published.filter((p) => p.date < today);

  const bySeries = {};
  for (const p of upcoming) (bySeries[p.series] ||= []).push(p);
  const series = Object.entries(bySeries)
    .map(([name, ps]) => [name, ps.sort((a, b) => a.date.localeCompare(b.date))])
    .sort((a, b) => b[1][0].date.localeCompare(a[1][0].date));

  return (
    <section className="mx-auto max-w-6xl px-4 pt-12">
      <div className="bg-live text-white strap anim-wipe pr-16 py-2.5 pl-4 display text-3xl sm:text-4xl inline-block">Upcoming</div>
      <p className="mt-4 text-lg max-w-2xl">
        A notes pack for every confirmed fixture: head to head, form, venue, matchups and the unusual facts worth saying on air.
        Built from data through {fmtDate(meta.dataThrough)}; rebuilt on every refresh.
      </p>
      {waiting > 0 && (
        <p className="mt-2 text-steel">{waiting} more packs are built and will appear once their fixtures are confirmed and the packs reviewed.</p>
      )}

      {series.map(([name, ps]) => (
        <div key={name} className="mt-10">
          <h2 className="display text-2xl sm:text-3xl border-b border-rule pb-2">{name}</h2>
          <ul>
            {ps.map((p) => (
              <li key={p.slug} className="border-b border-rule">
                <Link to={`/packs/${p.slug}`} className="group flex flex-wrap items-baseline gap-x-5 gap-y-1 py-3">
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

      {past.length > 0 && (
        <div className="mt-14">
          <h2 className="display text-2xl text-steel">Past packs (samples)</h2>
          <ul className="mt-2">
            {past.map((p) => (
              <li key={p.slug}><Link className="underline" to={`/packs/${p.slug}`}>{fmtDate(p.date)} · {p.teams}, {p.match}</Link></li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}
