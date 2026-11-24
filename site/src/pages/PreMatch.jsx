// /matches/pre-match: what a notes pack is, the next pack per audience, anatomy of a real pack, the printable sample PDF,
// and the archived NZ v India sample. Data: src/data/prematch.json (scripts/export_prematch.py); every number from the packs.
import { Link } from "react-router-dom";
import d from "../data/prematch.json";
import meta from "../data/meta.json";
import { fixtureState, fmtDate } from "../lib/format.js";
import Cov from "../components/Cov.jsx";
import { SectionHead } from "../components/hub.jsx";

const Badge = ({ b }) => <span className={`cov ${b === "verified" ? "cov-clear" : "cov-unchecked"}`}>{b}</span>;

export default function PreMatch() {
  const s = d.sample;
  const next = d.next.filter((n) => n.pack && fixtureState(n.pack) === "upcoming");
  return (
    <article className="mx-auto max-w-[1200px] px-4 pt-10 pb-16">
      <div className="display text-sm text-live">Match Centre · Pre-match notes</div>
      <h1 className="head text-[2.3rem] md:text-[3.8rem] leading-[1.05] mt-2 anim-rise max-w-[980px]">Pre-match notes: a commentator's pack for every fixture</h1>
      <p className="mt-4 text-lg max-w-3xl">
        Each pack holds head to head, venue, form, matchups, milestones and the rare facts worth saying on air, rebuilt from data through {fmtDate(meta.dataThrough)} on every refresh.
        Packs carry a badge (<Badge b="auto-checked" /> every automated check passed, <Badge b="verified" /> checked by hand against ESPNcricinfo) and each fact a coverage tag
        (<Cov c="clear" />, <Cov c="gap" />, <Cov c="unchecked" />).
      </p>
      <p className="mt-3"><Link to="/matches/upcoming" className="display text-[13px] underline">All packs →</Link></p>

      <SectionHead id="next" kicker="Next up" title="The next pack for each audience" />
      <ul className="grid grid-cols-12 gap-4 mt-4">
        {next.map((n) => {
          const p = n.pack;
          return (
            <li key={n.key} className="col-span-12 sm:col-span-6 lg:col-span-3 border-t-[3px] border-ink pt-3 flex flex-col">
              <div className="display text-[12px] text-live">{n.label}</div>
              <div className="num text-[14px] mt-1">{fmtDate(p.date)}</div>
              <Link to={`/matches/upcoming/${p.slug}`} className="display text-xl leading-tight mt-1 hover:text-live">{p.teams}</Link>
              <div className="text-[13px] text-steel">{p.match} · {p.venue}</div>
              {p.fact ? <p className="text-[15px] mt-3 flex-1">{p.fact.text} <Cov c={p.fact.coverage} note={p.fact.note} />
                {p.fact.coverage !== "clear" ? <span className="block text-[12px] text-steel mt-1">No fact in this pack is cleared yet: this is its top fact, with its tag.</span> : null}</p>
                : <p className="text-[14px] text-steel mt-3 flex-1">No facts passed the checks for this fixture.</p>}
              <div className="mt-3 flex items-center gap-3"><Link to={`/matches/upcoming/${p.slug}`} className="display text-[12px] underline">Open the pack →</Link><Badge b={p.badge} /></div>
            </li>);
        })}
        {!next.length && <li className="col-span-12 text-steel">No published packs coming up.</li>}
      </ul>

      <SectionHead id="inside" kicker="Inside a pack" title={`${s.teams}, ${s.match}`}>{s.series} · {fmtDate(s.date)} · {s.venue}. One real example per section, pulled from the pack.</SectionHead>
      <ol className="mt-4">
        {d.anatomy.map((a, i) => (
          <li key={a.title} className="border-t border-rule py-4 grid grid-cols-12 gap-x-6 gap-y-2">
            <div className="col-span-12 md:col-span-4">
              <div className="flex items-baseline gap-3"><span className="num text-[13px] text-steel">{String(i + 1).padStart(2, "0")}</span>
                <Link to={`/matches/upcoming/${s.slug}#${a.id}`} className="display text-xl hover:text-live">{a.title}</Link></div>
              <p className="text-[14px] text-steel mt-1 md:pl-8">{a.what}</p>
            </div>
            <blockquote className="col-span-12 md:col-span-8 border-l-[3px] border-[var(--acc)] pl-4 text-[16px] self-center">
              {a.example}{a.fact ? <> <Cov c={a.fact.coverage} note={a.fact.note} />{a.fact.sample ? <span className="text-[12px] text-steel ml-2">sample: {a.fact.sample}</span> : null}</> : null}
            </blockquote>
          </li>))}
      </ol>

      <div className="grid grid-cols-12 gap-6 mt-14">
        <section id="print" className="col-span-12 md:col-span-7 self-start data-panel cut p-5 sm:p-6">
          <div className="display text-[12px]" style={{ color: "var(--acc)" }}>Print it</div>
          <h2 className="display text-2xl mt-1">The {s.series} {s.match} pack as a PDF</h2>
          <p className="text-[15px] mt-2 opacity-90">A4, as a commentator would carry it into the box. Generated from the pack page at every site build (data through {fmtDate(s.dataThrough)}).</p>
          <div className="flex flex-wrap gap-3 mt-4">
            <a href={s.pdf} download className="display text-[13px] bg-live px-4 py-2">Download the PDF</a>
            <Link to={`/matches/upcoming/${s.slug}`} className="display text-[13px] border border-white/40 px-4 py-2">Open it on the site</Link>
          </div>
        </section>
        <section id="archive" className="col-span-12 md:col-span-5 border-t-[3px] border-double border-ink pt-3">
          <div className="display text-[12px] text-steel">Archived sample · {fmtDate(d.archive.date)}</div>
          <h2 className="display text-xl mt-1">{d.archive.title}</h2>
          <p className="text-[13px] text-steel">{d.archive.venue}</p>
          <ul className="mt-2 space-y-1 text-[15px] list-disc pl-5">{d.archive.lines.map((l) => <li key={l}>{l}</li>)}</ul>
          <p className="text-[12px] text-steel mt-2">{d.archive.note}</p>
          <p className="mt-2 text-[14px]"><Link className="underline" to={`/matches/${d.archive.id}`}>How the match went</Link> · <Link className="underline" to="/matches/live">Live notes from the same match</Link></p>
        </section>
      </div>

      <div className="border-t-[3px] border-double border-ink pt-4 mt-14 flex flex-wrap items-center gap-x-6 gap-y-3">
        <p className="text-[17px] flex-1 min-w-[220px]">Need a pack for a fixture not listed? Tell me.</p>
        <Link to="/contact" className="display text-[13px] bg-live px-4 py-2">Contact</Link>
      </div>
    </article>
  );
}
