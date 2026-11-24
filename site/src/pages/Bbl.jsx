// BBL|16 season hub (/bbl). Data: bbl.json (scripts/export_bbl.py, from analysis/bbl_preview + scripts/hub_common.py).
// BBL phases: powerplay 1-4, Power Surge (two overs the batting side calls), middle, death 17-20. Every number from the JSON.
import { useState } from "react";
import { Link } from "react-router-dom";
import data from "../data/bbl.json";
import meta from "../data/meta.json";
import Stage from "../components/Stage.jsx";
import { PowerSurgeCard, TeamCard } from "../components/graphics.jsx";
import { Btn, cardNums, f1, f2, Fixtures, GraphicToggle, Hero, KeyPlayers, Method, More, PhaseBars, PlayerCard, SectionHead, sgn, StatStrip,
  Stripe, SubNav, Table, TypeNote, VenueCard, pct } from "../components/hub.jsx";
import { fmtDate } from "../lib/format.js";
import { HubTemplate, useHub } from "./Hub.jsx";

const C = data.colours;
const NOT = "not in a current squad";
const SPAN = data.span;
const PH = [["powerplay", "Powerplay 1-4"], ["surge", "Power Surge"], ["middle", "Middle"], ["death", "Death 17-20"]];
const FOOT = (sample, coverage) => ({ source: "Cricsheet ball-by-ball", sample, coverage, dataThrough: meta.dataThrough });

function Teams() {
  const [team, setTeam] = useState(data.teams[0].team);
  const T = data.teams.find((t) => t.team === team);
  const c = C[T.team];
  const squad = data.squads[T.team] || [];
  return (
    <>
      <SectionHead id="teams" kicker={`Teams · ${data.lastSeason}`} title="Eight teams, four phases">Pick a team: last season, phase numbers against the league, and four players to watch.</SectionHead>
      <div className="flex flex-wrap gap-2 mt-4" role="group" aria-label="Team">
        {data.teams.map((t) => (
          <button key={t.team} aria-pressed={t.team === team} onClick={() => setTeam(t.team)}
            className={`flex items-stretch gap-2 border px-2.5 py-1.5 display text-[12px] ${t.team === team ? "border-acc bg-panel text-panel-ink" : "border-rule"}`}>
            <Stripe c={C[t.team]} w={4} />{t.team}
          </button>))}
      </div>
      <div className="flex mt-6">
        <Stripe c={c} w={8} />
        <div className="flex-1 pl-4 md:pl-6 min-w-0">
          <h3 className="head text-2xl md:text-3xl">{T.team}</h3>
          <p className="mt-1 text-[16px]">{data.lastSeason}: won <span className="num">{T.won}</span> of {T.played}{T.champion ? ", champions" : ""}. Current run: {T.streak}. Titles: {T.titles.length}.</p>
          <div className="grid grid-cols-12 gap-x-6 gap-y-6 mt-5">
            <div className="col-span-12 md:col-span-5">
              <div className="display text-[12px] text-steel">Phase numbers v league · {data.lastSeason}</div>
              <div className="mt-3"><PhaseBars phases={T.phases} league={data.leagueRpo} labels={PH.filter(([k]) => data.leagueRpo[k] != null)} /></div>
            </div>
            <div className="col-span-12 md:col-span-7">
              <div className="display text-[12px] text-steel">Key players in the BBL|16 squad · {SPAN}</div>
              <div className="mt-3"><KeyPlayers list={data.keyPlayers[T.team] || []} c={c} /></div>
            </div>
          </div>
          <More label={`More: records and full BBL|16 squad (${squad.length})`}>
            <ul className="text-[14px] space-y-1">
              <li>{SPAN}: batting first won {T.batFirst3[0]} of {T.batFirst3[1]} ({pct(...T.batFirst3)}%), chasing {T.chase3[0]} of {T.chase3[1]} ({pct(...T.chase3)}%).</li>
              <li>Home ({T.home}, inferred = most played): won {T.homeRecord[0]} of {T.homeRecord[1]}; first innings there average {f1(T.homeFirstInns)} ({T.homeMatches} matches, all teams).</li>
              {T.surge ? <li>Power Surge since 2020/21: {f1(T.surge.runs)} runs from the two overs on average ({T.surge.n} innings), median start over {T.surge.start}.</li> : null}
              <li>Titles: {T.titles.join(", ") || "none"}.</li>
            </ul>
            <p className="mt-2 text-[14px]">{squad.join(" · ")}</p>
            <p className="mt-1 text-[12px] text-steel">Squad: <a className="underline" href={data.squadsSource} target="_blank" rel="noreferrer">cricket.com.au</a>. Key players: two batters and two bowlers by role-adjusted swing, else by runs or wickets.</p>
          </More>
          <GraphicToggle id={`bbl-team-${T.team}`} filename={`bbl-team-${T.team.toLowerCase().replace(/ /g, "-")}`} footer={FOOT(`BBL ${data.lastSeason}, ${T.played} matches`, "BBL in the data")}>
            <TeamCard t={T} season={data.lastSeason} league={data.leagueRpo} />
          </GraphicToggle>
        </div>
      </div>
    </>
  );
}

const TABS = [["bat", "Batters"], ["bowl", "Bowlers"], ["death", "Death bowlers"], ["denial", "Boundary denial"]];

function Players() {
  const [tab, setTab] = useState("bat");
  const [per, setPer] = useState(SPAN);
  let cards = [], head = [], rows = [], note = "";
  if (tab === "bat" || tab === "bowl") {
    const L = data.swing[`${per}|${tab}`];
    cards = L.squad.map((x) => ({ name: x.name, team: x.bbl16, role: x.role, nums: cardNums(tab, x.nums, [sgn(x.adj), `swing ± ${f2(x.margin)}`]), verdict: x.verdict }));
    head = ["Player", "BBL|16", "Role", "M", "Swing (wins)", "Verdict"];
    rows = L.squad.map((x) => [x.name, x.bbl16, x.role, x.matches, `${sgn(x.adj)} ± ${f2(x.margin)}`, x.verdict]);
    note = `${L.n} ranked. Runs, SR, wickets and economy are for ${SPAN}.${L.out.length ? ` High on the list but ${NOT}: ${L.out.map((x) => `${x.name} (${x.teamThen})`).join(", ")}.` : ""}`;
  } else if (tab === "death") {
    cards = data.death.map((r) => ({ name: r.name, team: r.bbl16, role: `${r.balls} death balls`, nums: cardNums("bowl", r.nums, [sgn(r.saved), "saved/over at death"]) }));
    head = ["Bowler", "BBL|16", "Balls", "Econ", "Wkts/over", "Saved/over"];
    rows = data.death.map((r) => [r.name, r.bbl16, r.balls, f2(r.econ), f2(r.wpo), sgn(r.saved)]);
    note = `Overs 17-20 outside the surge, ${SPAN}, 60+ death balls; league death economy ${data.deathLeagueRpo}. 60 balls = 10 overs: small samples.`;
  } else {
    cards = data.denial.map((r) => ({ name: r.name, team: r.bbl16, role: `${r.balls} balls`, nums: cardNums("bowl", r.nums, [sgn(r.denied, 1), `denied/100 ± ${f1(r.margin)}`]),
      verdict: r.denied > r.margin ? "clearly positive" : "within margin" }));
    head = ["Bowler", "BBL|16", "Balls", "Boundary %", "Expected %", "Denied /100"];
    rows = data.denial.map((r) => [r.name, r.bbl16, r.balls, f1(r.pct), f1(r.expected), `${sgn(r.denied, 1)} ± ${f1(r.margin)}`]);
    note = "Expected = league boundary rate in the phases each bowler bowled.";
  }
  return (
    <>
      <SectionHead id="players" kicker="Players · Match Swingers on the BBL" title="Who swings BBL matches">Current BBL|16 squads only. "Clearly" only beyond the 95% margin.</SectionHead>
      <div className="flex flex-wrap gap-2 mt-4">
        {TABS.map(([k, l]) => <Btn key={k} on={tab === k} onClick={() => setTab(k)}>{l}</Btn>)}
        {(tab === "bat" || tab === "bowl") && <span className="ml-auto flex gap-2">{[SPAN, data.lastSeason].map((p) => <Btn key={p} on={per === p} onClick={() => setPer(p)}>{p}</Btn>)}</span>}
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 mt-4">
        {cards.slice(0, 8).map((x) => <PlayerCard key={x.name} {...x} c={C[x.team]} />)}
      </div>
      <p className="text-[13px] text-steel mt-2">{note}</p>
      <More label={`See all (${rows.length})`}><Table head={head} rows={rows} min={560} /></More>
      <More label={`Overseas players in other T20 leagues (${data.overseas.length})`}>
        <Table head={["Player", "BBL|16", "Country", "Elsewhere (30+ balls faced or 60+ bowled)"]} min={640}
          rows={data.overseas.map((o) => [o.name, o.bbl16, o.country,
            o.records.map((r) => r.kind === "bat" ? `${r.comp}: ${r.runs} off ${r.balls} (SR ${r.sr})` : `${r.comp}: ${r.wkts} wkts, econ ${r.econ} (${r.balls} balls)`).join(" · ")])} />
      </More>
    </>
  );
}

function Venues() {
  const ch = data.chepauk;
  const chCard = { venue: "MA Chidambaram Stadium, Chennai", label: "Match 1 ground · men's T20 (IPL + T20Is)", matches: ch.all.matches, par: ch.all.avg_first_inns,
    batFirstWon: ch.all.results - ch.all.chasing_won, chaseWon: ch.all.chasing_won, results: ch.all.results, spinPct: ch.all.spin_share_balls, typeKnownPct: ch.all.type_known_pct };
  return (
    <>
      <SectionHead id="venues" kicker={`Venues · BBL ${SPAN}`} title="Where the runs are">The BBL|16 grounds; Chepauk uses men's IPL and T20I matches, as no BBL game has been played there.</SectionHead>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mt-4">
        <VenueCard v={chCard} tag={<span className="cov cov-gap">not BBL: IPL + T20Is, {ch.first}-{ch.last.slice(0, 4)}</span>}
          extra={<>Recent par about {Math.round(ch.recent_par)} ({ch.recent.matches} matches since 2023). <Link className="underline" to={`/matches/upcoming/${data.match1}`}>Match 1 pack →</Link></>} />
        {data.venueCards.filter((v) => v.host).map((v) => <VenueCard key={v.venue} v={v} />)}
      </div>
      {data.noCard?.length ? <p className="text-[13px] mt-3">Also hosting BBL|16: {data.noCard.join(", ")}, with no BBL match in {SPAN} in the data, so no card.</p> : null}
      <TypeNote />
      <More label={`More: other BBL grounds in ${SPAN} (${data.venueCards.filter((v) => !v.host).length})`}>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">{data.venueCards.filter((v) => !v.host).map((v) => <VenueCard key={v.venue} v={v} />)}</div>
      </More>
      <More label="More: Chepauk in detail, and squad players there">
        <Table head={["", ch.all.label, ch.recent.label]} min={520}
          rows={[["Matches", ch.all.matches, ch.recent.matches], ["Avg first innings", f1(ch.all.avg_first_inns), f1(ch.recent.avg_first_inns)],
            ["Chasing side won", `${ch.all.chasing_won} of ${ch.all.results}`, `${ch.recent.chasing_won} of ${ch.recent.results}`],
            ["Spin share of balls", `${ch.all.spin_share_balls}%`, `${ch.recent.spin_share_balls}%`], ["Spin share of wickets", `${ch.all.spin_share_wkts}%`, `${ch.recent.spin_share_wkts}%`],
            ["Runs an over: PP / middle / death", `${ch.all.rpo.powerplay} / ${ch.all.rpo.middle} / ${ch.all.rpo.death}`, `${ch.recent.rpo.powerplay} / ${ch.recent.rpo.middle} / ${ch.recent.rpo.death}`]]} />
        <p className="text-[12px] text-steel mt-1">Standard T20 phases (not BBL ones). Bowler type known for {ch.all.type_known_pct}% of balls.</p>
        <Table head={["Renegades / Scorchers player", "BBL|16", "M", "Batting", "Bowling"]} right={[2]} min={560}
          rows={ch.players.map((r) => [r.name, r.team, r.matches, r.balls ? `${r.runs} off ${r.balls}${r.outs ? `, out ${r.outs}` : ""}` : "–",
            r.balls_bowled ? `${r.wkts} for ${r.runs_conceded} in ${Math.floor(r.balls_bowled / 6)}.${r.balls_bowled % 6} ov` : "–"])} />
      </More>
      <More label={`More: every BBL ground in the data (${data.venues.length})`}>
        <Table head={["Ground", "Matches", "Avg 1st inns", "Bat first won", "Highest", "Highest chase", "Lowest defended"]} right={[1, 2]} min={780}
          rows={data.venues.map((v) => [v.venue, v.matches, f1(v.avg_first_inns), `${v.bat_first_won} of ${v.results}`, v.highest, v.highest_chase, v.lowest_defended])} />
      </More>
    </>
  );
}

function Stats() {
  const S = data.surge;
  const w = Object.fromEntries(S.window.map((r) => [r.rel, r]));
  const surgeTeams = [...data.teams].filter((t) => t.surge).sort((a, b) => b.surge.runs - a.surge.runs);
  const most = [...data.teams].sort((a, b) => b.titles.length - a.titles.length)[0];
  const run = [...data.teams].filter((t) => /win/.test(t.streak || "")).sort((a, b) => parseInt(b.streak) - parseInt(a.streak))[0];
  return (
    <>
      <SectionHead id="stats" kicker={`Stats · Power Surge · ${S.innings} complete surges since 2020/21`} title={`The surge adds ${f1(w[0].runs - w[-1].runs)} runs an over, and costs wickets`}>
        Wickets go from {f2(w[-1].wkts)} an over before the surge to {f2(w[0].wkts)} in its first over.
      </SectionHead>
      <div className="mt-4 max-w-[860px]">
        <Stage id="bbl-surge" dataThrough={meta.dataThrough} filename="bbl-power-surge"
          footer={{ source: "Cricsheet ball-by-ball + powerplay records", sample: `BBL 2020/21-${data.lastSeason}, ${S.innings} surges`, coverage: "BBL in the data; surge overs from Cricsheet JSON" }}>
          <PowerSurgeCard x={S} seasons={`2020/21-${data.lastSeason}`} />
        </Stage>
      </div>
      <More label="More: when the surge was taken, by team, by innings">
        <p className="text-[14px]">First-innings surges went at {S.byInnings["1"].rpo} an over ({S.byInnings["1"].n} innings, median start over {S.byInnings["1"].start}); chases at {S.byInnings["2"].rpo} ({S.byInnings["2"].n}, over {S.byInnings["2"].start}). No surge recorded in {S.unrecordedPct}% of innings.</p>
        <Table head={["Surge started", "Innings", "Surge runs an over", "Wickets in surge", "Score at 10", "Runs from over 11"]} right={[1, 2, 3, 4, 5]} min={560}
          rows={S.timing.map((r) => [r.when, r.innings, f2(r.rpo), f2(r.wkts), f1(r.at10), f1(r.from11)])} />
        <p className="text-[12px] text-steel mt-1">Start overs: {Object.entries(S.starts).map(([o, n]) => `${o}: ${n}`).join(" · ")}. Timing is the teams' choice: this describes, it doesn't say when to take it.</p>
        <Table head={["Team", "Innings", "Runs", "Wickets", "Median start", `${data.lastSeason} runs`]} right={[1, 2, 3, 4, 5]} min={520}
          rows={surgeTeams.map((t) => [t.team, t.surge.n, f1(t.surge.runs), f2(t.surge.wkts), t.surge.start, f1(t.surge.runsLast)])} />
      </More>
      <h3 className="display text-sm text-steel mt-10">Derbies</h3>
      <div className="grid grid-cols-12 gap-4 mt-3">
        {data.derbies.map((d) => {
          const [a, b] = d.pair.split(" v ");
          return (
            <div key={d.pair} className="col-span-12 md:col-span-6 data-panel cut p-5">
              <div className="flex flex-wrap gap-3"><span style={{ color: "var(--acc)" }}><TeamChip2 t={a} /></span><span className="opacity-60 text-[12px]">v</span><TeamChip2 t={b} /></div>
              <div className="mt-2 text-lg"><span className="num">{d[a]}</span>–<span className="num">{d[b]}</span> in {d.matches} matches since {fmtDate(d.since)}{d.no_result ? `, ${d.no_result} no result` : ""}{d.finals ? ` (incl. ${d.finals} final${d.finals > 1 ? "s" : ""})` : ""}.</div>
              <div className="text-sm mt-1 opacity-80">Current run: {d.streak} · Highest: {d.highest}</div>
              <More label="Last five"><ul className="text-sm opacity-80">{d.last5.map((x) => <li key={x}>{x}</li>)}</ul></More>
            </div>);
        })}
      </div>
      <h3 className="display text-sm text-steel mt-10">Unique stats</h3>
      <StatStrip items={[["Champions " + data.lastSeason, data.champion.team], ["Most titles", `${most.team}: ${most.titles.length}`],
        ["Longest current winning run", run ? `${run.team}: ${run.streak}` : "–"],
        ["Biggest surge, by team", `${surgeTeams[0].team}: ${f1(surgeTeams[0].surge.runs)} runs from the two overs (${surgeTeams[0].surge.n} innings)`],
        ["Highest BBL total in the data", [...data.venues].map((v) => v.highest).sort((x, y) => parseInt(y) - parseInt(x))[0]],
        ["First BBL match in India", `${data.fixtures[0].team1} v ${data.fixtures[0].team2}, ${fmtDate(data.fixtures[0].date)}`]]} />
    </>
  );
}

function TeamChip2({ t }) {
  return <span className="inline-flex items-stretch gap-1.5 display text-[12px]"><Stripe c={C[t]} w={4} />{t}</span>;
}

export default function Bbl() {
  const [h] = useHub("bbl");
  const w = Object.fromEntries(data.surge.window.map((r) => [r.rel, r]));
  const m1 = data.fixtures[0];
  if (!h) return <div className="mx-auto max-w-[1200px] px-4 pt-12 display text-sm text-steel" role="status">Loading…</div>;
  // An instance of the shared hub template (pages/Hub.jsx): hero and sections below are this league's own; Fixtures and Results come from the template.
  return (
    <HubTemplate h={h}
      hero={
      <Hero kicker={`BBL|16 · Big Bash League 2026-27 · data through ${fmtDate(data.dataThrough)}`} title="The Big Bash, by the numbers"
        sub={`Eight teams, ${data.fixtures.length} confirmed fixtures, and the first BBL match played in India.`} match1={m1} colours={C}
        story={{ kicker: `Headline · Power Surge · ${data.surge.innings} surges since 2020/21`, big: `${w[-1].runs.toFixed(1)} → ${w[0].runs.toFixed(1)}`,
          line: `runs an over into the first surge over; wickets ${f2(w[-1].wkts)} → ${f2(w[0].wkts)}`, sample: `${w[0].overs} first surge overs · BBL in the data` }}
        links={[{ label: "Teams", to: "#teams" }, { label: "Players", to: "#players" }, { label: "Match 1 pack", to: `/matches/upcoming/${data.match1}` }, { label: "Fixtures", to: "#fixtures" }]} />
      }
      slots={{
        teams: <Teams />, players: <Players />, venues: <Venues />,
        stats: <><Stats /></>,
        method: (
      <Method>
        <Table head={["Rule", "Status", "Source"]} min={600}
          rows={data.rules.map((r) => [r.rule, r.status, r.url ? <a className="underline" href={r.url} target="_blank" rel="noreferrer">cricket.com.au</a> : <span className="cov cov-unchecked">not found</span>])} />
        <Table head={["Season", "Matches", "Finals", "First", "Last", "No result"]} right={[1, 2, 5]} min={520}
          rows={data.coverage.map((c) => [c.season, c.matches, c.finals, fmtDate(c.first), fmtDate(c.last), c.no_result])} />
        <p className="text-sm text-steel mt-3">Cricsheet ball-by-ball, data through {fmtDate(data.dataThrough)}; Power Surge overs from Cricsheet's JSON powerplay records.
          Squads: cricket.com.au. Full names from ESPNcricinfo and Wikipedia, sourced per player. Men's BBL only; nothing mixed with the WBBL.
          Team colours are used only as stripes and chips.</p>
      </Method>
        ),
      }} />
  );
}
