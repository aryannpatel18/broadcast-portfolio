// Turning points (/turning-points): the single ball that swung each match most. Data: turning.json (+ turning_lines.json,
// loaded on demand) from scripts/export_turning.py. Every name, number and sentence part comes from the data.
import { useEffect, useMemo, useState } from "react";
import data from "../data/turning.json";
import meta from "../data/meta.json";
import Stage from "../components/Stage.jsx";
import { TurningPoint } from "../components/graphics.jsx";
import { fmtDate } from "../lib/format.js";
import { Caveat } from "../components/Dot.jsx";

const byId = Object.fromEntries(data.matches.map((x) => [x.id, x]));
const label = (x) => `${x.teams[0]} v ${x.teams[1]}`;
const swingTxt = (x) => `${x.battingTeam} ${x.before}% to ${x.after}%`;

function useLines() {
  const [lines, setLines] = useState(null);
  useEffect(() => { import("../data/turning_lines.json").then((m) => setLines(m.default)); }, []);
  return lines;
}

function Graphic({ x, lines }) {
  if (!lines) return <div className="aspect-video bg-panel cut grid place-items-center text-panel-ink display text-xs opacity-70">Loading graphic</div>;
  return (
    <Stage id={`turning-${x.id}`} dataThrough={meta.dataThrough} filename={`turning-point-${x.id}`}
      footer={{ source: "Cricsheet ball-by-ball", sample: `${x.comp}, ${fmtDate(x.date)}`,
                coverage: x.indicative ? "WPL win chances indicative: 4 seasons, smaller sample than the IPL" : "win chance = look-up of past matches",
                note: "Turning point = the ball that changed the batting side's win chance most." }}>
      <TurningPoint x={x} line={lines[String(x.id)]} />
    </Stage>
  );
}

export default function Turning() {
  const lines = useLines();
  const lead = byId[data.lead[0]];
  const [q, setQ] = useState("");
  const [shown, setShown] = useState(25);
  const [sel, setSel] = useState(null);
  const list = useMemo(() => {
    const s = q.trim().toLowerCase();
    if (!s) return data.matches;
    return data.matches.filter((x) => [x.teams.join(" v "), x.batter, x.bowler, x.series, x.headline, x.venue, x.comp, x.date, x.result]
      .join(" | ").toLowerCase().includes(s));
  }, [q]);
  const pick = sel ? byId[sel] : null;

  return (
    <div className="mx-auto max-w-[1200px] px-4 pt-10">
      <div className="display text-sm text-live">Turning points</div>
      <h1 className="head text-[2.6rem] md:text-[4rem] mt-2 anim-rise">The ball that turned it</h1>
      <p className="mt-4 text-lg max-w-[65ch]">For every match, the one ball that moved the batting side's chance of winning the most.</p>
      <Caveat className="mt-2">{data.count} matches since {data.since}: IPL, WPL and T20Is between full members. Win chance is a look-up of how often sides in the same spot won before; each match shows its win-chance line.</Caveat>

      {/* Lead: biggest turning point of 2026 */}
      <section className="grid grid-cols-12 gap-x-4 md:gap-x-6 gap-y-6 mt-10">
        <div className="col-span-12 lg:col-span-5">
          <div className="rule2 mb-4" />
          <div className="display text-sm text-live">Biggest turning point of 2026 · {lead.comp} · {fmtDate(lead.date)}</div>
          <h2 className="head text-3xl md:text-5xl mt-2">{lead.event ? lead.headline : `${lead.headline}: ${swingTxt(lead)} in one ball`}</h2>
          <p className="mt-4 text-lg leading-relaxed">
            {label(lead)}{lead.series ? `, ${lead.series}` : ""}{lead.matchNo ? ` (match ${lead.matchNo})` : ""}, {lead.venue}. Ball {lead.ball} of the{" "}
            {lead.innings === 1 ? "first" : "second"} innings: {lead.what}, with {lead.situation}. {lead.result}.
          </p>
          <div className="mt-5 border-t border-rule pt-3">
            <div className="display text-xs text-steel mb-2">Next biggest in 2026</div>
            <ul className="grid gap-2">
              {data.lead.slice(1).map((id) => byId[id]).map((x) => (
                <li key={x.id}>
                  <button className="text-left hover:text-live" onClick={() => setSel(x.id)}>
                    <span className="num text-live">{x.swing > 0 ? "+" : "−"}{Math.abs(x.swing).toFixed(0)}</span>{" "}
                    <span className="font-semibold">{x.headline}</span> <span className="text-steel text-sm">{label(x)}, {fmtDate(x.date)}</span>
                  </button>
                </li>
              ))}
            </ul>
            <p className="text-xs text-steel mt-2">Numbers = change in the batting side's win chance, in points. WPL left out of the lead (indicative).</p>
          </div>
        </div>
        <div className="col-span-12 lg:col-span-7 lg:pt-[23px]">
          <Graphic x={lead} lines={lines} />
        </div>
      </section>

      {/* Search + list */}
      <section className="mt-12">
        <div className="rule2 mb-4" />
        <h2 className="head text-3xl md:text-4xl">Every match</h2>
        <label className="block mt-4">
          <span className="display text-xs text-steel">Search by match, team or player</span>
          <input value={q} onChange={(e) => { setQ(e.target.value); setShown(25); }} placeholder="e.g. India, Bumrah, Wankhede"
            className="mt-1 w-full md:w-[480px] border border-rule bg-transparent px-3 py-2 text-base focus:outline-none focus:border-[color:var(--live)]" />
        </label>
        <p className="text-sm text-steel mt-2">{list.length} of {data.count} matches, latest first.</p>

        {pick && (
          <div className="mt-6">
            <div className="flex justify-between items-baseline gap-3">
              <h3 className="display text-sm">{label(pick)} · {fmtDate(pick.date)} · {pick.comp}{pick.indicative ? " · indicative" : ""}</h3>
              <button className="display text-xs border border-rule px-2 py-1 hover:text-live" onClick={() => setSel(null)}>Close</button>
            </div>
            <div className="mt-2"><Graphic x={pick} lines={lines} /></div>
          </div>
        )}

        <ul className="mt-6 border-t border-rule">
          {list.slice(0, shown).map((x) => (
            <li key={x.id} className="border-b border-rule">
              <button onClick={() => setSel(x.id)} className="w-full text-left grid grid-cols-1 md:grid-cols-[110px_1fr_160px] gap-x-4 gap-y-1 py-3 hover:bg-[color:var(--rule-soft)]">
                <span className="num text-sm text-steel">{fmtDate(x.date)}</span>
                <span>
                  <span className="display text-sm">{label(x)}</span> <span className="text-steel text-sm">· {x.comp}{x.indicative ? " (indicative)" : ""} · {x.result}</span>
                  <span className="block">{x.event ? x.headline : `Ball ${x.ball}: ${x.batter} v ${x.bowler}, ${x.what}`}</span>
                </span>
                <span className="num md:text-right">{swingTxt(x)}</span>
              </button>
            </li>
          ))}
        </ul>
        {shown < list.length && (
          <button onClick={() => setShown(shown + 25)} className="display text-xs border border-rule px-3 py-2 mt-4 hover:text-live">Show 25 more</button>
        )}
      </section>

      <section className="mt-12 text-[15px] max-w-3xl">
        <h3 className="display text-sm">How it works</h3>
        <p className="mt-2">Before and after every ball we look up how often sides in the same spot (score or runs needed, balls and wickets
          left) went on to win, using only matches played before that month. The turning point is the ball with the biggest change.
          It is the same look-up as Match Swingers; see that page for the calibration check and limitations.</p>
      </section>
    </div>
  );
}
