// Home (rebuilt 9 Dec 2026): who I am + proof stats + a featured on-air graphic; then Best matchups -> Big moments -> the three
// analysis stories (marquee players as the examples) -> upcoming notes packs -> contact band (Layout).
// Every name and number comes from generated JSON: stories.json (scripts/export_stories.py), home.json,
// public/data/matchups.json (scripts/export_matchups.py). Marquee players: data/marquee_players.csv.
import { Link } from "react-router-dom";
import home from "../data/home.json";
import S from "../data/stories.json";
import { fixtureState, fmtDate, fmtRange } from "../lib/format.js";
import { EMAIL } from "../lib/contact.js";
import { CopyEmail } from "../components/ContactBand.jsx";
import MatchupTabs, { useMatchups } from "../components/Matchups.jsx";
import { H2HCard, MomentCard, Reveal, Strip, h2hProps } from "../components/stats.jsx";
import { STORY } from "../components/arcs.jsx";

function SectionHead({ eyebrow, title, id, intro, children }) {
  return (
    <div className="flex flex-wrap items-end justify-between gap-x-8 gap-y-4">
      <div className="min-w-0">
        <div className="eyebrow">{eyebrow}</div>
        <h2 id={id} className="sec-title mt-2">{title}</h2>
        {intro ? <p className="text-[16px] text-steel mt-3">{intro}</p> : null}
      </div>
      {children}
    </div>
  );
}

function Hero() {
  const I = S.intro;
  return (
    <section className="grid grid-cols-12 gap-x-8 gap-y-12 items-start" aria-labelledby="hero-h">
      <div className="col-span-12 lg:col-span-6">
        <div className="eyebrow">Cricket stats for broadcast</div>
        <h1 id="hero-h" className="page-title !max-w-[20ch]">{I.line}</h1>
        <ul className="grid grid-cols-1 sm:grid-cols-3 gap-3 sm:gap-4 mt-8">
          {I.proof.map((p, i) => (
            <li key={p.label} className={`card ${i === 0 ? "card-key" : "card-data"} fit min-w-0 px-5 py-4 sm:p-6 flex sm:flex-col items-baseline sm:items-start gap-x-4`}>
              <span className={`big shrink-0 ${i === 0 ? "text-live" : ""}`} style={{ "--big": "44px" }}>{p.value}</span>
              <span className="min-w-0">
                <span className="label !text-[color:var(--panel-ink)] block sm:mt-2">{p.label}</span>
                <span className="text-[12px] text-steel block mt-1">{p.sample}</span>
              </span>
            </li>))}
        </ul>
        <div className="flex flex-wrap items-center gap-4 mt-8">
          <a href={`mailto:${EMAIL}?subject=${encodeURIComponent("Notes pack request")}`} className="btn">Request a notes pack</a>
          <CopyEmail />
        </div>
      </div>
      {I.featured ? (
        <div className="col-span-12 lg:col-span-6 min-w-0">
          <div className="label mb-2">Featured graphic · {I.featured.format} · head to head</div>
          <H2HCard m={h2hProps(I.featured)} />
        </div>) : null}
    </section>
  );
}

function Matchups() {
  const d = useMatchups();
  return (
    <section className="sec" aria-labelledby="mu-h">
      <SectionHead eyebrow="Matchups" title="Best matchups" id="mu-h" intro="The biggest rivalries either way, from India's series to the leagues. Tap a card for the full head to head.">
        <Link to="/analysis/matchups" className="btn btn-line">All matchups</Link>
      </SectionHead>
      <MatchupTabs data={d} perSide={3} className="mt-8" />
    </section>
  );
}

function Moments() {
  if (!S.moments?.length) return null;
  return (
    <section className="sec" aria-labelledby="moments-h">
      <SectionHead eyebrow="Turning points" title="Big moments" id="moments-h"
        intro="World Cups, India against Australia, England and Pakistan, and the leagues: the over or wicket that moved the win chance most, each with a marquee player in it.">
        <Link to="/analysis/turning-points" className="btn btn-line">All turning points</Link>
      </SectionHead>
      <Strip always className="mt-8" label="Big moments">{S.moments.map((m) => <MomentCard key={m.id} m={m} />)}</Strip>
    </section>
  );
}

function Stories() {
  return (
    <section className="sec" aria-labelledby="stories-h">
      <SectionHead eyebrow="Analysis" title="Three stories from the data" id="stories-h" />
      {S.home.map((s) => { const C = STORY[s.key]; return <Reveal key={s.key} className="mt-12 md:mt-16 border-t border-rule pt-8"><C s={s} /></Reveal>; })}
    </section>
  );
}

function Upcoming() {
  const next = home.next.filter((p) => fixtureState(p) === "upcoming");
  if (!next.length && !home.others.length) return null;
  return (
    <section className="sec" aria-labelledby="packs-h">
      <SectionHead eyebrow="Upcoming" title="Notes packs for the next matches" id="packs-h">
        <Link to="/matches/upcoming" className="btn btn-line">All fixtures</Link>
      </SectionHead>
      {next.length ? (
        <ul className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 md:gap-6 mt-8">
          {next.map((p) => (
            <li key={p.slug} className="min-w-0">
              <Link to={`/matches/upcoming/${p.slug}`} className="card card-pad card-data flex flex-col h-full hover:border-[var(--acc)]">
                <span className="num text-[13px] text-steel">{fmtDate(p.date)}</span>
                <span className="font-bold text-[18px] leading-tight mt-2">{p.teams}</span>
                <span className="text-[13px] text-steel mt-2">{p.series} · {p.match} · {p.venue}</span>
                <span className="label !text-[color:var(--ink)] mt-auto pt-4">Notes pack <span aria-hidden="true">→</span></span>
              </Link>
            </li>))}
        </ul>) : null}
      {home.others.length ? (
        <ul className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4 md:gap-6 mt-6">
          {home.others.map((s) => (
            <li key={s.key} className="card card-pad flex flex-col">
              <span className="num text-[13px] text-steel">{fmtRange(s.start, s.end)}</span>
              <Link to={`/graphics?series=${s.key}`} className="font-extrabold text-[20px] leading-tight block mt-2 hover:text-live">{s.title}</Link>
              <span className="text-[14px] mt-2">Next: {s.next.team1} v {s.next.team2}, {s.next.match}, <span className="whitespace-nowrap">{fmtDate(s.next.date)}</span>, {s.next.venue}.</span>
              {s.star ? <span className="text-[13px] text-steel mt-2">Star matchup: {s.star}</span> : null}
              <span className="flex flex-wrap gap-x-6 gap-y-1 mt-auto pt-4 label !text-[color:var(--ink)]">
                <Link className="underline" to={`/graphics?series=${s.key}`}>{s.cards} graphics</Link>
                {s.next.hasPack ? <Link className="underline" to={`/matches/upcoming/${s.next.slug}`}>Notes pack</Link> : null}
              </span>
            </li>))}
        </ul>) : null}
    </section>
  );
}

export default function Home() {
  return (
    <div className="wrap page">
      <Hero />
      <Matchups />
      <Moments />
      <Stories />
      <Upcoming />
    </div>
  );
}
