// /matches/pre-match: what a notes pack is, the next pack per audience, anatomy of a real pack, the printable sample PDF,
// and the archived NZ v India sample. Data: src/data/prematch.json (scripts/export_prematch.py); every number from the packs.
// Decluttered (docs/declutter-brief.md): one dot per fact, details behind (i), badges explained once in Method.
import { Link } from "react-router-dom";
import d from "../data/prematch.json";
import meta from "../data/meta.json";
import { fixtureState, fmtDate } from "../lib/format.js";
import DataGap from "../components/DataGap.jsx";
import { Fact, InfoButton, InfoPanel, Legend, Note, useInfo } from "../components/Dot.jsx";

function H2({ id, kicker, title, children }) {
  return (
    <div id={id} className="mt-16 md:mt-24 scroll-mt-20">
      <div className="rule2 mb-4" />
      <div className="display text-[12px] text-live">{kicker}</div>
      <h2 className="head text-[1.8rem] md:text-[2.6rem] leading-tight mt-1">{title}</h2>
      {children ? <p className="text-[16px] mt-2 max-w-[65ch]">{children}</p> : null}
    </div>
  );
}

function Archive({ a }) {
  const info = useInfo();
  return (
    <section id="archive" className="col-span-12 md:col-span-5 border-t-[3px] border-double border-ink pt-3">
      <div className="display text-[12px] text-steel">Archived sample · {fmtDate(a.date)}</div>
      <h3 className="display text-xl mt-1">{a.title}<InfoButton open={info.open} onClick={info.toggle} controls={info.id} label="About this sample" /></h3>
      <InfoPanel info={info}>{a.venue}. {a.note}</InfoPanel>
      <ul className="mt-3 space-y-2 text-[16px] list-disc pl-5 max-w-[65ch]">{a.lines.map((l) => <li key={l}>{l}</li>)}</ul>
      <p className="mt-3 text-[15px]"><Link className="underline" to={`/matches/${a.id}`}>How the match went</Link> · <Link className="underline" to="/matches/live">Live notes from the same match</Link></p>
    </section>
  );
}

export default function PreMatch() {
  const s = d.sample;
  const next = d.next.filter((n) => n.pack && fixtureState(n.pack) === "upcoming");
  return (
    <article className="mx-auto max-w-[1200px] px-4 pt-8 pb-16">
      <div className="display text-sm text-live">Pre-match notes</div>
      <h1 className="head text-[2.3rem] md:text-[3.8rem] leading-[1.05] mt-2 anim-rise max-w-[980px]">A commentator's pack for every fixture</h1>
      <p className="mt-4 text-lg max-w-[65ch]">Head to head, venue, form, matchups, milestones and the rare facts worth saying on air, rebuilt on every refresh. <Link to="/matches/upcoming" className="underline whitespace-nowrap">All packs</Link></p>
      <Legend className="mt-5" />

      <H2 id="next" kicker="Next up" title="The next pack for each audience" />
      <ul className="grid grid-cols-12 gap-x-3 md:gap-x-8 gap-y-10 mt-6">
        {next.map((n) => {
          const p = n.pack;
          return (
            <li key={n.key} className="col-span-12 md:col-span-6 border-t-[3px] border-ink pt-3">
              <div className="display text-[12px] text-live">{n.label} · <span className="num">{fmtDate(p.date)}</span></div>
              <Link to={`/matches/upcoming/${p.slug}`} className="display text-2xl leading-tight mt-1 block hover:text-live">{p.teams}</Link>
              <div className="text-[14px] text-steel">{p.match} · {p.venue}{p.venueFull && p.venueFull !== p.venue ? <Note label="Full ground name">{p.venueFull}</Note> : null}</div>
              <DataGap teams={p.teams.split(" v ")} comp={p.competition} className="mt-2" />
              {p.fact ? <Fact f={p.fact} className="mt-3 max-w-[65ch]" textClass="text-[16px]"
                extra={p.fact.coverage !== "clear" ? "No fact in this pack is checked yet, so this is its top fact" : null} />
                : <p className="text-[15px] text-steel mt-3">No facts passed the checks for this fixture.</p>}
              <Link to={`/matches/upcoming/${p.slug}`} className="display text-[12px] underline inline-block mt-3">Open the notes →</Link>
            </li>);
        })}
        {!next.length && <li className="col-span-12 text-steel">No published packs coming up.</li>}
      </ul>

      <H2 id="inside" kicker="Inside a pack" title={`${s.teams}, ${s.match}`}>One real example per section, from the {s.series} pack ({s.venue}, {fmtDate(s.date)}).</H2>
      <ol className="mt-6">
        {d.anatomy.map((a, i) => (
          <li key={a.title} className="border-t border-rule py-5 grid grid-cols-12 gap-x-3 md:gap-x-8 gap-y-2">
            <div className="col-span-12 md:col-span-4">
              <div className="flex items-baseline gap-3"><span className="num text-[13px] text-steel">{String(i + 1).padStart(2, "0")}</span>
                <Link to={`/matches/upcoming/${s.slug}#${a.id}`} className="display text-xl hover:text-live">{a.title}</Link></div>
              <p className="text-[14px] text-steel mt-1 md:pl-8">{a.what}</p>
            </div>
            <div className="col-span-12 md:col-span-8 border-l-[3px] border-[var(--acc)] pl-4 self-center max-w-[65ch]">
              {a.fact ? <Fact f={a.fact} textClass="text-[16px]" /> : <p className="text-[16px]">{a.example}{a.note ? <Note label="Method">{a.note}</Note> : null}</p>}
            </div>
          </li>))}
      </ol>

      <div className="grid grid-cols-12 gap-x-3 md:gap-x-8 gap-y-8 mt-16 md:mt-24">
        <section id="print" className="col-span-12 md:col-span-7 self-start data-panel cut p-5 sm:p-6">
          <div className="display text-[12px]" style={{ color: "var(--acc)" }}>Print it</div>
          <h2 className="display text-2xl mt-1">The {s.series} {s.match} pack as a PDF</h2>
          <p className="text-[15px] mt-2 opacity-90 max-w-[60ch]">A4, as a commentator would carry it into the box.</p>
          <div className="flex flex-wrap gap-3 mt-4">
            <a href={s.pdf} download className="display text-[13px] bg-live px-4 py-2">Download the PDF</a>
            <Link to={`/matches/upcoming/${s.slug}`} className="display text-[13px] border border-white/40 px-4 py-2">Open it on the site</Link>
          </div>
        </section>
        <Archive a={d.archive} />
      </div>

      <section id="method" className="mt-16 md:mt-24 border-t border-rule pt-4 max-w-[65ch]">
        <h2 className="display text-[13px] text-steel">Method</h2>
        <ul className="text-[14px] text-steel mt-2 space-y-1.5 list-disc pl-5">
          <li>Each pack is built from Cricsheet ball-by-ball data through {fmtDate(meta.dataThrough)} and rebuilt on every refresh.</li>
          <li>A pack is published once its fixture is official and every automated check passes ("Checked automatically"). "Verified by hand" means every line was ticked against ESPNcricinfo.</li>
          <li>Each fact's dot comes from the coverage audit: green when the matches behind it are all accounted for, amber when matches may be missing or the line still needs a check before air, grey when the coverage hasn't been audited.</li>
          <li>The PDF is printed from the pack page at every site build (data through {fmtDate(s.dataThrough)}).</li>
        </ul>
      </section>

      <div className="border-t-[3px] border-double border-ink pt-4 mt-16 flex flex-wrap items-center gap-x-6 gap-y-3">
        <p className="text-[17px] flex-1 min-w-[220px]">Need a pack for a fixture not listed? Tell me.</p>
        <Link to="/contact" className="display text-[13px] bg-live px-4 py-2">Contact</Link>
      </div>
    </article>
  );
}
