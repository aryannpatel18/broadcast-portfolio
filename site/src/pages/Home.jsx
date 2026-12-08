// Home, story-first (redesign, 8 Dec 2026): one headline finding (hero), three flagship analysis stories as scroll blocks
// (question -> chart -> moment -> use on air -> full piece), then what I can deliver (notes packs, graphics, live notes), then contact.
// Every name and number comes from generated JSON: stories.json (scripts/export_stories.py), home.json, sampleMatch.json.
import { Link } from "react-router-dom";
import meta from "../data/meta.json";
import sample from "../data/sampleMatch.json";
import home from "../data/home.json";
import S from "../data/stories.json";
import { fixtureState, fmtDate, fmtRange } from "../lib/format.js";
import Stage from "../components/Stage.jsx";
import DataGap from "../components/DataGap.jsx";
import { useCountdown } from "../components/hub.jsx";
import { TEMPLATES } from "../components/graphics.jsx";
import { CovDot, Fact, InfoButton, InfoPanel, useInfo } from "../components/Dot.jsx";
import { BestMatchups, CompareBars, H2HCard, LowerThird, MomentCard, Reveal, StatCard, Strip, WinLine, h2hProps, sideLine, useWinLine } from "../components/stats.jsx";
import { STORY } from "../components/arcs.jsx";

function Hero() {
  const h = S.hero;
  const line = useWinLine(h.id);
  return (
    <section className="anim-rise" aria-labelledby="hero-h">
      <div className="label !text-live">{h.kicker} · {fmtDate(h.date)}</div>
      <h1 id="hero-h" className="head text-[2.3rem] sm:text-[3rem] md:text-[4.2rem] mt-2 max-w-[20ch]">{h.headline}</h1>
      <div className="grid grid-cols-12 gap-x-6 gap-y-6 mt-8">
        <div className="col-span-12 lg:col-span-7">
          <LowerThird kicker={`${h.series} · ${h.result}`} name={h.title} line={h.situation} value={h.big} valueLabel="pts" />
        </div>
        <div className="col-span-12 lg:col-span-5 grid grid-cols-3 gap-3 content-start">
          <StatCard value={`${h.before}%`} label={`${h.battingTeam} before`} />
          <StatCard value={`${h.after}%`} label="after it" accent />
          <StatCard value={`${h.later}%`} label={h.laterLabel} />
        </div>
      </div>
      {/* Large single-chart section: the hero's win line, full width */}
      <figure className="card p-4 md:p-6 mt-6">
        <figcaption className="flex flex-wrap justify-between gap-x-6 gap-y-1 mb-3">
          <span className="font-bold text-[16px]">{h.battingTeam}&rsquo;s win chance, ball by ball</span>
          <span className="text-[12px] text-steel max-w-[60ch]">{h.sample}</span>
        </figcaption>
        {line ? <WinLine {...sideLine(line, h.battingTeam, h.teams)} split={line.inn2} mark={line.start} markEnd={line.end} height={340} />
          : <div className="h-[340px] bg-track" aria-hidden="true" />}
      </figure>
    </section>
  );
}

function Countdown({ date }) {
  const cd = useCountdown(date);
  if (!cd) return null;
  if (cd.started) return <span className="label !text-live">Under way</span>;
  return <span className="flex gap-5">{[["days", cd.days], ["hours", cd.hours]].map(([l, v]) => (
    <span key={l}><span className="big text-[44px] text-live block">{v}</span><span className="label">{l}</span></span>))}</span>;
}

function NextSeries({ s }) {
  const g = s.graphic, T = g ? TEMPLATES[g.template] : null, n = s.next;
  const unit = n.competition.startsWith("test") ? "Test" : "match";
  return (
    <div>
      <div className="flex flex-wrap items-end justify-between gap-x-8 gap-y-4">
        <div>
          <div className="label !text-live">{s.played ? "Next match" : "The next big series"} · {n.match} · {n.venue}</div>
          <h3 className="head text-[1.7rem] md:text-[2.2rem] mt-1">{s.title}</h3>
          <p className="mt-1 text-[15px] text-steel"><span className="num">{fmtRange(s.start, s.end)}</span> · {s.matches} {s.matches === 1 ? unit : unit === "Test" ? "Tests" : "matches"}{s.kind === "national" ? ` · ${n.team1} v ${n.team2}` : ""}</p>
        </div>
        <Countdown date={n.date} />
      </div>
      <div className="grid grid-cols-12 gap-x-6 gap-y-6 mt-5">
        {T ? (
          <div className="col-span-12 lg:col-span-7">
            <Stage id={g.id} dataThrough={home.dataThrough} footer={g.footer} filename={`graphic-${g.id}`}><T g={g} /></Stage>
            <p className="text-[13px] text-steel mt-1">{g.title}<CovDot c={g.cov} note={g.covNote} /></p>
          </div>) : null}
        <div className={`col-span-12 ${T ? "lg:col-span-5" : ""}`}>
          <div className="label">Star facts</div>
          <ul className="mt-2 divide-hair">
            {s.facts.map((f) => <li key={f.text} className="py-3"><Fact f={f} textClass="text-[15px] leading-snug" /></li>)}
          </ul>
          <div className="flex flex-wrap gap-3 mt-4">
            <Link to={`/graphics?series=${s.key}`} className="btn">Graphics set</Link>
            {n.hasPack ? <Link to={`/matches/upcoming/${n.slug}`} className="btn btn-line">Notes pack</Link> : null}
          </div>
        </div>
      </div>
      {s.kind === "national" ? <DataGap teams={[n.team1, n.team2]} comp={n.competition} className="mt-5" /> : null}
    </div>
  );
}

function LiveSample() {
  const ts = sample.topScorer, bb = sample.bestBowler;
  const iPar = useInfo();
  const max = Math.max(...home.samplePar.flatMap((p) => [p.run_rate, p.par_rr]));
  return (
    <div className="grid grid-cols-12 gap-x-6 gap-y-6">
      <div className="col-span-12 lg:col-span-6">
        <div className="label !text-live">Live notes · {sample.label} · {fmtDate(sample.date)}</div>
        <h3 className="head text-[1.7rem] md:text-[2.2rem] mt-1">{sample.result}</h3>
        <p className="mt-2 text-[15px] max-w-[60ch]">One on-air line for every over of the sample match, with the worm against par and the chase look-up.</p>
        <div className="grid grid-cols-2 gap-3 mt-5">
          <StatCard value={ts.runs} label="top score" accent sub={`${ts.name}, off ${ts.balls}`} sample={`strike rate ${ts.sr.toFixed(1)}`} />
          <StatCard value={`${bb.wickets}-${bb.runs}`} label="best bowling" sub={`${bb.name}, ${bb.overs} overs`} />
        </div>
        <Link to="/matches/live" className="btn mt-5">Open the live notes <span aria-hidden="true">→</span></Link>
      </div>
      <div className="col-span-12 lg:col-span-6">
        <div className="card card-data p-5">
          <div className="label">{sample.label} · {sample.city} · run rate v par</div>
          <div className="mt-4 space-y-5">
            {home.samplePar.map((p) => (
              <div key={p.team}>
                <div className="flex items-baseline justify-between mb-2">
                  <span className="font-bold uppercase tracking-[0.03em] text-[15px]">{p.team}</span>
                  <span><span className="big text-[30px]">{p.score}</span> <span className="num text-[13px] text-steel">({p.over} ov)</span></span>
                </div>
                <CompareBars max={max} rows={[{ label: "Run rate", v: p.run_rate, text: p.run_rate.toFixed(2), key: p.run_rate >= p.par_rr },
                  { label: "Par rate", v: p.par_rr, text: p.par_rr.toFixed(2) }]} />
                <div className="text-[12px] text-steel mt-1">Par after {p.over} overs: <span className="num">{p.par}</span></div>
              </div>))}
          </div>
          <div className="mt-4 text-[12px] text-steel">What is par?<InfoButton open={iPar.open} onClick={iPar.toggle} controls={iPar.id} label="What par means" /></div>
          <InfoPanel info={iPar}>Par = average score at that point, men's T20Is between full members since {home.samplePar[0].par_since} ({home.samplePar.map((p) => `${p.team}: ${p.par_n} innings`).join(", ")}). Built from {meta.nMatches.toLocaleString("en-IN")} matches of Cricsheet ball-by-ball data.</InfoPanel>
        </div>
      </div>
    </div>
  );
}

function SectionTitle({ kicker, title, id, children }) {
  return (
    <div className="border-t border-rule pt-5 flex flex-wrap items-end justify-between gap-3">
      <div><div className="label">{kicker}</div><h2 id={id} className="head text-[1.9rem] md:text-[2.6rem] mt-1">{title}</h2></div>
      {children}
    </div>
  );
}

function Moments() {
  if (!S.moments?.length) return null;
  return (
    <section className="mt-14 md:mt-20" aria-labelledby="moments-h">
      <SectionTitle kicker="Turning Points" title="Big moments" id="moments-h">
        <Link to="/analysis/turning-points" className="btn btn-line">All turning points</Link>
      </SectionTitle>
      <p className="text-[15px] text-steel mt-3 max-w-[65ch]">World Cup matches, the big four against each other, and star players in the IPL and WPL, since 2024. Each line is the batting side&rsquo;s win chance through the match; the shaded band is the moment.</p>
      <Strip always className="mt-8">{S.moments.map((m) => <MomentCard key={m.id} m={m} />)}</Strip>
    </section>
  );
}

function HeadToHead() {
  const h = S.h2h;
  if (!h?.star && !h?.best?.bowler?.length && !h?.best?.batter?.length) return null;
  return (
    <section className="onair-band bleed mt-16 md:mt-24" aria-labelledby="h2h-h">
      <div className="mx-auto max-w-[1200px] px-4 py-10 md:py-14">
        <div className="label !text-live">Head to head · {h.series}</div>
        <h2 id="h2h-h" className="head text-[1.9rem] md:text-[2.6rem] mt-1">Next up: {h.next.team1} v {h.next.team2}</h2>
        <div className="grid grid-cols-12 gap-x-8 gap-y-8 mt-8">
          {h.star ? <Reveal className="col-span-12 lg:col-span-7"><H2HCard m={h2hProps(h.star)} /></Reveal> : null}
          <div className={`col-span-12 ${h.star ? "lg:col-span-5" : ""}`}>
            <h3 className="font-extrabold text-[20px]">Best matchups in the series</h3>
            <BestMatchups best={h.best} className="mt-3" stacked />
          </div>
        </div>
      </div>
    </section>
  );
}

export default function Home() {
  const next = home.next.filter((p) => fixtureState(p) === "upcoming");
  return (
    <div className="mx-auto max-w-[1200px] px-4 mt-8 md:mt-12 pb-4">
      <Hero />
      <Moments />

      <nav aria-label="Stories on this page" className="mt-12 flex flex-wrap gap-2">
        {S.stories.map((s, i) => <a key={s.key} href={`#story-${s.key}`} className="btn btn-line !text-[12px]"><span className="num text-steel">0{i + 1}</span> {s.kicker}</a>)}
      </nav>

      <HeadToHead />

      {S.stories.map((s) => { const C = STORY[s.key]; return <Reveal key={s.key} className="mt-12 md:mt-20 border-t border-rule pt-8"><C s={s} /></Reveal>; })}

      <section className="mt-16 md:mt-24" aria-labelledby="deliver">
        <SectionTitle kicker="What I can deliver" title="Notes, graphics and live lines for your next match" id="deliver">
          <Link to="/matches/upcoming" className="btn btn-line">All fixtures</Link>
        </SectionTitle>
        {next.length ? (
          <ul className="grid sm:grid-cols-2 lg:grid-cols-4 gap-3 mt-6">
            {next.map((p) => (
              <li key={p.slug}>
                <Link to={`/matches/upcoming/${p.slug}`} className="card card-data block p-4 h-full hover:border-[var(--acc)]">
                  <div className="num text-[13px] text-steel">{fmtDate(p.date)}</div>
                  <div className="font-bold text-[17px] leading-tight mt-1">{p.teams}</div>
                  <div className="text-[13px] text-steel mt-1">{p.series} · {p.match} · {p.venue}</div>
                  <div className="label !text-[color:var(--ink)] mt-3">Notes pack <span aria-hidden="true">→</span></div>
                </Link>
              </li>))}
          </ul>) : null}
        {home.hero ? <div className="mt-12"><NextSeries s={home.hero} /></div> : null}
        {home.others.length ? (
          <ul className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3 mt-10">
            {home.others.map((s) => (
              <li key={s.key} className="card p-4">
                <div className="num text-[13px] text-steel">{fmtRange(s.start, s.end)}</div>
                <Link to={`/graphics?series=${s.key}`} className="font-extrabold text-[20px] leading-tight block mt-1 hover:text-live">{s.title}</Link>
                <p className="text-[14px] mt-2">Next: {s.next.team1} v {s.next.team2}, {s.next.match}, <span className="whitespace-nowrap">{fmtDate(s.next.date)}</span>, {s.next.venue}.</p>
                {s.star ? <p className="text-[13px] text-steel mt-2">Star matchup: {s.star}</p> : null}
                <div className="flex flex-wrap gap-x-5 gap-y-1 mt-3 label !text-[color:var(--ink)]">
                  <Link className="underline" to={`/graphics?series=${s.key}`}>{s.cards} graphics</Link>
                  {s.next.hasPack ? <Link className="underline" to={`/matches/upcoming/${s.next.slug}`}>Notes pack</Link> : null}
                </div>
              </li>))}
          </ul>) : null}
        <div className="mt-14 border-t border-hair pt-8"><LiveSample /></div>
      </section>

    </div>
  );
}
