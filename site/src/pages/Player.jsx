// Player profile (/players/:id). Data: /data/players/<id>.json (scripts/export_players.py), fetched on open.
// Every competition on its own row (never added together), each labelled "in the data since"; official totals beside them.
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import DataGap from "../components/DataGap.jsx";
import { useCrumb } from "../components/Crumbs.jsx";
import { Btn, SectionHead, Table } from "../components/hub.jsx";
import { fmtDate } from "../lib/format.js";
import { Caveat, Dot, Note } from "../components/Dot.jsx";
import { StatCard } from "../components/stats.jsx";

const COMP = { ipl: "IPL", wpl: "WPL", t20i_m_full: "Men's full-member T20Is", t20i_w_full: "Women's full-member T20Is", t20i_m: "Men's T20Is (all teams)", t20i_w: "Women's T20Is (all teams)" };
const d1 = (v) => (v == null ? "–" : v.toFixed(1));

function MuTable({ rows, who }) {
  if (!rows?.length) return <p className="text-[13px] text-steel mt-2">None with 30+ balls.</p>;
  return <Table head={[who, "Balls", "Runs", "Outs", "SR"]} right={[1, 2, 3, 4]} min={360} rows={rows.map((r) => [r.name, r.balls, r.runs, r.outs, d1(r.sr)])} />;
}

export default function Player() {
  const { id } = useParams();
  const [p, setP] = useState(null);
  const [err, setErr] = useState(false);
  const [fam, setFam] = useState(null);
  useEffect(() => {
    let live = true; setP(null); setErr(false);
    fetch(`/data/players/${id}.json`).then((r) => (r.ok ? r.json() : Promise.reject())).then((j) => { if (live) { setP(j); setFam(Object.keys(j.matchups)[0]); } }).catch(() => live && setErr(true));
    return () => { live = false; };
  }, [id]);
  useCrumb(p?.name || null);
  if (err) return <section className="mx-auto max-w-[1200px] px-4 pt-12"><p>No profile for this player (profiles cover players since 2023 for full-member teams and in our leagues). <Link className="underline" to="/players">Find a player</Link></p></section>;
  if (!p) return <div className="mx-auto max-w-[1200px] px-4 pt-12 display text-sm text-steel" role="status">Loading…</div>;
  const bat = p.comps.filter((c) => c.bat), bowl = p.comps.filter((c) => c.bowl && c.bowl.balls);
  // One banner per national team / league he currently plays for (teamComps from the export).
  const gaps = Object.entries(p.teamComps || {}).filter(([c], i, a) => !/^(test|odi|t20i)_/.test(c) || a.findIndex(([x]) => /^(test|odi|t20i)_/.test(x)) === i);
  const M = fam ? p.matchups[fam] : null;
  return (
    <article className="mx-auto max-w-[1200px] px-4 pt-6 pb-16">
      <div className="display text-sm text-live">{Object.entries(p.teams).map(([c, t]) => `${t} (${c})`).join(" · ")}</div>
      <h1 className="head text-[2.4rem] md:text-[3.6rem] leading-[1.05] mt-2 anim-rise">{p.name}</h1>
      <p className="mt-3 text-[16px] max-w-[65ch]">
        Played {fmtDate(p.first)} to {fmtDate(p.last)} in the data{p.name !== p.scorecard ? `; scorecard name ${p.scorecard}` : ""}.{p.formal ? <Note label="Formal name">Formal name: {p.formal}.</Note> : null}
        {!p.fullNameSourced ? <Note label="About the name">Full name not yet sourced: scorecard name shown.</Note> : null}
      </p>

      {(() => {   // Headline numbers: the competition with most runs and the one with most wickets, each "in the data since".
        const b = [...bat].sort((x, y) => y.bat.runs - x.bat.runs)[0];
        const w = [...bowl].filter((c) => c.bowl.wkts > 0).sort((x, y) => y.bowl.wkts - x.bowl.wkts)[0];
        if (!b && !w) return null;
        return (
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 mt-6">
            {b ? <><StatCard accent value={b.bat.runs.toLocaleString("en-IN")} label={`runs · ${b.label}`} sample={`in the data since ${b.since} · ${b.bat.inns} inns`} />
              <StatCard value={d1(b.bat.sr)} label={`strike rate · ${b.label}`} sample={`${b.bat.balls.toLocaleString("en-IN")} balls`} /></> : null}
            {w ? <><StatCard accent={!b} value={w.bowl.wkts} label={`wickets · ${w.label}`} sample={`in the data since ${w.since} · ${w.bowl.inns} inns`} />
              <StatCard value={w.bowl.econ == null ? "–" : w.bowl.econ.toFixed(2)} label={`economy · ${w.label}`} sample={`${w.bowl.balls.toLocaleString("en-IN")} balls`} /></> : null}
          </div>);
      })()}

      {gaps.map(([c, t]) => <DataGap key={c + t} teams={[t]} comp={c} className="mt-4" />)}

      {bat.length ? <>
        <SectionHead id="batting" kicker="Batting" title="By competition" />
        <Table head={["Competition", "Since", "Inns", "Runs", "Balls", "SR", "Avg", "50s", "100s", "HS", "Coverage"]} right={[2, 3, 4, 5, 6, 7, 8, 9]} min={860}
          rows={bat.map((c) => [c.label, c.since, c.bat.inns, c.bat.runs.toLocaleString("en-IN"), c.bat.balls.toLocaleString("en-IN"), d1(c.bat.sr), d1(c.bat.avg), c.bat["50s"], c.bat["100s"], c.bat.hs,
            <Dot k={c.cover.startsWith("may") ? "warn" : "no"} why={c.cover} />])} />
      </> : null}
      {bowl.length ? <>
        <SectionHead id="bowling" kicker="Bowling" title="By competition" />
        <Table head={["Competition", "Since", "Inns", "Wkts", "Balls", "Econ", "Avg", "Best", "5w", "Coverage"]} right={[2, 3, 4, 5, 6, 8]} min={820}
          rows={bowl.map((c) => [c.label, c.since, c.bowl.inns, c.bowl.wkts, c.bowl.balls.toLocaleString("en-IN"), c.bowl.econ?.toFixed(2) ?? "–", d1(c.bowl.avg), c.bowl.wkts ? c.bowl.best : "–", c.bowl["5w"],
            <Dot k={c.cover.startsWith("may") ? "warn" : "no"} why={c.cover} />])} />
      </> : null}
      <Caveat className="mt-2">Each row is that competition in the data since the season shown, never a career total. Batting innings count innings with a ball faced; averages need a dismissal.</Caveat>
      {p.official.length ? (
        <div className="data-panel cut p-4 mt-4 max-w-[760px]">
          <div className="display text-[12px]" style={{ color: "var(--acc)" }}>Official career totals (career_totals.csv)</div>
          <ul className="text-[14px] mt-2 space-y-1">{p.official.map((o) => <li key={o.format}>{o.format}: {o.matches} matches{o.runs != null ? `, ${o.runs.toLocaleString("en-IN")} runs` : ""}{o.wickets != null ? `, ${o.wickets} wickets` : ""} · as of {fmtDate(o.asOf)} · <a className="underline" href={o.source} target="_blank" rel="noreferrer">source</a></li>)}</ul>
          <div className="text-[12px] opacity-75 mt-2">The official figure is the career total; the table above counts only matches in the data.</div>
        </div>) : null}

      <SectionHead id="form" kicker="Recent form" title="Last 10 innings and spells" />
      <div className="grid grid-cols-12 gap-x-3 md:gap-x-6 gap-y-6 mt-2">
        {p.recentBat.length ? <div className="col-span-12 md:col-span-6"><Table head={["Date", "Comp", "v", "Runs"]} right={[3]} min={380}
          rows={p.recentBat.map((r) => [r.page ? <Link className="underline" to={`/matches/${r.id}`}>{fmtDate(r.date)}</Link> : fmtDate(r.date), r.comp, r.opp, `${r.runs}${r.out ? "" : "*"} (${r.balls})`])} /></div> : null}
        {p.recentBowl.length ? <div className="col-span-12 md:col-span-6"><Table head={["Date", "Comp", "v", "Figures"]} right={[3]} min={380}
          rows={p.recentBowl.map((r) => [r.page ? <Link className="underline" to={`/matches/${r.id}`}>{fmtDate(r.date)}</Link> : fmtDate(r.date), r.comp, r.opp, `${r.wkts}/${r.runs} (${r.overs})`])} /></div> : null}
      </div>

      {M ? <>
        <SectionHead id="matchups" kicker="Key matchups · 30+ balls" title="Who has the edge">{fam === "T20" ? "All T20 in the data (T20Is + leagues, labelled; The Hundred left out)" : `${fam}s in the data`}: {M.comps.join(", ")}.</SectionHead>
        <div className="flex gap-2 mt-3">{Object.keys(p.matchups).map((f) => <Btn key={f} on={f === fam} onClick={() => setFam(f)}>{f === "Test" ? "Tests" : f === "ODI" ? "ODIs" : "T20"}</Btn>)}</div>
        <div className="grid grid-cols-12 gap-x-3 md:gap-x-6 gap-y-6 mt-2">
          <div className="col-span-12 md:col-span-6">
            <h3 className="display text-[12px] text-steel mt-3">As a batter: bowlers with the most dismissals</h3><MuTable rows={M.v_bowlers.most_outs} who="Bowler" />
            <h3 className="display text-[12px] text-steel mt-3">As a batter: fastest scoring against</h3><MuTable rows={M.v_bowlers.best} who="Bowler" />
          </div>
          <div className="col-span-12 md:col-span-6">
            <h3 className="display text-[12px] text-steel mt-3">As a bowler: batters dismissed most</h3><MuTable rows={M.v_batters.most_outs} who="Batter" />
            <h3 className="display text-[12px] text-steel mt-3">As a bowler: batters who score fastest</h3><MuTable rows={M.v_batters.toughest} who="Batter" />
          </div>
        </div>
        {M.types.length ? <>
          <h3 className="display text-[12px] text-steel mt-6">Batting v pace and spin</h3>
          <Table head={["Bowler type", "Balls", "Runs", "Outs", "SR"]} right={[1, 2, 3, 4]} min={360} rows={M.types.map((t) => [t.kind, t.balls, t.runs, t.outs, d1(t.sr)])} />
          <Caveat className="mt-1" label={<>Bowler types{M.typeKnownPct < 80 ? <Dot k="warn" why="bowler type known for under 80% of balls" /> : null}</>}>Bowler type known for {d1(M.typeKnownPct)}% of balls faced.</Caveat>
        </> : null}
      </> : null}

      {p.swing.length ? <>
        <SectionHead id="swing" kicker="Match Swingers" title="Wins swung, role-adjusted" />
        <Table head={["Competition", "Period", "Role", "M", "Swing (wins)", "Verdict"]} right={[3]} min={620}
          rows={p.swing.map((s) => [COMP[s.comp] || s.comp, s.period, `${s.role === "bat" ? "batting" : "bowling"} · ${s.mainRole}`, s.matches, `${s.adj > 0 ? "+" : ""}${s.adj.toFixed(2)} ± ${s.margin.toFixed(2)}`,
            <span className={s.verdict.startsWith("clearly positive") ? "text-live" : "text-steel"}>{s.verdict}</span>])} />
        <Caveat className="mt-1">"Clearly" only beyond the 95% margin. WPL: indicative, 4 seasons, smaller sample than the IPL. <Link className="underline" to="/analysis/swingers">Method</Link></Caveat>
      </> : null}
      <Caveat className="mt-8">Cricsheet ball-by-ball. Cricsheet withholds Afghanistan matches and misses some older matches, so totals here can be lower than official records.</Caveat>
    </article>
  );
}
