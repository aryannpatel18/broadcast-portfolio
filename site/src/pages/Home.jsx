// Home: "Match-day Edition" (docs/design-brief-v2.md). Every name and number comes from generated JSON.
import { Link } from "react-router-dom";
import meta from "../data/meta.json";
import sample from "../data/sampleMatch.json";
import graphics from "../data/graphics.json";
import home from "../data/home.json";
import { fmtDate } from "../lib/format.js";
import { Fact, InfoButton, InfoPanel, Legend, Note, useInfo } from "../components/Dot.jsx";
import DataGap from "../components/DataGap.jsx";
import { headlineOf } from "../lib/facts.js";

const pack = home.lead.pack; // only the parts Home shows (scripts/export_home.py); packs load per page
const matchup = graphics.graphics.find((g) => g.id === "matchup-men");
const TEAM = { India: "#1d4ed8", "New Zealand": "#e5e7eb" };
const ord = (n) => n + (["th", "st", "nd", "rd"][(n % 100 > 10 && n % 100 < 14) ? 0 : n % 10] || "th");

function Bar({ label, v, max, n, color = "var(--acc)" }) {
  return (
    <div className="grid grid-cols-[104px_1fr_80px] items-center gap-3">
      <span className="display text-[11px] opacity-70">{label}</span>
      <div className="h-3 bg-white/10"><div className="bar h-3 origin-left" style={{ width: `${Math.min(100, (v / max) * 100)}%`, background: color }} /></div>
      <span className="num text-sm text-right">{n}</span>
    </div>
  );
}

function Stat({ k, v, sub, keyNum }) {
  return (
    <div>
      <div className={`num text-3xl leading-none ${keyNum ? "text-live" : ""}`}>{v}</div>
      <div className="display text-[10px] opacity-60 mt-1">{k}</div>
      {sub ? <div className="text-[11px] opacity-50">{sub}</div> : null}
    </div>
  );
}

// 16:9 graphic: always the studio palette, whatever the page theme.
function Matchup() {
  const [t, a] = [matchup.lines["T20Is"], matchup.lines["All T20 in the data"]];
  const s = home.matchupStory;
  const dim = "#8b93a7", gold = "#e8b04b";
  const allLab = `All T20 (${["T20Is", ...a.comps.slice(1)].join(" + ")})`;
  const srMax = Math.max(s.v_bowler.sr, s.v_style.sr);
  return (
    <div className="onair-card relative overflow-hidden text-[#f5f3ee] md:aspect-video" style={{ background: "linear-gradient(120deg,#05070d 0%,#111a33 60%,#05070d 100%)" }}>
      <div className="absolute inset-y-0 left-0 w-2" style={{ background: TEAM["New Zealand"] }} />
      <div className="absolute inset-y-0 right-0 w-2" style={{ background: TEAM.India }} />
      <div className="relative md:absolute md:inset-0 px-[6%] py-6 md:py-[3.5%] flex flex-col gap-4 md:gap-0 md:justify-between">
        <div>
          <div className="display text-[clamp(10px,1.2vw,15px)]" style={{ color: gold }}>The matchup · bowler v batter</div>
          <div className="anton uppercase leading-[.9] text-[clamp(28px,4.6vw,66px)] mt-1">{matchup.bowler} <span style={{ color: dim }}>v</span> {matchup.batter}</div>
        </div>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-2 md:gap-[1.6%]">
          {s.dismissals.map((x, k) => (
            <div key={k} className="border-l-2 pl-2 py-1" style={{ borderColor: gold, background: "rgba(255,255,255,.04)" }}>
              <div className="display text-[clamp(9px,.95vw,12px)]" style={{ color: gold }}>Out {k + 1} · {fmtDate(x.date)}</div>
              <div className="text-[clamp(11px,1.1vw,15px)] leading-tight mt-0.5">{x.comp}{x.match_no ? `, ${ord(x.match_no)} match` : ""} · {x.bat_team} v {x.bowl_team}</div>
              <div className="display text-[clamp(10px,1vw,13px)] mt-0.5">{x.how} · ball {x.over}</div>
            </div>
          ))}
        </div>
        <div className="grid gap-1.5">
          <div className="display text-[clamp(9px,.95vw,12px)]" style={{ color: dim }}>{matchup.batter}'s strike rate, {s.comps.join(" + ")}</div>
          {[[`v ${matchup.bowler}`, s.v_bowler, gold], [`v all ${s.style} bowlers`, s.v_style, "#5b6b8f"]].map(([lab, l, c]) => (
            <div key={lab} className="grid grid-cols-[minmax(0,34%)_1fr_auto] items-center gap-3">
              <span className="text-[clamp(11px,1.1vw,15px)] truncate">{lab}</span>
              <div className="h-[clamp(8px,1vw,14px)] bg-white/10"><div className="bar h-full origin-left" style={{ width: `${(l.sr / srMax) * 100}%`, background: c }} /></div>
              <span className="anton text-[clamp(16px,2vw,28px)]">{l.sr} <span className="font-sans text-[clamp(9px,.9vw,12px)] tracking-wider" style={{ color: dim }}>{l.balls} balls</span></span>
            </div>
          ))}
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5 md:gap-[5%]">
          {[["T20Is", t], [allLab, a]].map(([lab, l]) => (
            <div key={lab} className="border-t-2 pt-2" style={{ borderColor: gold }}>
              <div className="display text-[clamp(10px,1.1vw,14px)]">{lab}</div>
              <div className="text-[clamp(9px,.85vw,11px)] mb-1.5" style={{ color: dim }}>since {l.since} · {l.matches} matches</div>
              <div className="grid grid-cols-4 gap-[4%] items-end">
                {[["dismissals", l.outs], ["balls", l.balls], ["runs", l.runs], ["SR", l.sr]].map(([k, v], i) => (
                  <div key={k}>
                    <div className={`anton leading-none ${i ? "text-[clamp(18px,2.6vw,38px)]" : "text-[clamp(28px,4.2vw,60px)]"}`} style={i ? null : { color: gold }}>{v}</div>
                    <div className="display text-[clamp(8px,.9vw,11px)] mt-1" style={{ color: dim }}>{k}</div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
        <div className="text-[clamp(8px,.85vw,11px)]" style={{ color: dim }}>Cricsheet ball-by-ball · data through {fmtDate(graphics.dataThrough)} · {matchup.footer.coverage} · bowler style known for {s.type_coverage_pct}% of balls faced · The Hundred left out</div>
      </div>
    </div>
  );
}

export default function Home() {
  const ts = sample.topScorer, bb = sample.bestBowler;
  const fx = pack.fixture, v = pack.venue, h = pack.h2h;
  const best = pack.facts.top.find((f) => f.id === home.lead.fact_id);
  const more = pack.facts.top.filter((f) => f.id !== best.id).slice(0, 3);
  const headline = headlineOf(best.text);
  const iH2h = useInfo(), iPar = useInfo(), iNext = useInfo();
  const [t1, t2] = [fx.team1, fx.team2];
  const nextPack = home.lead.is_next ? null : { fixture: home.lead.nextFixture };
  return (
    <div className="mx-auto max-w-[1200px] px-4 grid grid-cols-12 gap-x-4 md:gap-x-8 gap-y-12 md:gap-y-16 mt-8 md:mt-12">
      {/* Lead: the next published pack with a fully checked ("clear") fact */}
      <section className="col-span-12 lg:col-span-7 anim-rise">
        <div className="display text-sm text-live">{home.lead.is_next ? "Next up" : "Coming up"} · {t1} v {t2}, {fx.match_no} · {fx.venue} · {fmtDate(fx.date)}{fx.venue_full && fx.venue_full !== fx.venue ? <Note label="Full ground name">{fx.venue_full}, {fx.city}.</Note> : null}</div>
        <h1 className="head text-[2.4rem] md:text-[4rem] mt-3">{headline}</h1>
        <Fact f={best} className="mt-4 max-w-[65ch]" textClass="text-lg leading-relaxed" />
        <DataGap teams={[t1, t2]} comp={fx.competition} className="mt-4" />
        <Legend className="mt-3" />
        <div className="mt-8 border-t border-rule pt-4 max-w-[65ch]">
          <div className="display text-xs text-steel mb-3">Also in the notes</div>
          <ul className="grid gap-3">
            {more.map((f) => (
              <li key={f.id} className="border-b border-[color:var(--rule-soft)] pb-3 break-words">
                <Fact f={f} />
              </li>
            ))}
          </ul>
          {nextPack ? (
            <div className="mt-4">
              <p className="text-[15px]">Before that: <Link className="underline" to={`/matches/upcoming/${nextPack.fixture.slug}`}>{nextPack.fixture.team1} v {nextPack.fixture.team2}, {nextPack.fixture.match_no}, {fmtDate(nextPack.fixture.date)}</Link>
                <InfoButton open={iNext.open} onClick={iNext.toggle} controls={iNext.id} label="Why this one isn't the lead" /></p>
              <InfoPanel info={iNext}>The lead is the next pack with a checked fact; this earlier pack has none yet.</InfoPanel>
            </div>
          ) : null}
        </div>
      </section>
      <aside className="col-span-12 lg:col-span-5 anim-rise" style={{ animationDelay: "60ms" }}>
        <div className="data-panel cut p-5">
          <div className="display text-xs opacity-70">{fx.series} · {fx.venue}</div>
          <div className="mt-5 display text-[11px] opacity-60">Head to head, {fx.format}s</div>
          <div className="flex items-baseline justify-between mt-1">
            <span className="display text-base">{t1}</span>
            <span className="num text-5xl"><span className="text-live">{h.wins[t1]}</span><span className="opacity-40 mx-2">–</span>{h.wins[t2]}</span>
            <span className="display text-base">{t2}</span>
          </div>
          <div className="text-xs opacity-60 mt-1">{h.matches} matches</div>
          <div className="mt-4 grid gap-2">
            <Bar label={`${t1} wins`} v={h.wins[t1]} max={h.matches} n={`${h.wins[t1]} of ${h.matches}`} />
            <Bar label={`${t2} wins`} v={h.wins[t2]} max={h.matches} n={`${h.wins[t2]} of ${h.matches}`} />
          </div>
          {v.matched && v.matches ? (
            <div className="grid grid-cols-3 gap-4 mt-5 pt-4 border-t border-white/10">
              <Stat k="matches here" v={v.matches} />
              <Stat k="avg 1st inns" v={v.avg_first_innings} />
              <Stat k="bat 1st won" v={`${v.results.bat_first_won}/${v.results.n}`} />
            </div>
          ) : null}
          <div className="mt-4 text-sm opacity-80">Last meeting: {fmtDate(h.last5[0].date)}, {h.last5[0].result}.<InfoButton open={iH2h.open} onClick={iH2h.toggle} controls={iH2h.id} label="About these numbers" /></div>
          <InfoPanel info={iH2h} className="!text-[color:inherit] opacity-70">{fx.format}s in the data since {h.since.slice(0, 4)}{h.other ? `; ${h.other} no result or tied` : ""}. Ground: {fx.venue_full}, {v.matches} matches{v.matches < 10 ? " (small sample)" : ""}; average first innings from {v.n_first_innings} innings. Cricsheet withholds Afghanistan matches.</InfoPanel>
          <Link to={`/matches/upcoming/${fx.slug}`} className="display text-xs inline-block mt-4 px-3 py-2" style={{ background: "var(--acc)", color: "#0a0a0a" }}>Open the notes pack</Link>
        </div>
      </aside>

      {/* Graphic */}
      <section className="col-span-12">
        <div className="rule2 mb-4" />
        <div className="flex flex-wrap items-baseline justify-between gap-2 mb-4">
          <h2 className="head text-3xl md:text-5xl">{matchup.bowler} has dismissed {matchup.batter} {matchup.lines["All T20 in the data"].outs} times in {matchup.lines["All T20 in the data"].balls} balls</h2>
          <Link to="/graphics" className="display text-xs border-b-2 border-current">Graphics package</Link>
        </div>
        <Matchup />
      </section>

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
  );
}
