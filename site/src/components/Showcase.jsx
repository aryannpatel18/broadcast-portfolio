// Home hero: the on-air showcase. Four 1920x1080 studio graphics from stories.json "showcase" (scripts/export_stories.py):
// a marquee head to head, a big moment with its win-chance line, a Match Swinger, the BBL opener's notes pack.
// Under 640px each slide is a stacked native card (MobileSlide). Auto-advances every 6 s; pauses on hover or keyboard focus; never moves under reduced motion or ?static.
// Dots + arrows, swipe on touch screens. Every number comes from the JSON.
import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import Stage from "./Stage.jsx";
import { FaceOff, PackPreview, SwingerCard, TurningPoint } from "./graphics.jsx";
import MatchupCard, { MatchupModal } from "./MatchupCard.jsx";
import { WinLine } from "./stats.jsx";
import { fmtDate } from "../lib/format.js";

// Under 640px the 16:9 graphics would shrink below reading size: phones get stacked, native versions of the same numbers.
function useNarrow() {
  const q = "(max-width: 639px)";
  const [n, setN] = useState(() => typeof window !== "undefined" && window.matchMedia?.(q).matches);
  useEffect(() => {
    const m = window.matchMedia?.(q);
    if (!m) return undefined;
    const f = () => setN(m.matches);
    m.addEventListener("change", f);
    return () => m.removeEventListener("change", f);
  }, []);
  return n;
}

function MobileSlide({ s, onOpen }) {
  if (s.kind === "h2h") return <MatchupCard g={s.g} onOpen={() => onOpen(s.g)} />;
  if (s.kind === "moment") {
    const x = s.x, L = s.line;
    const p = x.battingTeam === L.bat1 ? L.p : L.p.map((v) => 100 - v);
    return (
      <article className="card card-pad">
        <div className="eyebrow">Big moment · {x.comp}</div>
        <div className="text-[13px] text-steel mt-1">{x.teams[0]} v {x.teams[1]} · {fmtDate(x.date)}</div>
        <h3 className="font-extrabold text-[22px] leading-tight mt-3">{s.player}: {x.title}</h3>
        <div className="flex items-baseline gap-3 mt-4"><span className="big text-[44px] leading-none">{x.before}%</span><span className="text-steel">to</span>
          <span className="big text-[44px] leading-none text-live">{x.after}%</span></div>
        <div className="text-[13px] text-steel mt-1">{x.battingTeam} win chance</div>
        <WinLine p={p} mark={L.start} markEnd={L.end} split={L.inn2} team={x.battingTeam} height={170} className="mt-4" />
        <p className="text-[14px] mt-3">{x.situation}. {x.result}.</p>
      </article>);
  }
  if (s.kind === "swinger") {
    const x = s.x;
    return (
      <article className="card card-pad">
        <div className="eyebrow">Match Swingers · {s.comp}</div>
        <h3 className="font-extrabold text-[22px] leading-tight mt-3">{x.name}</h3>
        <div className="text-[13px] text-steel mt-1">{x.team} · {x.role} · {x.matches} matches, {s.period}</div>
        <div className="big text-[56px] leading-none text-live mt-4">{x.adj >= 0 ? "+" : ""}{x.adj.toFixed(2)}</div>
        <div className="text-[13px] text-steel mt-1">wins added, role-adjusted (± {x.adjMargin.toFixed(2)}, {x.verdict})</div>
        <div className="grid grid-cols-2 gap-4 mt-4 text-[15px]">
          <div><span className="num font-bold text-[22px]">{x.rank}</span> <span className="text-steel">of {x.n} on match swing</span></div>
          <div><span className="num font-bold text-[22px]">{x.statRank}</span> <span className="text-steel">on {x.roleKind === "bat" ? "runs" : "wickets"} ({x.stat})</span></div>
        </div>
      </article>);
  }
  if (s.kind === "pack") {
    const [a, b] = s.teams;
    return (
      <article className="card card-pad">
        <div className="eyebrow">Notes pack · {s.series} · {s.match}</div>
        <h3 className="font-extrabold text-[22px] leading-tight mt-3">{a} v {b}</h3>
        <div className="text-[13px] text-steel mt-1">{s.venue} · {fmtDate(s.date)}</div>
        {s.h2h ? <div className="flex gap-8 mt-4">{[a, b].map((t) => <div key={t}><div className="big text-[44px] leading-none">{s.h2h.wins?.[t] ?? 0}</div>
          <div className="text-[13px] text-steel mt-1">{t} wins</div></div>)}</div> : null}
        {s.h2h ? <div className="text-[13px] text-steel mt-1">{s.h2h.matches} matches since {s.h2h.since?.slice(0, 4)}</div> : null}
        <ul className="mt-4 space-y-2">{s.facts.map((f, i) => <li key={i} className="text-[14px] leading-snug border-t border-hair pt-2">{f.text}{f.check ? <span className="text-live"> · check before air</span> : null}</li>)}</ul>
      </article>);
  }
  return null;
}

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
  const narrow = useNarrow();
  const [open, setOpen] = useState(null);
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
              {narrow ? <MobileSlide s={x} onOpen={setOpen} /> : <Slide s={x} dataThrough={dataThrough} />}
            </div>))}
        </div>
      </div>
      <div className="flex flex-wrap items-center gap-x-6 gap-y-3 mt-4">
        <div className="flex items-center gap-3">
          <button type="button" className="strip-btn" onClick={() => go(i - 1)} aria-label="Previous graphic">←</button>
          <span className="flex items-center gap-1">
            {slides.map((x, k) => (
              <button key={x.kind} type="button" onClick={() => go(k)} aria-label={`Show graphic ${k + 1}: ${x.label}`} aria-current={k === i}
                className="w-6 h-6 flex items-center justify-center"><span className={`block w-2.5 h-2.5 rounded-full ${k === i ? "bg-live" : "bg-[color:var(--rule)]"}`} /></button>))}
          </span>
          <button type="button" className="strip-btn" onClick={() => go(i + 1)} aria-label="Next graphic">→</button>
        </div>
        <div className="flex items-center gap-3 min-w-0">
          <span className="label !text-live whitespace-nowrap">{i + 1} / {n}</span>
          <span className="font-semibold text-[15px]" aria-live="polite">{s.label}</span>
          {link ? <Link to={link[0]} className="text-[14px] underline underline-offset-4 whitespace-nowrap">{link[1]}</Link> : null}
        </div>
      </div>
      <MatchupModal g={open} onClose={() => setOpen(null)} />
    </section>
  );
}
