// Turning point v2 as a short note (packs, live notes, match pages): the turning point, or "decided early", plus "The finish".
// x = one row of turning.json (turning fields flat, plus finish / decided). Every word comes from the export.
import { Link } from "react-router-dom";

const inn = (i) => (i === 1 ? "1st" : "2nd");
export const poss = (t) => (t.endsWith("s") ? `${t}'` : `${t}'s`);

export function TurningLine({ x }) {
  if (!x.kind) {
    return <p className="mt-1 text-[17px]"><b>No turning point: the match was decided early.</b> {x.decided ? x.decided.line : null}</p>;
  }
  return (
    <p className="mt-1 text-[17px]">
      <b>{x.title}</b>, {inn(x.innings)} innings ({x.phase}), {x.what}. {poss(x.battingTeam)} win chance <span className="num">{x.before}%</span> to{" "}
      <span className="num text-live">{x.after}%</span> ({x.swing > 0 ? "+" : "−"}<span className="num">{Math.abs(x.swing).toFixed(0)}</span> pts; {x.situation}).{" "}
      {x.nextBalls ? <>{x.laterLabel}: <span className="num">{x.later}%</span>.</> : null}
    </p>
  );
}

export function FinishLine({ f, className = "" }) {
  if (!f) return null;
  return (
    <div className={`border-l-[3px] border-rule pl-4 py-1 ${className}`}>
      <div className="display text-[12px] text-steel">The finish · ball {f.ball}</div>
      <p className="mt-1 text-[15px]">{f.what} ({f.situation}). {f.battingTeam} <span className="num">{f.before}%</span> to <span className="num">{f.after}%</span>. It decided the match; it is not counted as the turning point.</p>
    </div>
  );
}

export default function TurningNote({ x, heading, extra, all = true }) {
  return (
    <div className="mt-6 break-inside-avoid max-w-[65ch]">
      <div className="border-l-[3px] border-live pl-4 py-1">
        <div className="display text-[12px] text-steel">{heading}</div>
        <TurningLine x={x} />
        {extra}
        {all ? <p className="text-[14px] mt-1 no-print"><Link className="underline" to="/analysis/turning-points">All turning points</Link></p> : null}
      </div>
      <FinishLine f={x.finish} className="mt-3" />
    </div>
  );
}
