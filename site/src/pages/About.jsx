// /about: who Aryan is, what he's open to and what he can deliver. Copy supplied by Aryan (24 Nov 2026); no playing role, no social links.
import { Link } from "react-router-dom";
import ContactCta from "../components/ContactCta.jsx";
import { PERFORMANCE_URL } from "../lib/contact.js";

const OPEN_TO = ["Broadcast stats & graphics", "Commentary and production notes", "Performance analysis", "Video analysis", "Cricket data analysis"];
const DELIVER = [
  ["A notes pack for any fixture", "Head to head, form, venue and matchups, with lines ready for commentary.", "/matches/upcoming"],
  ["Match graphics", "16:9 on-air graphics built from the numbers, with source and sample on every frame.", "/graphics"],
  ["A season preview", "Teams, players to watch, venues and phase-by-phase stats for a league or series.", "/competitions/bbl"],
  ["A player or matchup report", "Records by competition, matchups against bowlers and batters, pace v spin.", "/players"],
];

// Credentials, newest first (Aryan, 8 Dec 2026).
const CREDS = [
  { title: "Sports Performance Analytics Specialization", by: "University of Michigan (Coursera)", date: "Dec 2026", extra: "5 courses",
    line: "Win-probability, prediction and machine-learning models built on real sports data, the methods behind this site's win-chance and Match Swingers work.",
    verify: "https://coursera.org/verify/specialization/84MLEERV70HI" },
  { title: "Sports Analytics", by: "Rajasthan Royals", date: "Jan 2024", extra: null,
    line: "Applied cricket analytics from an IPL franchise's own programme.", verify: null },
];

export default function About() {
  return (
    <article className="mx-auto max-w-[1200px] px-4 pt-10 pb-16">
      <div className="display text-sm text-live">About</div>
      <h1 className="head text-[2.4rem] md:text-[4rem] leading-[1.05] mt-2 anim-rise">Aryan Patel - cricket analyst</h1>
      <div className="grid grid-cols-12 gap-x-3 md:gap-x-6 gap-y-10 mt-8">
        <div className="col-span-12 md:col-span-7 space-y-4 text-[17px] leading-relaxed">
          <p>I played competitive cricket for 10+ years and represented the Baroda Cricket Association at U-14 level. I'm a Computer Science graduate, based in Vadodara.</p>
          <p>On this site you'll find <Link className="underline" to="/matches/upcoming">notes packs</Link> for upcoming fixtures, <Link className="underline" to="/matches/live">live match notes</Link>, <Link className="underline" to="/graphics">on-air graphics</Link> and original metrics (<Link className="underline" to="/analysis/swingers">Match Swingers</Link>, <Link className="underline" to="/analysis/turning-points">Turning Points</Link>, <Link className="underline" to="/analysis/captains-call">Captain's Call</Link>). The numbers come from Cricsheet ball-by-ball data, and each page states its sample and the period it covers.</p>
          <p>I also built my own video analysis tool (ball tagging, pitch maps, wagon wheels, AI pose analysis of batters) and a performance analysis portfolio for teams.</p>
          <ul className="pt-2 text-[15px] space-y-1">
            <li><span className="display text-[12px] text-steel mr-2">Performance analysis portfolio</span>
              {PERFORMANCE_URL ? <a className="underline" href={PERFORMANCE_URL} target="_blank" rel="noreferrer">open</a> : <span className="text-steel">link coming soon</span>}</li>
            <li><span className="display text-[12px] text-steel mr-2">Video analysis tool</span><Link className="underline" to="/contact">demo on request</Link></li>
          </ul>
        </div>
        <aside className="col-span-12 md:col-span-5">
          <div className="data-panel cut p-5">
            <div className="display text-[12px]" style={{ color: "var(--acc)" }}>Open to</div>
            <ul className="mt-3 space-y-1.5 text-[16px]">{OPEN_TO.map((o) => <li key={o} className="border-t border-white/15 pt-1.5">{o}</li>)}</ul>
            <p className="mt-4 text-[14px] opacity-80">Freelance, contract or full-time. Remote or on-site.</p>
          </div>
        </aside>
      </div>
      <h2 className="display text-2xl sm:text-3xl border-b border-rule pb-2 mt-14">What I can deliver this week</h2>
      <ul className="grid sm:grid-cols-2 gap-x-6">
        {DELIVER.map(([t, d, to]) => (
          <li key={t} className="border-b border-rule py-4">
            <Link to={to} className="group block"><span className="display text-xl group-hover:text-live">{t} <span aria-hidden="true">→</span></span>
              <span className="block text-[15px] text-steel mt-1">{d}</span></Link>
          </li>))}
      </ul>
      <section className="mt-14" aria-labelledby="credentials">
        <h2 id="credentials" className="display text-2xl sm:text-3xl border-b border-rule pb-2">Credentials</h2>
        <ul className="grid sm:grid-cols-2 gap-x-6">
          {CREDS.map((c) => (
            <li key={c.title} className="border-b border-rule py-4 max-w-[65ch]">
              <div className="display text-[17px]">{c.title}</div>
              <div className="text-[14px] text-steel mt-0.5">{c.by}{c.date ? <> · <span className="num">{c.date}</span></> : null}{c.extra ? ` · ${c.extra}` : ""}</div>
              {c.line ? <p className="text-[15px] mt-1.5">{c.line}</p> : null}
              {c.verify ? <a className="text-[14px] underline inline-block mt-1.5" href={c.verify} target="_blank" rel="noopener">Verify ↗</a> : null}
            </li>))}
        </ul>
      </section>
      <ContactCta className="mt-12" pitch />
    </article>
  );
}
