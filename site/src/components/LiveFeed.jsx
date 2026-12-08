// Producer-feed pieces shared by /matches/live and the Home mini replay: scoreboard, ball chips, win meter, note cards.
import { useEffect, useState } from "react";

export const CARD_LABEL = {
  stats: "Stats note", matchup: "Matchup alert", milestone: "Milestone watch", partnership: "Partnership",
  projected: "Projected score", chase: "Chase look-up", turning: "Turning point",
};

// Load one match's live notes: the bundled sample when it matches, else /data/live/<id>.json.
export function useLiveMatch(id, bundled) {
  const [data, setData] = useState(bundled && bundled.meta.match === id ? bundled : null);
  useEffect(() => {
    if (bundled && bundled.meta.match === id) { setData(bundled); return; }
    let on = true;
    setData(null);
    fetch(`/data/live/${id}.json`).then((r) => r.json()).then((d) => on && setData(d)).catch(() => {});
    return () => { on = false; };
  }, [id, bundled]);
  return data;
}

const chipKind = (c) => (c === "W" ? "w" : c === "6" ? "six" : c === "4" ? "four" : /[a-z]/.test(c) ? "x" : c === "0" ? "dot" : "run");
export function BallChips({ balls, label }) {
  return (
    <ol className="ball-chips" aria-label={label || "Balls in this over"}>
      {balls.map((c, i) => (
        <li key={i} className={`ball-chip ball-${chipKind(c)}`} aria-label={c === "0" ? "dot ball" : c === "W" ? "wicket" : c}>
          {c === "0" ? "•" : c}
        </li>
      ))}
    </ol>
  );
}

export function Scoreboard({ o, meta, compact = false }) {
  const col = meta.colours?.[o.team] || "var(--acc)";
  return (
    <div className={`live-score ${compact ? "live-score-sm" : ""}`} style={{ "--tc": col }}>
      <span className="live-team">{o.team}</span>
      <span className="big num live-runs">{o.score}</span>
      <span className="live-meta">
        <span>{o.over} ov</span>
        {o.run_rate != null && <span>RR <b className="num">{o.run_rate}</b></span>}
        {o.par?.full_members?.avg != null && <span>Par <b className="num">{o.par.full_members.avg}</b></span>}
        {o.innings === 2 && o.required > 0 && <span>Need <b className="num">{o.required}</b> off <b className="num">{o.balls_left}</b></span>}
      </span>
    </div>
  );
}

// Both sides' win chance after this over, as one split bar in team colours.
export function WinMeter({ o, meta }) {
  if (!o.win) return null;
  const [a, b] = meta.teams[0] === o.win.bat1 ? meta.teams : [meta.teams[1], meta.teams[0]];
  const pa = o.win.p, pb = 100 - pa;
  const ca = meta.colours?.[a] || "var(--acc)", cb = meta.colours?.[b] || "var(--acc-2)";
  return (
    <div className="win-meter" role="img" aria-label={`Win chance: ${a} ${pa}%, ${b} ${pb}%`}>
      <div className="flex justify-between text-[13px] font-semibold">
        <span>{a} <span className="num">{pa}%</span></span>
        <span className="text-steel uppercase tracking-[0.06em] text-[13px] self-center">Win chance</span>
        <span><span className="num">{pb}%</span> {b}</span>
      </div>
      <div className="win-bar"><span style={{ width: `${pa}%`, "--c": ca }} /><span style={{ width: `${pb}%`, "--c": cb }} /></div>
    </div>
  );
}

export function NoteCard({ c, copy = true }) {
  const [done, setDone] = useState(false);
  const doCopy = () => {
    navigator.clipboard?.writeText(c.text).then(() => { setDone(true); setTimeout(() => setDone(false), 1500); }).catch(() => {});
  };
  return (
    <article className="feed-card" data-t={c.type}>
      <div className="flex items-center justify-between gap-2">
        <span className="feed-chip">{CARD_LABEL[c.type] || c.type}</span>
        {copy && <button type="button" onClick={doCopy} className="feed-copy" aria-label={`Copy for commentary: ${c.text}`}>{done ? "Copied" : "Copy for commentary"}</button>}
      </div>
      <p className="mt-2 text-[16px] leading-snug font-semibold">{c.text}</p>
      {c.sample && <p className="mt-1 text-[13px] text-steel leading-snug">{c.sample}</p>}
    </article>
  );
}
