// Home hero: full-screen story slider. Four stories from stories.json "heroStories" (scripts/export_stories.py), each a different
// analysis and a different marquee player. Auto-advances every 8 s; pauses on hover, keyboard focus or touch; never moves under
// reduced motion or ?static. Dots + arrows, swipe on touch screens. On phones each slide stacks; no text under 13px.
import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { CompareBars, WinLine } from "./stats.jsx";
import { fmtDate } from "../lib/format.js";

const STILL = () => typeof window !== "undefined" && (window.matchMedia?.("(prefers-reduced-motion: reduce)").matches || new URLSearchParams(window.location.search).has("static"));

const initials = (n = "") => { const t = n.split(/\s+/).filter(Boolean); return ((t[0]?.[0] || "") + (t.length > 1 ? t[t.length - 1][0] : "")).toUpperCase(); };

function Chart({ s }) {
  const c = s.chart;
  if (c.type === "line") {
    const p = c.team === c.bat1 ? c.p : c.p.map((v) => 100 - v);       // the story team's chance
    const wide = typeof window !== "undefined" && window.innerWidth >= 1024;
    return <WinLine p={p} mark={c.start} markEnd={c.end} split={c.inn2} team={c.team} height={wide ? 380 : 220} color="var(--tc-line)"
      callout={c.callout} label={`${c.team} win chance after every ball; ${c.callout}`} />;
  }
  return <CompareBars rows={c.rows} signed title={c.title} className="text-[15px]" />;
}

function Story({ s }) {
  const [match, comp, when] = s.meta;
  const date = /^\d{4}-\d{2}-\d{2}$/.test(when) ? fmtDate(when) : when;
  return (
    <article className="hero-slide" style={{ "--tc": s.colour || "var(--acc)" }}>
      <div className="wrap grid grid-cols-1 lg:grid-cols-12 lg:gap-x-10 gap-y-8 items-center">
        <div className="lg:col-span-6 min-w-0">
          <div className="flex items-center gap-3 flex-wrap">
            <span className="hero-badge" aria-hidden="true">{initials(s.player)}</span>
            <span className="min-w-0"><span className="block font-bold text-[16px] leading-tight">{s.player}</span>
              <span className="block text-[13px] text-steel">{s.team}</span></span>
            <span className="hero-chip">{s.label}</span>
          </div>
          <div className="text-[13px] text-steel mt-3">{[match, comp, date].filter(Boolean).join(" · ")}</div>
          <h2 className="hero-headline mt-4"><span className="hero-name">{s.player}</span><span className="font-medium">{s.rest}</span></h2>
          <ul className="grid grid-cols-3 gap-3 mt-6">
            {s.stats.map((x) => (
              <li key={x.label} className="hero-tile min-w-0">
                <div className={`big leading-none text-[34px] sm:text-[40px] lg:text-[44px] ${x.key ? "hero-key" : ""}`}>
                  {x.dir ? <span className="text-[18px] sm:text-[22px] align-middle mr-1" aria-label={x.dir === "up" ? "up" : "down"}>{x.dir === "up" ? "▲" : "▼"}</span> : null}{x.value}</div>
                <div className="text-[12px] uppercase tracking-[0.06em] text-steel mt-2 leading-snug">{x.label}</div>
              </li>))}
          </ul>
          {s.result ? <div className="hero-won mt-4">{s.team} {s.result}</div> : null}
        </div>
        <div className="lg:col-span-6 min-w-0">
          <div className="hero-chart"><Chart s={s} /></div>
          <blockquote className="hero-quote mt-4"><span className="hero-chip !bg-[color:var(--ink)] !text-[color:var(--studio)] mr-2">On air</span>{s.onAir}</blockquote>
          <Link to={s.to} className="inline-block mt-4 font-bold text-[16px] underline underline-offset-4 hover:text-live">Read the story <span aria-hidden="true">→</span></Link>
        </div>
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
    <section aria-roledescription="carousel" aria-label="Analysis stories" className="hero-stories bleed"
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
      <div className="wrap hero-controls flex items-center gap-3 mt-6">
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
