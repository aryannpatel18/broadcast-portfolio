// /graphics: one set per upcoming series (tabs, ?series=<key>; order = data/featured_series.csv priority), then the templates
// and samples. Data: series.json (scripts/export_series.py) and graphics.json. ?only=<id> renders one stage (PNG export).
import { Link, useSearchParams } from "react-router-dom";
import data from "../data/graphics.json";
import sets from "../data/series.json";
import Stage from "../components/Stage.jsx";
import DataGap, { LeagueGap } from "../components/DataGap.jsx";
import { TEMPLATES } from "../components/graphics.jsx";
import { Caveat, CovDot, Fact, Note } from "../components/Dot.jsx";
import { BestMatchups, FactCard, H2HCard, Strip, bigNumberOf, h2hProps } from "../components/stats.jsx";
import { headlineOf, noUrl } from "../lib/facts.js";
import { fmtDate, fmtRange } from "../lib/format.js";

const setOf = (l) => [...l.matchups, ...l.forms, l.opener, l.milestones].filter(Boolean);
const everything = [...sets.series.flatMap((s) => [...s.legs.flatMap(setOf), s.chennai].filter(Boolean)), ...data.graphics];

function Card({ g, through, wide = false }) {
  const T = TEMPLATES[g.template];
  return (
    <article id={g.id} className={wide ? "md:col-span-2" : ""}>
      <h4 className="display text-[17px] mb-2">{g.lead ? `${g.team} lead: ` : ""}{g.title}{g.cov ? <CovDot c={g.cov} note={g.covNote} toVerify={g.toVerify} /> : null}
        {g.flag ? <span className="text-[12px] text-steel ml-2 normal-case">limited availability</span> : null}</h4>
      <Stage id={g.id} dataThrough={through} footer={g.footer} filename={`graphic-${g.id}`}><T g={g} /></Stage>
    </article>
  );
}

function Group({ title, note, children }) {
  return (
    <div className="mt-12">
      <h3 className="display text-[14px] text-key border-b border-rule pb-1">{title}{note ? <Note label={title}>{note}</Note> : null}</h3>
      <div className="grid md:grid-cols-2 gap-x-8 gap-y-12 mt-6">{children}</div>
    </div>
  );
}

function SeriesSet({ s }) {
  const league = s.kind === "league";
  return (
    <div className="mt-12">
      <h2 className="head text-[2rem] md:text-[3rem] leading-tight">{s.title}</h2>
      <p className="mt-2 text-[16px]"><span className="num">{fmtRange(s.start, s.end)}</span> · {s.matches} {s.matches === 1 ? "match" : "matches"} to play{s.confirmed < s.matches ? ` (${s.confirmed} confirmed)` : ""} · next: {s.next.hasPack
        ? <Link className="underline" to={`/matches/upcoming/${s.next.slug}`}>{s.next.team1} v {s.next.team2}, {s.next.match}</Link> : `${s.next.team1} v ${s.next.team2}, ${s.next.match}`}</p>
      {s.captains.length ? <p className="mt-1 text-[14px] text-steel">Captains: {s.captains.map((c) => `${c.player} (${c.team}${s.legs.length > 1 ? `, ${c.format}s` : ""})`).join(" · ")}</p> : null}
      {s.flagged.length ? <p className="mt-1 text-[14px] text-steel">Limited availability: {s.flagged.join(", ")}<Note label="Limited availability">In Australia's latest Test squad, so they may miss BBL matches. They are never used in a team's lead graphic.</Note></p> : null}
      {league ? <LeagueGap comp={s.comp} className="mt-4" /> : <DataGap teams={s.teams} comp={s.comp} className="mt-4" />}
      {s.held.length || s.heldMatchups ? (
        <Caveat className="mt-3" label="Held back by the data gap">
          {s.held.length ? <>{s.held.join("; ")}. </> : null}
          {s.heldMatchups ? `${s.heldMatchups} matchup${s.heldMatchups === 1 ? "" : "s"} hidden because the two players' teams may have met in a match that isn't in our data.` : ""}
        </Caveat>) : null}
      {s.starGraphic || s.facts.length ? (
        <div className="mt-12">
          <h3 className="display text-[14px] text-key border-b border-rule pb-1">Next match: {s.next.team1} v {s.next.team2}</h3>
          {s.starGraphic ? <H2HCard className="mt-6" m={h2hProps(s.starGraphic)} /> : null}
          {s.facts.length ? (
            <Strip className="mt-12">
              {s.facts.map((f) => (
                <FactCard key={f.text} big={bigNumberOf(f.text)} headline={headlineOf(f.text)} sample={f.sample ? noUrl(f.sample) : null}>
                  <Fact f={f} textClass="text-[15px] leading-snug" />
                </FactCard>))}
            </Strip>) : null}
        </div>) : null}
      {s.chennai ? <Group title="The Chennai file: Match 1 at Chepauk"><Card g={s.chennai} through={sets.dataThrough} wide /></Group> : null}
      {s.legs.map((l) => (
        <div key={l.comp}>
          {l.best ? <div className="mt-12"><h3 className="display text-[14px] text-key border-b border-rule pb-1">Best matchups{s.legs.length > 1 ? ` · ${l.label}` : ""}</h3><BestMatchups best={l.best} className="mt-4" /></div> : null}
          {s.legs.length > 1 ? <h3 className="display text-2xl mt-12 border-t-2 border-ink pt-3">{l.label}</h3> : null}
          <Group title="Star matchups" note="Approved star players only; balls faced exclude wides, dismissals credited to the bowler. Ranked by balls; at most two cards a player.">
            {l.matchups.length ? l.matchups.map((g, i) => <Card key={g.id} g={g} through={sets.dataThrough} wide={i === 0} />)
              : <p className="text-steel md:col-span-2">No approved pair has met the minimum balls in this format.</p>}
          </Group>
          <Group title={league ? "Team leads: last five" : "Player form: last five"}>
            {l.forms.length ? l.forms.map((g) => <Card key={g.id} g={g} through={sets.dataThrough} />)
              : <p className="text-steel md:col-span-2">All held back by the data gap.</p>}
          </Group>
          {l.opener ? <Group title="First match: head to head and ground"><Card g={l.opener} through={sets.dataThrough} wide /></Group> : null}
          {l.milestones ? <Group title="Milestone watch"><Card g={l.milestones} through={sets.dataThrough} wide /></Group> : null}
        </div>))}
    </div>
  );
}

export default function Graphics() {
  const [q, setQ] = useSearchParams();
  const only = q.get("only");
  if (only) {
    const g = everything.find((x) => x.id === only);
    if (!g) return <p className="wrap page">No graphic with that id.</p>;
    const T = TEMPLATES[g.template];
    if (q.get("stage") === "full") {
      // Bare 1920x1080 stage over everything, for scripts/export_png.mjs
      return <div className="fixed inset-0 z-50" style={{ background: "#05070d" }}><Stage id={g.id} dataThrough={data.dataThrough} footer={g.footer} bare><T g={g} /></Stage></div>;
    }
    return <section className="wrap page"><Card g={g} through={data.dataThrough} /></section>;
  }
  const cur = sets.series.find((s) => s.key === q.get("series")) || sets.series[0];
  return (
    <section className="wrap page">
      <div className="eyebrow">Graphics</div>
      <h1 className="page-title anim-rise">Graphics for the next big series</h1>
      <p className="page-intro">Star matchups, form and milestones for every upcoming series; each exports as a 1920×1080 PNG.</p>
      {sets.series.length ? (
        <>
          <div className="flex gap-2 mt-6 overflow-x-auto -mx-5 px-5 md:-mx-8 md:px-8 pb-1 [scrollbar-width:none]" role="tablist" aria-label="Series">
            {sets.series.map((s) => (
              <button key={s.key} role="tab" aria-selected={s === cur} onClick={() => setQ({ series: s.key }, { replace: true })}
                className={`display text-xs px-3 py-2 border whitespace-nowrap ${s === cur ? "bg-panel text-panel-ink border-acc" : "border-rule hover:text-live"}`}>{s.title}</button>))}
          </div>
          <SeriesSet key={cur.key} s={cur} />
        </>) : <p className="mt-8 text-steel">No featured series ahead.</p>}
      <div id="templates" className="mt-24 scroll-mt-20">
        <div className="rule2 mb-4" />
        <h2 className="head text-[1.8rem] md:text-[2.6rem]">Templates &amp; samples</h2>
        <Caveat className="mt-2">On-air templates filled with past matches. Data through {fmtDate(data.dataThrough)}.</Caveat>
        <div className="grid md:grid-cols-2 gap-x-8 gap-y-12 mt-6">
          {data.graphics.map((g) => <div key={g.id}><Card g={g} through={data.dataThrough} /><p className="mt-1 text-[13px] text-steel">{g.caption}</p></div>)}
        </div>
      </div>
    </section>
  );
}
