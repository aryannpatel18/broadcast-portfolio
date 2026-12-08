// Match result page (/matches/:id). Data: /data/matches/<id>.json (scripts/export_matches.py), fetched on open.
// T20 gets every block; ODI/Test the parts that apply. Win chance only where a calibrated look-up exists (IPL, WPL,
// full-member T20Is), said on the page. Every number from the JSON.
import TurningNote from "../components/TurningNote.jsx";
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useCrumb } from "../components/Crumbs.jsx";
import { SectionHead, Table } from "../components/hub.jsx";
import { LowerThird, StatTable } from "../components/stats.jsx";
import { fmtDate, fmtRange } from "../lib/format.js";
import { Caveat, Dot, Note } from "../components/Dot.jsx";

const poss = (t) => (t.endsWith("s") ? `${t}'` : `${t}'s`);
const PH = { powerplay: "Powerplay", middle: "Middle", death: "Death" };

// Axis ticks (Aryan, 24 Nov 2026): overs 0/5/10/15/20 for T20 (and The Hundred's 20 sets), 0/10/.../50 for ODIs.
const overTicks = (fmt, maxO) => (fmt === "ODI" ? [0, 10, 20, 30, 40, 50] : [0, 5, 10, 15, 20]).filter((t) => t <= Math.max(maxO, fmt === "ODI" ? 50 : 20));
const niceStep = (max) => [10, 20, 25, 50, 100].find((s) => max / s <= 5) || 100;

function Worm({ worm, fmt }) {
  const W = 760, H = 300, L = 76, R = 14, T = 14, B = 62;
  const full = fmt === "ODI" ? 50 : 20;
  const maxO = Math.max(full, ...worm.map((w) => w.runs.length));
  const top = Math.max(...worm.map((w) => w.runs[w.runs.length - 1] || 0));
  const step = niceStep(top), maxR = Math.ceil(top / step) * step || step;
  const x = (o) => L + (o / maxO) * (W - L - R), y = (r) => H - B - (r / maxR) * (H - T - B);
  const col = ["var(--ink)", "var(--live)"];
  const yt = Array.from({ length: maxR / step + 1 }, (_, i) => i * step);
  return (
    <figure>
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-auto" role="img" aria-label="Worm: cumulative runs by over for each innings">
        {yt.map((v) => <g key={v}><line x1={L} x2={W - R} y1={y(v)} y2={y(v)} stroke="var(--rule-soft)" />
          <text x={L - 8} y={y(v) + 4} textAnchor="end" fontSize="19" fill="var(--steel)">{v}</text></g>)}
        {overTicks(fmt, maxO).map((t) => <g key={t}><line x1={x(t)} x2={x(t)} y1={H - B} y2={H - B + 5} stroke="var(--steel)" />
          <text x={x(t)} y={H - B + 26} textAnchor="middle" fontSize="19" fill="var(--steel)">{t}</text></g>)}
        <line x1={L} x2={W - R} y1={H - B} y2={H - B} stroke="var(--steel)" />
        <text x={(L + W - R) / 2} y={H - 6} textAnchor="middle" fontSize="19" fill="var(--steel)">{fmt === "100" ? "Sets of five balls" : "Overs"}</text>
        <text transform={`translate(20 ${(T + H - B) / 2}) rotate(-90)`} textAnchor="middle" fontSize="19" fill="var(--steel)">Runs</text>
        {worm.map((w, i) => (
          <g key={i}>
            <polyline fill="none" stroke={col[i % 2]} strokeWidth="2.5" points={[`${x(0)},${y(0)}`, ...w.runs.map((r, o) => `${x(o + 1)},${y(r)}`)].join(" ")} />
            {w.wkts.map((o, k) => <circle key={k} cx={x(o)} cy={y(w.runs[o - 1] || 0)} r="3.5" fill={col[i % 2]} />)}
          </g>))}
      </svg>
      <figcaption className="text-[12px] text-steel flex flex-wrap gap-x-4">{worm.map((w, i) => <span key={i}><span style={{ color: col[i % 2] }}>■</span> {w.team}</span>)}<span>dots = wickets</span></figcaption>
    </figure>
  );
}

// Win line: one point per delivery, both innings; over ticks from win.ticks (scripts/export_matches.py).
function WinLine({ win, teams, first, fmt }) {
  const W = 760, H = 270, L = 76, R = 14, T = 14, B = 62, n = win.line.length - 1;
  const x = (i) => L + (i / n) * (W - L - R), y = (v) => H - B - (v / 100) * (H - T - B);
  // Exact over positions from the export (every delivery counted, so wides and no-balls don't shift them).
  const ticks = (win.ticks || []).map(([i, t, inn]) => ({ i, t, inn }));
  return (
    <figure>
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-auto" role="img" aria-label={`${poss(first)} chance of winning after every ball`}>
        {[0, 25, 50, 75, 100].map((v) => <g key={v}><line x1={L} x2={W - R} y1={y(v)} y2={y(v)} stroke="var(--rule-soft)" />
          <text x={L - 8} y={y(v) + 4} textAnchor="end" fontSize="19" fill="var(--steel)">{v}%</text></g>)}
        {ticks.map(({ i, t, inn }) => <g key={`${inn}-${t}`}><line x1={x(i)} x2={x(i)} y1={H - B} y2={H - B + 5} stroke="var(--steel)" />
          <text x={x(i)} y={H - B + 26} textAnchor="middle" fontSize="19" fill="var(--steel)">{t === 0 && inn === 2 ? "" : t}</text></g>)}
        <line x1={L} x2={W - R} y1={H - B} y2={H - B} stroke="var(--steel)" />
        <line x1={x(win.inn2)} x2={x(win.inn2)} y1={y(100)} y2={y(0)} stroke="var(--rule)" strokeDasharray="4 5" />
        <text x={(L + x(win.inn2)) / 2} y={H - 6} textAnchor="middle" fontSize="19" fill="var(--steel)">Overs, 1st innings</text>
        <text x={(x(win.inn2) + W - R) / 2} y={H - 6} textAnchor="middle" fontSize="19" fill="var(--steel)">Overs, 2nd innings</text>
        <text transform={`translate(20 ${(T + H - B) / 2}) rotate(-90)`} textAnchor="middle" fontSize="19" fill="var(--steel)">Win chance</text>
        <polyline fill="none" stroke="var(--ink)" strokeWidth="2.5" points={win.line.map((v, i) => `${x(i)},${y(v)}`).join(" ")} />
      </svg>
      <figcaption className="text-[12px] text-steel">Line: {poss(first)} chance of winning after every ball (look-up: {win.lookup}); dashed line = start of the chase. {teams.find((t) => t !== first)} = the gap above it.</figcaption>
    </figure>
  );
}

// Scorecard-only page (data/recent_results.csv) until Cricsheet's ball-by-ball data replaces it.
function BasicMatch({ m }) {
  return (
    <article className="mx-auto max-w-[1200px] px-4 pt-6 pb-16">
      <div className="display text-sm text-live">{m.compLabel} · {m.endDate ? fmtRange(m.date, m.endDate) : fmtDate(m.date)} · {m.venue}</div>
      <h1 className="head text-[2.2rem] md:text-[3.4rem] leading-[1.05] mt-2 anim-rise">{m.result}</h1>
      <p className="mt-3 text-[16px] max-w-[65ch]">{m.teams.join(" v ")}{m.event ? `, ${m.event}` : ""}.{m.toss ? <Note label="Toss">{m.toss}</Note> : null}</p>
      <p role="note" className="mt-4 border-l-[4px] pl-3 py-1 text-[14px]" style={{ borderColor: "var(--dot-warn)" }}>Scorecard summary; ball-by-ball data pending.<Dot k="warn" why="from a published scorecard, not Cricsheet" /></p>
      <p className="mt-3 text-[13px] text-steel">
        {m.pack ? <><Link className="underline font-semibold text-ink" to={`/matches/upcoming/${m.pack}`}>What the notes said before the match</Link> · </> : null}
        <a className="underline" href={m.source} target="_blank" rel="noreferrer">Source</a> · <a className="underline" href={m.cricinfo} target="_blank" rel="noreferrer">Scorecard on ESPNcricinfo</a>
      </p>
      <SectionHead id="scorecard" kicker="Scorecard summary" title="Innings" />
      {m.basicInnings.length ? <ul className="mt-4 max-w-[760px]">{m.basicInnings.map((x, i) => (
        <li key={i} className="border-t border-rule py-2.5 flex justify-between gap-4"><span className="display text-[14px]">{x.team}</span><span className="num text-[18px] whitespace-nowrap">{x.score}</span></li>))}</ul>
        : <p className="mt-4 text-steel">No innings total published.</p>}
      {m.batters.length ? <div className="grid sm:grid-cols-2 gap-8 mt-8 max-w-[760px]">
        {[["Leading batter, each innings", m.batters], ["Leading bowler, each innings", m.bowlers]].map(([t, l]) => (
          <div key={t}><h3 className="display text-[12px] text-steel">{t}</h3><ul className="mt-2">{l.map((x, i) => <li key={i} className="border-t border-rule py-1.5 text-[15px]">{x}</li>)}</ul></div>))}
      </div> : null}
      <p className="mt-6 text-[12px] text-steel max-w-[65ch]">Method: the source lists only the leading batter and bowler of each innings. Read on {fmtDate(m.retrieved)}; the result matches the innings totals{/_[mw]$/.test(m.comp) && m.comp !== "hundred_m" ? " and, for internationals, a second page" : ""}.</p>
    </article>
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
  if (m.basic) return <BasicMatch m={m} />;
  const first = m.innings[0]?.team;
  return (
    <article className="mx-auto max-w-[1200px] px-4 pt-6 pb-16">
      <div className="display text-sm text-live">{m.compLabel} · {fmtDate(m.date)} · {m.venue}</div>
      <h1 className="head text-[2.2rem] md:text-[3.4rem] leading-[1.05] mt-2 anim-rise">{m.result}</h1>
      <p className="mt-3 text-[16px] max-w-[65ch]">{m.teams.join(" v ")}, {m.event}{m.matchNo ? `, match ${m.matchNo}` : ""}.{m.pom ? ` Player of the match: ${m.pom}.` : ""}{m.toss ? <Note label="Toss">{m.toss}</Note> : null}</p>
      <p className="mt-2 text-[13px] text-steel">
        {m.pack ? <><Link className="underline font-semibold text-ink" to={`/matches/upcoming/${m.pack}`}>What the notes said before the match</Link> · </> : null}
        <a className="underline" href={m.cricinfo} target="_blank" rel="noreferrer">Scorecard on ESPNcricinfo</a>
        {m.hub ? <> · <Link className="underline" to={`/competitions/${m.hub}`}>{m.compLabel} hub</Link></> : null}
        {m.sourceGap ? <Dot k="warn" why="Cricsheet's ball data disagrees with its own result: scorecard only" /> : null}
      </p>

      <SectionHead id="scorecard" kicker="Scorecard summary" title="Top batters and bowlers, each innings" />
      <div className="grid grid-cols-12 gap-x-3 md:gap-x-8 gap-y-10 mt-6">
        {m.innings.map((inn, i) => (
          <div key={i} className="col-span-12 md:col-span-6 card card-data p-4">
            <div className="flex justify-between items-baseline gap-3">
              <span className="label !text-[color:var(--panel-ink)]">{inn.team}{m.innings.length > 2 ? ` · innings ${i + 1}` : ""}</span>
              <span><span className="big text-[34px]">{inn.runs}/{inn.wkts}</span> <span className="num text-[13px] text-steel">({inn.overs} ov)</span></span>
            </div>
            <StatTable className="mt-3" dense caption={`${inn.team} leading batters`}
              cols={[{ h: "Batter" }, { h: "" }, { h: "R", num: true }, { h: "B", num: true }, { h: "4s", num: true }, { h: "6s", num: true }]}
              rows={inn.bat.map((b, j) => ({ id: b.name, key: j === 0 ? [2] : undefined, cells: [b.name, <span className="text-[12px] text-steel">{b.out}</span>, b.runs, b.balls, b["4s"], b["6s"]] }))} />
            <StatTable className="mt-3" dense caption={`${inn.team} innings: leading bowlers`}
              cols={[{ h: "Bowler" }, { h: "O", num: true }, { h: "R", num: true }, { h: "W", num: true }]}
              rows={inn.bowl.map((b, j) => ({ id: b.name, key: j === 0 ? [3] : undefined, cells: [b.name, b.overs, b.runs, b.wkts] }))} />
            <div className="text-[12px] text-steel mt-2">Extras {inn.extras}.<Note label="How these are counted">Balls faced exclude wides; bowler runs exclude byes and leg-byes.</Note></div>
          </div>))}
      </div>

      {m.worm ? <><SectionHead id="worm" kicker="Worm" title="Runs, over by over" /><div className="mt-4 max-w-[820px]"><Worm worm={m.worm} fmt={m.format} /></div></> : null}

      {m.win ? (
        <>
          <SectionHead id="win" kicker="Win chance" title="Win chance" />
          {m.win.turning?.kind ? <LowerThird className="mt-4 max-w-[820px]" kicker={`Turning point · ${m.win.turning.situation}`} name={m.win.turning.title}
            line={`${m.win.turning.battingTeam} ${m.win.turning.before}% → ${m.win.turning.after}%`} value={`${m.win.turning.swing > 0 ? "+" : "−"}${Math.abs(m.win.turning.swing).toFixed(0)}`} valueLabel="pts" /> : null}
          {m.win.turning ? <TurningNote x={m.win.turning} heading="Turning point" /> : null}
          <div className="mt-4 max-w-[820px]"><WinLine win={m.win} teams={m.teams} first={first} fmt={m.format} /></div>
          <h3 className="display text-sm text-steel mt-6">Top 3 match swingers (wins added)</h3>
          <Table head={["Player", "Team", "Swing (wins)"]} right={[2]} min={360} rows={m.win.swingers.map((s) => [s.name, s.team, `${s.wins > 0 ? "+" : ""}${s.wins.toFixed(2)}`])} />
          <Caveat className="mt-1">Swing = change in win chance credited to each player over the match; run outs, byes and leg-byes go to the team. <Link className="underline" to="/analysis/swingers">Method</Link></Caveat>
        </>
      ) : m.format === "T20" || m.format === "100" ? <p className="text-[13px] text-steel mt-8">Win chance isn't shown: it needs a calibrated look-up, which exists only for the IPL, WPL and full-member T20Is.</p> : null}

      {m.phases ? (
        <>
          <SectionHead id="phases" kicker="Phases" title="Runs and wickets by phase" />
          <Table head={["Team", "Phase", "Runs", "Wkts", "Balls", "Runs/over"]} right={[2, 3, 4, 5]} min={520} group={0}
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
