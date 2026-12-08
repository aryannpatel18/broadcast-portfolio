// Home: a small auto-playing replay of one match's live notes (scoreboard, ball chips, one rotating note card).
// Advances every 3 s; still under reduced motion or ?static (then it shows the turning-point over). Fetched, not bundled.
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { BallChips, NoteCard, Scoreboard, WinMeter, useLiveMatch } from "./LiveFeed.jsx";
import { fmtDate } from "../lib/format.js";

const still = () => typeof window !== "undefined" && (window.matchMedia?.("(prefers-reduced-motion: reduce)").matches || new URLSearchParams(window.location.search).has("static"));

export default function LiveMini({ id }) {
  const data = useLiveMatch(id, null);
  const [i, setI] = useState(0);
  const [paused, setPaused] = useState(false);
  const n = data?.overs.length || 0;
  useEffect(() => {
    if (!data) return;
    if (still()) { const k = data.overs.findIndex((o) => o.cards.some((c) => c.type === "turning")); setI(k >= 0 ? k : n - 1); }
  }, [data, n]);
  useEffect(() => {
    if (!n || paused || still()) return;
    const t = setTimeout(() => setI((k) => (k + 1) % n), 3000);
    return () => clearTimeout(t);
  }, [i, n, paused]);
  if (!data) return <div className="card card-pad mt-8 text-steel" style={{ minHeight: 260 }}>Loading the replay…</div>;
  const { meta, overs } = data;
  const o = overs[i];
  const card = o.cards.find((c) => c.type === "turning") || o.cards[0];
  return (
    <div className="card card-pad mt-8 grid md:grid-cols-12 gap-6" onMouseEnter={() => setPaused(true)} onMouseLeave={() => setPaused(false)}
      onFocus={() => setPaused(true)} onBlur={() => setPaused(false)}>
      <div className="md:col-span-5 min-w-0">
        <p className="text-[13px] text-steel">{meta.teams[0]} v {meta.teams[1]} · {meta.tag} · {fmtDate(meta.date)}</p>
        <div className="mt-3"><Scoreboard o={o} meta={meta} compact /></div>
        <p className="mt-3 text-[13px] uppercase tracking-[0.06em] text-steel">{o.innings === 1 ? "1st" : "2nd"} innings · over {o.over} · {o.bowler}</p>
        <BallChips balls={o.balls} />
        <div className="mt-4"><WinMeter o={o} meta={meta} /></div>
      </div>
      <div className="md:col-span-7 min-w-0 flex flex-col gap-4" aria-live="off">
        <NoteCard c={card} copy={false} />
        <div className="flex flex-wrap items-center gap-3 mt-auto">
          <Link to={`/matches/live?m=${meta.match}`} className="font-bold text-[15px] bg-live text-[var(--on-live)] px-4 py-3">Open the live notes</Link>
          <button type="button" className="text-[14px] font-semibold underline underline-offset-4 min-h-[44px]" onClick={() => setPaused((p) => !p)}>{paused ? "Resume" : "Pause"}</button>
          <span className="text-[13px] text-steel">{meta.result}</span>
        </div>
      </div>
    </div>
  );
}
