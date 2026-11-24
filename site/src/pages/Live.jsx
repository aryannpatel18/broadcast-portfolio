import { useEffect, useMemo, useState } from "react";
import Cov from "../components/Cov.jsx";
import live from "../data/live.json";
import { fmtDate } from "../lib/format.js";
import { Caveat, Legend } from "../components/Dot.jsx";

const { meta, overs } = live;
const W = 640, H = 330, PAD = { l: 48, r: 12, t: 30, b: 50 };

function useKeys(setI, n) {
  useEffect(() => {
    const f = (e) => {
      if (e.target.tagName === "INPUT" && e.target.type !== "range") return;
      if (e.key === "ArrowRight") setI((i) => Math.min(n - 1, i + 1));
      if (e.key === "ArrowLeft") setI((i) => Math.max(0, i - 1));
    };
    window.addEventListener("keydown", f);
    return () => window.removeEventListener("keydown", f);
  }, [setI, n]);
}

// Worm: runs v overs for both innings up to the current position, with par lines
function Worm({ upto }) {
  const shown = overs.slice(0, upto + 1);
  const maxY = Math.max(220, ...overs.map((o) => o.runs), ...overs.map((o) => o.par.full_members.avg || 0));
  const x = (ov) => PAD.l + (ov / 20) * (W - PAD.l - PAD.r);
  const y = (r) => H - PAD.b - (r / maxY) * (H - PAD.t - PAD.b);
  const path = (pts) => pts.map((p, i) => `${i ? "L" : "M"}${x(p[0]).toFixed(1)},${y(p[1]).toFixed(1)}`).join(" ");
  const inn = (n) => [[0, 0], ...shown.filter((o) => o.innings === n).map((o) => [o.over, o.runs])];
  const par = (n, key) => [[0, 0], ...overs.filter((o) => o.innings === n && o.par[key].avg != null).map((o) => [o.over, o.par[key].avg])];
  const cur = overs[upto];
  const [t1, t2] = [overs.find((o) => o.innings === 1).team, overs.find((o) => o.innings === 2)?.team];
  const target = overs.find((o) => o.innings === 2)?.target;
  return (
    <figure className="mt-2">
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-auto" role="img"
        aria-label={`Worm chart: ${cur.team} ${cur.score} after ${cur.over} overs, with par lines`}>
        {[0, 50, 100, 150, 200].filter((v) => v <= maxY).map((v) => (
          <g key={v}>
            <line x1={PAD.l} x2={W - PAD.r} y1={y(v)} y2={y(v)} stroke="var(--rule)" />
            <text x={PAD.l - 6} y={y(v) + 4} textAnchor="end" fontSize="16" fill="var(--steel)">{v}</text>
          </g>
        ))}
        {[0, 5, 10, 15, 20].map((v) => (
          <text key={v} x={x(v)} y={H - PAD.b + 22} textAnchor="middle" fontSize="16" fill="var(--steel)">{v}</text>
        ))}
        <text x={W - PAD.r} y={H - 4} textAnchor="end" fontSize="15" fill="var(--steel)">Overs</text>
        <text x={PAD.l - 6} y={PAD.t - 6} textAnchor="end" fontSize="15" fill="var(--steel)">Runs</text>
        {target && cur.innings === 2 && (
          <g>
            <line x1={PAD.l} x2={W - PAD.r} y1={y(target)} y2={y(target)} stroke="var(--live)" strokeDasharray="2 4" />
            <text x={W - PAD.r} y={y(target) - 4} textAnchor="end" fontSize="16" fill="var(--live)">target {target}</text>
          </g>
        )}
        <path d={path(par(cur.innings, "full_members"))} fill="none" stroke="var(--steel)" strokeWidth="2" strokeDasharray="6 4" />
        <path d={path(par(cur.innings, "venue"))} fill="none" stroke="var(--steel)" strokeWidth="1.5" strokeDasharray="1 4" />
        <path d={path(inn(1))} fill="none" stroke="var(--ink)" strokeWidth="3" opacity={cur.innings === 2 ? 0.45 : 1} />
        {cur.innings === 2 && <path d={path(inn(2))} fill="none" stroke="var(--live)" strokeWidth="3" />}
        <circle cx={x(cur.over)} cy={y(cur.runs)} r="5" fill={cur.innings === 2 ? "var(--live)" : "var(--ink)"} />
      </svg>
      <figcaption className="flex flex-wrap gap-x-5 gap-y-1 text-sm text-steel">
        <span><span className="inline-block w-5 border-t-[3px] border-ink align-middle mr-1.5" />{t1}</span>
        {cur.innings === 2 && <span><span className="inline-block w-5 border-t-[3px] border-live align-middle mr-1.5" />{t2}</span>}
        <span><span className="inline-block w-5 border-t-2 border-dashed border-steel align-middle mr-1.5" />Par ({cur.innings === 1 ? "1st" : "2nd"} innings, full members)</span>
        <span><span className="inline-block w-5 border-t-2 border-dotted border-steel align-middle mr-1.5" />Par at this ground</span>
      </figcaption>
    </figure>
  );
}

// Chase look-up: share of similar past chases won, by over, up to now
function ChaseLine({ upto }) {
  const pts = overs.slice(0, upto + 1).filter((o) => o.innings === 2 && o.chase && o.chase.pct != null);
  if (!pts.length) return <p className="text-steel text-sm">Shown during the chase.</p>;
  const h = 170, x = (ov) => 58 + (ov / 20) * (W - 70), y = (p) => h - 44 - (p / 100) * (h - 58);
  return (
    <svg viewBox={`0 0 ${W} ${h}`} className="w-full h-auto" role="img"
      aria-label={`Chase look-up: teams in this spot have won ${pts.at(-1).chase.pct}% of similar chases`}>
      {[0, 50, 100].map((v) => (
        <g key={v}>
          <line x1={58} x2={W - 12} y1={y(v)} y2={y(v)} stroke="var(--rule)" />
          <text x={52} y={y(v) + 5} textAnchor="end" fontSize="16" fill="var(--steel)">{v}%</text>
        </g>
      ))}
      {[0, 5, 10, 15, 20].map((v) => <text key={v} x={x(v)} y={h - 22} textAnchor="middle" fontSize="16" fill="var(--steel)">{v}</text>)}
      <text x={W - 12} y={h - 2} textAnchor="end" fontSize="15" fill="var(--steel)">Overs, 2nd innings</text>
      <text x={52} y={y(100) - 8} textAnchor="end" fontSize="15" fill="var(--steel)">Won</text>
      <path d={pts.map((o, i) => `${i ? "L" : "M"}${x(o.over)},${y(o.chase.pct)}`).join(" ")} fill="none" stroke="var(--live)" strokeWidth="3" />
      {pts.map((o) => <circle key={o.over} cx={x(o.over)} cy={y(o.chase.pct)} r="3" fill="var(--live)" />)}
    </svg>
  );
}

export default function Live() {
  const [i, setI] = useState(0);
  useKeys(setI, overs.length);
  const o = overs[i];
  const label = useMemo(() => `${o.innings === 1 ? "1st" : "2nd"} innings · over ${o.over}`, [o]);
  const [t1, t2] = meta.teams;

  return (
    <section className="mx-auto max-w-[1200px] px-4 pt-10">
      <p className="display text-live text-sm">Live notes · {meta.event} · {meta.match_no}th T20I · {fmtDate(meta.date)}</p>
      <h1 className="head text-[2.6rem] md:text-[4rem] mt-1">{t1} v {t2}, over by over</h1>
      <p className="mt-3 max-w-[65ch] text-lg">The note a stats producer would feed commentary at each over.</p>
      <Legend className="mt-3" />
      <Caveat className="mt-2">{meta.venue}. Every number uses only matches before this one and the balls bowled so far: nothing from later. History used: {meta.history_matches_used.toLocaleString("en-IN")} T20Is to {fmtDate(meta.history_through)}. Data through {fmtDate(meta.data_through)}.</Caveat>

      {/* Scrubber */}
      <div className="mt-8 flex items-center gap-3">
        <button className="display border border-rule px-3 py-1.5 hover:text-live disabled:opacity-30" disabled={i === 0}
          onClick={() => setI(i - 1)} aria-label="Previous over">◀</button>
        <input type="range" min={0} max={overs.length - 1} value={i} onChange={(e) => setI(Number(e.target.value))}
          className="flex-1 accent-[var(--live)]" aria-label="Over" aria-valuetext={label} />
        <button className="display border border-rule px-3 py-1.5 hover:text-live disabled:opacity-30" disabled={i === overs.length - 1}
          onClick={() => setI(i + 1)} aria-label="Next over">▶</button>
      </div>
      <p className="display text-steel mt-1 text-sm">{label} · use ← → keys</p>

      {meta.turning && (
        <div className="mt-8 border-l-[3px] border-live pl-4 py-1 max-w-[65ch]">
          <div className="display text-[11px] text-steel">The turning point of this match</div>
          <p className="mt-1 text-[17px]">
            Ball {meta.turning.ball}, {meta.turning.innings === 1 ? "1st" : "2nd"} innings: {meta.turning.event ? <b>{meta.turning.headline}</b> : <><b>{meta.turning.batter} v {meta.turning.bowler}</b>, {meta.turning.what}</>}.{" "}
            {meta.turning.battingTeam}'s win chance <span className="num">{meta.turning.before}%</span> to <span className="num text-live">{meta.turning.after}%</span>{" "}
            ({meta.turning.situation}). <button className="underline" onClick={() => setI(overs.findIndex((o) => o.innings === meta.turning.innings && o.over === Math.floor(parseFloat(meta.turning.ball)) + 1))}>Go to that over</button>
            {" · "}<a className="underline" href="/analysis/turning-points">All turning points</a>
          </p>
        </div>
      )}

      {/* Score bug */}
      <div className="mt-4 flex flex-wrap items-stretch" aria-live="polite">
        <span className="bg-live text-white display text-2xl px-4 py-2">{o.team}</span>
        <span className="bg-panel text-panel-ink num text-3xl px-4 py-1.5">{o.score}</span>
        <span className="bg-panel text-panel-ink display text-xl px-4 py-2 border-l border-[color:var(--rule)]">{o.over} ov</span>
        <span className="bg-panel text-panel-ink display text-xl px-4 py-2 border-l border-[color:var(--rule)]">RR {o.run_rate}</span>
        {o.innings === 2 && o.required > 0 && (
          <span className="bg-panel text-panel-ink display text-xl px-4 py-2 border-l border-[color:var(--rule)]">
            Need {o.required} off {o.balls_left} · RRR {o.req_rate}
          </span>
        )}
      </div>

      {/* Lower third: this over's note */}
      <div className="mt-3 anim-rise" key={i}>
        <div className="flex items-stretch">
          <span className="bg-live text-white display text-sm px-3 py-1.5 tracking-wider">Stats note</span>
          <span className="bg-panel text-panel-ink display text-sm px-3 py-1.5 opacity-80">after over {o.over}</span>
        </div>
        <div className="data-panel cut px-4 py-3">
          <p className="text-xl sm:text-2xl font-semibold leading-snug">{o.note.text}</p>
          <p className="text-sm opacity-70 mt-1">
            Sample: {o.note.sample.replace(/\.$/, "")}. <Cov c={o.note.coverage} note={o.note.coverage_note} toVerify={o.note.to_verify} />
          </p>
        </div>
      </div>

      <div className="grid lg:grid-cols-3 gap-8 mt-10">
        <div className="lg:col-span-2">
          <h2 className="display text-2xl border-b border-rule pb-1">Worm v par</h2>
          <Worm upto={i} />
        </div>
        <div>
          <h2 className="display text-2xl border-b border-rule pb-1">Par</h2>
          <p className="mt-3"><span className="num text-4xl">{o.par.full_members.avg}</span>
            <span className="text-steel ml-2">par after {o.over} ({o.par.full_members.n} full-member T20Is since {o.par.full_members.since})</span></p>
          {o.par.venue.avg != null && (
            <p className="mt-1 text-steel">At this ground: <span className="num text-ink">{o.par.venue.avg}</span> ({o.par.venue.n} matches)</p>
          )}
          <p className="text-xs text-steel mt-3">{meta.par_method}</p>
        </div>
      </div>

      <div className="mt-10">
        <h2 className="display text-2xl border-b border-rule pb-1">Chase look-up</h2>
        {o.innings === 2 && o.chase?.line ? (
          <p className="display text-2xl mt-3">{o.chase.line}</p>
        ) : o.innings === 2 && o.required <= 0 ? (
          <p className="display text-2xl mt-3">{meta.result}.</p>
        ) : null}
        <ChaseLine upto={i} />
        <p className="text-xs text-steel">{o.chase?.method ?? meta.chase_method}</p>
      </div>
    </section>
  );
}
