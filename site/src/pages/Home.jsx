import { Link } from "react-router-dom";
import s from "../data/sampleMatch.json";
import meta from "../data/meta.json";
import { PAGES } from "../lib/pages.js";
import { fmtDate } from "../lib/format.js";

function LowerThird({ kicker, name, team, stats, note }) {
  return (
    <div className="anim-rise" style={{ animationDelay: "160ms" }}>
      <div className="flex items-stretch">
        <span className="bg-live text-white display text-sm px-3 py-1.5 tracking-wider">{kicker}</span>
        <span className="bg-panel text-panel-ink display text-sm px-3 py-1.5 tracking-wider opacity-80">{team}</span>
      </div>
      <div className="bg-panel text-panel-ink px-4 py-3 flex flex-wrap items-end gap-x-6 gap-y-2">
        <span className="display text-3xl sm:text-4xl mr-auto">{name}</span>
        {stats.map(([v, l]) => (
          <span key={l} className="flex items-baseline gap-1.5">
            <span className="num text-4xl sm:text-5xl leading-none">{v}</span>
            <span className="display text-sm opacity-70">{l}</span>
          </span>
        ))}
      </div>
      {note && <p className="text-sm text-steel mt-1.5">{note}</p>}
    </div>
  );
}

export default function Home() {
  const [a, b] = s.innings;
  const sr = s.topScorer.sr.toFixed(2);
  return (
    <>
      <section className="mx-auto max-w-6xl px-4 pt-10 sm:pt-16">
        <p className="display text-live text-lg tracking-wider">Cricket broadcast analyst</p>
        <h1 className="display text-[3.4rem] sm:text-[6rem] mt-2">On-air numbers,<br />from ball one.</h1>
        <p className="mt-5 max-w-xl text-lg">
          Graphics, storylines and match notes for broadcast, built from {meta.nMatches.toLocaleString("en-IN")} matches of
          ball-by-ball data. Every number on this site comes from the data, never typed by hand.
        </p>
      </section>

      <section className="mx-auto max-w-6xl px-4 mt-12" aria-label="Sample match">
        <div className="bg-live text-white strap anim-wipe pr-16 py-2.5 pl-4 display text-xl sm:text-2xl">
          {s.label} · {s.city} · {fmtDate(s.date)}
        </div>
        <div className="grid gap-4 mt-4">
          <LowerThird
            kicker="Top score"
            name={s.topScorer.name}
            team={s.topScorer.team}
            stats={[[s.topScorer.runs, "runs"], [s.topScorer.balls, "balls"], [sr, "SR"]]}
          />
          <LowerThird
            kicker="Best bowling"
            name={s.bestBowler.name}
            team={s.bestBowler.team}
            stats={[[`${s.bestBowler.wickets}-${s.bestBowler.runs}`, "figures"], [s.bestBowler.overs, "overs"]]}
          />
        </div>
        <p className="mt-4 display text-xl tracking-wide">
          {b.team} <span className="num">{b.runs}/{b.wickets}</span> <span className="text-steel">({b.overs} ov)</span>
          <span className="text-steel mx-2">beat</span>
          {a.team} <span className="num">{a.runs}/{a.wickets}</span> <span className="text-steel">({a.overs} ov)</span>
        </p>
        <p className="text-sm text-steel">{s.result}. {s.event}, {s.venue}.</p>
      </section>

      <section className="mx-auto max-w-6xl px-4 mt-16">
        <h2 className="display text-3xl">The package</h2>
        <ul className="mt-4 border-t border-rule">
          {PAGES.filter((p) => !["/", "/contact"].includes(p.path)).map((p) => (
            <li key={p.path} className="border-b border-rule">
              <Link to={p.path} className="group flex flex-wrap items-baseline gap-x-6 py-4">
                <span className="display text-2xl sm:text-3xl group-hover:text-live w-full sm:w-72">{p.title}</span>
                <span className="text-steel">{p.blurb}</span>
              </Link>
            </li>
          ))}
        </ul>
      </section>
    </>
  );
}
