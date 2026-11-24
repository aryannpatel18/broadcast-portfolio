// WPL 2027 season hub (/wpl). Data: wpl.json (scripts/export_wpl.py, from analysis/wpl_preview + scripts/hub_common.py).
// Standard T20 phases. WPL and men's IPL are only ever shown side by side, never combined. Every number from the JSON.
import { useState } from "react";
import { Link } from "react-router-dom";
import data from "../data/wpl.json";
import meta from "../data/meta.json";
import Stage from "../components/Stage.jsx";
import { PhaseGapCard, TeamCard } from "../components/graphics.jsx";
import { Btn, cardNums, f1, f2, Fixtures, GraphicToggle, Hero, KeyPlayers, Method, More, PhaseBars, PlayerCard, SectionHead, sgn, StatStrip,
  Stripe, SubNav, Table, TypeNote, VenueCard, pct } from "../components/hub.jsx";
import { fmtDate } from "../lib/format.js";
import { HubTemplate, useHub } from "./Hub.jsx";

const C = data.colours;
const L = data.lastSeason;
const PH = [["powerplay", "Powerplay 1-6"], ["middle", "Middle 7-15"], ["death", "Death 16-20"]];
const FOOT = (sample, coverage) => ({ source: "Cricsheet ball-by-ball", sample, coverage, dataThrough: meta.dataThrough });
const bat = (r, b, o) => (b ? `${r} off ${b}${o ? `, avg ${(r / o).toFixed(1)}` : ""} (SR ${((100 * r) / b).toFixed(1)})` : "–");
const ov = (b) => `${Math.floor(b / 6)}.${b % 6}`;
const bowl = (w, b, rc) => (b ? `${w} wkts in ${ov(b)} ov, econ ${((6 * rc) / b).toFixed(2)}` : "–");

function Teams() {
  const [team, setTeam] = useState(data.teams[0].team);
  const T = data.teams.find((t) => t.team === team);
  const c = C[T.team];
  const sq = data.squadList[T.team] || [];
  const dc = data.dc;
  return (
    <>
      <SectionHead id="teams" kicker={`Teams · ${L}`} title="Five teams, three phases">Pick a team: last season, phase numbers against the league, and four players to watch.</SectionHead>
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
          <p className="mt-1 text-[16px]">{L}: won <span className="num">{T.won}</span> of {T.played}{T.champion ? ", champions" : ""}. Current run: {T.current}. Titles: {T.titles.length ? T.titles.join(", ") : "none"}; finals: {T.finals}.</p>
          {T.team === "Delhi Capitals" ? <p className="mt-1 text-[15px]"><span className="cov cov-gap mr-1">storyline</span> {dc.finals} finals, no title: lost {dc.lost.map((f) => `${f.season} to ${f.to}`).join(", ")}.</p> : null}
          <div className="grid grid-cols-12 gap-x-6 gap-y-6 mt-5">
            <div className="col-span-12 md:col-span-5">
              <div className="display text-[12px] text-steel">Phase numbers v league · {L}</div>
              <div className="mt-3"><PhaseBars phases={T.phases} league={data.leagueRpo} labels={PH} /></div>
            </div>
            <div className="col-span-12 md:col-span-7">
              <div className="display text-[12px] text-steel">Key players in the 2027 squad · {data.span}</div>
              <div className="mt-3"><KeyPlayers list={data.keyPlayers[T.team] || []} c={c} /></div>
            </div>
          </div>
          <More label={`More: records and full 2027 squad (${sq.length})`}>
            <ul className="text-[14px] space-y-1">
              <li>All seasons: batting first won {T.batFirstAll[0]} of {T.batFirstAll[1]} ({pct(...T.batFirstAll)}%), chasing {T.chaseAll[0]} of {T.chaseAll[1]} ({pct(...T.chaseAll)}%).</li>
              <li>{L}: batting first won {T.batFirst[0]} of {T.batFirst[1]}, chasing {T.chase[0]} of {T.chase[1]}. Longest winning run: {T.longestWin}.</li>
              <li>{L} by ground: {T.venues.map((v) => `${v.venue} ${v.rec[0]} of ${v.rec[1]}`).join("; ")}.{T.vadodara ? ` At Kotambi Stadium, all seasons: won ${T.vadodara[0]} of ${T.vadodara[1]}.` : ""}</li>
              <li>2027 squad: {T.squad} players, {T.overseas} overseas; {T.kept} of the {T.usedLast} who played in {L} are still there.</li>
            </ul>
            <p className="mt-2 text-[14px]">{sq.map((p) => `${p.name}${p.overseas ? " (o)" : ""}`).join(" · ")}</p>
            <p className="mt-1 text-[12px] text-steel">(o) = overseas. Squad: <a className="underline" href={data.squadSource} target="_blank" rel="noreferrer">official 2027 list</a>. The WPL has no home grounds, so records are by ground.</p>
          </More>
          <GraphicToggle id={`wpl-team-${T.team}`} filename={`wpl-team-${T.team.toLowerCase().replace(/ /g, "-")}`} footer={FOOT(`WPL ${L}, ${T.played} matches`, "every WPL match in the data")}>
            <TeamCard t={T} season={L} league={data.leagueRpo} comp="WPL" P={PH}
              foot={<>{L}: batting first won {T.batFirst[0]} of {T.batFirst[1]} · chasing won {T.chase[0]} of {T.chase[1]} · finals: {T.finals}</>} />
          </GraphicToggle>
        </div>
      </div>
    </>
  );
}

const TABS = [["bat", "Batters"], ["bowl", "Bowlers"], ["death", "Death bowlers"], ["denial", "Boundary denial"]];

function Players() {
  const [tab, setTab] = useState("bat");
  const [per, setPer] = useState(data.periods[0]);
  let cards = [], head = [], rows = [], note = "";
  if (tab === "bat" || tab === "bowl") {
    const S = data.swing[`${per}|${tab}`];
    cards = S.rows.map((x) => ({ name: x.name, team: x.squad, role: x.role, nums: cardNums(tab, x.nums, [sgn(x.adj), `swing ± ${f2(x.margin)}`]), verdict: x.verdict }));
    head = ["Player", "2027 squad", "Role", "M", "Swing (wins)", "Verdict"];
    rows = S.rows.map((x) => [x.name, x.squad, x.role, x.matches, `${sgn(x.adj)} ± ${f2(x.margin)}`, x.verdict]);
    note = `${S.n} ranked (${S.min}+ matches). Runs, SR, wickets and economy are for ${data.span}.`;
  } else if (tab === "death") {
    cards = data.death.map((r) => ({ name: r.name, team: r.squad, role: `${r.balls} death balls`, nums: cardNums("bowl", r.nums, [sgn(r.saved), "saved/over at death"]) }));
    head = ["Bowler", "2027 squad", "Balls", "Econ", "Wkts/over", "Saved/over"];
    rows = data.death.map((r) => [r.name, r.squad, r.balls, f2(r.econ), f2(r.wpo), sgn(r.saved)]);
    note = `Overs 16-20, ${data.span}, 60+ death balls; league death economy ${data.deathLeagueRpo}. Small samples.`;
  } else {
    cards = data.denial.map((r) => ({ name: r.name, team: r.squad, role: `${r.balls} balls`, nums: cardNums("bowl", r.nums, [sgn(r.denied, 1), `denied/100 ± ${f1(r.margin)}`]),
      verdict: r.clear ? "clearly positive" : "within margin" }));
    head = ["Bowler", "2027 squad", "Balls", "Boundary %", "Expected %", "Denied /100"];
    rows = data.denial.map((r) => [r.name, r.squad, r.balls, f1(r.pct), f1(r.expected), `${sgn(r.denied, 1)} ± ${f1(r.margin)}`]);
    note = "Expected = WPL boundary rate in the phases each bowler bowled.";
  }
  return (
    <>
      <SectionHead id="players" kicker="Players · Match Swingers on the WPL" title="Who swings WPL matches">
        <span className="cov cov-gap mr-1">indicative: {data.seasons.length} seasons, smaller sample than the IPL</span> "Clearly" only beyond the 95% margin.
      </SectionHead>
      <div className="flex flex-wrap gap-2 mt-4">
        {TABS.map(([k, l]) => <Btn key={k} on={tab === k} onClick={() => setTab(k)}>{l}</Btn>)}
        {(tab === "bat" || tab === "bowl") && <span className="ml-auto flex gap-2">{data.periods.map((p) => <Btn key={p} on={per === p} onClick={() => setPer(p)}>{p}</Btn>)}</span>}
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 mt-4">
        {cards.slice(0, 8).map((x) => <PlayerCard key={x.name} {...x} c={C[x.team]} />)}
      </div>
      <p className="text-[13px] text-steel mt-2">{note}</p>
      <More label={`See all (${rows.length})`}><Table head={head} rows={rows} min={560} /></More>
      <More label={`Overseas players elsewhere since 2024: WBBL, The Hundred, women's T20Is (${data.overseas.length})`}>
        <Table head={["Player", "2027 squad", "Country", "Record (30+ balls faced or 60+ bowled)"]} min={720}
          rows={data.overseas.map((o) => [o.name, o.squad, o.country,
            o.records.map((r) => [r.bf ? `${r.comp}: ${bat(r.runs, r.bf, r.outs)}` : null, r.bb ? `${r.comp}: ${r.wkts} wkts, econ ${f2(r.econ)} (${r.bb} balls)` : null].filter(Boolean).join(" · ")).join(" · ")])} />
        <p className="text-[12px] text-steel mt-1">Each competition on its own; nothing added across them.</p>
      </More>
      <More label={`Newly capped Indians: WPL v India T20Is (${data.newCaps.length})`}>
        <Table head={["Player", "2027 squad", "First India game", "WPL", "India T20Is"]} min={720}
          rows={data.newCaps.map((r) => [r.name, r.squad, fmtDate(r.first), `${r.wplM} M · ${[r.wpl.bf ? bat(r.wpl.runs, r.wpl.bf, r.wpl.outs) : null, r.wpl.bb ? bowl(r.wpl.wkts, r.wpl.bb, r.wpl.rc) : null].filter(Boolean).join(" · ") || "–"}`,
            [r.t20i.bf ? bat(r.t20i.runs, r.t20i.bf, r.t20i.outs) : null, r.t20i.bb ? bowl(r.t20i.wkts, r.t20i.bb, r.t20i.rc) : null].filter(Boolean).join(" · ") || "–"])} />
        <p className="text-[12px] text-steel mt-1"><span className="cov cov-gap">may be incomplete</span> First India match in the data from 2025 on; Cricsheet can miss matches.</p>
      </More>
      <More label={`Uncapped Indians in 2027 squads with WPL games (${data.uncapped.length})`}>
        <Table head={["Player", "2027 squad", "M", "Batting", "Bowling", "Swing"]} right={[2]} min={640}
          rows={data.uncapped.map((r) => [r.name, r.squad, r.matches, r.bf ? bat(r.runs, r.bf, r.outs) : "–", r.bb ? `${r.wkts} wkts in ${ov(r.bb)} ov, econ ${f2(r.econ)}` : "–",
            r.swingBat != null ? `bat ${sgn(r.swingBat)}` : r.swingBowl != null ? `bowl ${sgn(r.swingBowl)}` : "–"])} />
        <p className="text-[12px] text-steel mt-1"><span className="cov cov-unchecked">not checked</span> No India international in the data. Domestic records are not in Cricsheet.</p>
      </More>
    </>
  );
}

function Venues() {
  const wk = data.wankhede.cards;
  return (
    <>
      <SectionHead id="venues" kicker={`Venues · WPL ${data.span}`} title="Vadodara, then the Wankhede">2027 is played at Kotambi Stadium and the Wankhede. The Wankhede has no WPL match yet, so its cards are other competitions, labelled.</SectionHead>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mt-4">
        {data.venueCards.filter((v) => v.venue.startsWith("Kotambi")).map((v) => <VenueCard key={v.venue} v={{ ...v, label: `2027 host · ${v.label}` }} tag={<span className="cov cov-clear">WPL</span>} />)}
        {wk.map((v) => <VenueCard key={v.label} v={{ ...v, label: `2027 host · ${v.label}` }} tag={<span className="cov cov-gap">not WPL: {v.label.toLowerCase()}</span>} />)}
      </div>
      <TypeNote />
      <More label={`More: past WPL grounds (${data.venueCards.filter((v) => !v.venue.startsWith("Kotambi")).length})`}>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">{data.venueCards.filter((v) => !v.venue.startsWith("Kotambi")).map((v) => <VenueCard key={v.venue} v={v} />)}</div>
      </More>
      <p className="text-[12px] text-steel mt-2">Bowler types for women's cricket are not in the data yet, so spin shares are blank. Men's IPL numbers are shown only for the ground, never mixed with the WPL.</p>
      <More label={`More: every WPL ground, highest totals (${data.venues.length})`}>
        <Table head={["Ground", "Seasons", "M", "Avg 1st inns", "Bat first won", "Highest"]} right={[2, 3, 5]} min={720}
          rows={data.venues.map((v) => [v.venue, v.seasons, v.matches, f1(v.firstInns), `${v.batFirstWon} of ${v.results}`, v.highest])} />
      </More>
    </>
  );
}

function Stats() {
  const G = data.gap;
  const g = Object.fromEntries(G.rows.map((r) => [r.phase, r]));
  const tz = data.toss, trend = data.seasonTrend, t0 = trend[0], tN = trend[trend.length - 1];
  return (
    <>
      <SectionHead id="stats" kicker={`Stats · WPL v men's IPL · ${L}`} title={`The gap closes at the death: ${f2(g.powerplay.gap)} in the powerplay, ${f2(g.death.gap)} at the death`}>
        Runs an over fewer than the men's IPL; two competitions side by side, never one stat.
      </SectionHead>
      <div className="mt-4 max-w-[860px]">
        <Stage id="wpl-gap" dataThrough={meta.dataThrough} filename="wpl-v-ipl-phase-gap"
          footer={{ source: "Cricsheet ball-by-ball", sample: `WPL ${L} ${G.wplMatches} matches · IPL ${L} ${G.iplMatches} matches`, coverage: "two competitions compared, not combined" }}>
          <PhaseGapCard x={G} />
        </Stage>
      </div>
      <More label="More: the gap by season, balls per boundary">
        <Table head={["Season", "Powerplay", "Middle", "Death"]} right={[1, 2, 3]} min={360} rows={G.bySeason.map((r) => [r.season, f2(r.pp), f2(r.middle), f2(r.death)])} />
        <p className="text-[13px] mt-2">Balls per boundary at the death: WPL {f1(g.death.wplBpb)}, IPL {f1(g.death.iplBpb)}; powerplay {f1(g.powerplay.wplBpb)} v {f1(g.powerplay.iplBpb)}. The IPL has the Impact Player; this describes the leagues, it doesn't rank players.</p>
      </More>
      <h3 className="display text-sm text-steel mt-10">Trends: first-innings scores by season</h3>
      <div className="data-panel cut p-5 mt-3">
        {trend.map((s) => (
          <div key={s.season} className="grid grid-cols-12 items-center gap-3 py-1.5">
            <div className="col-span-2 sm:col-span-1 num">{s.season}</div>
            <div className="col-span-7 sm:col-span-9"><div style={{ width: `${(s.firstInns / Math.max(...trend.map((x) => x.firstInns))) * 100}%`, height: 14, background: s === tN ? "var(--acc)" : "var(--steel)" }} /></div>
            <div className="col-span-3 sm:col-span-2 num text-right">{f1(s.firstInns)}</div>
          </div>))}
      </div>
      <p className="text-[14px] mt-2">Up from {f1(t0.firstInns)} ({t0.season}) to {f1(tN.firstInns)} ({tN.season}). Toss winners chose to bowl {tz.field_first} times in {tz.matches} and won {tz.won_after_fielding} ({pct(tz.won_after_fielding, tz.field_first)}%).</p>
      <More label="More: season-by-season table">
        <Table head={["Season", "M", "Avg 1st inns", "Runs/over", "Sixes/match", "180+", "Chasing won", "Toss: bowl", "Toss winner won"]} right={[1, 2, 3, 4, 5]} min={820}
          rows={trend.map((s) => [s.season, s.matches, f1(s.firstInns), f2(s.rpo), f1(s.sixes), s.s180, `${s.chasingWon} of ${s.results}`, `${s.tossBowl} of ${s.matches}`, `${s.tossWon} of ${s.results}`])} />
      </More>
      <h3 className="display text-sm text-steel mt-10">Rivalries and records</h3>
      <StatStrip items={[["Delhi Capitals", `${data.dc.finals} finals, no title`], ["Most one-sided rivalry", data.rivalry], ["Only hundred", data.records.hundreds[0]],
        ["Highest chase", data.records.highest_chases[0]], ["Highest total", data.records.highest_totals[0]], ["Best bowling", data.bestBowling]]} />
      <More label={`More: head to head, finals (${data.h2h.length} pairs)`}>
        <Table head={["Pair", "M", "Record", "Current run", "Last meeting"]} right={[1]} min={720}
          rows={data.h2h.map((h) => { const [a, b] = h.pair.split(" v "); return [h.pair, h.matches, `${h[a]}-${h[b]}${h.nr ? `, ${h.nr} NR` : ""}`, h.streak, h.last]; })} />
        <Table head={["Season", "Final", "Winner", "Ground"]} min={620} rows={data.finals.map((f) => [f.season, f.teams.join(" v "), f.winner, f.venue])} />
      </More>
    </>
  );
}

export default function Wpl() {
  const [h] = useHub("wpl");
  const G = data.gap;
  const g = Object.fromEntries(G.rows.map((r) => [r.phase, r]));
  const m1 = data.fixtures[0];
  if (!h) return <div className="mx-auto max-w-[1200px] px-4 pt-12 display text-sm text-steel" role="status">Loading…</div>;
  // An instance of the shared hub template (pages/Hub.jsx): hero and sections below are this league's own; Fixtures and Results come from the template.
  return (
    <HubTemplate h={h}
      hero={
      <Hero kicker={`WPL 2027 · Women's Premier League · data through ${fmtDate(data.dataThrough)}`} title="The WPL, by the numbers"
        sub={`Five teams; ${data.season.rows[0].value}. Vadodara first, then the Wankhede.`} match1={m1} colours={C}
        story={{ kicker: `Headline · WPL v men's IPL · ${L}`, big: `${f2(g.powerplay.gap)} → ${f2(g.death.gap)}`,
          line: "runs an over behind the IPL: powerplay gap, then death gap", sample: `WPL ${G.wplMatches} matches, IPL ${G.iplMatches} · two competitions side by side` }}
        links={[{ label: "Teams", to: "#teams" }, { label: "Players", to: "#players" }, { label: "Venues", to: "#venues" }, { label: "Fixtures", to: "#fixtures" }]} />
      }
      slots={{
        teams: <Teams />, players: <Players />, venues: <Venues />,
        stats: <>
<More label="Season 2027: official announcements">
        <Table head={["", "WPL 2027", "Status", "Source"]} min={620}
          rows={data.season.rows.map((r) => [<span className="display text-xs">{r.item}</span>, r.value,
            <span className={`cov ${r.status.startsWith("official") ? "cov-clear" : "cov-unchecked"}`}>{r.status}</span>,
            r.url ? <a className="underline" href={r.url} target="_blank" rel="noreferrer">wplt20.com</a> : "–"])} />
        <p className="text-[12px] text-steel mt-1">Notes packs publish automatically once every automated check passes ("auto-checked"); hand-checked packs say "verified".</p>
      </More>
<Stats /></>,
        method: (
      <Method>
        <Table head={["Season", "Matches", "Playoffs", "First", "Last", "No result"]} right={[1, 2, 5]} min={520}
          rows={data.coverage.map((c) => [c.season, c.matches, c.playoffs, fmtDate(c.first), fmtDate(c.last), c.nr])} />
        <p className="text-sm text-steel mt-3">Cricsheet ball-by-ball, data through {fmtDate(data.dataThrough)}. Standard T20 phases (1-6, 7-15, 16-20). Women's numbers only,
          except the WPL v IPL comparison and the Wankhede men's card, which sit beside WPL numbers and are never added to them. Squads: official 2027 list
          ({data.squads.linked_wpl_players} of {data.squads.players} linked; {data.squads.no_wpl_match_in_data.length} have no WPL match yet). Full names from the
          official list and ESPNcricinfo. Team colours only as stripes and chips. <Link className="underline" to="/analysis/storylines?for=wpl">WPL storylines →</Link></p>
      </Method>
        ),
      }} />
  );
}
