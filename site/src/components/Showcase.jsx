// Home hero: the on-air showcase. Four 1920x1080 studio graphics from stories.json "showcase" (scripts/export_stories.py):
// a marquee head to head, a big moment with its win-chance line, a Match Swinger, the BBL opener's notes pack.
// Auto-advances every 6 s; pauses on hover or keyboard focus; never moves under reduced motion or ?static.
// Dots + arrows, swipe on touch screens. Every number comes from the JSON.
import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import Stage from "./Stage.jsx";
import { FaceOff, PackPreview, SwingerCard, TurningPoint } from "./graphics.jsx";

const STILL = () => typeof window !== "undefined" && (window.matchMedia?.("(prefers-reduced-motion: reduce)").matches || new URLSearchParams(window.location.search).has("static"));

function Slide({ s, dataThrough }) {
  if (s.kind === "h2h") {
    const L = s.g.line || {};
    return (
      <Stage id="show-h2h" dataThrough={dataThrough} tools={false}
        footer={{ sample: `${L.balls} balls in ${L.matches} ${s.g.format} matches since ${L.since}; "everyone else" = the batter's other ${s.g.h2h?.restBalls?.toLocaleString("en-IN")} balls` }}>
        <FaceOff g={s.g} />
      </Stage>);
  }
  if (s.kind === "moment") {
    return (
      <Stage id="show-moment" dataThrough={dataThrough} tools={false}
        footer={{ sample: `${s.x.comp} · win chance = look-up of past matches before this one`, note: "" }}>
        <TurningPoint x={{ ...s.x, title: `${s.player}: ${s.x.title}` }} line={s.line} />
      </Stage>);
  }
  if (s.kind === "swinger") {
    return (
      <Stage id="show-swinger" dataThrough={dataThrough} tools={false}
        footer={{ sample: `${s.x.matches} matches, ${s.comp}, ${s.period}; role-adjusted = compared with players in the same role` }}>
        <SwingerCard x={s.x} comp={s.comp} />
      </Stage>);
  }
  if (s.kind === "pack") {
    return (
      <Stage id="show-pack" dataThrough={dataThrough} tools={false} footer={{ sample: "from the published notes pack; every fact with its sample on the page" }}>
        <PackPreview x={s} />
      </Stage>);
  }
  return null;
}

const LINK = { h2h: ["/analysis/matchups", "All matchups"], moment: ["/analysis/turning-points", "All turning points"],
  swinger: ["/analysis/swingers", "Match Swingers"], pack: null };

export default function Showcase({ slides, dataThrough }) {
  const [i, setI] = useState(0);
  const [hold, setHold] = useState(false);
  const touch = useRef(null);
  const n = slides.length;
  const go = (k) => setI(((k % n) + n) % n);
  useEffect(() => {
    if (hold || n < 2 || STILL()) return undefined;
    const t = setTimeout(() => go(i + 1), 6000);
    return () => clearTimeout(t);
  }, [i, hold, n]);
  if (!n) return null;
  const s = slides[i];
  const link = s.kind === "pack" ? [`/matches/upcoming/${s.slug}`, "Open the notes pack"] : LINK[s.kind];
  return (
    <section aria-roledescription="carousel" aria-label="On-air graphics" className="showcase"
      onMouseEnter={() => setHold(true)} onMouseLeave={() => setHold(false)}
      onFocus={() => setHold(true)} onBlur={(e) => { if (!e.currentTarget.contains(e.relatedTarget)) setHold(false); }}
      onKeyDown={(e) => { if (e.key === "ArrowRight") go(i + 1); if (e.key === "ArrowLeft") go(i - 1); }}>
      <div className="overflow-hidden"
        onTouchStart={(e) => { touch.current = e.touches[0].clientX; setHold(true); }}
        onTouchEnd={(e) => { const dx = e.changedTouches[0].clientX - (touch.current ?? 0); if (Math.abs(dx) > 40) go(i + (dx < 0 ? 1 : -1)); touch.current = null; setHold(false); }}>
        <div className="showcase-track flex" style={{ transform: `translateX(-${i * 100}%)` }}>
          {slides.map((x, k) => (
            <div key={x.kind} className="w-full shrink-0" role="group" aria-roledescription="slide" aria-label={`${k + 1} of ${n}: ${x.label}`} aria-hidden={k !== i}
              inert={k !== i}>
              <Slide s={x} dataThrough={dataThrough} />
            </div>))}
        </div>
      </div>
      <div className="flex flex-wrap items-center justify-between gap-4 mt-4">
        <div className="flex items-center gap-3 min-w-0">
          <span className="label !text-live whitespace-nowrap">{i + 1} / {n}</span>
          <span className="font-semibold text-[15px] truncate" aria-live="polite">{s.label}</span>
          {link ? <Link to={link[0]} className="text-[14px] underline underline-offset-4 whitespace-nowrap">{link[1]}</Link> : null}
        </div>
        <div className="flex items-center gap-3">
          <button type="button" className="strip-btn" onClick={() => go(i - 1)} aria-label="Previous graphic">←</button>
          <span className="flex items-center gap-1">
            {slides.map((x, k) => (
              <button key={x.kind} type="button" onClick={() => go(k)} aria-label={`Show graphic ${k + 1}: ${x.label}`} aria-current={k === i}
                className="w-6 h-6 flex items-center justify-center"><span className={`block w-2.5 h-2.5 rounded-full ${k === i ? "bg-live" : "bg-[color:var(--rule)]"}`} /></button>))}
          </span>
          <button type="button" className="strip-btn" onClick={() => go(i + 1)} aria-label="Next graphic">→</button>
        </div>
      </div>
    </section>
  );
}
