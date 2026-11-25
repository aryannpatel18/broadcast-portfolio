// Shared competition hub template (docs/site-ia-plan.md, stage 2). Data: /data/hubs/<key>.json (scripts/export_hubs.py),
// fetched on open. Sections: Overview (hero), Teams, Players, Venues, Fixtures, Results, Stats, Method. A hub can replace any
// section with its own (BBL and WPL pass their league-specific sections as slots, so all their content is kept).
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import DataGap, { LeagueGap } from "../components/DataGap.jsx";
import { useCrumb } from "../components/Crumbs.jsx";
import { Btn, cardNums, f1, f2, Fixtures, Hero, KeyPlayers, Method, More, PhaseBars, PlayerCard, SectionHead, sgn, StatStrip,
  Stripe, SubNav, Table, TypeNote, VenueCard, pct } from "../components/hub.jsx";
import { fmtDate } from "../lib/format.js";
import { Dot } from "../components/Dot.jsx";

export const HUB_SECTIONS = [["overview", "Overview"], ["teams", "Teams"], ["players", "Players"], ["venues", "Venues"], ["fixtures", "Fixtures"],
  ["results", "Results"], ["stats", "Stats"], ["method", "Method"]];

export function useHub(key) {
  const [h, setH] = useState(null);
  const [err, setErr] = useState(false);
  useEffect(() => {
    let live = true;
    setH(null);
    fetch(`/data/hubs/${key}.json`).then((r) => (r.ok ? r.json() : Promise.reject())).then((j) => live && setH(j)).catch(() => live && setErr(true));
    return () => { live = false; };
  }, [key]);
  return [h, err];
}

function LeagueTeams({ h }) {
  const [team, setTeam] = useState(h.teams[0].team);
  const T = h.teams.find((t) => t.team === team);
  const c = h.colours[T.team];
  return (
    <>
      <SectionHead id="teams" kicker={`Teams · ${h.lastSeason}`} title={`${h.teams.length} teams, three phases`}>Pick a team: last season, phase numbers against the league, and four players to watch.</SectionHead>
      <div className="flex flex-wrap gap-2 mt-4" role="group" aria-label="Team">
        {h.teams.map((t) => (
          <button key={t.team} aria-pressed={t.team === team} onClick={() => setTeam(t.team)}
            className={`flex items-stretch gap-2 border px-2.5 py-1.5 display text-[12px] ${t.team === team ? "border-acc bg-panel text-panel-ink" : "border-rule"}`}>
            <Stripe c={h.colours[t.team]} w={4} />{t.team}
          </button>))}
      </div>
      <div className="flex mt-6">
        <Stripe c={c} w={8} />
        <div className="flex-1 pl-4 md:pl-6 min-w-0">
          <h3 className="head text-2xl md:text-3xl">{T.team}</h3>
          <p className="mt-1 text-[16px]">{h.lastSeason}: won <span className="num">{T.won}</span> of {T.played}{T.nr ? ` (${T.nr} no result)` : ""}{T.champion ? ", champions" : ""}. Titles in the data: {T.titles.length ? T.titles.join(", ") : "none"}.</p>
          <div className="grid grid-cols-12 gap-x-3 md:gap-x-6 gap-y-6 mt-5">
            <div className="col-span-12 md:col-span-5">
              <div className="display text-[12px] text-steel">Phase numbers v league · {h.lastSeason}</div>
              <div className="mt-3"><PhaseBars phases={T.phases} league={h.leagueRpo} labels={h.phases} /></div>
            </div>
            <div className="col-span-12 md:col-span-7">
              <div className="display text-[12px] text-steel">Key players · {h.span}</div>
              <div className="mt-3"><KeyPlayers list={h.keyPlayers[T.team] || []} c={c} /></div>
            </div>
          </div>
          <More label={`More: ${T.squadLabel.toLowerCase()} (${T.squad.length})`}><p className="text-[14px]">{T.squad.join(" · ")}</p></More>
        </div>
      </div>
    </>
  );
}

function NationalTeams({ h, fmt, setFmt }) {
  const F = h.formats.find((f) => f.comp === fmt) || h.formats[0];
  return (
    <>
      <SectionHead id="teams" kicker={`Squad & opponents · since ${F.since}`} title={`${h.team} in ${F.label}`}>Record since {F.since}, by opponent, with four players to watch.</SectionHead>
      <div className="flex flex-wrap gap-2 mt-4" role="group" aria-label="Format">
        {h.formats.map((f) => <Btn key={f.comp} on={f.comp === F.comp} onClick={() => setFmt(f.comp)}>{f.label} ({f.played})</Btn>)}
      </div>
      <p className="mt-4 text-[16px]">Since {F.since}: won <span className="num">{F.won}</span>, lost {F.lost} of {F.played}.
        {F.small ? <Dot k="warn" why="small sample" /> : null}</p>
      <div className="grid grid-cols-12 gap-x-3 md:gap-x-6 gap-y-6 mt-4">
        <div className="col-span-12 md:col-span-5">
          <Table head={["Opponent", "P", "W", "L"]} right={[1, 2, 3]} min={300} rows={F.opponents.map((o) => [o.opp, o.p, o.w, o.l])} />
        </div>
        <div className="col-span-12 md:col-span-7">
          <div className="display text-[12px] text-steel">Key players · since {F.since}</div>
          <div className="mt-3"><KeyPlayers list={F.keyPlayers} c={null} /></div>
        </div>
      </div>
      <More label={`More: ${F.squadLabel.toLowerCase()} (${F.squad.length})`}><p className="text-[14px]">{F.squad.join(" · ")}</p></More>
    </>
  );
}

function Players({ h, fmt }) {
  const [tab, setTab] = useState("bat");
  const src = h.kind === "national" ? (h.formats.find((f) => f.comp === fmt) || h.formats[0]) : h.players;
  const list = src[tab];
  const span = h.kind === "national" ? `since ${src.since}` : h.span;
  return (
    <>
      <SectionHead id="players" kicker={`Players · ${span}`} title={h.kind === "national" ? `Leading ${h.team} players in ${src.label}` : "Leading run-scorers and wicket-takers"}>
        Runs and strike rate, or wickets and economy{src.swing ? ", with role-adjusted swing where Match Swingers covers the player" : ""}.
      </SectionHead>
      <div className="flex flex-wrap gap-2 mt-4">{[["bat", "Batters"], ["bowl", "Bowlers"]].map(([k, l]) => <Btn key={k} on={tab === k} onClick={() => setTab(k)}>{l}</Btn>)}</div>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-x-8 gap-y-10 mt-6">
        {list.map((x) => <PlayerCard key={x.name} pid={x.pid} name={x.name} team={x.team} c={h.colours[x.team]} role={x.swing?.role || (tab === "bat" ? "batter" : "bowler")}
          nums={cardNums(tab, x.nums, x.swing ? [sgn(x.swing.adj), `swing ± ${f2(x.swing.margin)}`] : [x.nums?.m ?? "–", "matches"])} verdict={x.swing?.verdict} />)}
      </div>
    </>
  );
}

function Venues({ h }) {
  const host = h.venues.filter((v) => v.host), other = h.venues.filter((v) => !v.host);
  return (
    <>
      <SectionHead id="venues" kicker="Venues" title={host.length ? "Grounds hosting upcoming fixtures" : "Grounds"}>Par, batting first v chasing, and spin share where bowler types are known.</SectionHead>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mt-4">{(host.length ? host : other.slice(0, 6)).map((v) => <VenueCard key={v.venue + v.label} v={v} />)}</div>
      <TypeNote />
      {host.length && other.length ? <More label={`More: other grounds (${other.length})`}>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">{other.map((v) => <VenueCard key={v.venue + v.label} v={v} />)}</div></More> : null}
    </>
  );
}

export function Results({ h }) {
  return (
    <>
      <SectionHead id="results" kicker="Results" title="Latest results">The most recent matches in the data (through {fmtDate(h.dataThrough)}). <Link className="underline" to={`/matches/results?comp=${h.comps.length === 1 ? h.comps[0] : ""}${h.team ? `&team=${h.team}` : ""}`}>All results →</Link></SectionHead>
      <ul className="mt-4">
        {h.results.map((r) => (
          <li key={r.id} className="border-t border-rule py-2.5 grid grid-cols-12 gap-x-3 gap-y-1 items-baseline">
            <span className="col-span-4 sm:col-span-2 num text-[14px]">{fmtDate(r.date)}</span>
            <span className="col-span-8 sm:col-span-2 display text-[11px] text-steel">{r.comp}</span>
            <Link to={`/matches/${r.id}`} className="col-span-12 sm:col-span-4 display text-[13px] underline decoration-rule hover:text-live">{r.teams.join(" v ")}</Link>
            <span className="col-span-12 sm:col-span-4 text-[14px]">{r.result}</span>
          </li>))}
      </ul>
    </>
  );
}

function Stats({ h }) {
  return (
    <>
      <SectionHead id="stats" kicker="Stats" title="Records and rivalries">From the data, with the period each covers.</SectionHead>
      {h.strip ? <StatStrip items={h.strip} /> : null}
      {h.rivalries?.length ? <Table head={["Most-played rivalry", "Matches", "Record", "Since"]} right={[1]} min={520}
        rows={h.rivalries.map((r) => { const [a, b] = r.pair.split(" v "); return [r.pair, r.matches, `${r[a]}-${r[b]}`, fmtDate(r.since)]; })} /> : null}
      {h.kind === "national" ? <StatStrip items={h.formats.map((f) => [`${h.team} in ${f.label} since ${f.since}`, `Won ${f.won}, lost ${f.lost} of ${f.played}`])} /> : null}
    </>
  );
}

// The template. slots = { teams, players, venues, stats, method, hero } override the generic sections.
export function HubTemplate({ h, slots = {}, hero }) {
  const [fmt, setFmt] = useState(h.formats?.[0]?.comp);
  const nxt = h.fixtures[0];
  const colours = h.colours || {};
  return (
    <div className="mx-auto max-w-[1200px] px-4 pb-16">
      {hero || (
        <Hero kicker={`${h.title} · ${h.kicker}`} title={`${h.title}, by the numbers`}
          sub={nxt ? `${h.fixtures.length} confirmed fixture${h.fixtures.length === 1 ? "" : "s"} ahead; the next is ${nxt.team1} v ${nxt.team2}.` : "No confirmed fixture yet: results, players and records below."}
          match1={nxt || { date: h.dataThrough, matchNo: "No fixture", team1: "–", team2: "–", venue: "" }} colours={colours}
          story={h.headline ? { kicker: h.headline.kicker, big: "", line: h.headline.text, sample: `${h.headline.sample} · ${{ clear: "coverage clear", gap: "may be incomplete", unchecked: "coverage not checked" }[h.headline.coverage]}` }
            : { kicker: "Latest result", big: "", line: h.results[0] ? `${h.results[0].teams.join(" v ")}: ${h.results[0].result}` : "–", sample: h.results[0] ? fmtDate(h.results[0].date) : "" }}
          links={[{ label: "Teams", to: "#teams" }, { label: "Players", to: "#players" }, { label: "Fixtures", to: "#fixtures" }, { label: "Results", to: "#results" }]} />
      )}
      {h.kind === "national" ? <DataGap teams={[h.team]} comp={h.comps[0]} className="mt-6" /> : <LeagueGap comp={h.comps[0]} className="mt-6" />}
      <SubNav sections={HUB_SECTIONS} />
      {slots.teams || (h.kind === "national" ? <NationalTeams h={h} fmt={fmt} setFmt={setFmt} /> : <LeagueTeams h={h} />)}
      {slots.players || <Players h={h} fmt={fmt} />}
      {slots.venues || <Venues h={h} />}
      <SectionHead id="fixtures" kicker="Fixtures" title={h.fixtures.length ? `${h.fixtures.length} fixtures${h.fixtures.some((f) => f.status && f.status !== "official") ? `, ${h.fixtures.filter((f) => !f.status || f.status === "official").length} confirmed` : ""}` : "No confirmed fixtures"}>
        Each links to its notes pack once published; provisional dates are marked.
      </SectionHead>
      {h.fixtures.length ? <Fixtures rows={h.fixtures} colours={colours} /> : null}
      <Results h={h} />
      {slots.stats || <Stats h={h} />}
      {slots.method || <Method><ul className="text-sm text-steel space-y-1 list-disc pl-5">{(h.notes || []).map((n) => <li key={n}>{n}</li>)}
        <li>Cricsheet ball-by-ball, data through {fmtDate(h.dataThrough)}.</li></ul></Method>}
    </div>
  );
}

export default function Hub() {
  const { key } = useParams();
  const [h, err] = useHub(key);
  useCrumb(h?.title || null);
  if (err) return <section className="mx-auto max-w-[1200px] px-4 pt-12"><p>No hub for "{key}". <Link className="underline" to="/competitions">All competitions</Link></p></section>;
  if (!h) return <div className="mx-auto max-w-[1200px] px-4 pt-12 display text-sm text-steel" role="status">Loading…</div>;
  return <HubTemplate h={h} />;
}
