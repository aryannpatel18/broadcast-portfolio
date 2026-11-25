// Home: the next big series first (series.json via scripts/export_home.py), then the other series, the next packs and, lower,
// the live-notes sample. Every name and number comes from generated JSON.
import { Link } from "react-router-dom";
import meta from "../data/meta.json";
import sample from "../data/sampleMatch.json";
import home from "../data/home.json";
import { fixtureState, fmtDate, fmtRange } from "../lib/format.js";
import Stage from "../components/Stage.jsx";
import DataGap from "../components/DataGap.jsx";
import { useCountdown } from "../components/hub.jsx";
import { TEMPLATES } from "../components/graphics.jsx";
import { CovDot, Fact, InfoButton, InfoPanel, Legend, useInfo } from "../components/Dot.jsx";

function Bar({ label, v, max, n, color = "var(--acc)" }) {
  return (
    <div className="grid grid-cols-[104px_1fr_80px] items-center gap-3">
      <span className="display text-[11px] opacity-70">{label}</span>
      <div className="h-3 bg-white/10"><div className="bar h-3 origin-left" style={{ width: `${Math.min(100, (v / max) * 100)}%`, background: color }} /></div>
      <span className="num text-sm text-right">{n}</span>
    </div>
  );
}

function Countdown({ date }) {
  const cd = useCountdown(date);
  if (!cd) return <span className="num text-[2.6rem] leading-none">–</span>;
  if (cd.started) return <span className="display text-2xl text-live">Under way</span>;
  return <span className="flex gap-6">{[["days", cd.days], ["hours", cd.hours]].map(([l, v]) => (
    <span key={l}><span className="num text-[3rem] md:text-[4rem] leading-none text-live block">{v}</span><span className="display text-[11px] text-steel">{l}</span></span>))}</span>;
}

function Hero({ s }) {
  const g = s.graphic, T = g ? TEMPLATES[g.template] : null, n = s.next;
  const unit = n.competition.startsWith("test") ? "Test" : "match";
  return (
    <section className="anim-rise">
      <div className="display text-sm text-live">{s.played ? "Next match" : "The next big series"} · {n.match} · {n.venue}</div>
      <div className="flex flex-wrap items-end justify-between gap-x-10 gap-y-5 mt-2">
        <div>
          <h1 className="head text-[2.6rem] md:text-[5rem] leading-[1]">{s.title}</h1>
          <p className="mt-3 text-lg"><span className="num">{fmtRange(s.start, s.end)}</span> · {s.matches} {s.matches === 1 ? unit : unit === "Test" ? "Tests" : "matches"}{s.kind === "national" ? ` · ${n.team1} v ${n.team2}` : ""}</p>
        </div>
        <Countdown date={n.date} />
      </div>
      <div className="grid grid-cols-12 gap-x-3 md:gap-x-8 gap-y-8 mt-8">
        {T ? (
          <div className="col-span-12 lg:col-span-8">
            <Stage id={g.id} dataThrough={home.dataThrough} footer={g.footer} filename={`graphic-${g.id}`}><T g={g} /></Stage>
            <p className="text-[13px] text-steel mt-1">{g.title}<CovDot c={g.cov} note={g.covNote} /></p>
          </div>) : null}
        <div className={`col-span-12 ${T ? "lg:col-span-4" : ""}`}>
          <div className="display text-[12px] text-live">Star facts</div>
          <ul className="mt-2">
            {s.facts.map((f) => <li key={f.text} className="border-t border-rule py-3"><Fact f={f} textClass="text-[16px] leading-snug" /></li>)}
          </ul>
          <div className="flex flex-wrap gap-3 mt-4">
            <Link to={`/graphics?series=${s.key}`} className="display text-[13px] bg-live px-4 py-2">Graphics set</Link>
            {n.hasPack ? <Link to={`/matches/upcoming/${n.slug}`} className="display text-[13px] border border-current px-4 py-2 hover:text-live">Notes pack</Link> : null}
          </div>
        </div>
      </div>
      {s.kind === "national" ? <DataGap teams={[n.team1, n.team2]} comp={n.competition} className="mt-6" /> : null}
      <Legend className="mt-4" />
    </section>
  );
}

export default function Home() {
  const ts = sample.topScorer, bb = sample.bestBowler;
  const iPar = useInfo();
  const next = home.next.filter((p) => fixtureState(p) === "upcoming");
  return (
    <div className="mx-auto max-w-[1200px] px-4 mt-8 md:mt-10 pb-8">
      {home.hero ? <Hero s={home.hero} /> : <h1 className="head text-[2.6rem] md:text-[4rem]">No featured series ahead</h1>}

      {home.others.length ? (
        <section className="mt-16 md:mt-24">
          <div className="rule2 mb-4" />
          <h2 className="head text-[1.8rem] md:text-[2.6rem]">Also coming up</h2>
          <ul className="grid sm:grid-cols-2 lg:grid-cols-3 gap-x-8 gap-y-10 mt-6">
            {home.others.map((s) => (
              <li key={s.key} className="border-t-[3px] border-ink pt-3">
                <div className="num text-[13px] text-steel">{fmtRange(s.start, s.end)}</div>
                <Link to={`/graphics?series=${s.key}`} className="display text-2xl leading-tight block mt-1 hover:text-live">{s.title}</Link>
                <p className="text-[15px] mt-2">Next: {s.next.team1} v {s.next.team2}, {s.next.match}, <span className="whitespace-nowrap">{fmtDate(s.next.date)}</span>, {s.next.venue}.</p>
                {s.star ? <p className="text-[14px] text-steel mt-2">Star matchup: {s.star}</p> : null}
                <div className="flex flex-wrap gap-x-5 gap-y-1 mt-3 display text-[12px]">
                  <Link className="underline" to={`/graphics?series=${s.key}`}>{s.cards} graphics</Link>
                  {s.next.hasPack ? <Link className="underline" to={`/matches/upcoming/${s.next.slug}`}>Notes pack</Link> : null}
                </div>
              </li>))}
          </ul>
        </section>) : null}

      {next.length ? (
        <section className="mt-16 md:mt-24">
          <div className="rule2 mb-4" />
          <div className="flex flex-wrap items-baseline justify-between gap-2"><h2 className="head text-[1.8rem] md:text-[2.6rem]">Next notes packs</h2>
            <Link to="/matches/upcoming" className="display text-xs border-b-2 border-current">All fixtures</Link></div>
          <ul className="mt-4">
            {next.map((p) => (
              <li key={p.slug} className="border-t border-rule">
                <Link to={`/matches/upcoming/${p.slug}`} className="grid grid-cols-[auto_1fr] gap-x-5 py-2.5 items-baseline hover:text-live">
                  <span className="num text-[14px] whitespace-nowrap">{fmtDate(p.date)}</span>
                  <span><span className="display text-[16px]">{p.teams}</span><span className="block text-[13px] text-steel">{p.series} · {p.match} · {p.venue}</span></span>
                </Link>
              </li>))}
          </ul>
        </section>) : null}

      <div className="grid grid-cols-12 gap-x-4 md:gap-x-8 gap-y-8 mt-16 md:mt-24">
      {/* Live notes sample */}
      <section className="col-span-12 lg:col-span-7">
        <div className="rule2 mb-4" />
        <div className="display text-sm text-live">Live notes sample · {sample.label} · {fmtDate(sample.date)}</div>
        <h2 className="head text-3xl md:text-5xl mt-2">{sample.result}</h2>
        <p className="mt-4 text-lg leading-relaxed max-w-[65ch]">The match replayed over by over: one on-air line per over, the worm against par and the chase look-up.</p>
        <div className="grid grid-cols-2 gap-6 mt-6 border-t border-rule pt-4">
          <div>
            <div className="num text-[4rem] md:text-[5.5rem] leading-none text-live">{ts.runs}</div>
            <div className="mt-1">{ts.name}, off {ts.balls}</div>
            <div className="display text-[11px] text-steel">top score · strike rate {ts.sr.toFixed(1)}</div>
          </div>
          <div>
            <div className="num text-[4rem] md:text-[5.5rem] leading-none">{bb.wickets}-{bb.runs}</div>
            <div className="mt-1">{bb.name}, {bb.overs} overs</div>
            <div className="display text-[11px] text-steel">best bowling</div>
          </div>
        </div>
        <Link to="/matches/live" className="display text-xs inline-block mt-5 border-b-2 border-current">Open the live notes</Link>
      </section>
      <aside className="col-span-12 lg:col-span-5 lg:pt-[23px]">
        <div className="data-panel cut p-5">
          <div className="display text-xs opacity-70">{sample.label} · {sample.city} · {fmtDate(sample.date)}</div>
          <div className="mt-4 grid gap-4">
            {home.samplePar.map((p) => (
              <div key={p.team} className="border-b border-white/10 pb-3">
                <div className="flex items-baseline justify-between">
                  <span className="display text-base">{p.team}</span>
                  <span className="num text-3xl">{p.score}<span className="text-sm opacity-60"> ({p.over} ov)</span></span>
                </div>
                <div className="mt-2 grid gap-1.5">
                  <Bar label="Run rate" v={p.run_rate} max={Math.max(p.run_rate, p.par_rr)} n={p.run_rate.toFixed(2)} />
                  <Bar label="Par rate" v={p.par_rr} max={Math.max(p.run_rate, p.par_rr)} n={p.par_rr.toFixed(2)} color="#5b6b8f" />
                </div>
                <div className="text-xs opacity-60 mt-1">Par after {p.over} overs: <span className="num">{p.par}</span></div>
              </div>
            ))}
          </div>
          <div className="mt-3 text-xs opacity-70">What is par?<InfoButton open={iPar.open} onClick={iPar.toggle} controls={iPar.id} label="What par means" /></div>
          <InfoPanel info={iPar} className="!text-[color:inherit] opacity-70">Par = average score at that point, men's T20Is between full members since {home.samplePar[0].par_since} ({home.samplePar.map((p) => `${p.team}: ${p.par_n} innings`).join(", ")}). Built from {meta.nMatches.toLocaleString("en-IN")} matches of Cricsheet ball-by-ball data.</InfoPanel>
        </div>
      </aside>
      </div>
    </div>
  );
}
