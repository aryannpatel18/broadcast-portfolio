// Stat Storylines (/storylines). Data: storylines.json (scripts/export_storylines.py, from analysis/storylines) plus the
// source pages' JSON for each graphic. Filter by audience: /storylines?for=australia|india|wpl. Every number from the JSON.
import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import data from "../data/storylines.json";
import meta from "../data/meta.json";
import sw from "../data/swingers.json";
import bbl from "../data/bbl.json";
import wpl from "../data/wpl.json";
import cap from "../data/captains.json";
import turning from "../data/turning.json";
import Stage from "../components/Stage.jsx";
import { CaptainsCall, DidYouKnow, Matchup, Milestones, PhaseGapCard, PowerSurgeCard, SwingerCard, TeamCard, TurningPoint } from "../components/graphics.jsx";
import { fmtDate } from "../lib/format.js";

const AUD = data.audiences;
const COV = { clear: ["cov-clear", "clear"], "may be incomplete": ["cov-gap", "may be incomplete"], "not checked": ["cov-unchecked", "not checked"],
  "labelled model": ["cov-unchecked", "model: expected values"], "unchecked, to verify": ["cov-gap", "to verify"] };
const PH = [["powerplay", "Powerplay 1-6"], ["middle", "Middle 7-15"], ["death", "Death 16-20"]];

function Graphic({ s, lines }) {
  const k = s.key;
  if (k === "sundar") {
    const c = sw.comps.find((x) => x.key === sw.lead.comp);
    return <SwingerCard x={sw.lead} comp={`${sw.lead.compLabel}${c?.view ? `, ${c.view.toLowerCase()}` : ""}`} />;
  }
  if (k === "surge") return <PowerSurgeCard x={bbl.surge} seasons={`2020/21-${bbl.lastSeason}`} />;
  if (k === "wpl_gap") return <PhaseGapCard x={wpl.gap} />;
  if (k === "dc_finals") {
    const T = wpl.teams.find((t) => t.team === "Delhi Capitals");
    return <TeamCard t={T} season={wpl.lastSeason} league={wpl.leagueRpo} comp="WPL" P={PH}
      foot={<>Finals: {wpl.dc.finals}, titles: {wpl.dc.titles} · lost {wpl.dc.lost.map((f) => `${f.season} to ${f.to}`).join(", ")}</>} />;
  }
  if (k === "captains_call") return <CaptainsCall x={cap.lead} />;
  if (k === "turning") {
    const x = turning.matches.filter((m) => m.date.startsWith("2026")).sort((a, b) => Math.abs(b.swing) - Math.abs(a.swing))[0];
    return lines ? <TurningPoint x={x} line={lines[String(x.id)]} /> : null;
  }
  if (s.g && s.g.lines) return <Matchup g={s.g} />;
  if (s.g && s.g.items) return <Milestones g={s.g} />;
  if (s.g && s.g.fact) return <DidYouKnow g={s.g} />;
  return null;
}

function Card({ s, lines }) {
  const tv = s.verify && !s.verify.verified;
  const cov = tv ? COV["unchecked, to verify"] : s.verify?.verified ? ["cov-clear", "verified by Aryan"] : COV[s.coverage];
  const fname = `storyline-${s.rank}-${s.key.replace(/_/g, "-")}`;
  return (
    <article className="grid grid-cols-12 gap-x-4 md:gap-x-6 gap-y-5 pt-6 mt-12 border-t-4 border-double border-rule" id={s.key}>
      <div className="col-span-12 lg:col-span-5">
        <div className="display text-sm text-live">
          #{s.rank} · {AUD[s.audience]}{s.new ? " · new" : ""} <span className={`cov ${cov[0]} ml-2`}>{cov[1]}</span>
        </div>
        <h2 className="head text-2xl md:text-3xl mt-2">{s.headline}</h2>
        <div className="data-panel cut p-4 mt-4">
          <div className="display text-xs" style={{ color: "var(--acc)" }}>On air · under 30 seconds</div>
          <p className="mt-2 text-[16px] leading-relaxed">"{s.onair}"</p>
        </div>
        <dl className="mt-4 text-[15px] space-y-2">
          <div><dt className="display text-[11px] text-steel">Key numbers</dt><dd className="num text-[14px]">{s.numbers}</dd></div>
          <div><dt className="display text-[11px] text-steel">Sample</dt><dd>{s.sample}</dd></div>
          <div><dt className="display text-[11px] text-steel">Coverage</dt><dd>{s.cov_note}
            {s.verify ? <> · scorecards ticked {s.verify.ticked} of {s.verify.lines}</> : null}</dd></div>
          {s.milestone ? <div><dt className="display text-[11px] text-steel">Milestone</dt>
            <dd>{s.milestone.now.toLocaleString("en-IN")} as of {fmtDate(s.milestone.asOf)} (official total{s.milestone.source.includes("later") ? " + later matches in the data" : ""}). Hidden automatically once passed.</dd></div> : null}
          {s.caveat ? <div><dt className="display text-[11px] text-steel">Caveat</dt><dd>{s.caveat}</dd></div> : null}
          <div><dt className="display text-[11px] text-steel">Why it matters</dt><dd>{s.why}</dd></div>
        </dl>
        <Link className="underline font-semibold mt-3 inline-block" to={s.page}>Source page: {s.page} →</Link>
      </div>
      <div className="col-span-12 lg:col-span-7 lg:pt-[23px]">
        <Stage id={`story-${s.key}`} dataThrough={meta.dataThrough} filename={fname}
          footer={{ source: "Cricsheet ball-by-ball", sample: s.sample, coverage: cov[1] }}>
          <Graphic s={s} lines={lines} />
        </Stage>
      </div>
    </article>
  );
}

export default function Storylines() {
  const [q, setQ] = useSearchParams();
  const f = q.get("for");
  const sel = AUD[f] ? f : null;
  const [lines, setLines] = useState(null);
  useEffect(() => { import("../data/turning_lines.json").then((m) => setLines(m.default)); }, []);
  const list = data.stories.filter((s) => !sel || s.audience === sel);
  const n = (a) => data.stories.filter((s) => s.audience === a).length;
  const tv = data.stories.filter((s) => s.verify && !s.verify.verified).length;
  const set = (a) => setQ(a ? { for: a } : {}, { replace: true });

  return (
    <div className="mx-auto max-w-[1200px] px-4 pt-10 pb-16">
      <div className="display text-sm text-live">Stat Storylines · data through {fmtDate(data.dataThrough)}</div>
      <h1 className="head text-[2.6rem] md:text-[4rem] mt-2 anim-rise">{data.stories.length} stories ready for air</h1>
      <p className="mt-4 text-lg max-w-3xl">
        Each story has a headline, a line to read on air, the numbers with their samples and coverage, and a graphic you can export.
        Ranked by surprise, relevance to the BBL, the WPL and India's home season, and strength of evidence.
        {tv ? <> {tv} carry a <span className="cov cov-gap">to verify</span> tag until every dismissal is checked on the scorecard.</> : null}
      </p>
      <div className="flex flex-wrap gap-2 mt-6" role="group" aria-label="Filter by audience">
        <button onClick={() => set(null)} aria-pressed={!sel}
          className={`display text-xs px-3 py-2 border ${!sel ? "bg-panel text-panel-ink border-acc" : "border-rule"}`}>All ({data.stories.length})</button>
        {Object.entries(AUD).map(([k, l]) => (
          <button key={k} onClick={() => set(k)} aria-pressed={sel === k}
            className={`display text-xs px-3 py-2 border ${sel === k ? "bg-panel text-panel-ink border-acc" : "border-rule"}`}>{l} ({n(k)})</button>))}
      </div>
      {sel ? <p className="text-sm text-steel mt-2">Shareable link: /storylines?for={sel}</p> : null}
      <ol className="mt-6 text-[15px] columns-1 md:columns-2 gap-8">
        {list.map((s) => <li key={s.key} className="py-1 break-inside-avoid"><a className="underline" href={`#${s.key}`}>#{s.rank} {s.headline}</a></li>)}
      </ol>
      {list.map((s) => <Card key={s.key} s={s} lines={lines} />)}
      <p className="text-sm text-steel mt-14">
        Source: Cricsheet ball-by-ball, data through {fmtDate(data.dataThrough)}, via the pages linked on each story. Spoken lines round
        numbers; the graphic carries the exact figure. Milestones use the official total at its date and disappear once passed.
      </p>
    </div>
  );
}
