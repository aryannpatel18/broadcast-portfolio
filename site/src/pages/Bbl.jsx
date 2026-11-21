// BBL|16 preview (/bbl). Data: bbl.json (scripts/export_bbl.py, from analysis/bbl_preview). BBL phases: powerplay 1-4,
// Power Surge (two overs chosen by the batting side), middle, death 17-20. Every number from the JSON.
import { useState } from "react";
import { Link } from "react-router-dom";
import data from "../data/bbl.json";
import meta from "../data/meta.json";
import Stage from "../components/Stage.jsx";
import { PowerSurgeCard, TeamCard } from "../components/graphics.jsx";
import { fmtDate } from "../lib/format.js";

const NOT = "not in a current squad";
const R = data.recent;
const SPAN = `${R[0]}-${R[R.length - 1]}`;
const pct = (a, b) => (b ? Math.round((100 * a) / b) : 0);
const f1 = (v) => (v == null ? "–" : v.toFixed(1));
const sgn = (v, d = 2) => (v == null ? "–" : `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(d)}`);

function Squad({ s }) {
  return s === NOT ? <span className="cov cov-unchecked">{NOT}</span> : <span>{s}</span>;
}

function Table({ head, rows, right = [], min = 560 }) {
  return (
    <div className="overflow-x-auto -mx-4 px-4 mt-3">
      <table className="w-full text-[15px]" style={{ minWidth: min }}>
        <thead><tr className="text-left text-steel">
          {head.map((h, i) => <th key={h} className={`display text-[11px] py-1 pr-3 ${right.includes(i) ? "text-right" : ""}`}>{h}</th>)}
        </tr></thead>
        <tbody>
          {rows.map((r, j) => (
            <tr key={j} className="border-t border-rule">
              {r.map((c, i) => <td key={i} className={`py-1.5 pr-3 ${right.includes(i) ? "num text-right" : ""}`}>{c}</td>)}
            </tr>))}
        </tbody>
      </table>
    </div>
  );
}

function H2({ kicker, children }) {
  return (<><div className="rule2 mb-4 mt-14" /><div className="display text-sm text-live">{kicker}</div>
    <h2 className="head text-3xl md:text-4xl mt-1">{children}</h2></>);
}

export default function Bbl() {
  const S = data.surge;
  const w = Object.fromEntries(S.window.map((r) => [r.rel, r]));
  const lift = w[0].runs - w[-1].runs;
  const [team, setTeam] = useState(data.teams[0].team);
  const T = data.teams.find((t) => t.team === team);
  const [per, setPer] = useState(SPAN);
  const C = data.chepauk;
  const m1 = data.match1;
  const surgeTeams = [...data.teams].filter((t) => t.surge).sort((a, b) => b.surge.runs - a.surge.runs);

  return (
    <div className="mx-auto max-w-[1200px] px-4 pt-10 pb-16">
      <div className="display text-sm text-live">BBL|16 preview · Big Bash League 2026-27 · data through {fmtDate(data.dataThrough)}</div>
      <h1 className="head text-[2.6rem] md:text-[4rem] mt-2 anim-rise">The Power Surge adds {f1(lift)} runs an over, and costs wickets</h1>
      <p className="mt-4 text-lg max-w-3xl">
        Ball-by-ball BBL since 2020/21, when the surge began, in BBL phases: powerplay overs 1-4, the two-over Power Surge
        the batting side calls, the middle, and the death (17-20). Teams below are last season's ({data.lastSeason});
        champions {data.champion.team}.
      </p>

      {/* Lead: Power Surge */}
      <section className="grid grid-cols-12 gap-x-4 md:gap-x-6 gap-y-6 mt-10">
        <div className="col-span-12 lg:col-span-5">
          <div className="rule2 mb-4" />
          <div className="display text-sm text-live">Power Surge · {S.innings} complete surges since 2020/21</div>
          <h2 className="head text-3xl md:text-5xl mt-2">
            <span className="num text-live">{w[0].runs.toFixed(1)}</span> runs in the first surge over, up from {w[-1].runs.toFixed(1)}
          </h2>
          <p className="mt-4 text-lg leading-relaxed">
            Wickets go from {w[-1].wkts.toFixed(2)} an over before the surge to {w[0].wkts.toFixed(2)} in its first over and
            {" "}{w[1].wkts.toFixed(2)} in the second. First-innings surges went at {S.byInnings["1"].rpo} an over
            ({S.byInnings["1"].n} innings, median start over {S.byInnings["1"].start}); chases at {S.byInnings["2"].rpo}
            {" "}({S.byInnings["2"].n}, over {S.byInnings["2"].start}).
          </p>
          <p className="text-sm text-steel mt-2">
            No surge is recorded in {S.unrecordedPct}% of innings (ended early, or not in the data). Timing is the teams' choice,
            so the comparison below describes, it doesn't say when to take it.
          </p>
        </div>
        <div className="col-span-12 lg:col-span-7 lg:pt-[23px]">
          <Stage id="bbl-surge" dataThrough={meta.dataThrough} filename="bbl-power-surge"
            footer={{ source: "Cricsheet ball-by-ball + powerplay records", sample: `BBL 2020/21-${data.lastSeason}, ${S.innings} surges`, coverage: "BBL in the data; surge overs from Cricsheet JSON" }}>
            <PowerSurgeCard x={S} seasons={`2020/21-${data.lastSeason}`} />
          </Stage>
        </div>
      </section>

      <div className="grid grid-cols-12 gap-x-6 mt-8">
        <div className="col-span-12 md:col-span-6">
          <h3 className="display text-sm text-steel">When the surge was taken</h3>
          <Table head={["Surge started", "Innings", "Surge runs an over", "Wickets in surge", "Score at 10", "Runs from over 11"]} right={[1, 2, 3, 4, 5]} min={520}
            rows={S.timing.map((r) => [r.when, r.innings, r.rpo.toFixed(2), r.wkts.toFixed(2), f1(r.at10), f1(r.from11)])} />
          <p className="text-sm text-steel mt-2">Start overs: {Object.entries(S.starts).map(([o, n]) => `${o}: ${n}`).join(" · ")}.</p>
        </div>
        <div className="col-span-12 md:col-span-6">
          <h3 className="display text-sm text-steel mt-6 md:mt-0">By team (surge overs, 2020/21 on)</h3>
          <Table head={["Team", "Innings", "Runs", "Wickets", "Median start", `${data.lastSeason} runs`]} right={[1, 2, 3, 4, 5]} min={520}
            rows={surgeTeams.map((t) => [t.team, t.surge.n, f1(t.surge.runs), t.surge.wkts.toFixed(2), t.surge.start, f1(t.surge.runsLast)])} />
        </div>
      </div>

      {/* Teams */}
      <H2 kicker={`Team by team · ${data.lastSeason}`}>Eight teams, four phases</H2>
      <div className="flex flex-wrap gap-2 mt-4">
        {data.teams.map((t) => (
          <button key={t.team} onClick={() => setTeam(t.team)}
            className={`display text-xs px-3 py-2 border ${t.team === team ? "bg-panel text-panel-ink border-acc" : "border-rule"}`}>{t.team}</button>))}
      </div>
      <section className="grid grid-cols-12 gap-x-4 md:gap-x-6 gap-y-6 mt-6">
        <div className="col-span-12 lg:col-span-7">
          <Stage id={`bbl-team-${T.team}`} dataThrough={meta.dataThrough} filename={`bbl-team-${T.team.toLowerCase().replace(/ /g, "-")}`}
            footer={{ source: "Cricsheet ball-by-ball", sample: `BBL ${data.lastSeason}, ${T.played} matches`, coverage: "BBL in the data" }}>
            <TeamCard t={T} season={data.lastSeason} league={data.leagueRpo} />
          </Stage>
        </div>
        <div className="col-span-12 lg:col-span-5 data-panel cut p-5">
          <div className="display text-sm" style={{ color: "var(--acc)" }}>{T.team}</div>
          <ul className="mt-3 space-y-2 text-[15px]">
            <li>{data.lastSeason}: won <span className="num">{T.won}</span> of {T.played}{T.champion ? ", champions" : ""}. Current run: {T.streak || "–"}.</li>
            <li>{SPAN}: batting first won {T.batFirst3[0]} of {T.batFirst3[1]} ({pct(...T.batFirst3)}%), chasing {T.chase3[0]} of {T.chase3[1]} ({pct(...T.chase3)}%).</li>
            <li>Home ({T.home}): won {T.homeRecord[0]} of {T.homeRecord[1]} there; first innings there average {f1(T.homeFirstInns)} ({T.homeMatches} matches, all teams); side batting first won {T.homeBatFirst[0]} of {T.homeBatFirst[1]}.</li>
            <li>Titles: {T.titles.length ? T.titles.join(", ") : "none"}.</li>
          </ul>
          <p className="text-xs mt-3 opacity-75">Home ground = the ground the team played at most (inferred). Streaks count BBL matches in the data.</p>
        </div>
      </section>

      {/* Players to watch */}
      <H2 kicker="Players to watch · Match Swingers on the BBL">Who swings BBL matches</H2>
      <p className="mt-3 max-w-3xl">
        Role-adjusted swing: wins added through the change in win chance on every ball, against players in the same role.
        Only players in confirmed BBL|16 squads are ranked (<a className="underline" href={data.squadsSource} target="_blank" rel="noreferrer">official squad lists</a>).
        "Clearly" only beyond the 95% margin.
      </p>
      <div className="flex gap-2 mt-4">
        {[SPAN, data.lastSeason].map((p) => (
          <button key={p} onClick={() => setPer(p)} className={`display text-xs px-3 py-2 border ${p === per ? "bg-panel text-panel-ink border-acc" : "border-rule"}`}>{p}</button>))}
      </div>
      <div className="grid grid-cols-12 gap-x-6">
        {["bat", "bowl"].map((role) => {
          const L = data.swing[`${per}|${role}`];
          return (
            <div key={role} className="col-span-12 md:col-span-6 mt-4">
              <h3 className="display text-sm text-steel">{role === "bat" ? "Batters" : "Bowlers"} · {L.n} ranked</h3>
              <Table head={["Player", "BBL|16", "Role", "M", "Swing (wins)", "Verdict"]} right={[3, 4]} min={540}
                rows={L.squad.map((x) => [x.name, x.bbl16, x.role, x.matches, `${sgn(x.adj)} ± ${x.margin.toFixed(2)}`,
                  <span className={`cov ${x.verdict.startsWith("clearly positive") ? "cov-clear" : x.verdict.startsWith("clearly") ? "cov-gap" : "cov-unchecked"}`}>{x.verdict}</span>])} />
              {L.out.length > 0 && <p className="text-sm text-steel mt-2">High on the list but {NOT}: {L.out.map((x) => `${x.name} (${x.teamThen})`).join(", ")}.</p>}
            </div>);
        })}
      </div>

      <div className="grid grid-cols-12 gap-x-6">
        <div className="col-span-12 md:col-span-6">
          <h3 className="display text-sm text-steel mt-10">Death bowlers · {SPAN} · 60+ death balls</h3>
          <Table head={["Bowler", "BBL|16", "Balls", "Econ", "Wkts/over", "Saved/over"]} right={[2, 3, 4, 5]} min={520}
            rows={data.death.map((r) => [r.name, <Squad s={r.bbl16} />, r.balls, r.econ.toFixed(2), r.wpo.toFixed(2), sgn(r.saved)])} />
          <p className="text-sm text-steel mt-2">Overs 17-20 outside the surge; league death economy {data.deathLeagueRpo}. 60 balls = 10 overs: small samples.</p>
        </div>
        <div className="col-span-12 md:col-span-6">
          <h3 className="display text-sm text-steel mt-10">Boundary denial · {SPAN}</h3>
          <Table head={["Bowler", "BBL|16", "Balls", "Boundary %", "Expected %", "Denied /100"]} right={[2, 3, 4, 5]} min={520}
            rows={data.denial.map((r) => [r.name, <Squad s={r.bbl16} />, r.balls, f1(r.pct), f1(r.expected), `${sgn(r.denied, 1)} ± ${f1(r.margin)}`])} />
          <p className="text-sm text-steel mt-2">Expected = league boundary rate in the phases each bowler bowled.</p>
        </div>
      </div>

      <h3 className="display text-sm text-steel mt-10">Overseas players: other T20 leagues (30+ balls faced or 60+ bowled)</h3>
      <Table head={["Player", "BBL|16", "Country", "Elsewhere"]} min={640}
        rows={data.overseas.map((o) => [o.name, <Squad s={o.bbl16} />, o.country,
          o.records.map((r) => r.kind === "bat" ? `${r.comp}: ${r.runs} off ${r.balls} (SR ${r.sr})` : `${r.comp}: ${r.wkts} wkts, econ ${r.econ} (${r.balls} balls)`).join(" · ")])} />

      {/* Derbies and unique stats */}
      <H2 kicker="Derbies and records">City rivalries</H2>
      <div className="grid grid-cols-12 gap-x-6 gap-y-6 mt-4">
        {data.derbies.map((d) => {
          const [a, b] = d.pair.split(" v ");
          return (
            <div key={d.pair} className="col-span-12 md:col-span-6 data-panel cut p-5">
              <div className="display text-sm" style={{ color: "var(--acc)" }}>{d.pair}</div>
              <div className="mt-2 text-lg"><span className="num">{d[a]}</span>–<span className="num">{d[b]}</span> in {d.matches} matches since {fmtDate(d.since)}{d.no_result ? `, ${d.no_result} no result` : ""}{d.finals ? ` (incl. ${d.finals} final${d.finals > 1 ? "s" : ""})` : ""}.</div>
              <div className="text-sm mt-1 opacity-80">Current run: {d.streak} · Highest: {d.highest}</div>
              <ul className="text-sm mt-2 opacity-80">{d.last5.map((x) => <li key={x}>{x}</li>)}</ul>
            </div>);
        })}
      </div>
      <h3 className="display text-sm text-steel mt-10">Grounds ({data.venues.length})</h3>
      <Table head={["Ground", "Matches", "Avg 1st inns", "Bat first won", "Highest", "Highest chase", "Lowest defended"]} right={[1, 2]} min={780}
        rows={data.venues.map((v) => [v.venue, v.matches, f1(v.avg_first_inns), `${v.bat_first_won} of ${v.results}`, v.highest, v.highest_chase, v.lowest_defended])} />

      {/* Match 1 at Chepauk */}
      <H2 kicker="Match 1 · first BBL match in India">Renegades v Scorchers at Chepauk</H2>
      <p className="mt-3 max-w-3xl">
        No BBL match in the data has been played outside Australia. The MA Chidambaram Stadium's men's T20 record comes from
        {" "}{C.ipl} IPL matches and {C.t20i} men's T20Is ({C.first}-{C.last.slice(0, 4)}), in standard T20 phases, not BBL ones.
        {" "}<Link className="underline font-semibold" to={`/packs/${m1}`}>Open the Match 1 notes pack →</Link>
      </p>
      <Table head={["", C.all.label, C.recent.label]} min={520}
        rows={[["Matches", C.all.matches, C.recent.matches], ["Avg first innings", f1(C.all.avg_first_inns), f1(C.recent.avg_first_inns)],
          ["Chasing side won", `${C.all.chasing_won} of ${C.all.results}`, `${C.recent.chasing_won} of ${C.recent.results}`],
          ["Spin share of balls", `${C.all.spin_share_balls}%`, `${C.recent.spin_share_balls}%`],
          ["Spin share of wickets", `${C.all.spin_share_wkts}%`, `${C.recent.spin_share_wkts}%`],
          ["Runs an over: PP / middle / death", `${C.all.rpo.powerplay} / ${C.all.rpo.middle} / ${C.all.rpo.death}`, `${C.recent.rpo.powerplay} / ${C.recent.rpo.middle} / ${C.recent.rpo.death}`]]} />
      <p className="text-sm text-steel mt-2">
        Bowler type known for {C.all.type_known_pct}% of balls overall and {C.recent.type_known_pct}% since 2023 <span className="cov cov-gap">may be incomplete</span>.
        {" "}Par for a first innings on recent form: about {Math.round(C.recent_par)} ({C.recent.matches} matches).
      </p>
      <h3 className="display text-sm text-steel mt-6">Renegades and Scorchers squad players at Chepauk (any T20 in the data)</h3>
      <Table head={["Player", "BBL|16", "M", "Batting", "Bowling"]} right={[2]} min={560}
        rows={C.players.map((r) => [r.name, r.team, r.matches, r.balls ? `${r.runs} off ${r.balls}${r.outs ? `, out ${r.outs}` : ""}` : "–",
          r.balls_bowled ? `${r.wkts} for ${r.runs_conceded} in ${Math.floor(r.balls_bowled / 6)}.${r.balls_bowled % 6} ov` : "–"])} />

      {/* Rules + coverage */}
      <H2 kicker="Method">Rules, sources and coverage</H2>
      <Table head={["Rule", "Status", "Source"]} min={600}
        rows={data.rules.map((r) => [r.rule, r.status, r.url ? <a className="underline" href={r.url} target="_blank" rel="noreferrer">cricket.com.au</a> : <span className="cov cov-unchecked">not found</span>])} />
      <h3 className="display text-sm text-steel mt-6">BBL matches in the data, by season</h3>
      <Table head={["Season", "Matches", "Finals", "First", "Last", "No result"]} right={[1, 2, 5]} min={520}
        rows={data.coverage.map((c) => [c.season, c.matches, c.finals, fmtDate(c.first), fmtDate(c.last), c.no_result])} />
      <p className="text-sm text-steel mt-3">
        Source: Cricsheet ball-by-ball, data through {fmtDate(data.dataThrough)}; Power Surge overs from Cricsheet's JSON powerplay
        records. Squads: cricket.com.au "Full squads" page. Full names from ESPNcricinfo and Wikipedia (sourced per player).
        Men's BBL only; nothing mixed with WBBL.
      </p>
    </div>
  );
}
