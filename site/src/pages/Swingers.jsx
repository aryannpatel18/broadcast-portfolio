// Match Swingers (/swingers): how much each batter and bowler moved the win chance. Data: swingers.json
// (analysis/match_swingers -> scripts/export_swingers.py). Every name and number comes from that JSON.
import { useMemo, useState } from "react";
import data from "../data/swingers.json";
import Stage from "../components/Stage.jsx";
import { SwingerCard } from "../components/graphics.jsx";
import { fmtDate } from "../lib/format.js";
import { Caveat } from "../components/Dot.jsx";

const ord = (n) => n + (["th", "st", "nd", "rd"][(n % 100 > 10 && n % 100 < 14) ? 0 : n % 10] || "th");
const sgn = (v, d = 2) => `${v >= 0 ? "+" : "−"}${Math.abs(v).toFixed(d)}`;
const VCLASS = { "clearly positive": "cov-clear", "clearly negative": "cov-gap", "within margin": "cov-unchecked" };

function Verdict({ v }) {
  return <span className={`display text-[11px] ${v === "clearly positive" ? "text-live" : "text-steel"}`}>{v}</span>;
}

function Toggle({ options, value, onChange, label }) {
  return (
    <div role="group" aria-label={label} className="flex flex-wrap gap-1">
      {options.map(([k, lab]) => (
        <button key={k} onClick={() => onChange(k)} aria-pressed={value === k}
          className={`display text-[11px] px-2.5 py-1.5 border ${value === k ? "bg-live border-transparent" : "border-rule hover:text-live"}`}>
          {lab}
        </button>
      ))}
    </div>
  );
}

function Calibration({ c }) {
  const W = 320, H = 320, P = 36;
  const x = (v) => P + (v / 100) * (W - P - 8), y = (v) => H - P - (v / 100) * (H - P - 8);
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="w-full max-w-[360px]" role="img"
      aria-label={`Calibration: what the look-up said against how often sides won, ${c.label}`}>
      {[0, 25, 50, 75, 100].map((v) => (
        <g key={v}>
          <line x1={x(0)} x2={x(100)} y1={y(v)} y2={y(v)} stroke="var(--rule-soft)" />
          <text x={P - 6} y={y(v) + 4} textAnchor="end" fontSize="10" fill="var(--steel)">{v}%</text>
          <text x={x(v)} y={H - P + 16} textAnchor="middle" fontSize="10" fill="var(--steel)">{v}%</text>
        </g>
      ))}
      <line x1={x(0)} y1={y(0)} x2={x(100)} y2={y(100)} stroke="var(--steel)" strokeDasharray="3 4" />
      <polyline fill="none" stroke="var(--live)" strokeWidth="2.5" points={c.calibration.map((b) => `${x(b.said)},${y(b.won)}`).join(" ")} />
      {c.calibration.map((b) => <circle key={b.bin} cx={x(b.said)} cy={y(b.won)} r="4" fill="var(--live)"><title>{`Said ${b.said}%, won ${b.won}% (${b.matches} matches)`}</title></circle>)}
      <text x={x(50)} y={H - 4} textAnchor="middle" fontSize="11" fill="var(--steel)">look-up said</text>
      <text x={10} y={y(50)} textAnchor="middle" fontSize="11" fill="var(--steel)" transform={`rotate(-90 10 ${y(50)})`}>sides won</text>
    </svg>
  );
}

function Table({ rows, role, title }) {
  const stat = role === "bat" ? "Runs" : "Wkts";
  return (
    <div>
      <h3 className="display text-sm mb-2">{title}</h3>
      <div className="overflow-x-auto -mx-4 px-4">
        <table className="w-full text-[15px] border-collapse min-w-[640px]">
          <thead>
            <tr className="text-left text-steel">
              {["#", "Player", "Role", "M", "Role-adjusted (wins)", "Raw", stat, "Verdict"].map((h, i) => (
                <th key={h} className={`display text-[11px] py-1 pr-3 ${i === 3 || i === 4 || i === 5 || i === 6 ? "text-right" : ""}`}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((x) => (
              <tr key={x.name + x.team} className="border-t border-rule">
                <td className="num py-1.5 pr-3 text-steel">{x.rank}</td>
                <td className="py-1.5 pr-3"><span className="font-semibold">{x.name}</span> <span className="text-steel text-sm">{x.team}</span></td>
                <td className="py-1.5 pr-3 text-sm text-steel">{x.role}</td>
                <td className="num py-1.5 pr-3 text-right">{x.matches}</td>
                <td className="num py-1.5 pr-3 text-right whitespace-nowrap">{sgn(x.adj)} <span className="text-steel text-xs">± {x.adjMargin.toFixed(2)}</span></td>
                <td className="num py-1.5 pr-3 text-right text-steel whitespace-nowrap">{sgn(x.raw)}</td>
                <td className="num py-1.5 pr-3 text-right whitespace-nowrap">{x.stat ?? "–"}{x.statRank ? <span className="text-steel text-xs"> ({ord(x.statRank)})</span> : null}</td>
                <td className="py-1.5"><Verdict v={x.verdict} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default function Swingers() {
  const groups = [...new Set(data.comps.filter((c) => !c.hidden).map((c) => c.group))];
  const [group, setGroup] = useState(groups[0]);
  const [allTeams, setAllTeams] = useState(false);
  const [role, setRole] = useState("bat");
  const [period, setPeriod] = useState("2023-26");
  const c = useMemo(() => {
    const def = data.comps.find((x) => x.group === group && !x.hidden);
    return allTeams && def.alt ? data.comps.find((x) => x.key === def.alt) : def;
  }, [group, allTeams]);
  const tb = c.tables[period]?.[role];
  const L = data.lead;
  const leadComp = data.comps.find((x) => x.key === L.comp);
  const better = L.rank < L.statRank;

  return (
    <div className="mx-auto max-w-[1200px] px-4 pt-10">
      <div className="display text-sm text-live">Match Swingers</div>
      <h1 className="head text-[2.6rem] md:text-[4rem] mt-2 anim-rise">Who moves the match</h1>
      <p className="mt-4 text-lg max-w-[65ch]">How many wins each batter or bowler swung, compared with players doing the same job.</p>
      <Caveat className="mt-2">Every ball changes each side's chance of winning; a player's swing adds up the change they caused. Seasons {data.since}–{data.dataThrough.slice(0, 4)}, data through {fmtDate(data.dataThrough)}.</Caveat>

      {/* Lead story */}
      <div className="grid grid-cols-12 gap-x-4 md:gap-x-6 gap-y-8 mt-10">
        <section className="col-span-12 lg:col-span-7">
          <div className="rule2 mb-4" />
          <div className="display text-sm text-live">Biggest positive gap · {leadComp.label}{leadComp.view ? ` (${leadComp.view.toLowerCase()})` : ""} · {L.roleKind === "bat" ? "batters" : "bowlers"}</div>
          <h2 className="head text-3xl md:text-5xl mt-2">
            {L.name} is {ord(L.statRank)} on {L.statName} but {ord(L.rank)} of {L.n} on match swing
          </h2>
          <p className="mt-4 text-lg leading-relaxed">
            {L.name} ({L.team}, {L.roleKind === "bowl" ? `bowls ${L.role} overs` : `mostly ${L.role === "opener" ? "an opener" : L.role}`}) has {L.stat} {L.statName} in {L.matches} matches since {data.since}.
            Compared with other {L.roleKind === "bat" ? `${L.role}s` : "bowlers in the same phases"}, that {L.roleKind === "bat" ? "batting" : "bowling"} moved
            the win chance by <span className="num text-live">{sgn(L.adj)}</span> wins (± {L.adjMargin.toFixed(2)}), beyond the error margin:
            a {better ? "higher" : "lower"} place than the {L.statName} total gives. <Verdict v={L.verdict} />
          </p>
          <p className="text-sm text-steel mt-2">
            Raw swing, before comparing with the same role: {sgn(L.raw)} ± {L.rawMargin.toFixed(2)} ({L.rawVerdict}). Why the gap is a hypothesis to
            check on video, not a finding: the look-up knows score, wickets and balls left, not the bowling or the pitch.
          </p>
        </section>
        <aside className="col-span-12 lg:col-span-5">
          <div className="data-panel cut p-5">
            <div className="display text-xs opacity-70">{L.name} · {L.team} · {L.matches} matches</div>
            <div className="grid grid-cols-2 gap-4 mt-4">
              <div><div className="num text-5xl text-live leading-none">{sgn(L.adj)}</div><div className="display text-[10px] opacity-60 mt-1">role-adjusted wins</div><div className="text-[11px] opacity-50">± {L.adjMargin.toFixed(2)} (95%)</div></div>
              <div><div className="num text-5xl leading-none">{sgn(L.perMatch, 3)}</div><div className="display text-[10px] opacity-60 mt-1">per match</div></div>
            </div>
            <div className="mt-5 grid gap-2">
              {[["Swing rank", L.rank], [`${L.statName[0].toUpperCase()}${L.statName.slice(1)} rank`, L.statRank]].map(([k, v]) => (
                <div key={k} className="grid grid-cols-[110px_1fr_70px] items-center gap-3">
                  <span className="display text-[11px] opacity-70">{k}</span>
                  <div className="h-3 bg-white/10"><div className="bar h-3 origin-left" style={{ width: `${100 * (1 - (v - 1) / L.n)}%`, background: "var(--acc)" }} /></div>
                  <span className="num text-sm text-right">{v} of {L.n}</span>
                </div>
              ))}
            </div>
            <div className="mt-3 text-xs opacity-60">Bars: higher rank = longer bar. {leadComp.matches} matches scored; Cricsheet ball-by-ball.</div>
          </div>
        </aside>
      </div>

      {/* Graphic */}
      <section className="mt-12">
        <div className="rule2 mb-4" />
        <h2 className="head text-3xl md:text-4xl mb-4">Match Swinger card</h2>
        <Stage id="swinger-card" dataThrough={data.dataThrough} filename="graphic-match-swinger"
          footer={{ source: "Cricsheet ball-by-ball", sample: `${L.matches} matches, ${leadComp.label}${leadComp.view ? ` (${leadComp.view.toLowerCase()})` : ""}`,
                    coverage: "not checked against official match lists", note: "Win chance = look-up of past matches; role-adjusted = compared with players in the same role." }}>
          <SwingerCard x={L} comp={`${leadComp.label}${leadComp.view ? `, ${leadComp.view.toLowerCase()}` : ""}`} />
        </Stage>
      </section>

      {/* Tables */}
      <section className="mt-12">
        <div className="rule2 mb-4" />
        <h2 className="head text-3xl md:text-4xl">Best and worst</h2>
        <div className="mt-4 grid gap-3 md:flex md:flex-wrap md:items-center md:gap-6">
          <Toggle label="Competition" value={group} onChange={(g) => { setGroup(g); setAllTeams(false); }} options={groups.map((g) => [g, g])} />
          {data.comps.find((x) => x.group === group && !x.hidden).alt && (
            <Toggle label="Teams" value={allTeams ? "all" : "full"} onChange={(v) => setAllTeams(v === "all")} options={[["full", "Full members"], ["all", "All teams"]]} />
          )}
          <Toggle label="Role" value={role} onChange={setRole} options={[["bat", "Batters"], ["bowl", "Bowlers"]]} />
          <Toggle label="Period" value={period} onChange={setPeriod} options={[["2023-26", "2023-26"], ["2026", "2026"]]} />
        </div>
        <p className="text-sm text-steel mt-3">
          {c.label}{c.view ? ` (${c.view.toLowerCase()})` : ""}{c.note ? ` · ${c.note}` : ""} · {c.matches} matches scored ({c.leftOut} left out: too few similar past matches).
          {tb ? ` ${tb.n} ${role === "bat" ? "batters" : "bowlers"} with at least ${tb.min} matches; ${tb.clear} clearly beyond their margin; ${tb.changes} change verdict once compared with their role.` : ""}
        </p>
        {tb ? (
          <div className="grid gap-8 mt-6">
            <Table rows={tb.best} role={role} title="Best 10, role-adjusted" />
            <Table rows={tb.worst} role={role} title="Worst 10, role-adjusted" />
          </div>
        ) : <p className="mt-6 text-steel">No players qualify for this view.</p>}
        <div className="mt-6 border-t border-rule pt-3 text-sm">
          <span className="display text-xs text-live">Team / not credited</span>{" "}
          Run outs and other non-bowler dismissals ({c.bucket.not_credited_wickets_n}) moved the batting sides by <span className="num">{sgn(c.bucket.not_credited_wickets_wins)}</span> wins in all;
          byes, leg-byes and penalty runs by <span className="num">{sgn(c.bucket.byes_legbyes_penalty_wins)}</span>. Neither is credited to a player.
        </div>
      </section>

      {/* Method, calibration, limitations */}
      <section className="mt-12 grid grid-cols-12 gap-x-4 md:gap-x-6 gap-y-8">
        <div className="col-span-12 lg:col-span-7">
          <div className="rule2 mb-4" />
          <h2 className="head text-3xl md:text-4xl">How it works</h2>
          <div className="mt-4 grid gap-3 text-[17px] leading-relaxed">
            <p><b>Win chance.</b> Before every ball: in past matches, when a side was in this spot (score or runs needed, balls left,
              wickets), how often did it win? A plain count of past results, closer spots counting more (late in an innings only very close spots count, since one run can decide it). Only matches before that
              month count, so no match predicts itself. No model is fitted.</p>
            <p><b>Swing.</b> Each ball's swing is the batting side's win chance after it minus before it, so a season's swing is
              measured in wins.</p>
            <p><b>Who gets it.</b> The batter gets runs off the bat, and the bowler gets the same with the sign flipped, plus wides and no-balls.
              Byes, leg-byes, penalties and run outs are not credited to anyone.</p>
            <p><b>Same job.</b> Openers and powerplay bowlers face different games from finishers and death bowlers, so every ball is
              compared with the average for the same batting position or bowling phase. A player is called clearly positive or
              negative only when that role-adjusted total is beyond its 95% error margin.</p>
          </div>
        </div>
        <aside className="col-span-12 lg:col-span-5">
          <div className="rule2 mb-4" />
          <h3 className="display text-sm">Does the look-up tell the truth? · {c.label}{c.view ? ` (${c.view.toLowerCase()})` : ""}</h3>
          <p className="text-sm text-steel mt-1">When it said 70%, did sides win about 70%? Dots on the dashed line = yes.</p>
          <Calibration c={c} />
          <p className="text-xs text-steel">Accuracy (Brier) {c.brier}; a coin flip scores {c.coinFlip}. Look-up built from {c.history.join(" + ")} matches{c.key.endsWith("_full") ? " between full members" : ""}.</p>
        </aside>
        <div className="col-span-12">
          <h3 className="display text-sm">Limitations</h3>
          <ul className="mt-2 grid md:grid-cols-2 gap-x-8 gap-y-1 text-[15px] list-disc pl-5">
            <li>A look-up, not a model: it doesn't know the teams, ground, pitch, dew or who is still to bat.</li>
            <li>No fielding credit: catches, drops and run outs aren't credited to fielders.</li>
            <li>Most error margins are as wide as the totals: only players beyond theirs get a verdict.</li>
            <li>T20I totals are "in the data": Cricsheet withholds Afghanistan matches and some others; league coverage not checked.</li>
            <li>WPL is indicative: 4 seasons, smaller sample than the IPL; its look-up also uses past WBBL matches.</li>
            <li>Reasons for a gap (why a player swings more or less than their numbers suggest) are hypotheses, not findings.</li>
          </ul>
        </div>
      </section>
    </div>
  );
}
