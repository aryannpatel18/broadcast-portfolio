// Home hero: full-screen story slider. Four stories from stories.json "heroStories" (scripts/export_stories.py), each a different
// analysis and a different marquee player. Auto-advances every 8 s; pauses on hover, keyboard focus or touch; never moves under
// reduced motion or ?static. Dots + arrows, swipe on touch screens. On phones each slide stacks; no text under 13px.
import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { CompareBars, WinLine } from "./stats.jsx";
import { fmtDate } from "../lib/format.js";

const STILL = () => typeof window !== "undefined" && (window.matchMedia?.("(prefers-reduced-motion: reduce)").matches || new URLSearchParams(window.location.search).has("static"));

function Chart({ c, tall }) {
  if (c.type === "line") {
    const p = c.team === c.bat1 ? c.p : c.p.map((v) => 100 - v);       // the story team's chance
    return <WinLine p={p} mark={c.start} markEnd={c.end} split={c.inn2} team={c.team} height={tall && typeof window !== "undefined" && window.innerWidth >= 1024 ? 300 : 200}
      label={`${c.team} win chance after every ball; the moment is shaded`} />;
  }
  return <CompareBars rows={c.rows} signed title={c.title} className="text-[15px]" />;
}

function Story({ s }) {
  const [type, ...rest] = s.eyebrow;
  const when = /^\d{4}-\d{2}-\d{2}$/.test(rest[rest.length - 1]) ? [...rest.slice(0, -1), fmtDate(rest[rest.length - 1])] : rest;
  return (
    <article className="grid grid-cols-12 gap-x-8 gap-y-8 items-center h-full">
      <div className="col-span-12 lg:col-span-6 min-w-0">
        <div className="eyebrow">{type}</div>
        <div className="text-[14px] text-steel mt-1">{when.join(" · ")}</div>
        <h2 className="hero-headline mt-4">{s.headline}</h2>
        <ul className="grid grid-cols-3 gap-4 mt-8">
          {s.stats.map((x) => (
            <li key={x.label} className="min-w-0">
              <div className={`big leading-none hero-stat ${x.key ? "text-live" : ""}`}>{x.value}</div>
              <div className="text-[13px] text-steel mt-2 leading-snug">{x.label}</div>
            </li>))}
        </ul>
      </div>
      <div className="col-span-12 lg:col-span-6 min-w-0">
        <div className="card card-pad"><Chart c={s.chart} tall /></div>
        <p className="mt-4 text-[16px] leading-snug"><span className="label !text-live mr-2">On air</span>{s.onAir}</p>
        <Link to={s.to} className="inline-block mt-4 font-bold text-[16px] underline underline-offset-4 hover:text-live">Read the story <span aria-hidden="true">→</span></Link>
      </div>
    </article>
  );
}

export default function HeroStories({ stories }) {
  const [i, setI] = useState(0);
  const [hold, setHold] = useState(false);
  const touch = useRef(null);
  const n = stories.length;
  const go = (k) => setI(((k % n) + n) % n);
  useEffect(() => {
    if (hold || n < 2 || STILL()) return undefined;
    const t = setTimeout(() => go(i + 1), 8000);
    return () => clearTimeout(t);
  }, [i, hold, n]);
  if (!n) return null;
  return (
    <section aria-roledescription="carousel" aria-label="Analysis stories" className="hero-stories"
      onMouseEnter={() => setHold(true)} onMouseLeave={() => setHold(false)}
      onFocus={() => setHold(true)} onBlur={(e) => { if (!e.currentTarget.contains(e.relatedTarget)) setHold(false); }}
      onKeyDown={(e) => { if (e.key === "ArrowRight") go(i + 1); if (e.key === "ArrowLeft") go(i - 1); }}>
      <div className="overflow-hidden flex-1"
        onTouchStart={(e) => { touch.current = e.touches[0].clientX; setHold(true); }}
        onTouchEnd={(e) => { const dx = e.changedTouches[0].clientX - (touch.current ?? 0); if (Math.abs(dx) > 40) go(i + (dx < 0 ? 1 : -1)); touch.current = null; }}>
        <div className="showcase-track flex h-full" style={{ transform: `translateX(-${i * 100}%)` }}>
          {stories.map((s, k) => (
            <div key={s.kind} className="w-full shrink-0 h-full" role="group" aria-roledescription="slide" aria-label={`${k + 1} of ${n}: ${s.headline}`}
              aria-hidden={k !== i} inert={k !== i}>
              <Story s={s} />
            </div>))}
        </div>
      </div>
      <div className="hero-controls flex items-center gap-3 mt-8">
        <button type="button" className="strip-btn" onClick={() => go(i - 1)} aria-label="Previous story">←</button>
        <span className="flex items-center gap-1">
          {stories.map((s, k) => (
            <button key={s.kind} type="button" onClick={() => go(k)} aria-label={`Show story ${k + 1}: ${s.player}`} aria-current={k === i}
              className="w-6 h-6 flex items-center justify-center"><span className={`block w-2.5 h-2.5 rounded-full ${k === i ? "bg-live" : "bg-[color:var(--rule)]"}`} /></button>))}
        </span>
        <button type="button" className="strip-btn" onClick={() => go(i + 1)} aria-label="Next story">→</button>
        <span className="label whitespace-nowrap ml-2">{i + 1} / {n}</span>
      </div>
    </section>
  );
}
