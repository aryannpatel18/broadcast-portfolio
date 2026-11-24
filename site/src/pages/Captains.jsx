// Captain's Call (/captains-call): before each over, the bowler the data favoured v the captain's choice.
// Data: captains.json + captains/<id>.json (scripts/export_captains.py). Expected values only, said on every output.
import { useEffect, useMemo, useState } from "react";
import data from "../data/captains.json";
import meta from "../data/meta.json";
import Stage from "../components/Stage.jsx";
import { CaptainsCall } from "../components/graphics.jsx";
import { fmtDate } from "../lib/format.js";
import { Caveat } from "../components/Dot.jsx";

const loaders = import.meta.glob("../data/captains/*.json");
const NOTE = "Expected values only: nothing here says what another bowler would actually have done.";
const VCLS = { agree: "cov-clear", "close call": "cov-unchecked", "data's call": "cov-gap" };
const VLAB = { agree: "agree", "close call": "close call", "data's call": "data's call" };
const sgn = (v) => `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(1)}`;
const ord = (n) => n + (["th", "st", "nd", "rd"][(n % 100 > 10 && n % 100 < 14) ? 0 : n % 10] || "th");
const label = (m) => `${m.teams[0]} v ${m.teams[1]}`;

function Verdict({ v }) { return <span className={`display text-[11px] ${v === "data's call" ? "text-live" : "text-steel"}`}>{VLAB[v]}</span>; }

function Card({ x, m }) {
  return (
    <Stage id={`captains-${m.id}-${x.inn}-${x.over}`} dataThrough={meta.dataThrough} filename={`captains-call-${m.id}-${x.inn}-${x.over}`}
      footer={{ source: "Cricsheet ball-by-ball", sample: `${label(m)}, ${fmtDate(m.date)}`,
                coverage: "player records: men's T20 in the data, last 3 years, before the match month", note: NOTE }}>
      <CaptainsCall x={{ ...x, comp: m.comp, date: m.date }} />
    </Stage>
  );
}

export default function Captains() {
  const L = data.lead;
  const [q, setQ] = useState("");
  const [sel, setSel] = useState(L.id);
  const [match, setMatch] = useState(null);
  const [inn, setInn] = useState(1);
  const [pick, setPick] = useState(null);
  const [onlyCalls, setOnlyCalls] = useState(false);
  const m = data.matches.find((x) => x.id === sel);

  useEffect(() => {
    setMatch(null); setPick(null);
    loaders[`../data/captains/${sel}.json`]?.().then((mod) => setMatch(mod.default));
  }, [sel]);

  const found = useMemo(() => {
    const s = q.trim().toLowerCase();
    const list = s ? data.matches.filter((x) => [label(x), x.series, x.venue, x.date, x.comp].join(" | ").toLowerCase().includes(s)) : data.matches;
    return list.slice(0, 40);
  }, [q]);
  const overs = match ? match.overs.filter((o) => o.inn === inn && (!onlyCalls || o.verdict === "data's call")) : [];
  const leadOver = { ...L };

  return (
    <div className="mx-auto max-w-[1200px] px-4 pt-10">
      <div className="display text-sm text-live">Captain's Call</div>
      <h1 className="head text-[2.6rem] md:text-[4rem] mt-2 anim-rise">Who should bowl the next over?</h1>
      <p className="mt-4 text-lg max-w-[65ch]">Before every over, the bowler the data would pick, set against the captain's choice. <b>{NOTE}</b></p>
      <Caveat className="mt-2">{Object.values(data.comps).reduce((a, c) => a + c.overs, 0).toLocaleString("en-IN")} overs since {data.since}, IPL and men's T20Is between full members. Each available bowler's record in that phase, against those two batters, is turned into the expected change in win chance; the data's call is shown only when it is clearly ahead of the captain's choice.</Caveat>

      {/* Lead: the biggest clear call of 2026 */}
      <section className="grid grid-cols-12 gap-x-4 md:gap-x-6 gap-y-6 mt-10">
        <div className="col-span-12 lg:col-span-5">
          <div className="rule2 mb-4" />
          <div className="display text-sm text-live">Biggest clear call of 2026 · {L.comp} · {fmtDate(L.date)}</div>
          <h2 className="head text-3xl md:text-5xl mt-2">{L.bowl} gave the {L.over === 20 ? "last" : ord(L.over)} over to {L.actual}; the data favoured {L.call}</h2>
          <p className="mt-4 text-lg leading-relaxed">
            {L.bat} {L.score}{L.need != null ? `, needing ${L.need} off ${L.balls}` : `, ${L.balls} balls left`}. Expected change in
            {" "}{L.bowl}'s win chance: <span className="num">{sgn(L.actualExp)}</span> points with {L.actual}, <span className="num text-live">{sgn(L.callExp)}</span> with {L.call}
            {" "}(gap {L.gap.toFixed(1)} ± {L.margin.toFixed(1)}). The over went {L.runs} runs, {L.wkts} wicket{L.wkts === 1 ? "" : "s"}. {L.result}.
          </p>
          <p className="text-sm text-steel mt-2">Why: {L.reason}</p>
          <p className="text-sm text-steel mt-2">{NOTE} Why a captain might choose otherwise is a question for him, not a finding.</p>
        </div>
        <div className="col-span-12 lg:col-span-7 lg:pt-[23px]">
          <Card x={{ ...L }} m={{ ...L }} />
        </div>
      </section>

      {/* Storyline from the selection-bias check */}
      {(() => {
        const g = (c, k) => data.bias.find((b) => b.comp === c && b.group === k);
        const ip = g("IPL", "spinner"), ipp = g("IPL", "pace regular"), ts = g("Men's T20I", "spinner"), tp = g("Men's T20I", "pace regular");
        return (
          <section className="mt-10 data-panel cut p-5">
            <div className="display text-xs opacity-70">Storyline · who bowls the death overs, 2023-26</div>
            <p className="head text-2xl md:text-3xl mt-2">
              In IPL chases, spinners bowl death overs at a median required rate of {ip.rrr.toFixed(1)}, pace regulars at {ipp.rrr.toFixed(1)}:
              captains save spin at the death for easier chases.
            </p>
            <p className="text-sm opacity-80 mt-2">
              IPL: {ip.chaseOvers} spinners' death overs in chases ({ip.under10}% needing under 10 an over) v {ipp.chaseOvers} by pace regulars ({ipp.under10}%).
              The batters at the crease were of the same quality (death runs per ball {ip.batQuality.toFixed(2)} v {ipp.batQuality.toFixed(2)} of the average).
              {" "}<b>Men's T20Is: no clear pattern</b>{" "}
              (median {ts.rrr.toFixed(1)} v {tp.rrr.toFixed(1)}; {ts.chaseOvers} v {tp.chaseOvers} chase overs).
            </p>
            <p className="text-xs opacity-60 mt-2">So a spinner's death record partly comes from softer moments; that's one reason a spinner can't be the data's call at the death.</p>
          </section>
        );
      })()}

      {/* Match picker + over by over */}
      <section className="mt-12">
        <div className="rule2 mb-4" />
        <h2 className="head text-3xl md:text-4xl">Over by over</h2>
        <div className="grid md:grid-cols-[360px_1fr] gap-6 mt-4">
          <div>
            <label className="block">
              <span className="display text-xs text-steel">Find a match (team, series, ground)</span>
              <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="e.g. Mumbai, India, Wankhede"
                className="mt-1 w-full border border-rule bg-transparent px-3 py-2 text-base focus:outline-none focus:border-[color:var(--live)]" />
            </label>
            <ul className="mt-3 border-t border-rule max-h-[420px] overflow-y-auto">
              {found.map((x) => (
                <li key={x.id}>
                  <button onClick={() => { setSel(x.id); setInn(1); }} aria-pressed={x.id === sel}
                    className={`w-full text-left py-2 px-2 border-b border-rule ${x.id === sel ? "bg-[color:var(--rule-soft)]" : "hover:bg-[color:var(--rule-soft)]"}`}>
                    <span className="num text-xs text-steel">{fmtDate(x.date)}</span> <span className="display text-xs">{x.comp}</span>
                    <span className="block font-semibold">{label(x)}</span>
                    <span className="text-xs text-steel">{x.agree} agree · {x.dataCalls} data's call{x.dataCalls === 1 ? "" : "s"} · {x.overs} overs</span>
                  </button>
                </li>
              ))}
            </ul>
          </div>
          <div>
            {m && <div className="display text-sm">{label(m)} · {m.comp} · {fmtDate(m.date)} <span className="text-steel normal-case font-normal">· {m.result}</span></div>}
            <div className="flex flex-wrap gap-2 mt-3">
              {[1, 2].map((i) => (
                <button key={i} onClick={() => setInn(i)} aria-pressed={inn === i}
                  className={`display text-[11px] px-2.5 py-1.5 border ${inn === i ? "bg-live border-transparent" : "border-rule hover:text-live"}`}>{i === 1 ? "1st innings" : "2nd innings"}</button>
              ))}
              <button onClick={() => setOnlyCalls(!onlyCalls)} aria-pressed={onlyCalls}
                className={`display text-[11px] px-2.5 py-1.5 border ${onlyCalls ? "bg-live border-transparent" : "border-rule hover:text-live"}`}>Only clear calls</button>
            </div>
            {!match ? <p className="mt-4 text-steel">Loading…</p> : (
              <ol className="mt-3 border-t border-rule">
                {overs.map((o) => (
                  <li key={`${o.inn}-${o.over}`} className="border-b border-rule py-2.5">
                    <button className="w-full text-left" onClick={() => setPick(pick === o.over ? null : o.over)} aria-expanded={pick === o.over}>
                      <div className="grid grid-cols-[48px_1fr] md:grid-cols-[48px_1fr_180px] gap-x-3 gap-y-1 items-baseline">
                        <span className="num text-lg">{o.over}</span>
                        <span>
                          <span className="font-semibold">{o.actual}</span>
                          {o.verdict === "data's call" && <span className="text-steel"> · data: {o.call}</span>} <Verdict v={o.verdict} />
                          {o.unusual && <span className="text-steel text-[12px] ml-1" title={`${o.unusual}: outside the usual role for this over, but rated ${sgn(o.unusualExp)} pts`}>unusual option: {o.unusual}</span>}
                          <span className="block text-xs text-steel">{o.score}{o.need != null ? `, need ${o.need} off ${o.balls}` : ""} · {o.phase} · went {o.runs} run{o.runs === 1 ? "" : "s"}, {o.wkts} wkt</span>
                        </span>
                        <span className="num text-sm md:text-right col-start-2 md:col-start-auto">exp {sgn(o.actualExp)}{o.verdict === "data's call" ? ` v ${sgn(o.callExp)}` : ""}</span>
                      </div>
                    </button>
                    {pick === o.over && (
                      <div className="mt-3 ml-0 md:ml-[60px]">
                        <p className="text-[15px]">{o.verdict === "close call" ? "Close call: either choice is reasonable. " : ""}{o.reason}</p>
                        <table className="mt-2 text-sm w-full max-w-[520px]">
                          <thead><tr className="text-steel text-left"><th className="display text-[10px] py-1">Option</th><th className="display text-[10px] text-right">Expected (pts)</th></tr></thead>
                          <tbody>
                            {o.options.map((p) => (
                              <tr key={p.name} className="border-t border-rule">
                                <td className="py-1">{p.name}{p.chosen ? " (chosen)" : ""}{p.unusual ? <span className="text-live text-[12px] ml-2">unusual option worth considering</span> : p.outside ? <span className="text-steel text-[12px] ml-2">outside usual role</span> : null}</td>
                                <td className="num text-right">{sgn(p.exp)}</td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                        <p className="text-xs text-steel mt-1">Gap {o.gap.toFixed(1)} ± {o.margin.toFixed(1)} points. Actual change in {o.bowl}'s win chance over this over: {o.actualSwing == null ? "–" : sgn(o.actualSwing)}. {NOTE}</p>
                        {o.verdict === "data's call" && <div className="mt-3"><Card x={o} m={m} /></div>}
                      </div>
                    )}
                  </li>
                ))}
                {!overs.length && <li className="py-3 text-steel">No overs to show.</li>}
              </ol>
            )}
          </div>
        </div>
      </section>

      {/* Team agreement */}
      <section className="mt-12">
        <div className="rule2 mb-4" />
        <h2 className="head text-3xl md:text-4xl">How often captains agree</h2>
        <p className="text-sm text-steel mt-2">By bowling side (100+ overs). Captains aren't recorded in the data, so this is per team. With about{" "}
          {data.comps.IPL.options} eligible bowlers an over, picking at random would agree about one time in {Math.round(data.comps.IPL.options)}. {NOTE}</p>
        <div className="overflow-x-auto -mx-4 px-4 mt-4">
          <table className="w-full text-[15px] min-w-[640px]">
            <thead><tr className="text-left text-steel">
              {["Competition", "Bowling side", "Overs", "Eligible / over", "Agree", "Close call", "Data's call", "Chosen overs: expected", "actual"].map((h, i) => (
                <th key={h} className={`display text-[11px] py-1 pr-3 ${i >= 2 ? "text-right" : ""}`}>{h}</th>))}
            </tr></thead>
            <tbody>
              {data.teams.map((t) => (
                <tr key={t.comp + t.team} className="border-t border-rule">
                  <td className="py-1.5 pr-3 text-steel">{t.comp}</td><td className="pr-3 font-semibold">{t.team}</td>
                  <td className="num text-right pr-3">{t.overs}</td><td className="num text-right pr-3">{t.options}</td>
                  <td className="num text-right pr-3">{t.agree}%</td><td className="num text-right pr-3">{t.close}%</td>
                  <td className="num text-right pr-3 text-live">{t.dataCall}%</td>
                  <td className="num text-right pr-3">{sgn(t.chosenExp)}</td><td className="num text-right">{sgn(t.chosenActual)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="text-xs text-steel mt-2">Expected / actual = average change in the bowling side's win chance per over bowled by the captain's choice, in points.</p>
      </section>

      {/* Method + limitations */}
      <section className="mt-12 grid grid-cols-12 gap-x-4 md:gap-x-6 gap-y-6">
        <div className="col-span-12 lg:col-span-7">
          <div className="rule2 mb-4" />
          <h2 className="head text-3xl md:text-4xl">How it works</h2>
          <div className="mt-4 grid gap-3 text-[17px] leading-relaxed">
            <p><b>Options.</b> Players in the XI with 120+ T20 balls before the month, overs left, and not the bowler of the previous over.</p>
            <p><b>Role rules.</b> Only a regular in the phase can be the data's call: 60+ balls in that phase in the last 3 years and
              at least a quarter of his overs there, and his type (pace or spin) must bowl at least 15% of that over in that
              league. Spin at the 18th over of an IPL innings is below that line.</p>
            <p><b>Unusual option worth considering.</b> A bowler outside those rules who still rates clearly better than the call
              (2+ points, beyond the margin) gets this separate label. It is never the call.</p>
            <p><b>Expected over.</b> His runs and wickets per ball in this phase, measured against the average of the league where he
              bowled them and scaled to this competition. Thin samples are pulled toward the average for his type in that phase
              (e.g. spin at the death).</p>
            <p><b>Match situation.</b> The two batters' records in this phase, whether each is set or new, their record against his
              type and his record against their batting hand, and in a chase the required rate and wickets in hand.</p>
            <p><b>Win chance.</b> Turned into the expected change in win chance with the same look-up as Match Swingers.</p>
            <p><b>Clear or close.</b> A data's call is shown only when it is ahead of the captain's choice by more than its error margin
              and at least 2 points; otherwise it's a close call.</p>
            <p><b>Baseline.</b> With the role rules a typical over has about {data.comps.IPL.options} eligible bowlers, so picking at
              random would agree about one time in {Math.round(data.comps.IPL.options)}. Agreement mostly says the captain picked a regular;
              the clear calls are the signal.</p>
            <p><b>{NOTE}</b></p>
          </div>
        </div>
        <aside className="col-span-12 lg:col-span-5">
          <div className="rule2 mb-4" />
          <h3 className="display text-sm">Limitations</h3>
          <ul className="mt-2 grid gap-1 text-[15px] list-disc pl-5">
            <li>{NOTE}</li>
            <li>The data can't see field settings, pitch, dew, injuries, form on the day, plans for later batters or match-ups the captain knew about.</li>
            <li>Spinners and part-timers bowl some death overs in softer moments (see the storyline), so their records there flatter them; the role rules keep them from being the death call.</li>
            <li>One over is mostly luck: the over's actual result is context, not proof.</li>
            <li>The call looks one over at a time: it keeps enough overs for the death, but doesn't plan every bowler's four overs, so the same bowler can top several overs in a row.</li>
            <li>Batting hand known for most batters, bowler type for part of the bowlers; unknown means no adjustment.</li>
            <li>T20I records are "in the data": Cricsheet withholds Afghanistan matches.</li>
          </ul>
        </aside>
      </section>
    </div>
  );
}
