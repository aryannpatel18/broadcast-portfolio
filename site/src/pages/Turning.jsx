// Turning points v3 (/analysis/turning-points): the moment, with time left, that changed where each match was heading.
// Ranked by the moment's OWN swing (just before v just after: the wicket ball or the over); it must last (12 legal balls
// later no more than half given back). Both innings; phases (BBL adds the Power Surge). Finishes boxed separately; one-sided
// matches say when they were decided. Lead = biggest of 2026 for the biggest audiences (India / Australia / England men,
// IPL, WPL, BBL); ranked top 10 of major cricket below; tabs per competition; "All matches" adds associate T20Is.
// Data: turning.json (scripts/export_turning.py); win lines /data/turning/<id>.json fetched on demand.
import { useEffect, useMemo, useRef, useState } from "react";
import { AnalysisArc } from "../components/arcs.jsx";
import { useSearchParams } from "react-router-dom";
import data from "../data/turning.json";
import meta from "../data/meta.json";
import Stage from "../components/Stage.jsx";
import { TurningPoint } from "../components/graphics.jsx";
import { fmtDate } from "../lib/format.js";
import { Caveat } from "../components/Dot.jsx";
import { FinishLine, TurningLine, poss } from "../components/TurningNote.jsx";

const featured = Object.fromEntries(data.matches.map((x) => [x.id, x]));
const label = (x) => `${x.teams[0]} v ${x.teams[1]}`;
const pts = (x) => `${x.swing > 0 ? "+" : "−"}${Math.abs(x.swing).toFixed(0)}`;
const TABS = [["major", "Major cricket"], ["ipl", "IPL"], ["wpl", "WPL"], ["bbl", "BBL"], ["wbbl", "WBBL"],
  ["t20i_m_full", "Men's T20Is"], ["t20i_w_full", "Women's T20Is"], ["all", "All matches"]];
const PHASES = ["powerplay", "power surge", "middle", "death"];
const inTab = (t) => (x) => (t === "all" ? true : t === "major" ? x.major : x.compKey === t);

function useLine(id) {
  const [line, setLine] = useState(null);
  useEffect(() => {
    let on = true;
    setLine(null);
    fetch(`/data/turning/${id}.json`).then((r) => r.json()).then((l) => on && setLine(l)).catch(() => {});
    return () => { on = false; };
  }, [id]);
  return line;
}

function Graphic({ x }) {
  const line = useLine(x.id);
  if (!line) return <div className="aspect-video bg-panel cut grid place-items-center text-panel-ink display text-xs opacity-70">Loading graphic</div>;
  return (
    <Stage id={`turning-${x.id}`} dataThrough={meta.dataThrough} filename={`turning-point-${x.id}`}
      footer={{ source: "Cricsheet ball-by-ball", sample: `${x.comp}, ${fmtDate(x.date)}`,
                coverage: x.indicative ? "WPL win chances indicative: 4 seasons, smaller sample than the IPL" : "win chance = look-up of past matches",
                note: "Turning point = the moment, with time left, with the biggest swing in the batting side's win chance that still held 12 legal balls later." }}>
      <TurningPoint x={x} line={line} />
    </Stage>
  );
}

function Row({ x, n, onPick }) {
  return (
    <li>
      <button className="text-left hover:text-live" onClick={() => onPick(x.id)}>
        {n ? <span className="num text-steel text-sm mr-2">{n}</span> : null}<span className="num text-key">{pts(x)}</span>{" "}
        <span className="font-semibold">{x.title}</span>{" "}
        <span className="text-steel text-sm">{label(x)}, {fmtDate(x.date)} · {x.before}% to {x.after}%, {x.later}% {x.laterLabel}{x.indicative ? " · indicative" : ""}</span>
      </button>
    </li>
  );
}

export default function Turning() {
  const [all, setAll] = useState(null);       // every match: /data/turning/index.json (featured rows are bundled)
  useEffect(() => { fetch("/data/turning/index.json").then((r) => r.json()).then((j) => setAll(j.matches)).catch(() => {}); }, []);
  const rows = all || data.matches;
  const byId = useMemo(() => (all ? Object.fromEntries(all.map((x) => [x.id, x])) : featured), [all]);
  const [sp, setSp] = useSearchParams();
  const tab = TABS.some(([k]) => k === sp.get("for")) ? sp.get("for") : "major";
  const lead = byId[data.lead[0]];
  const [q, setQ] = useState("");
  const [shown, setShown] = useState(25);
  const linked = Number(sp.get("match")) || null;      // ?match=<id>: opened from a Home story, straight to that match
  const [sel, setSel] = useState(linked);
  const pickRef = useRef(null);
  const inT = useMemo(() => rows.filter(inTab(tab)), [tab, rows]);
  const y26 = useMemo(() => inT.filter((x) => x.kind && x.date >= "2026-01-01").sort((a, b) => Math.abs(b.swing) - Math.abs(a.swing)), [inT]);
  const top = tab === "major" ? data.top10.map((id) => featured[id]) : all ? y26.slice(0, 10) : [];
  const phases = PHASES.map((ph) => [ph, y26.find((x) => x.phase === ph)]).filter(([, x]) => x);
  const list = useMemo(() => {
    const s = q.trim().toLowerCase();
    if (!s) return inT;
    return inT.filter((x) => [x.teams.join(" v "), x.batter, x.bowler, x.series, x.title, x.venue, x.comp, x.date, x.result]
      .join(" | ").toLowerCase().includes(s));
  }, [q, inT]);
  const pick = sel ? byId[sel] : null;
  const arrived = Boolean(linked && pick && pick.id === linked);
  useEffect(() => {
    if (!arrived) return undefined;
    const t = setTimeout(() => pickRef.current?.scrollIntoView({ block: "start" }), 150);   // after the page's own scroll to top
    return () => clearTimeout(t);
  }, [arrived]);
  const setTab = (k) => { setSp(k === "major" ? {} : { for: k }, { replace: true }); setShown(25); setSel(null); };

  return (
    <div className="wrap page">
      <div className="eyebrow">Turning points</div>
      <h1 className="page-title anim-rise">The moment that turned it</h1>
      <p className="page-intro">For every match, the moment with time left that moved the win chance most and held: twelve legal balls later, no more than half of the swing had been given back. Finishes in the chase's last two overs are shown in a separate box.</p>
      <Caveat className="mt-2">{data.count} matches since {data.since} ({data.majorCount} major: IPL, WPL, BBL, WBBL and T20Is between full members; the rest are T20Is involving associates). {data.decidedCount} had no turning point (decided early); {data.finishCount} had a finish worth its own box. Win chance is a look-up of how often sides in the same spot won before.</Caveat>
      <div className="mt-12"><AnalysisArc k="turning" /></div>
      <h2 id="detail" className="label !text-[color:var(--ink)] mt-12 border-t border-rule pt-4">The detail</h2>

      {/* Lead: biggest of 2026 for the biggest audiences */}
      <section className="grid grid-cols-12 gap-x-4 md:gap-x-6 gap-y-6 mt-12">
        <div className="col-span-12 lg:col-span-5">
          <div className="rule2 mb-4" />
          <div className="eyebrow">Turning point of 2026 · {lead.comp} · {fmtDate(lead.date)}{lead.indicative ? " · indicative" : ""}</div>
          <h2 className="head text-3xl md:text-5xl mt-2">{lead.title}: {poss(lead.battingTeam)} chance {lead.before}% to {lead.after}%</h2>
          <p className="mt-4 text-lg leading-relaxed">
            {label(lead)}{lead.series ? `, ${lead.series}` : ""}{lead.matchNo ? ` (match ${lead.matchNo})` : ""}, {lead.venue}. {lead.innings === 1 ? "First" : "Second"} innings ({lead.phase}),{" "}
            {lead.what}, with {lead.situation}. {lead.nextBalls ? `${lead.laterLabel}: ${lead.later}%.` : ""} {lead.result}.
          </p>
          <Caveat className="mt-2">The biggest of 2026 in India's, Australia's and England's men's matches, the IPL, WPL and BBL. The ranked top 10 of all major cricket is below.</Caveat>
          <FinishLine f={lead.finish} className="mt-4" />
        </div>
        <div className="col-span-12 lg:col-span-7 lg:pt-6"><Graphic x={lead} /></div>
      </section>

      {/* Tabs */}
      <nav className="mt-12 flex flex-wrap gap-2" aria-label="Competition">
        {TABS.map(([k, t]) => (
          <button key={k} onClick={() => setTab(k)} aria-pressed={tab === k}
            className={`display text-[12px] px-3 py-2 border ${tab === k ? "bg-panel text-panel-ink border-acc" : "border-rule hover:text-live"}`}>{t}</button>
        ))}
      </nav>

      <section className="grid grid-cols-12 gap-x-4 md:gap-x-8 gap-y-8 mt-6">
        <div className="col-span-12 lg:col-span-7">
          <div className="rule2 mb-3" />
          <h2 className="display text-xl">Top 10 of 2026{tab === "major" ? ", major cricket" : `, ${TABS.find(([k]) => k === tab)[1]}`}</h2>
          {top.length ? <ol className="grid gap-2 mt-3">{top.map((x, i) => <Row key={x.id} x={x} n={i + 1} onPick={setSel} />)}</ol>
            : <p className="text-steel mt-3">No turning points in 2026 yet.</p>}
          <p className="text-xs text-steel mt-2">Number = the moment's own swing in the batting side's win chance, in points (just before v just after); then where it stood 12 legal balls later.</p>
        </div>
        <div className="col-span-12 lg:col-span-5">
          <div className="rule2 mb-3" />
          <h2 className="display text-xl">Biggest by phase, 2026</h2>
          <ul className="mt-3 grid gap-3">
            {phases.map(([ph, x]) => (
              <li key={ph} className="border-t border-rule pt-2">
                <div className="display text-[12px] text-steel">{ph}</div>
                <ul><Row x={x} onPick={setSel} /></ul>
              </li>))}
            {!phases.length && <li className="text-steel">None in 2026 yet.</li>}
          </ul>
          <p className="text-xs text-steel mt-2">T20 phases: powerplay 1-6, middle 7-15, death 16-20. BBL and WBBL: powerplay 1-4, death 17-20; the BBL's two Power Surge overs are their own phase (from the powerplay records). WBBL surge overs aren't in the data, so they count as middle overs.</p>
        </div>
      </section>

      {pick && (
        <div className="mt-8 scroll-mt-20" ref={pickRef}>
          <div className="flex justify-between items-baseline gap-3">
            <h3 className="display text-sm">{label(pick)} · {fmtDate(pick.date)} · {pick.comp}{pick.indicative ? " · indicative" : ""}</h3>
            <button className="display text-xs border border-rule px-2 py-1 hover:text-live" onClick={() => setSel(null)}>Close</button>
          </div>
          <div className="mt-2"><Graphic x={pick} /></div>
          <div className="max-w-[65ch] mt-3"><TurningLine x={pick} /><FinishLine f={pick.finish} className="mt-3" /></div>
        </div>
      )}

      {/* Search + list */}
      <section className="mt-12">
        <div className="rule2 mb-4" />
        <h2 className="head text-3xl md:text-4xl">Every match</h2>
        <label className="block mt-4">
          <span className="display text-xs text-steel">Search by match, team or player</span>
          <input value={q} onChange={(e) => { setQ(e.target.value); setShown(25); }} placeholder="e.g. India, Bumrah, Wankhede"
            className="mt-1 w-full md:w-[480px] border border-rule bg-transparent px-3 py-2 text-base focus:outline-none focus:border-[color:var(--live)]" />
        </label>
        <p className="text-sm text-steel mt-2">{all ? `${list.length} of ${inT.length} matches, latest first.` : "Loading every match"}</p>
        <ul className="mt-6 border-t border-rule">
          {list.slice(0, shown).map((x) => (
            <li key={x.id} className="border-b border-rule">
              <button onClick={() => { setSel(x.id); window.scrollTo({ top: 0 }); }} className="w-full text-left grid grid-cols-1 md:grid-cols-[110px_1fr_220px] gap-x-4 gap-y-1 py-3 hover:bg-[color:var(--rule-soft)]">
                <span className="num text-sm text-steel">{fmtDate(x.date)}</span>
                <span>
                  <span className="display text-sm">{label(x)}</span> <span className="text-steel text-sm">· {x.comp}{x.indicative ? " (indicative)" : ""} · {x.result}</span>
                  <span className="block">{x.kind ? `${x.title}: ${x.innings === 1 ? "1st" : "2nd"} innings (${x.phase}), ${x.what}` : "No turning point: the match was decided early"}</span>
                  {x.finish ? <span className="block text-steel text-sm">The finish: {x.finish.what}, ball {x.finish.ball}</span> : null}
                </span>
                <span className="num md:text-right">{x.kind ? <>{x.battingTeam} {x.before}% to {x.after}% <span className="text-steel">({pts(x)}; {x.later}% {x.laterLabel})</span></> : "decided early"}</span>
              </button>
            </li>
          ))}
        </ul>
        {shown < list.length && (
          <button onClick={() => setShown(shown + 25)} className="display text-xs border border-rule px-3 py-2 mt-4 hover:text-live">Show 25 more</button>
        )}
      </section>

      <section className="mt-12 text-[15px] max-w-[65ch]">
        <h3 className="display text-sm">How it works</h3>
        <p className="mt-2">Before and after every ball we look up how often sides in the same spot (score or runs needed, balls and wickets
          left) went on to win, using only matches played before that month: the same look-up as Match Swingers. The BBL and WBBL each use their own league's past matches (8 seasons).</p>
        <p className="mt-2">Some spots are rare, such as a fast start early in the first innings, and a figure built on a handful of past
          matches can look far too sure. So each figure is pulled toward a broader reading of the same spot (same wickets and balls left, the
          score within about 15 runs either side), and that broader reading toward the competition's average result. The fewer past matches
          behind a spot, the bigger the pull: a spot seen hundreds of times barely moves; one seen a few times moves most of the way.
          We check the result by grouping every figure into 10-point bins and comparing it with how often those sides actually won.</p>
        <p className="mt-2">{data.method}</p>
        <p className="mt-2">The finish is the biggest ball of the chase's last 2 overs, boxed only when the match was still open (10-90%) going into them. A match with no qualifying moment says when it was decided: the first ball after which the win chance never came back inside 10-90%.</p>
      </section>
    </div>
  );
}
