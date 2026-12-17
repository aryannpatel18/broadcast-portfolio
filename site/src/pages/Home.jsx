// Home (9 Dec 2026): a small name line (Layout), the full-screen story slider (new turning points + the Bumrah Captain's Call), the proof strip,
// then Live notes -> Big moments -> Best matchups -> Broadcast graphics (the 16:9 showcase; stacked cards on phones) -> upcoming stat packs.
// Every name and number comes from generated JSON: stories.json (scripts/export_stories.py), home.json,
// public/data/matchups.json (scripts/export_matchups.py). Marquee players: data/marquee_players.csv.
import { Link } from "react-router-dom";
import home from "../data/home.json";
import S from "../data/stories.json";
import { fixtureState, fmtDate, fmtRange } from "../lib/format.js";
import MatchupTabs, { useMatchups } from "../components/Matchups.jsx";
import { MomentCard, Strip } from "../components/stats.jsx";
import Showcase from "../components/Showcase.jsx";
import HeroStories from "../components/HeroStories.jsx";
import LiveMini from "../components/LiveMini.jsx";
import liveIndex from "../data/liveIndex.json";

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
  return (
    <>
      <h1 className="sr-only">Aryan Patel: cricket analyst, broadcast stats and graphics</h1>
      <HeroStories stories={S.heroStories || []} />
    </>
  );
}

function Proof() {
  return (
    <ul className="proof-strip mt-8" aria-label="In the data">
      {S.intro.proof.map((p) => (
        <li key={p.label}>{p.to ? <Link to={p.to} className="hover:underline"><span className="num font-bold text-[color:var(--ink)]">{p.value}</span> {p.label}</Link> : <><span className="num font-bold text-[color:var(--ink)]">{p.value}</span> {p.label}</>}{p.sample ? <span className="text-steel"> ({p.sample})</span> : null}</li>))}
    </ul>
  );
}

function LiveNotes() {
  return (
    <section className="sec" aria-labelledby="live-h">
      <SectionHead eyebrow="Live notes" title="The feed a stats producer sends commentary" id="live-h"
        intro="A match replayed over by over: score v par, win chance, and the note for the next over.">
        <Link to="/matches/live" className="font-bold text-[15px] underline underline-offset-4">All {liveIndex.matches.length} matches</Link>
      </SectionHead>
      <LiveMini id={liveIndex.home} />
    </section>
  );
}

function Graphics() {
  if (!S.showcase?.length) return null;
  return (
    <section className="sec" aria-labelledby="gfx-h">
      <SectionHead eyebrow="On air" title="Broadcast graphics" id="gfx-h"
        intro="The same numbers as TV graphics: a head to head, a big moment, a Match Swinger and a stat-pack preview.">
        <Link to="/graphics" className="btn btn-line">All graphics</Link>
      </SectionHead>
      <div className="mt-8"><Showcase slides={S.showcase} dataThrough={S.dataThrough} /></div>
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
    <section className="sec scroll-mt-20" id="big-moments" aria-labelledby="moments-h">
      <SectionHead eyebrow="Turning points" title="Big moments" id="moments-h"
        intro="World Cups, India against Australia, England and Pakistan, and the leagues: the over or wicket that moved the win chance most, each made by a marquee player.">
        <Link to="/analysis/turning-points" className="btn btn-line">All turning points</Link>
      </SectionHead>
      <Strip always className="mt-8" label="Big moments">{S.moments.map((m) => <MomentCard key={m.id} m={m} />)}</Strip>
    </section>
  );
}

// Fixture cards fill the row whatever their count (2 cards used to sit in a 4-column grid with half the row empty).
const COLS = { 1: "lg:grid-cols-1", 2: "lg:grid-cols-2", 3: "lg:grid-cols-3", 4: "lg:grid-cols-4" };

function Upcoming() {
  const next = home.next.filter((p) => fixtureState(p) === "upcoming");
  if (!next.length && !home.others.length) return null;
  return (
    <section className="sec" aria-labelledby="packs-h">
      <SectionHead eyebrow="Upcoming" title="Stat packs for the next matches" id="packs-h">
        <Link to="/matches/upcoming" className="btn btn-line">All fixtures</Link>
      </SectionHead>
      {next.length ? (
        <ul className={`grid sm:grid-cols-2 ${COLS[Math.min(next.length, 4)]} gap-4 md:gap-6 mt-8`}>
          {next.map((p) => (
            <li key={p.slug} className="min-w-0">
              <Link to={`/matches/upcoming/${p.slug}`} className="card card-pad card-data flex flex-col h-full hover:border-[var(--acc)]">
                <span className="num text-[13px] text-steel">{fmtDate(p.date)}</span>
                <span className="font-bold text-[18px] leading-tight mt-2">{p.teams}</span>
                <span className="text-[13px] text-steel mt-2">{p.series} · {p.match} · {p.venue}</span>
                <span className="label !text-[color:var(--ink)] mt-auto pt-4">Stat pack <span aria-hidden="true">→</span></span>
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
                {s.next.hasPack ? <Link className="underline" to={`/matches/upcoming/${s.next.slug}`}>Stat pack</Link> : null}
              </span>
            </li>))}
        </ul>) : null}
    </section>
  );
}

export default function Home() {
  return (
    <div className="wrap pt-2 md:pt-4">
      <Hero />
      <Proof />
      <LiveNotes />
      <Moments />
      <Matchups />
      <Graphics />
      <Upcoming />
    </div>
  );
}
