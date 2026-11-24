// Match result page (/matches/:id). Data: /data/matches/<id>.json (scripts/export_matches.py), fetched on open.
// T20 gets every block; ODI/Test the parts that apply. Win chance only where a calibrated look-up exists (IPL, WPL,
// full-member T20Is), said on the page. Every number from the JSON.
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useCrumb } from "../components/Crumbs.jsx";
import { SectionHead, Table } from "../components/hub.jsx";
import { fmtDate } from "../lib/format.js";
import { Caveat, Dot, Note } from "../components/Dot.jsx";

const poss = (t) => (t.endsWith("s") ? `${t}'` : `${t}'s`);
const PH = { powerplay: "Powerplay", middle: "Middle", death: "Death" };

function Worm({ worm }) {
  const W = 760, H = 240, P = 36;
  const maxO = Math.max(...worm.map((w) => w.runs.length)), maxR = Math.max(...worm.map((w) => w.runs[w.runs.length - 1] || 0));
  const x = (o) => P + (o / maxO) * (W - P - 10), y = (r) => H - 24 - (r / maxR) * (H - 40);
  const col = ["var(--ink)", "var(--live)"];
  return (
    <figure>
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-auto" role="img" aria-label="Worm: cumulative runs by over for each innings">
        {[0, 0.5, 1].map((f) => <g key={f}><line x1={P} x2={W - 10} y1={y(maxR * f)} y2={y(maxR * f)} stroke="var(--rule-soft)" />
          <text x={P - 6} y={y(maxR * f) + 4} textAnchor="end" fontSize="11" fill="var(--steel)">{Math.round(maxR * f)}</text></g>)}
        {worm.map((w, i) => (
          <g key={i}>
            <polyline fill="none" stroke={col[i % 2]} strokeWidth="2.5" points={[`${x(0)},${y(0)}`, ...w.runs.map((r, o) => `${x(o + 1)},${y(r)}`)].join(" ")} />
            {w.wkts.map((o, k) => <circle key={k} cx={x(o)} cy={y(w.runs[o - 1] || 0)} r="3.5" fill={col[i % 2]} />)}
          </g>))}
        <text x={W - 10} y={H - 6} textAnchor="end" fontSize="11" fill="var(--steel)">overs</text>
      </svg>
      <figcaption className="text-[12px] text-steel flex gap-4">{worm.map((w, i) => <span key={i}><span style={{ color: col[i % 2] }}>■</span> {w.team}</span>)} · dots = wickets</figcaption>
    </figure>
  );
}

function WinLine({ win, teams, first }) {
  const W = 760, H = 200, P = 36, n = win.line.length - 1;
  const x = (i) => P + (i / n) * (W - P - 10), y = (v) => H - 20 - (v / 100) * (H - 36);
  const tp = win.turning;
  return (
    <figure>
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-auto" role="img" aria-label={`${poss(first)} chance of winning after every ball`}>
        {[0, 50, 100].map((v) => <g key={v}><line x1={P} x2={W - 10} y1={y(v)} y2={y(v)} stroke="var(--rule-soft)" />
          <text x={P - 6} y={y(v) + 4} textAnchor="end" fontSize="11" fill="var(--steel)">{v}%</text></g>)}
        <line x1={x(win.inn2)} x2={x(win.inn2)} y1={y(100)} y2={y(0)} stroke="var(--rule)" strokeDasharray="4 5" />
        <polyline fill="none" stroke="var(--ink)" strokeWidth="2.5" points={win.line.map((v, i) => `${x(i)},${y(v)}`).join(" ")} />
      </svg>
      <figcaption className="text-[12px] text-steel">Line: {poss(first)} chance of winning after every ball (look-up: {win.lookup}); dashed line = start of the chase. {teams.find((t) => t !== first)} = the gap above it.</figcaption>
    </figure>
  );
}

export default function Match() {
  const { id } = useParams();
  const [m, setM] = useState(null);
  const [err, setErr] = useState(false);
  useEffect(() => {
    let live = true; setM(null); setErr(false);
    fetch(`/data/matches/${id}.json`).then((r) => (r.ok ? r.json() : Promise.reject())).then((j) => live && setM(j)).catch(() => live && setErr(true));
    return () => { live = false; };
  }, [id]);
  useCrumb(m ? `${m.teams.join(" v ")}, ${fmtDate(m.date)}` : null);
  if (err) return <section className="mx-auto max-w-[1200px] px-4 pt-12"><p>No result page for this match (pages cover 2025 on: leagues, full members, and associates v a full member). <Link className="underline" to="/matches/results">All results</Link></p></section>;
  if (!m) return <div className="mx-auto max-w-[1200px] px-4 pt-12 display text-sm text-steel" role="status">Loading…</div>;
  const first = m.innings[0]?.team;
  return (
    <article className="mx-auto max-w-[1200px] px-4 pt-6 pb-16">
      <div className="display text-sm text-live">{m.compLabel} · {fmtDate(m.date)} · {m.venue}</div>
      <h1 className="head text-[2.2rem] md:text-[3.4rem] leading-[1.05] mt-2 anim-rise">{m.result}</h1>
      <p className="mt-3 text-[16px] max-w-[65ch]">{m.teams.join(" v ")}, {m.event}{m.matchNo ? `, match ${m.matchNo}` : ""}.{m.pom ? ` Player of the match: ${m.pom}.` : ""}{m.toss ? <Note label="Toss">{m.toss}</Note> : null}</p>
      <p className="mt-2 text-[13px] text-steel">
        <a className="underline" href={m.cricinfo} target="_blank" rel="noreferrer">Scorecard on ESPNcricinfo</a>
        {m.hub ? <> · <Link className="underline" to={`/competitions/${m.hub}`}>{m.compLabel} hub</Link></> : null}
        {m.sourceGap ? <Dot k="warn" why="Cricsheet's ball data disagrees with its own result: scorecard only" /> : null}
      </p>

      <SectionHead id="scorecard" kicker="Scorecard summary" title="Top batters and bowlers, each innings" />
      <div className="grid grid-cols-12 gap-x-8 gap-y-10 mt-6">
        {m.innings.map((inn, i) => (
          <div key={i} className="col-span-12 md:col-span-6 border-t-[3px] border-ink pt-3">
            <div className="flex justify-between items-baseline">
              <span className="display text-[13px] text-live">{inn.team}{m.innings.length > 2 ? ` · innings ${i + 1}` : ""}</span>
              <span className="num text-[22px]">{inn.runs}/{inn.wkts} <span className="text-[13px] opacity-75">({inn.overs} ov)</span></span>
            </div>
            <table className="w-full text-[14px] mt-3"><tbody>
              {inn.bat.map((b) => <tr key={b.name} className="border-t border-rule"><td className="py-1">{b.name}</td><td className="text-[12px] opacity-70">{b.out}</td>
                <td className="num text-right">{b.runs} ({b.balls})</td><td className="num text-right text-[12px] opacity-70">{b["4s"]}x4 {b["6s"]}x6</td></tr>)}
            </tbody></table>
            <table className="w-full text-[14px] mt-2"><tbody>
              {inn.bowl.map((b) => <tr key={b.name} className="border-t border-rule"><td className="py-1">{b.name}</td><td className="num text-right">{b.wkts}/{b.runs}</td><td className="num text-right text-[12px] opacity-70">{b.overs} ov</td></tr>)}
            </tbody></table>
            <div className="text-[12px] text-steel mt-2">Extras {inn.extras}.<Note label="How these are counted">Balls faced exclude wides; bowler runs exclude byes and leg-byes.</Note></div>
          </div>))}
      </div>

      {m.worm ? <><SectionHead id="worm" kicker="Worm" title="Runs, over by over" /><div className="mt-4 max-w-[820px]"><Worm worm={m.worm} /></div></> : null}

      {m.win ? (
        <>
          <SectionHead id="win" kicker="Win chance" title={m.win.turning ? `Turning point: ball ${m.win.turning.ball}, ${m.win.turning.wicket ? `${m.win.turning.batter} out` : `${m.win.turning.runs} off ${m.win.turning.bowler}`}` : "Win chance"}>
            {m.win.turning ? `${poss(m.win.turning.battingTeam)} chance went from ${m.win.turning.before}% to ${m.win.turning.after}% (${m.win.turning.batter} v ${m.win.turning.bowler}).` : null}
          </SectionHead>
          <div className="mt-4 max-w-[820px]"><WinLine win={m.win} teams={m.teams} first={first} /></div>
          <h3 className="display text-sm text-steel mt-6">Top 3 match swingers (wins added)</h3>
          <Table head={["Player", "Team", "Swing (wins)"]} right={[2]} min={360} rows={m.win.swingers.map((s) => [s.name, s.team, `${s.wins > 0 ? "+" : ""}${s.wins.toFixed(2)}`])} />
          <Caveat className="mt-1">Swing = change in win chance credited to each player over the match; run outs, byes and leg-byes go to the team. <Link className="underline" to="/analysis/swingers">Method</Link></Caveat>
        </>
      ) : m.format === "T20" || m.format === "100" ? <p className="text-[13px] text-steel mt-8">Win chance isn't shown: it needs a calibrated look-up, which exists only for the IPL, WPL and full-member T20Is.</p> : null}

      {m.phases ? (
        <>
          <SectionHead id="phases" kicker="Phases" title="Runs and wickets by phase" />
          <Table head={["Team", "Phase", "Runs", "Wkts", "Balls", "Runs/over"]} right={[2, 3, 4, 5]} min={520}
            rows={m.phases.flatMap((p) => p.rows.map((r) => [p.team, PH[r.phase], r.runs, r.wkts, r.balls, r.rpo.toFixed(2)]))} />
          <Caveat className="mt-1">{m.format === "ODI" ? "ODI phases: overs 1-10, 11-40, 41-50." : m.format === "100" ? "The Hundred: sets 1-5, 6-15, 16-20 of five balls." : "T20 phases: overs 1-6, 7-15, 16-20."}</Caveat>
        </>
      ) : null}

      <SectionHead id="facts" kicker="Unique facts" title="Records set in this match" />
      {m.facts?.length ? <ul className="mt-3 space-y-2 text-[15px]">{m.facts.map((f) => <li key={f}>{f}<Dot k="no" why="not checked against the scorecard" /></li>)}</ul>
        : <p className="mt-3 text-[14px] text-steel">No ground record set in this match (needs 5+ earlier matches at the ground in this competition in the data).</p>}
      <Caveat className="mt-6">Cricsheet ball-by-ball. Records cover only matches in the data; Cricsheet withholds Afghanistan matches.</Caveat>
    </article>
  );
}
