// Story graphics (broadcast look): always dark, India in one accent, everyone else grey.
// Used by pages/StoryGear.jsx (responsive) and its ?only=<g>&stage=social mode (fixed 1200x675 for PNG export).
// Every number comes from the story JSON passed in (scripts/export_story_gear.py); nothing typed here.
import { useEffect, useRef, useState } from "react";
import { fmtDate } from "../lib/format.js";

export const C = {
  bg: "#0a0e18", panel: "#121829", ink: "#F5F3EE", dim: "#8b93a7", rule: "#252d42",
  india: "#FF8A1F", grey: "#6b7385", greyLight: "#3a4256",
  up: "#4C8DFF", down: "#E5484D",
};

function useWidth() {
  const ref = useRef(null);
  const [w, setW] = useState(600);
  useEffect(() => {
    const ro = new ResizeObserver(([e]) => setW(Math.max(260, e.contentRect.width)));
    if (ref.current) ro.observe(ref.current);
    return () => ro.disconnect();
  }, []);
  return [ref, w];
}

/* One graphic: title, one-line subtitle, chart, footer. social = fixed 1200x675 frame for the PNG export. */
export function Frame({ id, title, sub, footer, children, social = false, flag }) {
  return (
    <figure data-graphic={id} className="m-0 flex flex-col overflow-hidden rounded-[4px]"
      style={{ background: `linear-gradient(135deg, ${C.bg} 0%, #121a30 100%)`, color: C.ink, fontFamily: "'Inter Tight', Arial, sans-serif",
        ...(social ? { width: 1200, height: 675, padding: "36px 48px 0" } : { padding: "clamp(16px, 4vw, 32px) clamp(14px, 4vw, 32px) 0" }) }}>
      <header className="mb-4">
        <div className="flex items-start gap-3">
          <h3 className="m-0 font-extrabold leading-tight" style={{ fontSize: social ? 40 : "clamp(20px, 4.6vw, 30px)" }}>{title}</h3>
          {flag}
        </div>
        <p className="m-0 mt-1" style={{ color: C.dim, fontSize: social ? 20 : "clamp(13px, 3.4vw, 16px)" }}>{sub}</p>
      </header>
      <div className="flex-1 min-h-0">{children}</div>
      <figcaption className="mt-4 py-3 border-t" style={{ borderColor: C.rule, color: C.dim, fontSize: social ? 16 : 12 }}>{footer}</figcaption>
    </figure>
  );
}

const Verify = () => (
  <span className="shrink-0 font-extrabold tracking-wider rounded-[2px] px-2 py-1" style={{ background: "#F5C518", color: "#111", fontSize: 13 }}
    title="Positions 4-11 and the fall of wickets are still TODO in analysis/india-odi-batting/output/vizag.json">VERIFY</span>
);

/* G1 Vizag: scoring rate, top 3 v positions 4-7; positions 8-11 and extras in grey */
export function G1({ s, social }) {
  const v = s.g1, m = v.match, T = m.total;
  const maxRate = Math.max(v.top.per100, v.mid.per100);
  const rows = [["Top 3", v.top, C.india], ["Positions 4-7", v.mid, C.ink]];
  const seg = [["Top 3", v.top.runs, C.india, "#111"], ["4-7", v.mid.runs, C.ink, "#111"],
    ["8-11", v.tail.runs, C.grey, C.ink], ["Extras", v.extras, C.greyLight, C.ink],
    ["To verify", v.unknown || null, "transparent", "#F5C518"]].filter(([, r]) => r);
  const big = !!social;
  return (
    <Frame id="g1" social={social} footer={`Data: Cricsheet | ${m.team} v ${m.opponent}, ${fmtDate(m.date)} | aryananalyst.com`} flag={v.verify && <Verify />}
      title={`Vizag: the top three scored at ${v.top.per100}, the next four at ${v.mid.per100}`}
      sub={`${m.team} ${T} all out (${m.overs} ov) v ${m.opponent}, ${m.venue}, ${fmtDate(m.date)}. Runs per 100 balls.`}>
      <div className="flex flex-col justify-center h-full" style={{ gap: big ? 22 : 16 }}>
        {rows.map(([label, x, col]) => (
          <div key={label}>
            <div className="flex items-baseline justify-between gap-3">
              <span className="font-bold" style={{ color: col, fontSize: big ? 22 : 15 }}>{label}<span className="font-normal" style={{ color: C.dim }}> · {x.runs} off {x.balls} balls</span></span>
              <span className="display leading-none" style={{ color: col, fontSize: big ? 56 : "clamp(32px, 8vw, 48px)" }}>{x.per100}</span>
            </div>
            <div className="mt-2 h-[14px] w-full" style={{ background: C.panel }}>
              <div className="h-full" style={{ width: `${(x.per100 / maxRate) * 100}%`, background: col }} />
            </div>
          </div>))}
        <div>
          <div className="mb-1" style={{ color: C.dim, fontSize: big ? 15 : 13 }}>Where the {T} runs came from</div>
          <div className="flex h-[34px] w-full overflow-hidden rounded-[2px]" role="img" aria-label={seg.map(([l, r]) => `${l} ${r}`).join(", ")}>
            {seg.map(([l, r, bg, fg]) => (
              <div key={l} className="flex items-center justify-center overflow-hidden" title={`${l}: ${r}`}
                style={{ width: `${(r / T) * 100}%`, background: bg, color: fg, border: bg === "transparent" ? "1px dashed #F5C518" : "none" }}>
                <span className="display text-[16px] leading-none">{r}</span>
              </div>))}
          </div>
          <div className="flex flex-wrap gap-x-4 gap-y-1 mt-2" style={{ color: C.dim, fontSize: big ? 15 : 12 }}>
            {seg.map(([l, r, bg]) => <span key={l}><span className="inline-block align-middle mr-1" style={{ width: 10, height: 10, background: bg === "transparent" ? "#F5C518" : bg }} />{l} {r}</span>)}
          </div>
        </div>
        {v.verify && <p className="m-0" style={{ color: "#F5C518", fontSize: big ? 15 : 13 }}>
          Not in Cricsheet: figures from the official scorecard.
          {v.tail.missing.length ? ` Still to fill: ${v.tail.missing.join(", ")}'s runs and balls${v.extras == null ? ", and the extras" : ""}.` : ""}
          {v.unknown ? ` ${v.unknown} runs not yet assigned.` : ""}</p>}
      </div>
    </Frame>
  );
}

/* G2 hero: dumbbell, top 3 v positions 4-7 runs per 100 balls, all innings */
export function G2({ s, social, compact }) {
  const rows = s.g2.rows;
  const vals = rows.flatMap((r) => [r.top, r.mid]);
  const lo = Math.floor(Math.min(...vals) / 5) * 5 - 5, hi = Math.ceil(Math.max(...vals) / 5) * 5 + 5;
  const x = (v) => `${((v - lo) / (hi - lo)) * 100}%`;
  const ind = rows.find((r) => r.team === "India");
  const chart = (
    <div className="flex flex-col h-full justify-between" style={{ gap: compact ? 4 : 6 }}>
      {!compact && <div className="flex gap-5 text-[13px]" style={{ color: C.dim }}>
        <span><Dot c={C.ink} hollow /> Top 3</span><span><Dot c={C.ink} /> Positions 4-7</span>
        <span><Bar c={C.up} /> 4-7 faster</span><span><Bar c={C.down} /> 4-7 slower</span>
      </div>}
      {rows.map((r) => {
        const I = r.team === "India", col = r.change >= 0 ? C.up : C.down;
        return (
          <div key={r.team} className="flex items-center gap-3" style={{ minHeight: compact ? 14 : 30 }}>
            {!compact && <div className="shrink-0 leading-tight" style={{ width: social ? 170 : "clamp(84px, 24vw, 150px)" }}>
              <div className="font-bold" style={{ color: I ? C.india : C.ink, fontSize: social ? 19 : 15 }}>{r.team}</div>
              <div style={{ color: C.dim, fontSize: social ? 13 : 11 }}>n {r.n} innings</div>
            </div>}
            <div className="relative flex-1" style={{ height: compact ? 10 : 22 }}>
              <div className="absolute top-1/2 h-[3px] -translate-y-1/2" style={{ left: x(Math.min(r.top, r.mid)), width: `${(Math.abs(r.mid - r.top) / (hi - lo)) * 100}%`, background: col, opacity: I ? 1 : 0.75 }} />
              <span className="absolute top-1/2 -translate-x-1/2 -translate-y-1/2 rounded-full" style={{ left: x(r.top), width: compact ? 8 : 14, height: compact ? 8 : 14, border: `2px solid ${I ? C.india : C.grey}`, background: C.bg }} />
              <span className="absolute top-1/2 -translate-x-1/2 -translate-y-1/2 rounded-full" style={{ left: x(r.mid), width: compact ? 8 : 14, height: compact ? 8 : 14, background: I ? C.india : C.grey }} />
            </div>
            {!compact && <div className="shrink-0 text-right num" style={{ width: social ? 120 : "clamp(64px, 18vw, 110px)", fontSize: social ? 17 : 13 }}>
              <span style={{ color: C.dim }}>{r.top} → </span><b style={{ color: I ? C.india : C.ink }}>{r.mid}</b>
              <div style={{ color: col, fontSize: social ? 14 : 11 }}>{r.change > 0 ? "+" : ""}{r.change}</div>
            </div>}
          </div>);
      })}
      {!compact && <div className="flex justify-between text-[11px] pl-[clamp(84px,24vw,150px)] pr-[clamp(64px,18vw,110px)]" style={{ color: C.dim }}>
        <span>{lo}</span><span>runs per 100 balls</span><span>{hi}</span></div>}
    </div>
  );
  if (compact) return <div className="p-4 h-full" style={{ background: C.bg }}>{chart}</div>;
  return (
    <Frame id="g2" social={social} footer={s.footer}
      title="India's middle order shifts down a gear"
      sub={`Runs per 100 balls: top 3 v positions 4-7, all innings. India ${ind.top} → ${ind.mid}. Batters 4-7 score faster than the top 3 for ${s.g2.faster} of ${s.g2.teams} teams.`}>
      {chart}
    </Frame>
  );
}
const Dot = ({ c, hollow }) => <span className="inline-block align-middle rounded-full mr-1" style={{ width: 10, height: 10, background: hollow ? "transparent" : c, border: `2px solid ${c}` }} />;
const Bar = ({ c }) => <span className="inline-block align-middle mr-1" style={{ width: 16, height: 3, background: c }} />;

/* Horizontal bars of 4-7 runs per 100 balls (G3, G5) */
function RateBars({ rows, social, extra }) {
  const max = Math.max(...rows.map((r) => r.sr));
  const lo = Math.max(0, Math.floor(Math.min(...rows.map((r) => r.sr)) / 10) * 10 - 20);
  return (
    <div className="flex flex-col h-full justify-between" style={{ gap: social ? 2 : 6 }}>
      {rows.map((r) => {
        const I = r.team === "India";
        const fill = I ? C.india : r.small ? C.greyLight : C.grey;
        return (
          <div key={r.team} className="flex items-center gap-3">
            <div className="shrink-0 font-bold leading-tight" style={{ width: social ? 330 : "clamp(84px, 24vw, 150px)", color: I ? C.india : r.small ? C.dim : C.ink, fontSize: social ? 18 : 15 }}>
              {r.team}
              <div className="font-normal" style={{ color: C.dim, fontSize: social ? 13 : 11 }}>{extra(r)}</div>
            </div>
            <div className="flex-1 relative" style={{ height: social ? 22 : 20 }}>
              <div className="absolute inset-y-0 left-0 flex items-center justify-end pr-2" style={{ width: `${((r.sr - lo) / (max - lo)) * 100}%`, background: fill }}>
                <span className="display leading-none" style={{ fontSize: social ? 22 : 16, color: I ? "#111" : C.ink }}>{r.sr}</span>
              </div>
            </div>
          </div>);
      })}
      <div className="text-[11px] text-right" style={{ color: C.dim }}>Runs per 100 balls by positions 4-7 (scale starts at {lo}). Lighter bars: small sample (n under 5).</div>
    </div>
  );
}

export function G3({ s, social }) {
  const ind = s.g3.find((r) => r.team === "India");
  return (
    <Frame id="g3" social={social} footer={s.footer}
      title="After a big start, India's 4-7 don't kick on"
      sub={`When the top 3 make 150+: positions 4-7, runs per 100 balls. India ${ind.sr}, ${ind.rank} of ${s.g3.length}.`}>
      <RateBars rows={s.g3} social={social} extra={(r) => `n ${r.n}${r.small ? " · small sample" : ""} · ${r.overs_left} overs left at handover`} />
    </Frame>
  );
}

export function G5({ s, social }) {
  const ind = s.g5.rows.find((r) => r.team === "India");
  return (
    <Frame id="g5" social={social} footer={s.footer} title={s.g5.title}
      sub={`The other side: when the top 3 make 60-149, positions 4-7 score at ${ind.sr} per 100 balls, ${ind.rank} of ${s.g5.rows.length}, and last ${ind.bpd} balls a wicket.`}>
      <RateBars rows={s.g5.rows} social={social} extra={(r) => `n ${r.n}${r.small ? " · small sample" : ""} · ${r.bpd} balls a wicket`} />
    </Frame>
  );
}

/* G4 Lord's timeline: score by over, handover marked, the wickets in the next 60 balls highlighted */
export function G4({ s, social }) {
  const L = s.g4;
  const [ref, w] = useWidth();
  const W = social ? 1104 : w, H = social ? 330 : Math.max(200, Math.min(300, w * 0.55));
  const pad = { l: 40, r: 12, t: 14, b: 28 };
  const ymax = Math.ceil(Math.max(L.target, ...L.overs.map((o) => o.score)) / 50) * 50;
  const X = (balls) => pad.l + (balls / 300) * (W - pad.l - pad.r);
  const Y = (r) => pad.t + (1 - r / ymax) * (H - pad.t - pad.b);
  const pts = [[0, 0], ...L.overs.map((o) => [Math.min(o.over * 6, 300), o.score])];
  const inWin = L.wickets.filter((k) => k.in_window);
  return (
    <Frame id="g4" social={social} footer={s.footer}
      title={`Lord's: ${L.window_wkts} wickets in 60 balls`}
      sub={`India v ${L.opponent}, ${fmtDate(L.date)}, chasing ${L.target}. ${L.handover.score}/${L.handover.wkts} at the handover (${L.handover.over} ov), needing ${L.need_at_handover} at ${L.rrr_at_handover} an over. Lost with ${L.total}.`}>
      <div ref={ref} className="w-full">
        <svg width={W} height={H} role="img" aria-label={`Score by over. Handover at ${L.handover.score} for ${L.handover.wkts} after ${L.handover.over} overs; ${L.window_wkts} wickets in the next 60 balls.`}>
          <rect x={X(L.handover.ball)} y={pad.t} width={X(L.window_end.ball) - X(L.handover.ball)} height={H - pad.t - pad.b} fill={C.down} opacity="0.13" />
          {[0, 10, 20, 30, 40, 50].map((o) => <g key={o}>
            <line x1={X(o * 6)} x2={X(o * 6)} y1={H - pad.b} y2={H - pad.b + 4} stroke={C.dim} />
            <text x={X(o * 6)} y={H - 8} fill={C.dim} fontSize="11" textAnchor="middle">{o}</text></g>)}
          {Array.from({ length: ymax / 100 + 1 }, (_, i) => i * 100).map((r) => <g key={r}>
            <line x1={pad.l} x2={W - pad.r} y1={Y(r)} y2={Y(r)} stroke={C.rule} />
            <text x={pad.l - 6} y={Y(r) + 4} fill={C.dim} fontSize="11" textAnchor="end">{r}</text></g>)}
          <line x1={pad.l} x2={W - pad.r} y1={Y(L.target)} y2={Y(L.target)} stroke={C.ink} strokeDasharray="4 4" opacity="0.6" />
          <text x={pad.l + 4} y={Y(L.target) - 5} fill={C.ink} fontSize="11" opacity="0.8">Target {L.target}</text>
          <polyline points={pts.map(([b, r]) => `${X(b)},${Y(r)}`).join(" ")} fill="none" stroke={C.india} strokeWidth="3" />
          <line x1={X(L.handover.ball)} x2={X(L.handover.ball)} y1={pad.t} y2={H - pad.b} stroke={C.ink} strokeWidth="1.5" />
          <text x={X(L.handover.ball) - 6} y={pad.t + 12} fill={C.ink} fontSize="12" textAnchor="end" fontWeight="700">Handover</text>
          {L.wickets.map((k) => <circle key={k.ball} cx={X(k.ball)} cy={Y(k.score)} r={k.in_window ? 6 : 4}
            fill={k.in_window ? C.down : C.bg} stroke={k.in_window ? C.ink : C.dim} strokeWidth="1.5" />)}
        </svg>
      </div>
      <ul className="flex flex-wrap gap-2 m-0 mt-2 p-0 list-none" style={{ fontSize: social ? 15 : 12 }}>
        {inWin.map((k) => <li key={k.ball} className="rounded-[2px] px-2 py-1" style={{ background: C.panel, borderLeft: `3px solid ${C.down}` }}>
          <b>{k.over}</b> {k.player} · {k.score}/{k.wkts}</li>)}
        <li className="px-1 py-1" style={{ color: C.dim }}>Overs on the x axis · shaded: the 60 balls after the handover</li>
      </ul>
    </Frame>
  );
}

/* G6 next: totals India posted and lost */
export function G6({ s, social }) {
  return (
    <Frame id="g6" social={social} footer={s.footer} title="Coming next: the bowling"
      sub={`${s.g6.length} defeats batting first where the runs were there: the total wasn't defended.`}>
      <ul className="grid gap-3 m-0 p-0 list-none h-full content-center" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))" }}>
        {s.g6.map((d) => (
          <li key={d.date} className="rounded-[2px] p-4" style={{ background: C.panel, borderTop: `3px solid ${C.india}` }}>
            <div className="display leading-none" style={{ fontSize: social ? 88 : "clamp(48px, 12vw, 72px)" }}>{d.total}<span style={{ color: C.down, fontSize: "0.45em" }}> - lost</span></div>
            <div className="mt-2 font-bold" style={{ fontSize: social ? 20 : 15 }}>v {d.opponent}</div>
            <div style={{ color: C.dim, fontSize: social ? 16 : 13 }}>{fmtDate(d.date)} · {d.score}</div>
          </li>))}
      </ul>
    </Frame>
  );
}

/* G7 Vizag and Bengaluru: run rate before and after Rohit's wicket, then overs 41-50 against India's rate without the big three in.
   Every bar is drawn on the same scale, from 0. */
export function G7({ s, social }) {
  const { matches, reference, verify } = s.g7;
  const big = !!social;
  const max = Math.max(reference.rr, ...matches.flatMap((m) => [m.before.rr, m.after.rr, m.last10.rr]));
  const w = (v) => `${(v / max) * 100}%`;
  const label = { color: C.dim, fontSize: big ? 18 : 13 };
  const wkts = (n) => `${n} wicket${n === 1 ? "" : "s"}`;
  const row = (name, x, col, extra) => (
    <div>
      <div className="flex items-baseline justify-between gap-3">
        <span style={label}><b style={{ color: col }}>{name}</b>{extra ? <b style={{ color: C.ink }}> · {extra}</b> : null}</span>
        <span className="display leading-none" style={{ color: col, fontSize: big ? 56 : 30 }}>{x.rr.toFixed(2)}</span>
      </div>
      <div className="mt-1" style={{ background: C.panel, height: big ? 22 : 12 }}><div className="h-full" style={{ width: w(x.rr), background: col }} /></div>
    </div>);
  return (
    <Frame id="g7" social={social} flag={verify && <Verify />} title="Two matches, same shape"
      footer={`Data: Cricsheet / official scorecards | India v ${matches[0].opponent}, ${matches.map((m) => new Date(m.date).getUTCDate()).join(" & ")} ${fmtDate(matches[1].date).slice(3)} | aryananalyst.com`}
      sub="India's runs an over: the 60 balls before Rohit's dismissal, and every ball after it.">
      <div className="flex flex-col h-full justify-between" style={{ gap: big ? 14 : 22 }}>
        <div className={big ? "grid grid-cols-2 gap-10" : "grid sm:grid-cols-2 gap-x-8 gap-y-6"}>
          {matches.map((m) => (
            <div key={m.date} className="min-w-0 flex flex-col" style={{ gap: big ? 16 : 10 }}>
              <div className="border-b pb-1" style={{ borderColor: C.rule }}>
                <span className="font-extrabold" style={{ fontSize: big ? 24 : 18 }}>{m.place}</span>
                <span style={label}> · {m.total}{m.wickets === 10 ? " all out" : `/${m.wickets}`} · Rohit out at {m.rohit_out.score}/{m.rohit_out.wkts}, {m.rohit_out.over} ov</span>
              </div>
              {row("Before", m.before, C.ink)}
              {row("After", m.after, C.india, `${wkts(m.after.wkts)} lost in ${m.after.balls} balls`)}
            </div>))}
        </div>
        <div>
          <div className="font-bold mb-2" style={{ fontSize: big ? 19 : 15 }}>Overs 41-50, with none of Rohit, Kohli or Gill batting at the start of over 41</div>
          <div className="relative flex flex-col" style={{ gap: 6, paddingTop: big ? 26 : 22 }}>
            {matches.map((m) => (
              <div key={m.date} className="flex items-center" style={{ height: big ? 36 : 26, background: C.panel }}>
                <div className="h-full flex items-center justify-between gap-2 px-2" style={{ width: w(m.last10.rr), background: C.india, color: "#111" }}>
                  <span className="font-bold truncate" style={{ fontSize: big ? 19 : 13 }}>{m.place}</span>
                  <span className="display leading-none" style={{ fontSize: big ? 28 : 18 }}>{m.last10.rr.toFixed(2)}</span>
                </div>
              </div>))}
            <div className="absolute bottom-0" style={{ left: w(reference.rr), top: big ? 20 : 17, borderLeft: `2px dashed ${C.ink}` }} />
            <div className="absolute top-0 whitespace-nowrap font-bold" style={{ right: `calc(100% - ${w(reference.rr)})`, color: C.ink, fontSize: big ? 16 : 12 }}>
              India since Jan 2025: {reference.rr.toFixed(2)} <span className="font-normal" style={{ color: C.dim }}>(n {reference.n})</span></div>
          </div>
        </div>
      </div>
    </Frame>
  );
}

export const GRAPHICS = { g1: G1, g2: G2, g3: G3, g4: G4, g5: G5, g6: G6, g7: G7 };
