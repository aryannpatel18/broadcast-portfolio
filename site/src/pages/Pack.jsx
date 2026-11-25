import DataGap, { GapLine } from "../components/DataGap.jsx";
import ContactCta from "../components/ContactCta.jsx";
import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { useCrumb } from "../components/Crumbs.jsx";
import { fmtDate, fmtRange } from "../lib/format.js";
import { Fact, InfoButton, InfoPanel, Legend, Note, useInfo } from "../components/Dot.jsx";
import { noUrl } from "../lib/facts.js";

const loaders = import.meta.glob(["../data/packs/*.json", "!../data/packs/index.json"]);

// Section notes (periods, sources, method) sit behind an (i) on the heading (docs/declutter-brief.md 3); they print open.
function Section({ id, title, note, children }) {
  const info = useInfo();
  return (
    <section id={id} className="mt-14 md:mt-20 break-inside-avoid scroll-mt-20">
      <h2 className="display text-2xl sm:text-3xl border-b border-rule pb-1">{title}{note ? <InfoButton open={info.open} onClick={info.toggle} controls={info.id} label="About this section" /> : null}</h2>
      {note ? <InfoPanel info={info}>{note}</InfoPanel> : null}
      <div className="mt-4">{children}</div>
    </section>
  );
}

function Table({ cols, rows }) {
  return (
    <div className="overflow-x-auto -mx-4 px-4">
      <table className="w-full text-[15px] border-collapse min-w-[480px]">
        <thead>
          <tr className="text-left text-steel">
            {cols.map((c) => <th key={c.k} className={`display font-bold py-1 pr-3 ${c.num ? "text-right" : ""}`}>{c.label}</th>)}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i} className="border-t border-rule">
              {cols.map((c) => <td key={c.k} className={`py-1.5 pr-3 ${c.num ? "num text-right" : ""}`}>{c.f ? c.f(r) : (r[c.k] ?? "–")}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function DidYouKnow({ facts }) {
  if (!facts.length) return null;
  return (
    <section id="facts" className="mt-12 dyk scroll-mt-20" aria-label="Did you know">
      <div className="flex flex-wrap items-end justify-between gap-x-6 gap-y-2">
        <span className="bg-live text-white display text-lg px-3 py-1.5">Did you know</span>
        <Legend className="pb-1" />
      </div>
      <ol className="data-panel cut divide-y divide-white/10">
        {facts.map((f, i) => (
          <li key={f.id} className="px-4 py-4 flex gap-4">
            <span className="num text-3xl text-live leading-none w-6 shrink-0">{i + 1}</span>
            <Fact f={f} className="max-w-[65ch] [&_.text-steel]:!text-[color:inherit] [&_.text-steel]:opacity-70" textClass="text-[17px] font-medium leading-snug" />
          </li>
        ))}
      </ol>
    </section>
  );
}

function FormStrip({ items }) {
  return (
    <div className="flex gap-1.5 flex-wrap">
      {items.map((x, i) => (
        <span key={i} title={`${fmtDate(x.date)} v ${x.opp}: ${x.result}`}
          className={`num w-8 h-8 grid place-items-center text-lg ${x.res === "W" ? "bg-live text-white" : "bg-panel text-panel-ink"}`}>
          {x.res}
        </span>
      ))}
    </div>
  );
}

function Venue({ v, fx }) {
  if (!v.matched) return <p className="text-steel">{v.note}</p>;
  if (!v.matches) return <p className="text-steel">No {fx.format} matches at this ground in the data.</p>;
  const rows = [
    ["Matches in data", `${v.matches} (since ${v.first.slice(0, 4)})`],
    ["Average 1st innings", `${v.avg_first_innings} (${v.n_first_innings} innings)`],
  ];
  if (v.par_recent?.n) rows.push([`Par, last ${v.par_recent.years} years`, `${v.par_recent.avg} (${v.par_recent.n} innings)`]);
  if (v.results) rows.push(["Batting first / chasing won", `${v.results.bat_first_won} / ${v.results.chase_won} (${v.results.n} results)`]);
  if (v.toss) rows.push(["Toss: chose bat / field", `${v.toss.chose_bat} / ${v.toss.chose_field}; toss winner won ${v.toss.toss_winner_won} of ${v.toss.n}`]);
  if (v.bat_first) rows.push(["Side batting first: W / L / D", `${v.bat_first.won} / ${v.bat_first.lost} / ${v.bat_first.drawn}`]);
  if (v.fourth_innings) rows.push(["4th innings: won by chasing side", `${v.fourth_innings.won_by_side_batting_4th} of ${v.fourth_innings.n}`]);
  if (v.fourth_innings?.highest_chase) rows.push(["Highest successful 4th-inns chase", `${v.fourth_innings.highest_chase.runs} by ${v.fourth_innings.highest_chase.team}`]);
  if (v.highest_chase) rows.push(["Highest successful chase", `${v.highest_chase.runs} by ${v.highest_chase.team}`]);
  rows.push(["Highest total", `${v.highest.runs}/${v.highest.wkts} by ${v.highest.team} (${v.highest.date.slice(0, 4)})`]);
  Object.entries(v.teams).forEach(([t, r]) => rows.push([`${t} here`, `won ${r.won} of ${r.played}`]));
  return (
    <dl className="grid sm:grid-cols-2 gap-x-8">
      {rows.map(([k, val]) => (
        <div key={k} className="flex justify-between gap-4 border-t border-rule py-1.5">
          <dt className="text-steel">{k}</dt><dd className="num text-right">{val}</dd>
        </div>
      ))}
    </dl>
  );
}

export default function Pack() {
  const { slug } = useParams();
  const [p, setP] = useState(null);
  const [missing, setMissing] = useState(false);
  // Anchor links from /matches/pre-match (#h2h, #venue, ...): scroll once the pack has loaded.
  useEffect(() => { if (p && location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView(); }, [p]);
  useCrumb(p ? `${p.fixture.team1} v ${p.fixture.team2}, ${p.fixture.match_no}` : null);
  useEffect(() => {
    const key = `../data/packs/${slug}.json`;
    if (!loaders[key]) { setMissing(true); return; }
    loaders[key]().then((m) => setP(m.default));
  }, [slug]);

  if (missing) return <section className="mx-auto max-w-[1200px] px-4 pt-12"><p>No pack for this fixture. <Link className="underline" to="/matches/upcoming">All packs</Link></p></section>;
  if (!p) return <section className="mx-auto max-w-[1200px] px-4 pt-12 text-steel">Loading…</section>;
  if (!p.published) return <section className="mx-auto max-w-[1200px] px-4 pt-12"><p>This fixture is provisional; its pack is published once the date is confirmed.</p></section>;

  return <PackBody p={p} />;
}

function Milestone({ x }) {
  const info = useInfo();
  return (
    <li className="border-t border-rule py-2.5">
      <span className="font-semibold">{x.player}</span> needs <span className="num">{x.needs}</span> for {x.what}
      <InfoButton open={info.open} onClick={info.toggle} controls={info.id} label="Where this comes from" />
      <InfoPanel info={info}>{noUrl(x.basis)}{x.to_verify ? " · to verify before air" : ""}.</InfoPanel>
    </li>
  );
}

// Body split out so its (i) hooks run only once the pack has loaded.
function PackBody({ p }) {
  const head = useInfo();
  const fx = p.fixture;
  const [t1, t2] = [fx.team1, fx.team2];
  return (
    <article className="mx-auto max-w-[1200px] px-4 pt-10 pack">
      <div className="flex flex-wrap items-center gap-3 justify-between">
        <Link to="/matches/upcoming" className="display text-steel hover:text-ink no-print">← All packs</Link>
        <button onClick={() => window.print()} className="display text-sm border border-rule px-3 py-1 hover:text-live no-print">Print notes</button>
      </div>
      {/* Status shown once, here, in plain words (docs/declutter-brief.md 2) */}
      <p className="display text-live text-lg mt-4">{fx.series}</p>
      <h1 className="head text-[2.4rem] md:text-[4.2rem] leading-[1.05] mt-1">{t1} <span className="text-steel">v</span> {t2}, {fx.match_no}</h1>
      {/* Ground subheading (Aryan, 24 Nov 2026): short name + date; full name behind (i), printed open */}
      <p className="display text-xl md:text-2xl mt-3">
        {fx.venue} · <span className="num whitespace-nowrap">{fmtRange(fx.date, fx.end_date)}</span>
        {fx.venue_full && fx.venue_full !== fx.venue ? <Note label="Full ground name">{fx.venue_full}, {fx.city}.</Note> : null}
      </p>
      <p className="text-[16px] mt-2 max-w-[65ch]">
        {p.verified ? "Verified by hand against ESPNcricinfo." : "Checked automatically; not yet verified by hand."}
        <InfoButton open={head.open} onClick={head.toggle} controls={head.id} label="About this pack" />
      </p>
      <InfoPanel info={head}>
        Notes from data through {fmtDate(p.dataThrough)}. Squads: {t1} {p.squads[t1].source}; {t2} {p.squads[t2].source}.
        {p.verified ? "" : " Every automated check passed (official fixture, sourced ground, coverage on every fact, milestones from official totals)."}
      </InfoPanel>

      <DataGap teams={[t1, t2]} comp={fx.competition} className="mt-5" />
      <DidYouKnow facts={p.facts.top} />

      <Section id="h2h" title="Head to head" note={`${fx.format}s in the data since ${p.h2h.since?.slice(0, 4) ?? "–"}`}>
        <GapLine comp={fx.competition} teams={[t1, t2]} kind="results" />
        <p className="display text-2xl mt-2">
          {t1} <span className="num">{p.h2h.wins[t1]}</span> <span className="text-steel">–</span> <span className="num">{p.h2h.wins[t2]}</span> {t2}
          <span className="text-steel text-lg ml-3">{p.h2h.matches} matches{p.h2h.other ? `, ${p.h2h.other} other` : ""}</span>
        </p>
        <Table cols={[{ k: "date", label: "Date", f: (r) => fmtDate(r.date) }, { k: "venue", label: "Venue" }, { k: "result", label: "Result", f: (r) => (r.date >= "2025-01-01" && r.match_id ? <Link className="underline" to={`/matches/${r.match_id}`}>{r.result}</Link> : r.result) }]} rows={p.h2h.last5} />
        {p.h2h.last_turning && (
          <div className="mt-6 border-l-[3px] border-live pl-4 py-1 break-inside-avoid max-w-[65ch]">
            <div className="display text-[11px] text-steel">Last meeting's turning point{p.h2h.last_turning.date ? ` · ${fmtDate(p.h2h.last_turning.date)}` : ""}</div>
            {p.h2h.last_turning.none ? (
              <p className="text-sm text-steel mt-1">{p.h2h.last_turning.none}</p>
            ) : (
              <p className="mt-1 text-[17px]">
                Ball {p.h2h.last_turning.ball}, {p.h2h.last_turning.innings === 1 ? "1st" : "2nd"} innings: {p.h2h.last_turning.event ? <b>{p.h2h.last_turning.headline}</b> : <><b>{p.h2h.last_turning.batter} v {p.h2h.last_turning.bowler}</b>, {p.h2h.last_turning.what}</>}.{" "}
                {p.h2h.last_turning.battingTeam}'s win chance <span className="num">{p.h2h.last_turning.before}%</span> to <span className="num text-live">{p.h2h.last_turning.after}%</span>{" "}
                ({p.h2h.last_turning.situation}). {p.h2h.last_turning.result}. <Link className="underline no-print" to="/analysis/turning-points">All turning points</Link>
              </p>
            )}
          </div>
        )}
      </Section>

      <Section id="form" title="Form" note="Last 5 in this format, newest first">
        <GapLine comp={fx.competition} teams={[t1, t2]} kind="results" />
        {[t1, t2].map((t) => (
          <div key={t} className="flex items-center gap-4 py-1.5"><span className="display text-xl w-40">{t}</span><FormStrip items={p.form[t]} /></div>
        ))}
      </Section>

      {p.series.played > 0 && (
        <Section title="Series so far">
          <p className="display text-xl">{t1} {p.series.wins[t1]} – {p.series.wins[t2]} {t2}</p>
          {p.series.supplement ? <p className="text-[13px] text-steel mt-1">Leading run-scorers and wicket-takers wait for ball-by-ball data ({p.series.supplement} of {p.series.played} matches are scorecard-only).</p> : <>
          <Table cols={[{ k: "player", label: "Leading run-scorers" }, { k: "team", label: "Team" }, { k: "runs", label: "Runs", num: true }, { k: "balls", label: "Balls", num: true }]} rows={p.series.top_bat} />
          <Table cols={[{ k: "player", label: "Leading wicket-takers" }, { k: "team", label: "Team" }, { k: "wkts", label: "Wkts", num: true }, { k: "runs", label: "Runs", num: true }]} rows={p.series.top_bowl} /></>}
        </Section>
      )}

      <Section id="venue" title={`Venue: ${fx.venue}`} note={p.venue.names ? `Matched on: ${p.venue.names.join("; ")}. Matches with source gaps left out.` : null}>
        <GapLine comp={fx.competition} teams={[t1, t2]} kind="balls" />
        <Venue v={p.venue} fx={fx} />
      </Section>

      {p.phases && (
        <Section title="Phases"  note={`Run rate and wickets, each team's last ${p.phases.teams[t1].matches} matches`}>
          <Table cols={[{ k: "team", label: "Team" }, { k: "side", label: "" },
            ...Object.entries(p.phases.labels).map(([ph, lab]) => ({ k: ph, label: lab, num: true, f: (r) => r[ph] ? `${r[ph].rr} (${r[ph].wkts}w)` : "–" }))]}
            rows={[t1, t2].flatMap((t) => ["batting", "bowling"].map((s) => ({ team: t, side: s, ...p.phases.teams[t][s] })))} />
        </Section>
      )}

      <Section title="Pace v spin" note={(() => {
        const share = Math.max(...[t1, t2].map((t) => {
          const x = p.paceSpin[t]; const all = ["pace", "spin", "unknown"].reduce((s, k) => s + (x[k]?.balls || 0), 0);
          return all ? (x.unknown?.balls || 0) / all : 0;
        }));
        const base = "Each team's batting, last 10 matches. Bowler types from a sourced file; unknown types counted separately.";
        return share > 0.25 ? `${base} Bowler type unknown for up to ${Math.round(share * 100)}% of balls: treat the split as partial until the type file is complete.` : base;
      })()}>
        <Table cols={[{ k: "team", label: "Team" }, { k: "ty", label: "v" }, { k: "runs", label: "Runs", num: true }, { k: "balls", label: "Balls", num: true },
          { k: "outs", label: "Outs", num: true }, { k: "sr", label: "SR", num: true }, { k: "avg", label: "Avg", num: true }]}
          rows={[t1, t2].flatMap((t) => ["pace", "spin", "unknown"].filter((k) => p.paceSpin[t][k]).map((k) => ({ team: t, ty: k, ...p.paceSpin[t][k] })))} />
      </Section>

      <Section id="matchups" title="Key matchups" note="Opposing squads, all matches in this format in the data. Balls faced exclude wides; outs credited to the bowler.">
        <GapLine comp={fx.competition} teams={[t1, t2]} kind="balls" />
        {p.matchups.length ? (
          <Table cols={[{ k: "batter", label: "Batter" }, { k: "bowler", label: "v Bowler" }, { k: "balls", label: "Balls", num: true },
            { k: "runs", label: "Runs", num: true }, { k: "outs", label: "Outs", num: true }, { k: "sr", label: "SR", num: true }]} rows={p.matchups} />
        ) : <p className="text-steel">No pairs above the minimum balls.</p>}
      </Section>

      <Section id="milestones" title="Milestones within reach" note={`From official career totals (Wikipedia infobox, source per player) plus later matches in the data. To verify before air.${p.officialCoverage?.missing?.length ? ` No official totals yet for: ${p.officialCoverage.missing.join(", ")}.` : ""}${p.officialCoverage?.note ? ` ${p.officialCoverage.note}.` : ""}`}>
        {p.milestones.length ? (
          <ul>{p.milestones.map((x) => <Milestone key={x.player + x.what} x={x} />)}</ul>
        ) : <p className="text-steel">{p.milestonesDropped?.some((x) => x.why.startsWith("data gap")) ? "Hidden: matches played since our data ends could change them." : "None within reach."}</p>}
      </Section>

      <Section title="Captains">
        <ul>{p.captains.map((c) => (
          <li key={c.team} className="border-t border-rule py-2">
            <span className="display text-lg">{c.team}</span>: {c.captain ?? <span className="text-steel">{c.note}</span>}
            {c.record && <span className="text-steel"> · won {c.record.won}, lost {c.record.lost} of {c.record.played} since {c.record.since} ({c.record.note})</span>}
            {c.captain && !c.record && <span className="text-steel"> · {c.note}</span>}
          </li>))}
        </ul>
      </Section>

      {[t1, t2].map((t) => (
        <Section key={t} title={`${t} squad sheet`} note="Official career figures where we have them; 'in data' figures are Cricsheet only and start at the year shown.">
          <Table cols={[
            { k: "player", label: "Player" },
            { k: "off", label: "Official M / runs / wkts", num: true, f: (r) => r.official ? `${r.official.matches} / ${r.official.runs ?? "–"} / ${r.official.wickets ?? "–"}` : "–" },
            { k: "data", label: "In data: runs (SR) / wkts (econ)", num: true, f: (r) => `${r.runs}${r.sr ? ` (${r.sr})` : ""} / ${r.wkts}${r.econ ? ` (${r.econ})` : ""}` },
            { k: "since", label: "Data since", num: true, f: (r) => r.data_since ?? "–" },
            { k: "l10", label: "Last 10 inns", num: true, f: (r) => r.last10.inns ? `${r.last10.runs} off ${r.last10.balls}` : "–" },
          ]} rows={p.players[t]} />
        </Section>
      ))}
      <ContactCta className="mt-12" />
    </article>
  );
}
