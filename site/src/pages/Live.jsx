// /matches/live: live notes as a stats-producer feed. Match picker, replay (play / pause, 1x 2x 4x, arrows and keys),
// timeline with wickets, milestones and the turning point, and per over: ball chips, score v par, win meter, typed note
// cards with "Copy for commentary". Every number from live.json / public/data/live/<id>.json (export_live.py).
import { useCallback, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import live from "../data/live.json";
import liveIndex from "../data/liveIndex.json";
import { fmtDate } from "../lib/format.js";
import { Caveat } from "../components/Dot.jsx";
import { BallChips, NoteCard, Scoreboard, WinMeter, useLiveMatch } from "../components/LiveFeed.jsx";

const W = 640, H = 330, PAD = { l: 48, r: 12, t: 30, b: 50 };
const SPEED = { 1: 2600, 2: 1300, 4: 650 };

function Worm({ overs, upto, meta }) {
  const shown = overs.slice(0, upto + 1);
  const maxY = Math.max(200, ...overs.map((o) => o.runs), ...overs.map((o) => o.par.full_members.avg || 0));
  const x = (ov) => PAD.l + (ov / 20) * (W - PAD.l - PAD.r);
  const y = (r) => H - PAD.b - (r / maxY) * (H - PAD.t - PAD.b);
  const path = (pts) => pts.map((p, i) => `${i ? "L" : "M"}${x(p[0]).toFixed(1)},${y(p[1]).toFixed(1)}`).join(" ");
  const inn = (n) => [[0, 0], ...shown.filter((o) => o.innings === n).map((o) => [o.over, o.runs])];
  const par = (n, key) => [[0, 0], ...overs.filter((o) => o.innings === n && o.par[key].avg != null).map((o) => [o.over, o.par[key].avg])];
  const cur = overs[upto];
  const t1 = overs[0].team, t2 = overs.find((o) => o.innings === 2)?.team;
  const c1 = meta.colours?.[t1] || "var(--ink)", c2 = meta.colours?.[t2] || "var(--live)";
  const target = overs.find((o) => o.innings === 2)?.target;
  return (
    <figure className="mt-2">
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-auto worm-svg" style={{ "--c1": c1, "--c2": c2 }} role="img" aria-label={`Worm: ${cur.team} ${cur.score} after ${cur.over} overs, with par`}>
        {[0, 50, 100, 150, 200, 250].filter((v) => v <= maxY).map((v) => (
          <g key={v}><line x1={PAD.l} x2={W - PAD.r} y1={y(v)} y2={y(v)} stroke="var(--hair)" />
            <text x={PAD.l - 6} y={y(v) + 4} textAnchor="end" fontSize="15" fill="var(--steel)">{v}</text></g>
        ))}
        {[0, 5, 10, 15, 20].map((v) => <text key={v} x={x(v)} y={H - PAD.b + 22} textAnchor="middle" fontSize="15" fill="var(--steel)">{v}</text>)}
        <text x={W - PAD.r} y={H - 4} textAnchor="end" fontSize="14" fill="var(--steel)">Overs</text>
        <text x={PAD.l - 6} y={PAD.t - 8} textAnchor="end" fontSize="14" fill="var(--steel)">Runs</text>
        {target && cur.innings === 2 && (
          <g><line x1={PAD.l} x2={W - PAD.r} y1={y(target)} y2={y(target)} stroke="var(--steel)" strokeDasharray="2 4" />
            <text x={W - PAD.r} y={y(target) - 5} textAnchor="end" fontSize="14" fill="var(--steel)">target {target}</text></g>
        )}
        <path d={path(par(cur.innings, "full_members"))} fill="none" stroke="var(--steel)" strokeWidth="2" strokeDasharray="6 4" />
        <path d={path(par(cur.innings, "venue"))} fill="none" stroke="var(--steel)" strokeWidth="1.5" strokeDasharray="1 4" />
        <path d={path(inn(1))} fill="none" style={{ stroke: "var(--wc1)" }} strokeWidth="2.5" opacity={cur.innings === 2 ? 0.5 : 1} />
        {cur.innings === 2 && <path d={path(inn(2))} fill="none" style={{ stroke: "var(--wc2)" }} strokeWidth="2.5" />}
        <circle cx={x(cur.over)} cy={y(cur.runs)} r="5" style={{ fill: cur.innings === 2 ? "var(--wc2)" : "var(--wc1)" }} />
      </svg>
      <figcaption className="flex flex-wrap gap-x-6 gap-y-1 text-[13px] text-steel">
        <span><span className="inline-block w-5 border-t-[3px] align-middle mr-2" style={{ borderColor: c1 }} />{t1}</span>
        {t2 && <span><span className="inline-block w-5 border-t-[3px] align-middle mr-2" style={{ borderColor: c2 }} />{t2}</span>}
        <span><span className="inline-block w-5 border-t-2 border-dashed border-steel align-middle mr-2" />Par ({cur.innings === 1 ? "1st" : "2nd"} innings)</span>
        <span><span className="inline-block w-5 border-t-2 border-dotted border-steel align-middle mr-2" />Par at this ground</span>
      </figcaption>
    </figure>
  );
}

function ChaseLine({ overs, upto, colour }) {
  const pts = overs.slice(0, upto + 1).filter((o) => o.innings === 2 && o.chase && o.chase.pct != null);
  if (!pts.length) return <p className="text-steel text-[14px] mt-2">Shown during the chase.</p>;
  const h = 170, x = (ov) => 58 + (ov / 20) * (W - 70), y = (p) => h - 44 - (p / 100) * (h - 58);
  return (
    <svg viewBox={`0 0 ${W} ${h}`} className="w-full h-auto" role="img" aria-label={`Chase look-up: ${pts.at(-1).chase.pct}% of similar chases won`}>
      {[0, 50, 100].map((v) => (
        <g key={v}><line x1={58} x2={W - 12} y1={y(v)} y2={y(v)} stroke="var(--hair)" />
          <text x={52} y={y(v) + 5} textAnchor="end" fontSize="15" fill="var(--steel)">{v}%</text></g>
      ))}
      {[0, 5, 10, 15, 20].map((v) => <text key={v} x={x(v)} y={h - 22} textAnchor="middle" fontSize="15" fill="var(--steel)">{v}</text>)}
      <text x={W - 12} y={h - 2} textAnchor="end" fontSize="14" fill="var(--steel)">Overs, 2nd innings</text>
      <path d={pts.map((o, i) => `${i ? "L" : "M"}${x(o.over)},${y(o.chase.pct)}`).join(" ")} fill="none" stroke={colour} strokeWidth="2.5" />
      {pts.map((o) => <circle key={o.over} cx={x(o.over)} cy={y(o.chase.pct)} r="3.5" fill={colour} />)}
    </svg>
  );
}

// Timeline across the top: one cell per over (both innings) + markers for wickets, milestones, the turning point.
function Timeline({ overs, i, setI }) {
  const n = overs.length;
  const marks = [];
  overs.forEach((o, k) => {
    const w = o.balls.filter((c) => c === "W").length;
    if (w) marks.push({ k, t: "w", label: `${w} wicket${w > 1 ? "s" : ""} in over ${o.over}, ${o.innings === 1 ? "1st" : "2nd"} innings` });
    if (o.cards.some((c) => c.type === "turning")) marks.push({ k, t: "tp", label: `Turning point: over ${o.over}` });
    if ([o.note, ...o.cards].some((c) => /reaches (50|100)\b/.test(c.text))) marks.push({ k, t: "ms", label: `Milestone in over ${o.over}` });
  });
  const inn2 = overs.findIndex((o) => o.innings === 2);
  return (
    <div className="live-timeline" aria-label="Match timeline">
      <div className="live-track">
        {overs.map((o, k) => (
          <button key={k} type="button" onClick={() => setI(k)} className={`live-cell ${k <= i ? "on" : ""} ${k === inn2 ? "inn2" : ""}`}
            aria-label={`${o.innings === 1 ? "1st" : "2nd"} innings, over ${o.over}: ${o.team} ${o.score}`} aria-current={k === i ? "step" : undefined} />
        ))}
      </div>
      <div className="live-marks" aria-label="Markers">
        {marks.map((m, j) => (
          <button key={j} type="button" onClick={() => setI(m.k)} className={`live-mark mark-${m.t}`}
            style={{ left: `${((m.k + 0.5) / n) * 100}%` }} aria-label={m.label} title={m.label}>
            {m.t === "w" ? "W" : m.t === "tp" ? "TP" : "50"}
          </button>
        ))}
      </div>
      <div className="relative h-5 text-[13px] text-steel mt-1 uppercase tracking-[0.06em]"><span className="absolute left-0">1st innings</span>{inn2 > 0 && <span className="absolute" style={{ left: `${(inn2 / n) * 100}%` }}>2nd innings</span>}</div>
    </div>
  );
}

export default function Live() {
  const [sp, setSp] = useSearchParams();
  const id = Number(sp.get("m")) || live.meta.match;
  const data = useLiveMatch(id, live);
  const [i, setI] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const n = data?.overs.length || 0;

  useEffect(() => { setI(0); setPlaying(false); }, [id]);
  useEffect(() => {
    if (!playing) return;
    if (i >= n - 1) { setPlaying(false); return; }
    const t = setTimeout(() => setI((k) => Math.min(n - 1, k + 1)), SPEED[speed]);
    return () => clearTimeout(t);
  }, [playing, i, n, speed]);
  const go = useCallback((k) => { setI(Math.max(0, Math.min(n - 1, k))); }, [n]);
  useEffect(() => {
    const f = (e) => {
      if (["INPUT", "TEXTAREA", "SELECT"].includes(e.target.tagName)) return;
      if (e.key === "ArrowRight") { e.preventDefault(); setI((k) => Math.min(n - 1, k + 1)); }
      if (e.key === "ArrowLeft") { e.preventDefault(); setI((k) => Math.max(0, k - 1)); }
    };
    window.addEventListener("keydown", f);
    return () => window.removeEventListener("keydown", f);
  }, [n]);

  const pick = (m) => { const q = new URLSearchParams(sp); if (m === live.meta.match) q.delete("m"); else q.set("m", m); setSp(q, { replace: true }); };

  return (
    <section className="wrap page">
      <p className="eyebrow">Live notes · producer feed</p>
      <h1 className="page-title">The notes a stats producer feeds commentary, over by over</h1>
      <p className="page-intro">Pick a match, press play, and the feed builds as the match did. Every line uses only matches before this one and the balls bowled so far.</p>

      <div className="live-picker mt-6" role="radiogroup" aria-label="Match">
        {liveIndex.matches.map((m) => (
          <button key={m.id} type="button" role="radio" aria-checked={m.id === id} onClick={() => pick(m.id)} className="live-pick">
            <span className="text-[13px] uppercase tracking-[0.06em] text-steel">{m.label} · {m.tag}</span>
            <span className="block font-bold text-[15px] leading-tight mt-0.5">{m.teams[0]} v {m.teams[1]}</span>
            <span className="block text-[13px] text-steel mt-0.5">{fmtDate(m.date)}</span>
          </button>
        ))}
      </div>

      {!data ? <p className="mt-10 text-steel">Loading the match…</p> : (() => {
        const { meta, overs } = data;
        const o = overs[Math.min(i, n - 1)];
        const c2 = meta.colours?.[overs.find((x) => x.innings === 2)?.team] || "var(--live)";
        return (
          <>
            <div className="mt-8 flex flex-wrap items-baseline justify-between gap-2">
              <h2 className="text-[22px] md:text-[26px] font-bold">{meta.teams[0]} v {meta.teams[1]}</h2>
              <p className="text-[14px] text-steel">{meta.event} · {meta.venue} · {fmtDate(meta.date)}</p>
            </div>

            <Timeline overs={overs} i={i} setI={go} />

            <div className="live-controls" role="group" aria-label="Replay">
              <button type="button" className="live-btn" onClick={() => go(i - 1)} disabled={i === 0} aria-label="Previous over">←</button>
              <button type="button" className="live-btn live-play" onClick={() => { if (i >= n - 1) setI(0); setPlaying((p) => !p); }} aria-pressed={playing}>
                {playing ? "Pause" : i >= n - 1 ? "Replay match" : "Play match"}
              </button>
              <button type="button" className="live-btn" onClick={() => go(i + 1)} disabled={i === n - 1} aria-label="Next over">→</button>
              <span className="live-speed" role="radiogroup" aria-label="Speed">
                {[1, 2, 4].map((s) => <button key={s} type="button" role="radio" aria-checked={speed === s} onClick={() => setSpeed(s)}>{s}x</button>)}
              </span>
              <span className="text-[13px] text-steel ml-auto">{o.innings === 1 ? "1st" : "2nd"} innings · over {o.over} · ← → keys</span>
            </div>

            <div className="grid lg:grid-cols-12 gap-6 mt-6" aria-live="polite">
              <div className="lg:col-span-5 card card-pad">
                <Scoreboard o={o} meta={meta} />
                <p className="mt-4 text-[13px] uppercase tracking-[0.06em] text-steel">Over {o.over} · {o.bowler}</p>
                <BallChips balls={o.balls} />
                <div className="mt-5"><WinMeter o={o} meta={meta} /></div>
                {o.innings === 2 && o.required <= 0 && <p className="mt-4 font-bold">{meta.result}.</p>}
              </div>
              <div className="lg:col-span-7 grid sm:grid-cols-2 gap-3 content-start" key={`${id}-${i}`}>
                {o.cards.map((c, k) => <NoteCard key={k} c={c} />)}
              </div>
            </div>

            <div className="grid lg:grid-cols-12 gap-8 mt-12">
              <div className="lg:col-span-8">
                <h3 className="text-[18px] font-bold border-b border-rule pb-1">Worm v par</h3>
                <Worm overs={overs} upto={i} meta={meta} />
              </div>
              <div className="lg:col-span-4">
                <h3 className="text-[18px] font-bold border-b border-rule pb-1">Chase look-up</h3>
                {o.innings === 2 && o.chase?.line && <p className="mt-3 font-semibold">{o.chase.line}</p>}
                <ChaseLine overs={overs} upto={i} colour={c2} />
                <p className="text-[13px] text-steel">{o.chase?.method ?? meta.chase_method}</p>
              </div>
            </div>
            <Caveat className="mt-6">{meta.par_method} {meta.win_note || ""} History used: {meta.history_matches_used.toLocaleString("en-IN")} matches to {fmtDate(meta.history_through)}.</Caveat>
          </>
        );
      })()}
    </section>
  );
}
