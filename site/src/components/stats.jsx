// "Studio Sheet" data components (redesign, 8 Dec 2026): one table, stat cards, comparison bars on a shared scale,
// an on-air lower third, a win-chance line and the story arc used on Home and the analysis pages.
// Nothing here holds a number: every value comes in through props from generated JSON.
import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";

/* ---------------------------------------------------------------- StatTable
   cols: [{ h, num?: true (right-aligned tabular), w?, className? }]
   rows: [{ cells: [...], key?: [colIndex...] (accent cells), id? } | { group: "Subhead" }]
   stack: on phones render each row as a small card instead of a scrolling table.
   The first column sticks when the table scrolls sideways; a right-edge fade and a "Scroll" cue show there is more. */
export function StatTable({ cols, rows, min = 0, stack = false, caption, className = "", dense = false }) {
  const wrap = useRef(null);
  const [more, setMore] = useState(false);
  const [scrolls, setScrolls] = useState(false);
  useLayoutEffect(() => {
    const el = wrap.current;
    if (!el) return;
    const upd = () => { const s = el.scrollWidth > el.clientWidth + 1; setScrolls(s); setMore(s && el.scrollLeft + el.clientWidth < el.scrollWidth - 2); };
    upd();
    el.addEventListener("scroll", upd, { passive: true });
    const ro = typeof ResizeObserver !== "undefined" ? new ResizeObserver(upd) : null;
    ro?.observe(el);
    return () => { el.removeEventListener("scroll", upd); ro?.disconnect(); };
  }, [rows.length, cols.length]);
  let z = 0;
  const body = rows.map((r, j) => {
    if (r.group) { z = 0; return <tr key={`g${j}`} className="grp"><th colSpan={cols.length} scope="colgroup">{r.group}</th></tr>; }
    z += 1;
    return (
      <tr key={r.id ?? j} className={`r${z % 2 === 0 ? " z" : ""}`}>
        {r.cells.map((c, i) => {
          const C = i === 0 ? "th" : "td";
          return <C key={i} scope={i === 0 ? "row" : undefined}
            className={`${cols[i]?.num ? "n" : ""}${i === 0 ? " stk" : ""}${(Array.isArray(r.key) && r.key.includes(i)) ? " k" : ""} ${cols[i]?.className ?? ""}`}>{c}</C>;
        })}
      </tr>);
  });
  return (
    <div className={`st-wrap ${stack ? "st-stackable" : ""} ${className}`}>
      {stack ? (
        <ul className="st-cards" aria-hidden="false">
          {rows.map((r, j) => r.group
            ? <li key={`g${j}`} className="st-card-grp label">{r.group}</li>
            : <li key={r.id ?? j} className="st-card">
                <div className="st-card-t">{r.cells[0]}</div>
                <dl>{r.cells.slice(1).map((c, i) => (
                  <div key={i}><dt className="label">{cols[i + 1].h}</dt><dd className={`${cols[i + 1].num ? "num" : ""}${(Array.isArray(r.key) && r.key.includes(i + 1)) ? " text-live" : ""}`}>{c}</dd></div>))}</dl>
              </li>)}
        </ul>) : null}
      <div className="st-scroll-box relative">
        {scrolls ? <div className="st-cue label" aria-hidden="true">Scroll <span className="num">→</span></div> : null}
        <div ref={wrap} className="st-scroll" tabIndex={scrolls ? 0 : undefined} role={scrolls ? "region" : undefined} aria-label={scrolls ? (caption || "Table") : undefined}>
          <table className={`st ${dense ? "st-dense" : ""}`} style={min ? { minWidth: min } : undefined}>
            {caption ? <caption className="sr-only">{caption}</caption> : null}
            <thead><tr>{cols.map((c, i) => <th key={i} scope="col" className={`${c.num ? "n" : ""}${i === 0 ? " stk" : ""}`} style={c.w ? { width: c.w } : undefined}>{c.h}</th>)}</tr></thead>
            <tbody>{body}</tbody>
          </table>
        </div>
        {more ? <div className="st-fade" aria-hidden="true" /> : null}
      </div>
    </div>
  );
}

/* ---------------------------------------------------------------- StatCard
   A headline number (Anton), a small-caps label under it, then the sample. accent = the one key number. */
export function StatCard({ value, label, sample, accent = false, size = "md", className = "", sub }) {
  const px = size === "lg" ? 72 : size === "sm" ? 44 : 60;     // desktop size; .fit caps it at 30% of the card's width
  return (
    <div className={`card card-pad fit h-full ${accent ? "card-key" : "card-data"} ${className}`}>
      <div className={`big ${accent ? "text-live" : ""}`} style={{ "--big": `${px}px` }}>{value}</div>
      <div className="label mt-2 !text-[color:var(--panel-ink)]">{label}</div>
      {sub ? <div className="text-[14px] mt-1">{sub}</div> : null}
      {sample ? <div className="text-[12px] text-steel mt-2">{sample}</div> : null}
    </div>
  );
}

/* ---------------------------------------------------------------- CompareBars
   Horizontal bars on ONE shared scale (max), value labelled at the end of each bar. rows: [{ label, v, text, key?, note? }].
   Signed values (v < 0) grow left from a centre line when `signed`. */
export function CompareBars({ rows, max, signed = false, unit = "", title, legend, className = "" }) {
  const m = max ?? Math.max(...rows.map((r) => Math.abs(r.v)), 1e-9);
  return (
    <figure className={className}>
      {title ? <figcaption className="label mb-2">{title}</figcaption> : null}
      <ul className="space-y-2">
        {rows.map((r) => {
          const w = Math.min(100, (Math.abs(r.v) / m) * 100);
          return (
            <li key={r.label} className="grid grid-cols-[minmax(88px,34%)_1fr] items-center gap-3" title={`${r.label}: ${r.text}${unit}`}>
              <span className={`text-[13px] leading-tight ${r.key ? "font-bold" : ""}`}>{r.label}{r.note ? <span className="block text-[12px] text-steel font-normal">{r.note}</span> : null}</span>
              <span className={`relative h-6 ${signed ? "grid grid-cols-2" : "block"}`}>
                {signed ? (<>
                  <span className="relative block h-6 border-r border-hair">{r.v < 0 ? <span className="bar absolute right-0 top-1 h-4 rounded-l-[3px] origin-right" style={{ width: `${w}%`, background: r.key ? "var(--live)" : "var(--acc-2)" }} /> : null}</span>
                  <span className="relative block h-6">{r.v >= 0 ? <span className="bar absolute left-0 top-1 h-4 rounded-r-[3px] origin-left" style={{ width: `${w}%`, background: r.key ? "var(--live)" : "var(--acc)" }} /> : null}</span>
                  <span className={`num absolute top-1/2 -translate-y-1/2 text-[12px] ${r.v >= 0 ? "right-0" : "left-0"}`}>{r.text}{unit}</span>
                </>) : (<>
                  <span className="absolute inset-y-1 left-0 right-12 bg-track rounded-r-[3px]" />
                  <span className="bar absolute top-1 h-4 left-0 rounded-r-[3px] origin-left" style={{ width: `calc((100% - 3rem) * ${w / 100})`, background: r.key ? "var(--live)" : "var(--acc)" }} />
                  <span className="num absolute right-0 top-1/2 -translate-y-1/2 text-[13px] w-11 text-right">{r.text}{unit}</span>
                </>)}
              </span>
            </li>);
        })}
      </ul>
      {legend ? <div className="text-[12px] text-steel mt-2">{legend}</div> : null}
    </figure>
  );
}

/* Grouped bars: the same categories for two or more groups, one shared 0-100 scale. series = [{ name, values: { cat: v } }]. */
export function GroupBars({ cats, series, max = 100, unit = "%", keyCat, className = "" }) {
  const tone = ["var(--acc)", "var(--acc-2)"];
  return (
    <figure className={className}>
      <div className="flex flex-wrap gap-x-4 gap-y-1 text-[12px] text-steel mb-3" aria-hidden="true">
        {series.map((s, i) => <span key={s.name} className="inline-flex items-center gap-2"><span className="w-2.5 h-2.5 rounded-[2px] inline-block" style={{ background: tone[i] }} />{s.name}</span>)}
      </div>
      <ul className="space-y-3">
        {cats.map((c) => (
          <li key={c}>
            <div className={`text-[13px] mb-1 ${c === keyCat ? "font-bold text-live" : ""}`}>{c}</div>
            {series.map((s, i) => {
              const v = s.values[c];
              return (
                <div key={s.name} className="grid grid-cols-[1fr_3.25rem] items-center gap-2 h-5" title={`${s.name}, ${c}: ${v}${unit}`}>
                  <span className="relative h-3.5 bg-track rounded-r-[3px]"><span className="bar absolute inset-y-0 left-0 rounded-r-[3px] origin-left" style={{ width: `${(v / max) * 100}%`, background: c === keyCat && i === 0 ? "var(--live)" : tone[i] }} /></span>
                  <span className="num text-[12px] text-right">{v}{unit}</span>
                </div>);
            })}
          </li>))}
      </ul>
    </figure>
  );
}

/* ---------------------------------------------------------------- LowerThird
   On-air style strap for a page's headline fact: team stripe, name, one line, the key number. Theme-aware (not a channel's look). */
export function LowerThird({ kicker, name, line, value, valueLabel, stripe = "var(--live)", className = "" }) {
  return (
    <div className={`lt flex items-stretch ${className}`}>
      <span className="w-1.5 shrink-0" style={{ background: stripe }} aria-hidden="true" />
      <div className="flex-1 min-w-0 px-4 py-3 md:px-5">
        {kicker ? <div className="label">{kicker}</div> : null}
        <div className="font-extrabold uppercase tracking-[0.02em] text-[18px] md:text-[22px] leading-tight mt-1">{name}</div>
        {line ? <div className="text-[14px] md:text-[15px] mt-1 text-steel">{line}</div> : null}
      </div>
      {value != null ? (
        <div className="lt-val shrink-0 grid place-items-center px-4 md:px-6 text-center">
          <div className="big text-[40px] md:text-[52px]">{value}</div>
          {valueLabel ? <div className="label !text-[color:inherit] opacity-80 -mt-1">{valueLabel}</div> : null}
        </div>) : null}
    </div>
  );
}

/* ---------------------------------------------------------------- WinLine
   Win chance after every ball (0-100) for one side. mark = ball index of the moment; split = index where innings 2 starts.
   Crosshair + tooltip on hover (dataviz: line charts ship a hover layer). */
// The SVG is drawn at its real pixel width (measured), so axis text stays 12px on a phone.
function useWidth(fallback = 640) {
  const box = useRef(null);
  const [w, setW] = useState(fallback);
  useLayoutEffect(() => {
    const el = box.current;
    if (!el || typeof ResizeObserver === "undefined") return;
    const ro = new ResizeObserver(([e]) => setW(Math.max(200, Math.round(e.contentRect.width))));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);
  return [box, w];
}

export function WinLine({ p, mark, markEnd, split, team, height = 200, className = "", label }) {
  const [hov, setHov] = useState(null);
  const ref = useRef(null);
  const [box, W] = useWidth();
  if (!p?.length) return null;
  const H = height, L = 40, R = 8, T = 10, B = 24;
  const x = (i) => L + (i / (p.length - 1)) * (W - L - R);
  const y = (v) => T + (1 - v / 100) * (H - T - B);
  const d = p.map((v, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join("");
  const onMove = (e) => {
    const r = ref.current.getBoundingClientRect();
    const i = Math.round(((e.clientX - r.left) / r.width * W - L) / (W - L - R) * (p.length - 1));
    setHov(i >= 0 && i < p.length ? i : null);
  };
  return (
    <figure className={className}>
      <div className="relative" ref={box}>
        <svg ref={ref} viewBox={`0 0 ${W} ${H}`} width={W} height={H} className="w-full h-auto block" role="img" aria-label={label || `${team} win chance after every ball`}
          onPointerMove={onMove} onPointerLeave={() => setHov(null)}>
          {[0, 50, 100].map((v) => <g key={v}><line x1={L} x2={W - R} y1={y(v)} y2={y(v)} stroke="var(--hair)" strokeWidth="1" />
            <text x={L - 6} y={y(v) + 4} textAnchor="end" fontSize="12" fill="var(--steel)">{v}%</text></g>)}
          {split ? <line x1={x(split)} x2={x(split)} y1={T} y2={H - B} stroke="var(--steel)" strokeDasharray="3 3" strokeWidth="1" /> : null}
          {mark != null ? <rect x={x(mark)} width={Math.max(3, x(markEnd ?? mark) - x(mark))} y={T} height={H - T - B} fill="var(--live)" opacity="0.14" /> : null}
          <path d={d} fill="none" stroke="var(--acc)" strokeWidth="2" strokeLinejoin="round" />
          {mark != null ? <circle cx={x(markEnd ?? mark)} cy={y(p[markEnd ?? mark])} r="4.5" fill="var(--live)" stroke="var(--panel)" strokeWidth="2" /> : null}
          {split ? <><text x={(L + x(split)) / 2} y={H - 6} textAnchor="middle" fontSize="12" fill="var(--steel)">1st innings</text>
            <text x={(x(split) + W - R) / 2} y={H - 6} textAnchor="middle" fontSize="12" fill="var(--steel)">2nd innings</text></> : null}
          {hov != null ? <><line x1={x(hov)} x2={x(hov)} y1={T} y2={H - B} stroke="var(--ink)" strokeWidth="1" opacity="0.4" />
            <circle cx={x(hov)} cy={y(p[hov])} r="4" fill="var(--acc)" stroke="var(--panel)" strokeWidth="2" /></> : null}
        </svg>
        {hov != null ? <div className="absolute top-0 pointer-events-none card px-2 py-1 text-[12px] -translate-x-1/2 whitespace-nowrap"
          style={{ left: `${(x(hov) / W) * 100}%` }}>{team}: <span className="num">{p[hov]}%</span></div> : null}
      </div>
      <figcaption className="text-[12px] text-steel mt-1">{team}'s win chance after every ball{mark != null ? "; the shaded band is the turning point" : ""}.</figcaption>
    </figure>
  );
}

/* The line file stores the first-batting side's chance (bat1). sideLine re-expresses it for `team` (100 - p for the other side),
   so the chart always shows the side the story is about. teams = [team1, team2] of the match. */
export function sideLine(line, team, teams) {
  if (!line) return null;
  if (team === line.bat1) return { p: line.p, team };
  if (teams && teams.includes(team)) return { p: line.p.map((v) => 100 - v), team };
  return { p: line.p, team: line.bat1 };
}

/* Lazy win line from public/data/turning/<id>.json ({ p: [...] , ...}). */
export function useWinLine(id) {
  const [d, setD] = useState(null);
  useEffect(() => {
    if (!id) return;
    let live = true;
    fetch(`/data/turning/${id}.json`).then((r) => (r.ok ? r.json() : null)).then((j) => { if (live) setD(j); }).catch(() => {});
    return () => { live = false; };
  }, [id]);
  return d;
}

/* ---------------------------------------------------------------- StoryArc
   The readable arc: The question / What the data shows / The moment that proves it / Use it on air. */
export function StoryArc({ kicker, title, question, chart, moment, onAir, to, linkLabel = "Read the full piece", className = "", id }) {
  return (
    <section id={id} className={`story ${className}`} aria-labelledby={id ? `${id}-h` : undefined}>
      {kicker ? <div className="label !text-live">{kicker}</div> : null}
      {title ? <h2 id={id ? `${id}-h` : undefined} className="page-title max-w-[22ch]">{title}</h2> : null}
      <div className="grid grid-cols-12 gap-x-6 gap-y-6 mt-6">
        <div className="col-span-12 lg:col-span-4 space-y-6">
          <div><div className="step">The question</div><p className="prose-serif mt-2 max-w-[42ch]">{question}</p></div>
          <div><div className="step">The moment that proves it</div><div className="mt-2">{moment}</div></div>
        </div>
        <div className="col-span-12 lg:col-span-8">
          <div className="card"><div className="step mb-3">What the data shows</div>{chart}</div>
        </div>
        <div className="col-span-12 grid md:grid-cols-[1fr_auto] gap-4 items-end border-t border-hair pt-4">
          <div><div className="step">Use it on air</div><p className="text-[15px] mt-1 max-w-[70ch]">{onAir}</p></div>
          {to ? <Link to={to} className="btn">{linkLabel} <span aria-hidden="true">→</span></Link> : null}
        </div>
      </div>
    </section>
  );
}

/* ---------------------------------------------------------------- Reveal
   Subtle entrance: fades/rises once when scrolled into view. Off under reduced motion or ?static (CSS). */
export function Reveal({ as: Tag = "div", className = "", children, ...rest }) {
  const ref = useRef(null);
  const [on, setOn] = useState(false);
  useEffect(() => {
    const el = ref.current;
    if (!el || typeof IntersectionObserver === "undefined") { setOn(true); return; }
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { setOn(true); io.disconnect(); } }, { rootMargin: "0px 0px -8% 0px" });
    io.observe(el);
    return () => io.disconnect();
  }, []);
  return <Tag ref={ref} className={`reveal ${on ? "in" : ""} ${className}`} {...rest}>{children}</Tag>;
}

/* ---------------------------------------------------------------- MiniLine
   Sparkline of a win-chance line (0-100), the moment shaded. No axes: the card states the numbers. */
export function MiniLine({ p, mark, markEnd, height = 56, className = "" }) {
  if (!p?.length) return null;
  const W = 240, H = height;
  const x = (i) => (i / (p.length - 1)) * W;
  const y = (v) => 3 + (1 - v / 100) * (H - 6);
  const d = p.map((v, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join("");
  return (
    <svg viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none" className={`w-full block ${className}`} style={{ height }} aria-hidden="true">
      <line x1="0" x2={W} y1={y(50)} y2={y(50)} stroke="var(--hair)" strokeDasharray="2 3" />
      {mark != null ? <rect x={x(mark)} width={Math.max(3, x(markEnd ?? mark) - x(mark))} y="0" height={H} fill="var(--live)" opacity="0.18" /> : null}
      <path d={d} fill="none" stroke="var(--acc)" strokeWidth="2" vectorEffect="non-scaling-stroke" />
      {mark != null ? <circle cx={x(markEnd ?? mark)} cy={y(p[markEnd ?? mark])} r="3.5" fill="var(--live)" /> : null}
    </svg>
  );
}

/* ---------------------------------------------------------------- FactCard
   One big number pulled from the fact's own text, the fact in one line, names, sample small, flag only where needed. */
const YEAR = /^(19|20)\d\d$/;
export function bigNumberOf(text) {
  const m = (text || "").replace(/\(data since \d{4}\)|since \d{4}/g, "").match(/\d[\d,]*(\.\d+)?%?/g) || [];
  return m.find((n) => !YEAR.test(n.replace(/,/g, ""))) ?? null;
}
export function FactCard({ big, headline, children, sample, flag, className = "" }) {
  return (
    <article className={`card card-pad card-key fit flex flex-col h-full ${className}`}>
      {big ? <div className="big text-live" style={{ "--big": "72px" }}>{big}</div> : null}
      <h3 className="font-extrabold text-[19px] leading-tight mt-2">{headline}{flag}</h3>
      {children ? <div className="text-[15px] mt-2 text-steel leading-snug">{children}</div> : null}
      {sample ? <div className="text-[12px] text-steel mt-auto pt-3">{sample}</div> : null}
    </article>
  );
}

/* Scroll strip: whole cards with a peek of the next one; arrow buttons from md up; scroll-snap; keyboard scrollable.
   `always` = a strip at every width; otherwise a strip on phones and a grid of `cols` from md up. */
export function Strip({ children, cols = 3, className = "", always = false, label = "Cards" }) {
  const ref = useRef(null);
  const [edge, setEdge] = useState({ start: true, end: false });
  const g = { 2: "md:grid-cols-2", 3: "md:grid-cols-3", 4: "md:grid-cols-4" }[cols];
  const sync = () => {
    const el = ref.current;
    if (el) setEdge({ start: el.scrollLeft < 4, end: el.scrollLeft + el.clientWidth >= el.scrollWidth - 4 });
  };
  useEffect(() => { sync(); }, []);
  const go = (dir) => {
    const el = ref.current;
    const card = el?.firstElementChild;
    if (el && card) el.scrollBy({ left: dir * (card.getBoundingClientRect().width + 16), behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  };
  return (
    <div className={`relative ${className}`}>
      {always ? (
        <div className="hidden md:flex justify-end gap-2 mb-4">
          <button type="button" className="strip-btn" onClick={() => go(-1)} disabled={edge.start} aria-label="Previous cards">←</button>
          <button type="button" className="strip-btn" onClick={() => go(1)} disabled={edge.end} aria-label="Next cards">→</button>
        </div>) : null}
      <div ref={ref} onScroll={sync} className={`strip ${always ? "strip-always" : `md:grid ${g}`}`} tabIndex={0} role="region" aria-label={`${label} (scroll sideways)`}>{children}</div>
    </div>
  );
}

/* ---------------------------------------------------------------- H2HCard
   Broadcast-style head to head: bowler and batter facing each other (team stripe, name, role), the key numbers in the
   middle, mirrored bars "v this bowler" against the batter's record against everyone else in the same competitions and
   period, the dismissal breakdown when the data has it, and a one-line on-air verdict. Every value comes from props. */
export function H2HCard({ m, className = "" }) {
  const L = m.line;
  const side = (who, role, team, color, right) => (
    <div className={`flex items-stretch gap-3 ${right ? "flex-row-reverse text-right" : ""}`}>
      <span className="w-1.5 shrink-0" style={{ background: color || "var(--acc-2)" }} aria-hidden="true" />
      <div className="min-w-0">
        <div className="label">{role}{team ? ` · ${team}` : ""}</div>
        <div className="font-extrabold uppercase text-[20px] md:text-[26px] leading-[1.05] mt-1">{who}</div>
      </div>
    </div>
  );
  const rows = (m.compare || []).filter((r) => r.a != null && r.b != null);
  return (
    <article className={`card card-pad card-key ${className}`}>
      <div className="grid grid-cols-[1fr_auto_1fr] items-center gap-3">
        {side(m.bowler, "Bowler", m.teams?.[0], m.colors?.[0], false)}
        <span className="label !text-[color:var(--ink)] text-center">v</span>
        {side(m.batter, "Batter", m.teams?.[1], m.colors?.[1], true)}
      </div>
      <div className="grid grid-cols-4 gap-2 mt-6 text-center">
        {[["wickets", L.outs, true], ["balls", L.balls], ["runs", L.runs], ["strike rate", L.sr?.toFixed ? L.sr.toFixed(1) : L.sr]].map(([l, v, k]) => (
          <div key={l} className={`fit py-3 px-1 ${k ? "bg-[color:var(--live)] text-[color:var(--on-live)]" : "bg-track"}`}>
            <div className="big" style={{ "--big": "48px" }}>{v}</div>
            <div className={`label !text-[color:inherit] ${k ? "" : "opacity-80"}`}>{l}</div>
          </div>))}
      </div>
      {rows.length ? (
        <div className="mt-6">
          <div className="grid grid-cols-2 gap-3 text-[12px] text-steel mb-2"><span>v {m.bowlerShort || "this bowler"}</span><span className="text-right">v everyone else</span></div>
          <ul className="space-y-2">
            {rows.map((r) => {
              const mx = Math.max(r.a, r.b) || 1;
              return (
                <li key={r.label} className="grid grid-cols-[2.75rem_1fr_5.5rem_1fr_2.75rem] sm:grid-cols-[3.25rem_1fr_7.5rem_1fr_3.25rem] items-center gap-2" title={`${r.label}: ${r.a}${r.unit || ""} v this bowler, ${r.b}${r.unit || ""} v everyone else`}>
                  <span className="num text-[13px] text-right">{r.a}{r.unit}</span>
                  <span className="h-4 flex justify-end"><span className="bar origin-right h-4 rounded-l-[3px]" style={{ width: `${(r.a / mx) * 100}%`, background: "var(--live)" }} /></span>
                  <span className="text-[12px] font-semibold text-center leading-tight">{r.label}</span>
                  <span className="h-4 flex"><span className="bar origin-left h-4 rounded-r-[3px]" style={{ width: `${(r.b / mx) * 100}%`, background: "var(--acc-2)" }} /></span>
                  <span className="num text-[13px]">{r.b}{r.unit}</span>
                </li>);
            })}
          </ul>
        </div>) : null}
      {m.how && Object.keys(m.how).length ? (
        <div className="mt-6">
          <div className="label mb-2">How {m.batterShort || "the batter"} gets out to {m.bowlerShort || "this bowler"}</div>
          <div className="flex h-6 overflow-hidden gap-[2px]" role="img" aria-label={Object.entries(m.how).map(([k, v]) => `${k} ${v}`).join(", ")}>
            {Object.entries(m.how).map(([k, v], i) => <span key={k} className="h-full" style={{ flex: v, background: i === 0 ? "var(--live)" : i === 1 ? "var(--acc)" : "var(--acc-2)" }} title={`${k}: ${v}`} />)}
          </div>
          <div className="flex flex-wrap gap-x-4 gap-y-1 mt-2 text-[13px]">{Object.entries(m.how).map(([k, v]) => <span key={k}><span className="num">{v}</span> {k}</span>)}</div>
        </div>) : null}
      {m.verdict ? <p className="mt-6 border-t border-hair pt-3 text-[15px]"><span className="label !text-live mr-2">On air</span>{m.verdict}</p> : null}
      {m.sample ? <p className="text-[12px] text-steel mt-2">{m.sample}</p> : null}
    </article>
  );
}

/* Compact H2H for lists: names, format, the four numbers and the verdict; opens the full card when clicked. */
export function H2HMini({ g, open, onToggle }) {
  const L = g.line || Object.values(g.lines || {})[0] || {};
  return (
    <div className={`card ${g.h2h?.edge === "bowler" ? "card-key" : "card-data"} h-full flex flex-col`}>
      <button type="button" onClick={onToggle} aria-expanded={open} className="text-left card-pad flex-1 flex flex-col">
        <span className="label">{g.format || ""}{g.teams?.length ? `${g.format ? " · " : ""}${g.teams[0]} v ${g.teams[1]}` : ""}</span>
        <span className="font-extrabold text-[18px] leading-tight mt-2">{g.bowler} <span className="text-steel font-semibold">v</span> {g.batter}</span>
        <span className="grid grid-cols-4 gap-2 mt-4 num">
          <span><b className="block text-[22px] leading-none">{L.outs}</b><span className="text-[12px] text-steel font-normal">wkts</span></span>
          <span><b className="block text-[22px] leading-none">{L.balls}</b><span className="text-[12px] text-steel font-normal">balls</span></span>
          <span><b className="block text-[22px] leading-none">{L.runs}</b><span className="text-[12px] text-steel font-normal">runs</span></span>
          <span><b className="block text-[22px] leading-none">{Math.round(L.sr)}</b><span className="text-[12px] text-steel font-normal">SR</span></span>
        </span>
        <span className="text-[15px] mt-4 leading-snug">{g.h2h?.verdict}</span>
        <span className="text-[13px] font-semibold underline underline-offset-4 mt-auto pt-4">{open ? "Hide the full card" : "Open the full card"}</span>
      </button>
    </div>
  );
}

/* Series matchup (series.json, export_series.py) -> H2HCard props. */
export function h2hProps(g) {
  if (!g) return null;
  const line = g.line || Object.values(g.lines || {})[0] || {};
  const h = g.h2h || {};
  return { bowler: g.bowler, batter: g.batter, teams: g.teams, colors: g.colors || h.colors || [], line, compare: h.compare, how: h.how,
    verdict: h.verdict, sample: g.sample || h.sample, format: g.format, bowlerShort: g.bowler?.split(" ").slice(-1)[0], batterShort: g.batter?.split(" ").slice(-1)[0] };
}

/* "Best matchups": the biggest rivalries either way, as compact rows; tap one to open its H2H card. */
export function BestMatchups({ best, className = "", stacked = false }) {
  const [open, setOpen] = useState(null);
  if (!best || (!best.bowler?.length && !best.batter?.length)) return null;
  const card = (x) => (typeof x === "string" ? best.cards?.[x] : x);   // series.json legs hold ids + cards; stories.json holds cards
  const row = (x) => {
    const g = card(x);
    if (!g) return null;
    const L = Object.values(g.lines || {})[0] || {};
    const id = g.id ?? `${g.bowler}-${g.batter}-${g.format ?? ""}`;
    const on = open === id;
    return (
      <li key={id} className="border-t border-hair">
        <button type="button" onClick={() => setOpen(on ? null : id)} aria-expanded={on}
          className="w-full text-left py-3 grid grid-cols-[1fr_auto] gap-3 items-baseline hover:text-live">
          <span className="font-bold text-[15px] leading-snug">{g.bowler} <span className="text-steel font-normal">v</span> {g.batter}</span>
          <span className="num text-[15px] whitespace-nowrap">{L.outs} out · SR {Math.round(L.sr)} · {L.balls} b</span>
        </button>
        {on ? <H2HCard m={h2hProps(g)} className="mb-4" /> : null}
      </li>);
  };
  return (
    <div className={`grid ${stacked ? "" : "md:grid-cols-2"} gap-x-8 gap-y-6 ${className}`}>
      {[["Bowler on top", best.bowler], ["Batter on top", best.batter]].map(([t, list]) => (
        <div key={t}>
          <h3 className="label !text-[color:var(--ink)]">{t}</h3>
          {list?.length ? <ul className="mt-1">{list.map(row)}</ul> : <p className="text-[15px] text-steel mt-2">No pair clears the bar yet.</p>}
        </div>))}
      <p className={`${stacked ? "" : "md:col-span-2"} text-[12px] text-steel`}>Approved star players only, {best.min}+ balls faced in the pair. Bowler on top = dismisses the batter at least a quarter more often than other bowlers do, or holds the strike rate 15% below the batter's record against everyone else; batter on top = strike rate 15% above that record with few dismissals.</p>
    </div>
  );
}

/* Big moment card: player, match, before -> after win chance, mini win line. */
export function MomentCard({ m }) {
  return (
    <article className="card card-pad fit flex flex-col h-full">
      <div className="label !text-live">{m.tag} · {m.date?.slice(0, 4)}</div>
      <div className="font-extrabold text-[20px] leading-tight mt-2">{m.player}</div>
      <h3 className="text-[16px] font-semibold leading-snug mt-1">{m.title}</h3>
      <div className="text-[13px] text-steel mt-1">{m.teams[0]} v {m.teams[1]} · {m.comp}</div>
      <MiniLine p={m.line.p} mark={m.line.mark} markEnd={m.line.markEnd} className="mt-4" />
      <div className="flex items-baseline gap-2 mt-3">
        <span className="big text-steel" style={{ "--big": "32px" }}>{m.before}%</span><span className="text-steel" aria-hidden="true">→</span>
        <span className="big text-live" style={{ "--big": "32px" }}>{m.after}%</span>
      </div>
      <div className="text-[13px] mt-2">{m.battingTeam}&rsquo;s win chance · {m.situation}</div>
      <div className="text-[12px] text-steel mt-auto pt-3">{m.result}</div>
    </article>
  );
}
