import DataGap, { GapLine } from "../components/DataGap.jsx";
import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import TurningNote from "../components/TurningNote.jsx";
import ChennaiFile from "../components/ChennaiFile.jsx";
import { useCrumb } from "../components/Crumbs.jsx";
import { fmtDate, fmtRange } from "../lib/format.js";
import { Fact, InfoButton, InfoPanel, Note, useInfo } from "../components/Dot.jsx";
import { noUrl } from "../lib/facts.js";
import MatchupCard, { MatchupModal } from "../components/MatchupCard.jsx";
import { FactCard, H2HCard, LowerThird, StatCard, StatTable, Strip, bigNumberOf } from "../components/stats.jsx";
import { headlineOf } from "../lib/facts.js";

const loaders = import.meta.glob(["../data/packs/*.json", "!../data/packs/index.json"]);

// Section notes (periods, sources, method) sit behind an (i) on the heading (docs/declutter-brief.md 3); they print open.
function Section({ id, title, note, children }) {
  const info = useInfo();
  return (
    <section id={id} className="sec break-inside-avoid scroll-mt-20">
      <h2 className="display text-2xl sm:text-3xl border-b border-rule pb-1">{title}{note ? <InfoButton open={info.open} onClick={info.toggle} controls={info.id} label="About this section" /> : null}</h2>
      {note ? <InfoPanel info={info}>{note}</InfoPanel> : null}
      <div className="mt-4">{children}</div>
    </section>
  );
}

// Pack tables use the shared StatTable; `stack` turns wide tables into cards on phones.
// group = a column key whose repeated values become subhead rows (that column is dropped).
function Table({ cols, rows, stack = false, min = 480, group = null }) {
  const cs = cols.filter((c) => c.k !== group);
  const out = [];
  let last;
  rows.forEach((r, i) => {
    if (group && r[group] !== last) { out.push({ group: r[group] }); last = r[group]; }
    out.push({ id: i, cells: cs.map((c) => (c.f ? c.f(r) : (r[c.k] ?? "–"))) });
  });
  return <StatTable cols={cs.map((c) => ({ h: c.label, num: c.num }))} stack={stack} min={group ? Math.max(0, min - 120) : min} rows={out} />;
}

function DidYouKnow({ facts }) {
  if (!facts.length) return null;
  return (
    <section id="facts" className="mt-12 dyk scroll-mt-20" aria-label="Did you know">
      <div className="flex flex-wrap items-end justify-between gap-x-6 gap-y-2">
        <span className="bg-live text-white display text-lg px-3 py-2">Did you know</span>
      </div>
      <LowerThird className="mt-3" kicker="Headline fact" name={headlineOf(facts[0].text)} line={facts[0].sample ? noUrl(facts[0].sample) : null} />
      <Strip className="mt-8">
        {facts.slice(1).map((f) => (
          <FactCard key={f.id} big={bigNumberOf(f.text)} headline={headlineOf(f.text)} sample={f.sample ? noUrl(f.sample) : null}>
            <Fact f={f} textClass="text-[15px] leading-snug" />
          </FactCard>
        ))}
      </Strip>
    </section>
  );
}

function FormStrip({ items }) {
  return (
    <div className="flex gap-2 flex-wrap">
      {items.map((x, i) => (
        <span key={i} title={`${fmtDate(x.date)} v ${x.opp}: ${x.result}`}
          className={`num w-8 h-8 grid place-items-center text-lg ${x.res === "W" ? "bg-[color:var(--key)] text-[color:var(--on-key)]" : "bg-panel text-panel-ink"}`}>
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
        <div key={k} className="flex justify-between gap-4 border-t border-rule py-2">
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

  if (missing) return <section className="wrap page"><p>No pack for this fixture. <Link className="underline" to="/matches/upcoming">All packs</Link></p></section>;
  if (!p) return <section className="wrap page text-steel">Loading…</section>;
  if (!p.published) return <section className="wrap page"><p>This fixture is provisional; its pack is published once the date is confirmed.</p></section>;

  return <PackBody p={p} />;
}

function Milestone({ x }) {
  const info = useInfo();
  return (
    <li className="border-t border-rule py-3">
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
    <article className="wrap page pack">
      <div className="flex flex-wrap items-center gap-3 justify-between">
        <Link to="/matches/upcoming" className="display text-steel hover:text-ink no-print">← All packs</Link>
        <button onClick={() => window.print()} className="display text-sm border border-rule px-3 py-1 hover:text-live no-print">Print notes</button>
      </div>
      {/* Status shown once, here, in plain words (docs/declutter-brief.md 2) */}
      <p className="display text-key text-lg mt-4">{fx.series}</p>
      <h1 className="page-title">{t1} <span className="text-steel">v</span> {t2}, {fx.match_no}</h1>
      {/* Ground subheading (Aryan, 24 Nov 2026): short name + date; full name behind (i), printed open */}
      <p className="display text-xl md:text-2xl mt-3">
        {fx.venue} · <span className="num whitespace-nowrap">{fmtRange(fx.date, fx.end_date)}</span>
        {fx.venue_full && fx.venue_full !== fx.venue ? <Note label="Full ground name">{fx.venue_full}, {fx.city}.</Note> : null}
      </p>
      <p className="text-[14px] text-steel mt-2 max-w-[65ch]">
        Data through <span className="whitespace-nowrap">{fmtDate(p.dataThrough)}</span>
        <InfoButton open={head.open} onClick={head.toggle} controls={head.id} label="About this pack" />
      </p>
      <InfoPanel info={head}>
        Squads: {t1} {p.squads[t1].source}; {t2} {p.squads[t2].source}.
      </InfoPanel>

      <DataGap teams={[t1, t2]} comp={fx.competition} className="mt-6" />
      {p.chennai ? <ChennaiFile c={p.chennai} /> : null}
      <DidYouKnow facts={p.facts.top} />

      <Section id="h2h" title="Head to head" note={`${fx.format}s in the data since ${p.h2h.since?.slice(0, 4) ?? "–"}`}>
        <GapLine comp={fx.competition} teams={[t1, t2]} kind="results" />
        <div className="grid grid-cols-3 gap-3 mt-3 max-w-[720px]">
          <StatCard value={p.h2h.wins[t1]} label={`${t1} won`} accent={p.h2h.wins[t1] > p.h2h.wins[t2]} size="sm" />
          <StatCard value={p.h2h.wins[t2]} label={`${t2} won`} accent={p.h2h.wins[t2] > p.h2h.wins[t1]} size="sm" />
          <StatCard value={p.h2h.matches} label="matches" sample={p.h2h.other ? `${p.h2h.other} other results` : null} size="sm" />
        </div>
        <Table cols={[{ k: "date", label: "Date", f: (r) => fmtDate(r.date) }, { k: "venue", label: "Venue" }, { k: "result", label: "Result", f: (r) => (r.date >= "2025-01-01" && r.match_id ? <Link className="underline" to={`/matches/${r.match_id}`}>{r.result}</Link> : r.result) }]} rows={p.h2h.last5} />
        {p.h2h.last_turning && (p.h2h.last_turning.none
          ? <p className="mt-6 text-sm text-steel">Last meeting's turning point: {p.h2h.last_turning.none}</p>
          : <TurningNote x={p.h2h.last_turning} heading={`Last meeting's turning point${p.h2h.last_turning.date ? ` · ${fmtDate(p.h2h.last_turning.date)}` : ""}`}
              extra={<p className="text-[15px] mt-1">{p.h2h.last_turning.result}.</p>} />)}
      </Section>

      <Section id="form" title="Form" note="Last 5 in this format, newest first">
        <GapLine comp={fx.competition} teams={[t1, t2]} kind="results" />
        {[t1, t2].map((t) => (
          <div key={t} className="flex items-center gap-4 py-2"><span className="display text-xl w-40">{t}</span><FormStrip items={p.form[t]} /></div>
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
          group="team" rows={[t1, t2].flatMap((t) => ["pace", "spin", "unknown"].filter((k) => p.paceSpin[t][k]).map((k) => ({ team: t, ty: k, ...p.paceSpin[t][k] })))} />
      </Section>

      <Section id="matchups" title="Key matchups" note="Opposing squads, all matches in this format in the data. Balls faced exclude wides; outs credited to the bowler.">
        <GapLine comp={fx.competition} teams={[t1, t2]} kind="balls" />
        {p.matchups.length ? (<>
          <PackMatchup p={p} fx={fx} />
          <Table cols={[{ k: "batter", label: "Batter" }, { k: "bowler", label: "v Bowler" }, { k: "balls", label: "Balls", num: true },
            { k: "runs", label: "Runs", num: true }, { k: "outs", label: "Outs", num: true }, { k: "sr", label: "SR", num: true }]} rows={p.matchups} />
        </>) : <p className="text-steel">No pairs above the minimum balls.</p>}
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
            { k: "om", label: "Official M", num: true, f: (r) => r.official?.matches ?? "–" },
            { k: "or", label: "Official runs", num: true, f: (r) => r.official?.runs ?? "–" },
            { k: "ow", label: "Official wkts", num: true, f: (r) => r.official?.wickets ?? "–" },
            { k: "runs", label: "Data runs", num: true },
            { k: "sr", label: "SR", num: true, f: (r) => r.sr ?? "–" },
            { k: "wkts", label: "Data wkts", num: true },
            { k: "econ", label: "Econ", num: true, f: (r) => r.econ ?? "–" },
            { k: "since", label: "Data since", num: true, f: (r) => r.data_since ?? "–" },
            { k: "l10r", label: "Last 10: runs", num: true, f: (r) => r.last10.inns ? r.last10.runs : "–" },
            { k: "l10b", label: "Last 10: balls", num: true, f: (r) => r.last10.inns ? r.last10.balls : "–" },
          ]} rows={p.players[t]} stack min={900} />
        </Section>
      ))}
    </article>
  );
}

// The pair with the most balls between these squads, as a face-off card; the full card opens in a modal.
function PackMatchup({ p, fx }) {
  const [open, setOpen] = useState(null);
  const m = p.matchups[0];
  const g = { bowler: m.bowler, batter: m.batter, line: m, format: fx.format, chip: "Most balls between these squads",
    note: `${m.balls} balls faced in ${fx.format}s in the data.`, sample: `${m.balls} balls faced in ${fx.format}s in the data. The pair with the most balls between these squads.` };
  return (
    <div className="mb-6 max-w-[420px]">
      <MatchupCard g={g} onOpen={() => setOpen(g)} />
      <MatchupModal g={open} onClose={() => setOpen(null)} />
    </div>
  );
}
