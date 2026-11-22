// WPL 2027 preview (/wpl). Data: wpl.json (scripts/export_wpl.py, from analysis/wpl_preview). Standard T20 phases.
// WPL and men's IPL are only ever shown side by side, never combined. Every number from the JSON.
import { useState } from "react";
import data from "../data/wpl.json";
import meta from "../data/meta.json";
import Stage from "../components/Stage.jsx";
import { PhaseGapCard, TeamCard } from "../components/graphics.jsx";
import { fmtDate } from "../lib/format.js";

const NOT = "not in a 2027 squad";
const pct = (a, b) => (b ? Math.round((100 * a) / b) : 0);
const f1 = (v) => (v == null ? "–" : v.toFixed(1));
const f2 = (v) => (v == null ? "–" : v.toFixed(2));
const sgn = (v, d = 2) => (v == null ? "–" : `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(d)}`);
const ov = (b) => `${Math.floor(b / 6)}.${b % 6}`;
const bat = (r, b, o) => (b ? `${r} off ${b}${o ? `, avg ${(r / o).toFixed(1)}` : ""} (SR ${((100 * r) / b).toFixed(1)})` : "–");
const bowl = (w, b, rc) => (b ? `${w} wkts in ${ov(b)} ov, econ ${((6 * rc) / b).toFixed(2)}` : "–");
const PH = [["powerplay", "Powerplay 1-6"], ["middle", "Middle 7-15"], ["death", "Death 16-20"]];

function Squad({ s }) {
  return s === NOT ? <span className="cov cov-unchecked">{NOT}</span> : <span>{s}</span>;
}

function Table({ head, rows, right = [], min = 560 }) {
  return (
    <div className="overflow-x-auto -mx-4 px-4 mt-3">
      <table className="w-full text-[15px]" style={{ minWidth: min }}>
        <thead><tr className="text-left text-steel">
          {head.map((h, i) => <th key={h + i} className={`display text-[11px] py-1 pr-3 ${right.includes(i) ? "text-right" : ""}`}>{h}</th>)}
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

function Verdict({ v }) {
  return <span className={`cov ${v.startsWith("clearly positive") ? "cov-clear" : v.startsWith("clearly") ? "cov-gap" : "cov-unchecked"}`}>{v}</span>;
}

function Tab({ on, onClick, children }) {
  return <button onClick={onClick} className={`display text-xs px-3 py-2 border ${on ? "bg-panel text-panel-ink border-acc" : "border-rule"}`}>{children}</button>;
}

export default function Wpl() {
  const G = data.gap, L = data.lastSeason;
  const g = Object.fromEntries(G.rows.map((r) => [r.phase, r]));
  const [team, setTeam] = useState(data.teams[0].team);
  const T = data.teams.find((t) => t.team === team);
  const [per, setPer] = useState(data.periods[0]);
  const m1 = data.season.match1;
  const dc = data.dc;
  const tz = data.toss;
  const trend = data.seasonTrend, t0 = trend[0], tN = trend[trend.length - 1];
  const fmtM = (d) => new Date(d + "T12:00:00").toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short", year: "numeric" });

  return (
    <div className="mx-auto max-w-[1200px] px-4 pt-10 pb-16">
      <div className="display text-sm text-live">WPL 2027 preview · Women's Premier League · data through {fmtDate(data.dataThrough)}</div>
      <h1 className="head text-[2.6rem] md:text-[4rem] mt-2 anim-rise">The gap closes at the death</h1>
      <p className="mt-4 text-lg max-w-3xl">
        In {L} the WPL scored <span className="num text-live font-semibold">{f2(g.powerplay.gap)}</span> runs an over fewer than the
        men's IPL in the powerplay, but only {f2(g.death.gap)} fewer at the death. Two competitions compared side by side, phase by
        phase; no number below mixes them.
      </p>

      {/* Lead */}
      <section className="grid grid-cols-12 gap-x-4 md:gap-x-6 gap-y-6 mt-10">
        <div className="col-span-12 lg:col-span-5">
          <div className="rule2 mb-4" />
          <div className="display text-sm text-live">WPL v men's IPL · {L} · standard T20 phases</div>
          <h2 className="head text-3xl md:text-5xl mt-2">
            Powerplay gap <span className="num text-live">{f2(g.powerplay.gap)}</span>, death gap {f2(g.death.gap)}
          </h2>
          <p className="mt-4 text-lg leading-relaxed">
            WPL {L}: {f2(g.powerplay.wpl)} an over in the powerplay, {f2(g.middle.wpl)} in the middle, {f2(g.death.wpl)} at the death
            {" "}({G.wplMatches} matches). Men's IPL {L}: {f2(g.powerplay.ipl)}, {f2(g.middle.ipl)}, {f2(g.death.ipl)} ({G.iplMatches} matches).
            {" "}Since {G.first.season} the powerplay gap has gone from {f2(G.first.pp)} to {f2(G.last.pp)}; the death gap from {f2(G.first.death)} to {f2(G.last.death)}.
          </p>
          <p className="text-sm text-steel mt-2">
            Balls per boundary at the death: WPL {f1(g.death.wplBpb)}, IPL {f1(g.death.iplBpb)}; in the powerplay {f1(g.powerplay.wplBpb)} v {f1(g.powerplay.iplBpb)}.
            Different players, grounds and rules (the IPL has the Impact Player), so this describes the two leagues, it doesn't rank players.
          </p>
        </div>
        <div className="col-span-12 lg:col-span-7 lg:pt-[23px]">
          <Stage id="wpl-gap" dataThrough={meta.dataThrough} filename="wpl-v-ipl-phase-gap"
            footer={{ source: "Cricsheet ball-by-ball", sample: `WPL ${L} ${G.wplMatches} matches · IPL ${L} ${G.iplMatches} matches`, coverage: "two competitions compared, not combined" }}>
            <PhaseGapCard x={G} />
          </Stage>
        </div>
      </section>
      <h3 className="display text-sm text-steel mt-8">Gap by season (IPL minus WPL, runs an over)</h3>
      <Table head={["Season", "Powerplay", "Middle", "Death"]} right={[1, 2, 3]} min={360}
        rows={G.bySeason.map((r) => [r.season, f2(r.pp), f2(r.middle), f2(r.death)])} />

      {/* Season 2027 */}
      <H2 kicker="Season 2027 · official announcements">Vadodara, then the Wankhede</H2>
      <section className="grid grid-cols-12 gap-x-4 md:gap-x-6 gap-y-6 mt-4">
        <div className="col-span-12 lg:col-span-7">
          <Table head={["", "WPL 2027", "Status", "Source"]} min={620}
            rows={data.season.rows.map((r) => [<span className="display text-xs">{r.item}</span>, r.value,
              r.status.startsWith("official") ? <span className="cov cov-clear">{r.status}</span> : <span className="cov cov-unchecked">{r.status}</span>,
              r.url ? <a className="underline" href={r.url} target="_blank" rel="noreferrer">wplt20.com</a> : "–"])} />
        </div>
        <div className="col-span-12 lg:col-span-5 data-panel cut p-5">
          <div className="display text-sm" style={{ color: "var(--acc)" }}>Match 1 · {fmtM(m1.date)} · {m1.time}</div>
          <div className="head text-2xl mt-2">{m1.team1} v {m1.team2}</div>
          <div className="mt-1">{m1.venue}</div>
          <ul className="mt-3 space-y-1 text-[15px]">
            <li>{L} final: {data.finalLast.winner} beat {data.finalLast.teams.find((t) => t !== data.finalLast.winner)} at {data.finalLast.venue}.</li>
            <li>At Kotambi Stadium ({data.vadodara.matches} WPL matches): {m1.team1} won {data.teams.find((t) => t.team === m1.team1).vadodara.join(" of ")}, {m1.team2} {data.teams.find((t) => t.team === m1.team2).vadodara.join(" of ")}.</li>
          </ul>
          <div className="mt-4 text-sm">
            Notes pack: <span className="cov cov-gap">draft</span> not published until checked (squads, captains, coverage audit and its top facts).
          </div>
          <a className="underline text-sm mt-2 inline-block" href={m1.url} target="_blank" rel="noreferrer">Fixture source (wplt20.com)</a>
        </div>
      </section>

      {/* Teams */}
      <H2 kicker={`Team by team · ${L}`}>Five teams, three phases</H2>
      <div className="flex flex-wrap gap-2 mt-4">
        {data.teams.map((t) => <Tab key={t.team} on={t.team === team} onClick={() => setTeam(t.team)}>{t.team}</Tab>)}
      </div>
      <section className="grid grid-cols-12 gap-x-4 md:gap-x-6 gap-y-6 mt-6">
        <div className="col-span-12 lg:col-span-7">
          <Stage id={`wpl-team-${T.team}`} dataThrough={meta.dataThrough} filename={`wpl-team-${T.team.toLowerCase().replace(/ /g, "-")}`}
            footer={{ source: "Cricsheet ball-by-ball", sample: `WPL ${L}, ${T.played} matches`, coverage: "every WPL match in the data" }}>
            <TeamCard t={T} season={L} league={data.leagueRpo} comp="WPL" P={PH}
              foot={<>{L}: batting first won {T.batFirst[0]} of {T.batFirst[1]} · chasing won {T.chase[0]} of {T.chase[1]} · finals: {T.finals}</>} />
          </Stage>
        </div>
        <div className="col-span-12 lg:col-span-5 data-panel cut p-5">
          <div className="display text-sm" style={{ color: "var(--acc)" }}>{T.team}</div>
          <ul className="mt-3 space-y-2 text-[15px]">
            <li>{L}: won <span className="num">{T.won}</span> of {T.played}{T.champion ? ", champions" : ""}. Current run: {T.current}; longest winning run {T.longestWin}.</li>
            <li>All seasons: batting first won {T.batFirstAll[0]} of {T.batFirstAll[1]} ({pct(...T.batFirstAll)}%), chasing {T.chaseAll[0]} of {T.chaseAll[1]} ({pct(...T.chaseAll)}%).</li>
            <li>{L} by ground: {T.venues.map((v) => `${v.venue} ${v.rec[0]} of ${v.rec[1]}`).join("; ")}.</li>
            <li>Titles: {T.titles.length ? T.titles.join(", ") : "none"} · finals: {T.finals}.</li>
            <li>2027 squad: {T.squad} players, {T.overseas} overseas; {T.kept} of the {T.usedLast} who played in {L} are still there.</li>
          </ul>
          <p className="text-xs mt-3 opacity-75">The WPL has no home grounds: each season is played in one or two host cities, so records are by ground.</p>
        </div>
      </section>

      <div className="data-panel cut p-5 mt-8">
        <div className="display text-sm" style={{ color: "var(--acc)" }}>Storyline · Delhi Capitals</div>
        <div className="head text-2xl md:text-3xl mt-1">{dc.finals} finals, no title</div>
        <p className="mt-2 text-[15px]">
          Delhi Capitals reached the final in {dc.finals} of {dc.seasons} seasons and lost every one: {dc.lost.map((f) => `${f.season} to ${f.to}`).join(", ")}.
        </p>
      </div>
      <Table head={["Season", "Final", "Winner", "Ground"]} min={620}
        rows={data.finals.map((f) => [f.season, f.teams.join(" v "), f.winner, f.venue])} />

      {/* Players */}
      <H2 kicker="Players to watch · Match Swingers on the WPL">Who swings WPL matches</H2>
      <p className="mt-3 max-w-3xl">
        Role-adjusted swing: wins added through the change in win chance on every ball, against players in the same role.
        <span className="cov cov-gap ml-2">indicative</span> The WPL has {data.seasons.length} seasons of {data.coverage[0].matches} matches, so margins are wide.
        "Clearly" only beyond the 95% margin. 2027 squads from the <a className="underline" href={data.season.links.find((l) => l.label === "squads").url} target="_blank" rel="noreferrer">official squad list</a>.
      </p>
      <div className="flex gap-2 mt-4">
        {data.periods.map((p) => <Tab key={p} on={p === per} onClick={() => setPer(p)}>{p}</Tab>)}
      </div>
      <div className="grid grid-cols-12 gap-x-6">
        {["bat", "bowl"].map((role) => {
          const S = data.swing[`${per}|${role}`];
          return (
            <div key={role} className="col-span-12 md:col-span-6 mt-4">
              <h3 className="display text-sm text-steel">{role === "bat" ? "Batters" : "Bowlers"} · {S.n} ranked ({S.min}+ matches)</h3>
              <Table head={["Player", "2027 squad", "Role", "M", "Swing (wins)", "Verdict"]} right={[3, 4]} min={560}
                rows={S.rows.map((x) => [x.name, <Squad s={x.squad} />, x.role, x.matches, `${sgn(x.adj)} ± ${f2(x.margin)}`, <Verdict v={x.verdict} />])} />
            </div>);
        })}
      </div>

      <div className="grid grid-cols-12 gap-x-6">
        <div className="col-span-12 md:col-span-6">
          <h3 className="display text-sm text-steel mt-10">Death bowlers · {data.span} · 60+ death balls</h3>
          <Table head={["Bowler", "2027 squad", "Balls", "Econ", "Wkts/over", "Saved/over"]} right={[2, 3, 4, 5]} min={540}
            rows={data.death.map((r) => [r.name, <Squad s={r.squad} />, r.balls, f2(r.econ), f2(r.wpo), sgn(r.saved)])} />
          <p className="text-sm text-steel mt-2">Overs 16-20; league death economy {data.deathLeagueRpo}. 60 balls = 10 overs: small samples.</p>
        </div>
        <div className="col-span-12 md:col-span-6">
          <h3 className="display text-sm text-steel mt-10">Boundary denial · {data.span}</h3>
          <Table head={["Bowler", "2027 squad", "Balls", "Boundary %", "Expected %", "Denied /100"]} right={[2, 3, 4, 5]} min={560}
            rows={data.denial.map((r) => [r.name, <Squad s={r.squad} />, r.balls, f1(r.pct), f1(r.expected),
              <span>{sgn(r.denied, 1)} ± {f1(r.margin)}{r.clear ? <span className="cov cov-clear ml-1">clearly</span> : null}</span>])} />
          <p className="text-sm text-steel mt-2">Expected = WPL boundary rate in the phases each bowler bowled. "Clearly" = beyond the 95% margin.</p>
        </div>
      </div>

      <h3 className="display text-sm text-steel mt-10">Overseas players elsewhere since 2024 (WBBL, The Hundred, women's T20Is; 30+ balls faced or 60+ bowled)</h3>
      <Table head={["Player", "2027 squad", "Country", "Record"]} min={720}
        rows={data.overseas.map((o) => [o.name, o.squad, o.country,
          o.records.map((r) => [r.bf ? `${r.comp}: ${bat(r.runs, r.bf, r.outs)}` : null, r.bb ? `${r.comp}: ${r.wkts} wkts, econ ${f2(r.econ)} (${r.bb} balls)` : null].filter(Boolean).join(" · ")).join(" · ")])} />
      <p className="text-sm text-steel mt-2">Each competition shown on its own; nothing is added across them. The Hundred's sets are counted as balls.</p>

      <div className="grid grid-cols-12 gap-x-6">
        <div className="col-span-12 lg:col-span-6">
          <h3 className="display text-sm text-steel mt-10">Newly capped Indians: WPL v India T20Is ({data.newCaps.length}) <span className="cov cov-gap ml-1">may be incomplete</span></h3>
          <Table head={["Player", "2027 squad", "First India game", "WPL", "India T20Is"]} min={720}
            rows={data.newCaps.map((r) => [r.name, r.squad, fmtDate(r.first), `${r.wplM} M · ${[r.wpl.bf ? bat(r.wpl.runs, r.wpl.bf, r.wpl.outs) : null, r.wpl.bb ? bowl(r.wpl.wkts, r.wpl.bb, r.wpl.rc) : null].filter(Boolean).join(" · ") || "–"}`,
              [r.t20i.bf ? bat(r.t20i.runs, r.t20i.bf, r.t20i.outs) : null, r.t20i.bb ? bowl(r.t20i.wkts, r.t20i.bb, r.t20i.rc) : null].filter(Boolean).join(" · ") || "–"])} />
          <p className="text-sm text-steel mt-2">First India match in the data from 2025 on (any format). Cricsheet can miss matches, so a first cap may be earlier.</p>
        </div>
        <div className="col-span-12 lg:col-span-6">
          <h3 className="display text-sm text-steel mt-10">Uncapped Indians in 2027 squads with WPL games ({data.uncapped.length}) <span className="cov cov-unchecked ml-1">not checked</span></h3>
          <Table head={["Player", "2027 squad", "M", "Batting", "Bowling", "Swing"]} right={[2]} min={640}
            rows={data.uncapped.map((r) => [r.name, r.squad, r.matches, r.bf ? bat(r.runs, r.bf, r.outs) : "–", r.bb ? `${r.wkts} wkts in ${ov(r.bb)} ov, econ ${f2(r.econ)}` : "–",
              r.swingBat != null ? `bat ${sgn(r.swingBat)}` : r.swingBowl != null ? `bowl ${sgn(r.swingBowl)}` : "–"])} />
          <p className="text-sm text-steel mt-2">Uncapped = no India international in the data. Domestic records are not in Cricsheet, so they are not shown. Tiny samples: read as notes, not ratings.</p>
        </div>
      </div>

      {/* Unique stats */}
      <H2 kicker="Unique stats · WPL 2023 on">Records, streaks and rivalries</H2>
      <div className="grid grid-cols-12 gap-4 mt-4">
        {[["Only hundred", data.records.hundreds[0]], ["Highest chase", data.records.highest_chases[0]], ["Highest total", data.records.highest_totals[0]],
          ["Lowest total defended", data.records.lowest_defended[0]], ["Best bowling", data.bestBowling],
          ["Most one-sided rivalry", data.rivalry]].map(([k, v]) => (
          <div key={k} className="col-span-12 sm:col-span-6 lg:col-span-4 data-panel cut p-4">
            <div className="display text-xs" style={{ color: "var(--acc)" }}>{k}</div>
            <div className="mt-1 text-[15px]">{v}</div>
          </div>))}
      </div>
      <p className="text-sm text-steel mt-3">
        {data.records.hundreds.length === 1 ? "One WPL hundred" : `${data.records.hundreds.length} WPL hundreds`} and {data.records.fivefors.length} five-wicket hauls in the data.
        Streaks and records count WPL matches in the data: {data.coverage.map((c) => `${c.matches} in ${c.season}`).join(", ")}.
      </p>
      <h3 className="display text-sm text-steel mt-8">Head to head (all WPL matches)</h3>
      <Table head={["Pair", "M", "Record", "Current run", "Last meeting"]} right={[1]} min={720}
        rows={data.h2h.map((h) => { const [a, b] = h.pair.split(" v "); return [h.pair, h.matches, `${h[a]}-${h[b]}${h.nr ? `, ${h.nr} NR` : ""}`, h.streak, h.last]; })} />
      <h3 className="display text-sm text-steel mt-8">Grounds ({data.venues.length})</h3>
      <Table head={["Ground", "Seasons", "M", "Avg 1st inns", "Bat first won", "Highest"]} right={[2, 3, 5]} min={720}
        rows={data.venues.map((v) => [v.venue, v.seasons, v.matches, f1(v.firstInns), `${v.batFirstWon} of ${v.results}`, v.highest])} />

      {/* Trends */}
      <H2 kicker="Trends · season by season">Scoring up, and the toss says bowl</H2>
      <p className="mt-3 max-w-3xl">
        First-innings scores averaged {f1(t0.firstInns)} in {t0.season} and {f1(tN.firstInns)} in {tN.season}.
        Toss winners chose to bowl {tz.field_first} times in {tz.matches} matches with a result and won {tz.won_after_fielding}
        {" "}({pct(tz.won_after_fielding, tz.field_first)}%); choosing to bat, they won {tz.won_after_batting} of {tz.bat_n}.
      </p>
      <div className="data-panel cut p-5 mt-6">
        {trend.map((s) => (
          <div key={s.season} className="grid grid-cols-12 items-center gap-3 py-1.5">
            <div className="col-span-2 sm:col-span-1 num">{s.season}</div>
            <div className="col-span-7 sm:col-span-9"><div className="bar" style={{ width: `${(s.firstInns / Math.max(...trend.map((x) => x.firstInns))) * 100}%`, height: 14, background: s === tN ? "var(--acc)" : "var(--steel, #8b93a7)" }} /></div>
            <div className="col-span-3 sm:col-span-2 num text-right">{f1(s.firstInns)}</div>
          </div>))}
        <div className="text-xs mt-2 opacity-75">Average first-innings score by season, all completed first innings.</div>
      </div>
      <Table head={["Season", "M", "Avg 1st inns", "Runs/over", "Sixes/match", "180+ scores", "Chasing won", "Toss: chose bowl", "Toss winner won"]} right={[1, 2, 3, 4, 5]} min={820}
        rows={trend.map((s) => [s.season, s.matches, f1(s.firstInns), f2(s.rpo), f1(s.sixes), s.s180, `${s.chasingWon} of ${s.results}`, `${s.tossBowl} of ${s.matches}`, `${s.tossWon} of ${s.results}`])} />

      {/* Method */}
      <H2 kicker="Method">Sources and coverage</H2>
      <h3 className="display text-sm text-steel mt-4">WPL matches in the data, by season</h3>
      <Table head={["Season", "Matches", "Playoffs", "First", "Last", "No result"]} right={[1, 2, 5]} min={520}
        rows={data.coverage.map((c) => [c.season, c.matches, c.playoffs, fmtDate(c.first), fmtDate(c.last), c.nr])} />
      <p className="text-sm text-steel mt-3">
        Source: Cricsheet ball-by-ball, data through {fmtDate(data.dataThrough)}. Standard T20 phases (1-6, 7-15, 16-20). Women's
        numbers only, except the lead, which puts the men's IPL beside the WPL and never adds them. Squads: official TATA WPL 2027 list
        ({data.squads.linked_wpl_players} of {data.squads.players} players linked to someone in the data; {data.squads.no_wpl_match_in_data.length} have no WPL match yet).
        Full names from the official squad list and ESPNcricinfo profiles, sourced per player.
      </p>
    </div>
  );
}
