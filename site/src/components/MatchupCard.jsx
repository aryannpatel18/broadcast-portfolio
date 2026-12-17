// Broadcast face-off card for matchup lists (Home, /analysis/matchups, series sets on Graphics, packs).
// Header = two TV-style name straps (role · team, the name in Anton, a team-colour bar under it; data/team_colours.csv),
// one hero number, a mirrored bar for the key stat, the on-air verdict and a format badge. Click: the full H2HCard in a modal.
// Every value comes from the matchup JSON (scripts/h2h_common.py via export_matchups.py / export_series.py).
import { useEffect, useRef } from "react";
import { H2HCard, h2hProps } from "./stats.jsx";

function lineOf(g) {
  return g.line || Object.values(g.lines || {})[0] || {};
}

// The key stat for the mirrored bar: balls per dismissal when the bowler's edge is dismissals, else strike rate.
function keyRow(g) {
  const rows = (g.h2h?.compare || []).filter((r) => r.a != null && r.b != null);
  const want = g.h2h?.edge === "bowler" && /dismissal/.test(g.h2h?.verdict || "") ? /dismissal/i : /strike/i;
  return rows.find((r) => want.test(r.label)) || rows[0] || null;
}

// A name strap, as on TV: role and team in small caps, the name big, and the team colour as a bar under the name.
function Side({ name, role, team, colour, right }) {
  return (
    <span className={`mu-side ${right ? "items-end text-right" : "items-start"}`} style={{ "--tc": colour || "var(--steel)" }}>
      <span className="mu-role">{role}{team ? ` · ${team}` : ""}</span>
      <span className="mu-name">{name}</span>
    </span>
  );
}

// "ODIs" -> "ODI", "Tests" -> "TEST", "T20Is" -> "T20I"; league names stay
export const fmtBadge = (f = "") => (/^(ODIs|Tests|T20Is)$/.test(f) ? f.slice(0, -1) : f).toUpperCase();

export default function MatchupCard({ g, onOpen }) {
  const L = lineOf(g);
  const edge = g.h2h?.edge;
  const k = keyRow(g);
  const hero = edge === "batter"
    ? { v: L.runs, unit: L.runs === 1 ? "RUN" : "RUNS", sub: `off ${L.balls} balls · ${L.outs} out` }
    : { v: L.outs, unit: L.outs === 1 ? "OUT" : "OUTS", sub: `in ${L.balls} balls · SR ${Math.round(L.sr)}` };
  const chip = edge === "bowler" ? ["Bowler on top", "chip-bowl"] : edge === "batter" ? ["Batter on top", "chip-bat"] : [g.h2h ? "Even contest" : (g.chip || "Matchup"), "chip-even"];
  const mx = k ? Math.max(k.a, k.b) || 1 : 1;
  return (
    <button type="button" onClick={onOpen} className="mu-card text-left w-full h-full flex flex-col"
      aria-label={`${g.bowler} v ${g.batter}, ${g.format}: ${g.h2h?.verdict || ""} Open the full head to head.`}>
      <span className="mu-head">
        <Side name={g.bowler} role="Bowler" team={g.teams?.[0]} colour={g.colors?.[0]} />
        <span className="mu-v" aria-hidden="true">v</span>
        <Side name={g.batter} role="Batter" team={g.teams?.[1]} colour={g.colors?.[1]} right />
      </span>
      <span className="flex-1 flex flex-col items-center text-center px-5 pt-5">
        <span className={`mu-chip ${chip[1]}`}>{chip[0]}</span>
        <span className="flex items-baseline gap-2 mt-3">
          <span className="big leading-none text-[56px]">{hero.v}</span>
          <span className="big leading-none text-[26px]">{hero.unit}</span>
        </span>
        <span className="num text-[14px] text-steel mt-1">{hero.sub}</span>
      </span>
      {k ? (
        <span className="block px-5 mt-4" title={`${k.label}: ${k.a}${k.unit || ""} in this matchup, ${k.b}${k.unit || ""} against everyone else`}>
          <span className="block text-[12px] font-semibold text-center">{k.label}</span>
          <span className="grid grid-cols-[3rem_1fr_1fr_3rem] items-center gap-2 mt-1">
            <span className="num text-[13px] text-right">{k.a}{k.unit}</span>
            <span className="h-3 flex justify-end"><span className="h-3 rounded-l-[3px]" style={{ width: `${(k.a / mx) * 100}%`, background: "var(--key)" }} /></span>
            <span className="h-3 flex"><span className="h-3 rounded-r-[3px]" style={{ width: `${(k.b / mx) * 100}%`, background: "var(--acc-2)" }} /></span>
            <span className="num text-[13px]">{k.b}{k.unit}</span>
          </span>
          <span className="grid grid-cols-2 text-[12px] text-steel mt-1"><span>this matchup</span><span className="text-right">v everyone else</span></span>
        </span>) : null}
      <span className="flex items-start gap-3 px-5 pb-5 pt-4 mt-4 border-t border-hair">
        <span className="text-[14px] leading-snug flex-1">{g.h2h?.verdict || g.note}</span>
        <span className="mu-fmt shrink-0">{fmtBadge(g.format)}</span>
      </span>
    </button>
  );
}

// The full H2H card in a modal (native <dialog>: Esc closes, focus is trapped; a click on the backdrop closes too).
export function MatchupModal({ g, onClose }) {
  const ref = useRef(null);
  useEffect(() => {
    const d = ref.current;
    if (g && d && !d.open) d.showModal();
    if (!g && d?.open) d.close();
  }, [g]);
  return (
    <dialog ref={ref} className="mu-modal" onClose={onClose} onClick={(e) => { if (e.target === ref.current) onClose(); }}
      aria-label={g ? `${g.bowler} v ${g.batter}, full head to head` : "Head to head"}>
      {g ? (
        <div>
          <div className="flex justify-end mb-2"><button type="button" onClick={onClose} className="mu-x" aria-label="Close">×</button></div>
          <H2HCard m={h2hProps(g)} />
        </div>) : null}
    </dialog>
  );
}
