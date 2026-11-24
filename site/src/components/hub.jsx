// Season hub building blocks (docs/nav-hubs-plan.md), shared by /bbl and /wpl. Every number comes from the league JSON
// passed in. Team colours (data/team_colours.csv, confirmed by Aryan) appear ONLY as stripes and chips.
// Decluttered (docs/declutter-brief.md): one black panel per section, coverage as dots, caveats behind (i).
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import Stage from "./Stage.jsx";
import { fixtureState, fmtDate } from "../lib/format.js";
import { Dot, FactText, Note } from "./Dot.jsx";

export const SECTIONS = [["overview", "Overview"], ["teams", "Teams"], ["players", "Players"], ["venues", "Venues"], ["fixtures", "Fixtures"], ["stats", "Stats"], ["method", "Method"]];
export const sgn = (v, d = 2) => (v == null ? "–" : `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(d)}`);
export const pct = (a, b) => (b ? Math.round((100 * a) / b) : 0);
export const f1 = (v) => (v == null ? "–" : v.toFixed(1));
export const f2 = (v) => (v == null ? "–" : v.toFixed(2));

export function Stripe({ c, w = 6, className = "" }) {
  return <span aria-hidden="true" className={`inline-block self-stretch shrink-0 ${className}`}
    style={{ width: w, background: c ? `linear-gradient(${c.primary} 0 60%, ${c.secondary} 60% 100%)` : "var(--rule)" }} />;
}

export function TeamChip({ team, c }) {
  return <span className="inline-flex items-stretch gap-1.5 display text-[11px] leading-none"><Stripe c={c} w={4} /><span className="py-0.5">{team}</span></span>;
}

export function Btn({ on, onClick, children, ...rest }) {
  return <button onClick={onClick} aria-pressed={on} {...rest}
    className={`display text-xs px-3 py-2 border ${on ? "bg-panel text-panel-ink border-acc" : "border-rule hover:text-live"}`}>{children}</button>;
}

export function More({ label, children, open = false }) {
  return (
    <details className="mt-4 border-t border-rule pt-3 group" open={open}>
      <summary className="display text-[12px] cursor-pointer select-none hover:text-live">{label}</summary>
      <div className="mt-2">{children}</div>
    </details>
  );
}

export function Table({ head, rows, right = [], min = 560 }) {
  return (
    <div className="overflow-x-auto -mx-4 px-4 mt-2">
      <table className="w-full text-[14px]" style={{ minWidth: min }}>
        <thead><tr className="text-left text-steel">
          {head.map((h, i) => <th key={h + i} className={`display text-[11px] py-1 pr-3 ${right.includes(i) ? "text-right" : ""}`}>{h}</th>)}
        </tr></thead>
        <tbody>{rows.map((r, j) => (
          <tr key={j} className="border-t border-rule">{r.map((c, i) => <td key={i} className={`py-1.5 pr-3 ${right.includes(i) ? "num text-right" : ""}`}>{c}</td>)}</tr>))}
        </tbody>
      </table>
    </div>
  );
}

function useCountdown(date) {
  const [now, setNow] = useState(null);
  useEffect(() => { setNow(Date.now()); const t = setInterval(() => setNow(Date.now()), 60000); return () => clearInterval(t); }, []);
  if (now == null) return null;
  const ms = new Date(`${date}T00:00:00`).getTime() - now;
  return ms <= 0 ? { started: true } : { days: Math.floor(ms / 864e5), hours: Math.floor((ms % 864e5) / 36e5) };
}

export function Hero({ kicker, title, sub, match1, colours, story, links }) {
  const cd = useCountdown(match1.date);
  return (
    <section id="overview" className="grid grid-cols-12 gap-x-4 md:gap-x-6 gap-y-6 pt-8 scroll-mt-28">
      <div className="col-span-12 lg:col-span-7">
        <div className="display text-sm text-live">{kicker}</div>
        <h1 className="head text-[2.4rem] md:text-[3.6rem] leading-[1.05] mt-2 anim-rise">{title}</h1>
        <p className="mt-3 text-lg max-w-[65ch]">{sub}</p>
        <div className="border-l-[3px] border-live pl-4 mt-8 max-w-[65ch]">
          <div className="display text-xs text-live">{story.kicker}</div>
          <div className="mt-2 flex items-baseline gap-3 flex-wrap">
            <span className="num text-[2.6rem] leading-none text-live">{story.big}</span>
            <span className="text-[16px]"><FactText text={story.line} />{story.sample ? <Note label="Sample">{story.sample}</Note> : null}</span>
          </div>
        </div>
      </div>
      <div className="col-span-12 lg:col-span-5">
        <div className="data-panel cut p-5">
          <div className="display text-xs" style={{ color: "var(--acc)" }}>Countdown · {match1.matchNo} · {fmtDate(match1.date)}</div>
          <div className="flex gap-6 mt-3">
            {cd?.started ? <span className="head text-3xl">Under way</span> : [["days", cd?.days], ["hours", cd?.hours]].map(([l, v]) => (
              <div key={l}><div className="num text-[3.4rem] leading-none">{v == null ? "–" : v}</div><div className="display text-[11px] opacity-75 mt-1">{l}</div></div>))}
          </div>
          <div className="mt-4 flex flex-col gap-1.5 text-[15px]">
            <TeamChip team={match1.team1} c={colours[match1.team1]} /><TeamChip team={match1.team2} c={colours[match1.team2]} />
          </div>
          <div className="text-sm mt-2 opacity-80">{match1.venue}</div>
        </div>
        <ul className="mt-4 grid grid-cols-2 gap-2">
          {links.map((l) => (
            <li key={l.label}>{l.to.startsWith("#")
              ? <a href={l.to} className="block border border-rule px-3 py-2 display text-[12px] hover:text-live">{l.label} →</a>
              : <Link to={l.to} className="block border border-rule px-3 py-2 display text-[12px] hover:text-live">{l.label} →</Link>}</li>))}
        </ul>
      </div>
    </section>
  );
}

export function SubNav({ sections = SECTIONS }) {
  const [cur, setCur] = useState(sections[0][0]);
  useEffect(() => {
    const els = sections.map(([id]) => document.getElementById(id)).filter(Boolean);
    const io = new IntersectionObserver((es) => {
      const v = es.filter((e) => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top)[0];
      if (v) setCur(v.target.id);
    }, { rootMargin: "-120px 0px -60% 0px" });
    els.forEach((e) => io.observe(e));
    return () => io.disconnect();
  }, []);
  return (
    <div className="sticky top-[49px] z-30 bg-studio border-b border-rule mt-10 -mx-4 px-4">
      <ul className="flex gap-1 overflow-x-auto [scrollbar-width:none] [&::-webkit-scrollbar]:hidden" aria-label="On this page">
        {sections.map(([id, l]) => (
          <li key={id}>
            <a href={`#${id}`} aria-current={cur === id ? "location" : undefined}
              className={`display text-[12px] px-3 py-2 inline-block whitespace-nowrap border-b-[3px] ${cur === id ? "border-live" : "border-transparent hover:text-live"}`}>{l}</a>
          </li>))}
      </ul>
    </div>
  );
}

export function SectionHead({ id, kicker, title, children }) {
  return (
    <div id={id} className="scroll-mt-28 pt-16 md:pt-24">
      <div className="rule2 mb-4" />
      <div className="display text-sm text-live">{kicker}</div>
      <h2 className="head text-3xl md:text-4xl mt-1">{title}</h2>
      {children ? <p className="mt-2 max-w-[65ch] text-[16px]">{children}</p> : null}
    </div>
  );
}

export function PhaseBars({ phases, league, labels }) {
  const max = Math.max(...labels.flatMap(([k]) => [phases[k].bat ?? 0, phases[k].bowl ?? 0, league[k] ?? 0]));
  return (
    <div className="space-y-3">
      {labels.map(([k, l]) => (
        <div key={k}>
          <div className="display text-[11px] text-steel flex justify-between"><span>{l}</span><span>league {league[k]?.toFixed(2)}</span></div>
          {[["Scored", phases[k].bat, phases[k].batBalls], ["Conceded", phases[k].bowl, phases[k].bowlBalls]].map(([n, v, b]) => (
            <div key={n} className="flex items-center gap-2 mt-1 text-[13px]">
              <span className="w-[68px] shrink-0">{n}</span>
              <div className="relative flex-1 h-3 bg-[var(--rule-soft)]">
                <div className="absolute inset-y-0 left-0" style={{ width: `${((v ?? 0) / max) * 100}%`, background: n === "Scored" ? "var(--ink)" : "var(--steel)" }} />
                <div className="absolute inset-y-[-3px] w-[2px] bg-live" style={{ left: `${(league[k] / max) * 100}%` }} title="league rate" />
              </div>
              <span className="num w-[44px] text-right">{v?.toFixed(2) ?? "–"}</span>
              <span className="text-steel text-[11px] w-[64px] text-right">{b} balls</span>
            </div>))}
        </div>))}
      <div className="text-[11px] text-steel">Runs an over. Coloured mark = league rate.</div>
    </div>
  );
}

// Three numbers per card: batters runs + SR + swing; bowlers wickets + economy + swing (or the tab's own third number).
export function cardNums(kind, n, third) {
  if (!n) return [["–", kind === "bat" ? "runs" : "wickets"], ["–", kind === "bat" ? "strike rate" : "economy"], third];
  return kind === "bat"
    ? [[n.runs, `runs (${n.bf} balls)`], [f1(n.sr), "strike rate"], third]
    : [[n.wkts, `wickets (${n.m} M)`], [f2(n.econ), "economy"], third];
}

export function PlayerCard({ name, team, c, role, nums, verdict, pid }) {
  return (
    <div className="flex border border-rule bg-[color-mix(in_srgb,var(--studio)_92%,var(--ink))]">
      <Stripe c={c} w={5} />
      <div className="p-3 flex-1 min-w-0">
        <div className="head text-[19px] leading-tight">{pid ? <Link className="hover:text-live" to={`/players/${pid}`}>{name}</Link> : name}</div>
        <div className="display text-[11px] text-steel mt-0.5 truncate">{team} · {role}</div>
        <div className="grid grid-cols-3 gap-2 mt-3">
          {nums.map(([v, l]) => <div key={l}><div className="num text-[18px] leading-none">{v}</div><div className="display text-[10px] text-steel mt-1">{l}</div></div>)}
        </div>
        {verdict ? <div className={`text-[13px] mt-3 ${verdict.startsWith("clearly positive") ? "text-live" : "text-steel"}`}>{verdict[0].toUpperCase() + verdict.slice(1)}</div> : null}
      </div>
    </div>
  );
}

export function KeyPlayers({ list, c }) {
  return (
    <div className="grid sm:grid-cols-2 gap-2">
      {list.map((p) => (
        <PlayerCard key={p.name + p.kind} pid={p.pid} name={p.name} team={p.kind === "bat" ? "batter" : "bowler"} c={c} role={p.role}
          nums={cardNums(p.kind, p.nums, p.basis === "swing" ? [sgn(p.adj), `swing ± ${f2(p.margin)}`] : ["–", `not ranked: by ${p.basis}`])}
          verdict={p.verdict} />))}
    </div>
  );
}

export function GraphicToggle({ id, filename, footer, children }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="mt-5">
      <Btn on={open} onClick={() => setOpen(!open)} aria-expanded={open}>{open ? "Hide graphic" : "Graphic / Export PNG"}</Btn>
      {open && <div className="mt-4 max-w-[760px]"><Stage id={id} dataThrough={footer.dataThrough} filename={filename} footer={footer}>{children}</Stage></div>}
    </div>
  );
}

export const TYPE_MIN = 80; // bowler type known for under 80% of balls -> "may be incomplete" (footnote: TypeNote)
export function TypeNote() {
  return null; // the bowler-type caveat now sits behind (i) on each venue card's spin share
}

export function VenueCard({ v, tag, extra }) {
  return (
    <div className="border-t-[3px] border-ink pt-3 flex flex-col">
      <div className="display text-[12px] text-live">{v.label}</div>
      <div className="head text-[20px] leading-tight mt-1">{v.venue}</div>
      <dl className="grid grid-cols-2 gap-x-4 gap-y-2 mt-3 text-[13px]">
        <div><dt className="text-steel display text-[10px]">Matches</dt><dd className="num text-[18px]">{v.matches}</dd></div>
        <div><dt className="text-steel display text-[10px]">Par (avg 1st inns)</dt><dd className="num text-[18px]">{f1(v.par)}</dd></div>
        <div><dt className="text-steel display text-[10px]">Bat first won</dt><dd className="num text-[18px]">{v.batFirstWon} of {v.results}</dd></div>
        <div><dt className="text-steel display text-[10px]">Chasing won</dt><dd className="num text-[18px]">{v.chaseWon} of {v.results}</dd></div>
        <div className="col-span-2"><dt className="text-steel display text-[10px]">Spin share of balls</dt>
          <dd>{v.spinPct == null ? <span className="text-steel">Not in the data yet<Dot k="no" why="bowler types not in the data yet" /></span>
            : <><span className="num text-[18px]">{f1(v.spinPct)}%</span>{v.typeKnownPct < TYPE_MIN ? <Dot k="warn" why={`bowler type known for only ${f1(v.typeKnownPct)}% of balls`} /> : null}
              <Note label="Bowler types">Counts only balls whose bowler type is known: {f1(v.typeKnownPct)}% here. Under {TYPE_MIN}% known, the share may be incomplete.</Note></>}</dd></div>
      </dl>
      {tag ? <div className="mt-3">{tag}</div> : null}
      {extra ? <div className="text-[13px] mt-2 text-steel">{extra}</div> : null}
    </div>
  );
}

export function Fixtures({ rows, colours, show = 10 }) {
  const [all, setAll] = useState(false);
  rows = rows.filter((f) => fixtureState(f) === "upcoming");
  const list = all ? rows : rows.slice(0, show);
  return (
    <>
      <ul className="mt-4">
        {list.map((f) => (
          <li key={f.slug} className="border-t border-rule py-2.5 grid grid-cols-12 gap-x-3 gap-y-1 items-baseline">
            <span className="col-span-4 sm:col-span-2 num text-[14px]">{fmtDate(f.date)}</span>
            <span className="col-span-8 sm:col-span-2 display text-[11px] text-steel">{f.matchNo}</span>
            <span className="col-span-12 sm:col-span-5 flex flex-wrap gap-x-3 gap-y-1"><TeamChip team={f.team1} c={colours[f.team1]} /><span className="text-steel text-[12px]">v</span><TeamChip team={f.team2} c={colours[f.team2]} /></span>
            <span className="col-span-8 sm:col-span-2 text-[13px] text-steel">{f.venue}</span>
            <span className="col-span-4 sm:col-span-1 text-right">
              {f.pack === "published" ? <Link className="underline display text-[11px]" to={`/matches/upcoming/${f.slug}`}>Pack →</Link>
                : <span className="text-[12px] text-steel">{f.pack === "draft" ? "Pack coming" : "No pack"}</span>}
            </span>
          </li>))}
      </ul>
      {rows.length > show && <div className="mt-3"><Btn on={all} onClick={() => setAll(!all)}>{all ? "Show fewer" : `See all ${rows.length} fixtures`}</Btn></div>}
    </>
  );
}

export function StatStrip({ items }) {
  return (
    <div className="grid grid-cols-12 gap-3 mt-4">
      {items.map(([k, v]) => (
        <div key={k} className="col-span-12 sm:col-span-6 lg:col-span-4 border-t-[3px] border-ink pt-3">
          <div className="display text-xs text-live">{k}</div>
          <div className="mt-1 text-[15px]">{v}</div>
        </div>))}
    </div>
  );
}

export function Method({ children }) {
  return (
    <div id="method" className="scroll-mt-28 pt-16 md:pt-24">
      <div className="rule2 mb-4" />
      <details>
        <summary className="cursor-pointer select-none"><span className="display text-sm text-live">Method</span>
          <span className="head text-2xl md:text-3xl ml-3">Rules, sources and coverage</span></summary>
        <div className="mt-3">{children}</div>
      </details>
    </div>
  );
}
