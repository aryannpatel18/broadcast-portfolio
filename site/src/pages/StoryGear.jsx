// /stories/india-middle-order-gear. Data: data/stories/india-middle-order-gear.json (scripts/export_story_gear.py,
// from analysis/india-odi-batting). Rate stats only (fairness check). Copy: india-middle-order-gear.copy.js (Aryan). Layout parts: components/storyLayout.jsx.
// ?only=g1..g7&stage=social renders one graphic at 1200x675 for scripts/export_story_png.mjs.
import { Fragment, useRef } from "react";
import { Link, useSearchParams } from "react-router-dom";
import s from "../data/stories/india-middle-order-gear.json";
import list from "../data/storyList.json";
import { GRAPHICS } from "../components/storyGraphics.jsx";
import { useCrumb } from "../components/Crumbs.jsx";
import { fmtDate } from "../lib/format.js";
import { COPY } from "../data/stories/india-middle-order-gear.copy.js";
import { AboutAnalysis, Chapter, ChapterJump, ChapterNav, ProgressBar, PullQuote, ShareRow, StoryGraphic, useReading } from "../components/storyLayout.jsx";
import { readingTime, useTitle } from "../lib/story.js";

const meta = list.stories.find((x) => x.slug === s.slug);
const india = (rows) => rows.find((r) => r.team === "India");
const ord = (n) => `${n}${n % 100 > 10 && n % 100 < 14 ? "th" : { 1: "st", 2: "nd", 3: "rd" }[n % 10] || "th"}`;
const gear = india(s.g2.rows), big = india(s.g3), plain = india(s.g5.rows);

// Hero cards and share lines: every number read from the story JSON.
const KEY = [
  { big: <>{gear.top} <span className="text-steel text-[0.5em]">v</span> {gear.mid}</>, line: "Runs per 100 balls: India's top three v numbers 4 to 7." },
  { big: big.sr, line: `Runs per 100 balls by numbers 4 to 7 after a 150+ start: ${ord(big.rank)} of ${s.g3.length} teams.` },
  { big: <>{ord(plain.rank)} <span className="text-steel text-[0.5em]">of {s.g5.rows.length}</span></>, line: `Numbers 4 to 7 when the top three make 60 to 149: ${plain.sr} per 100 balls.` },
];
const CHAPTERS = [
  { id: "hook", title: "The hook", copy: "COPY_0", g: "g1", share: `Vizag: India's top three scored at ${s.g1.top.per100} per 100 balls. Numbers 4 to 7: ${s.g1.mid.per100}.` },
  { id: "gear-change", title: "The gear change", copy: "COPY_1", g: "g2", share: `India's top three score at ${gear.top} per 100 balls in ODIs. Numbers 4 to 7: ${gear.mid}.` },
  { id: "big-start", title: "After a big start", copy: "COPY_2", g: "g3", share: `When India's top three make 150+, numbers 4 to 7 score at ${big.sr} per 100 balls: ${ord(big.rank)} of ${s.g3.length} teams.` },
  { id: "lords", title: "Case study: Lord's", copy: "COPY_3", g: "g4", share: `Lord's: India were ${s.g4.handover.score}/${s.g4.handover.wkts} chasing ${s.g4.target}, then lost ${s.g4.window_wkts} wickets in 60 balls.` },
  { id: "fair-play", title: "Fair play", copy: "COPY_4", g: "g5", share: `When India's top three have an ordinary day, numbers 4 to 7 score at ${plain.sr} per 100 balls: ${ord(plain.rank)} of ${s.g5.rows.length} teams.` },
  { id: "bengaluru", title: "Three days later: Bengaluru", copy: "COPY_7", g: "g7", share: `India's run rate before and after Rohit's wicket: ${s.g7.matches.map((m) => `${m.place} ${m.before.rr} then ${m.after.rr}`).join(", ")}.` },
  { id: "next", title: "What's next", copy: "COPY_5", g: "g6", share: `Totals India posted batting first and still lost: ${s.g6.map((d) => d.total).join(", ")}.` },
];
const IDS = CHAPTERS.map((c) => c.id);
const QUOTE = "When India get a platform, they don't push on from it the way the best sides do.";   // Aryan's line, from COPY_2

function Copy({ id }) {
  const paras = COPY[id];
  if (!paras) return <p className="prose-serif my-5 border border-dashed border-[var(--hair)] p-4 text-steel"><b className="text-key">[{id}]</b> Placeholder: copy to come.</p>;
  return <div className="prose-serif my-5 max-w-[65ch]">{paras.map((t, i) => <p key={i} className="mt-0 mb-4">{t}</p>)}</div>;
}

export default function StoryGear() {
  const [q] = useSearchParams();
  useCrumb(meta.title);
  useTitle(meta.title);
  const ref = useRef(null);
  const { progress, current } = useReading(ref, IDS);
  const only = q.get("only");
  if (only && GRAPHICS[only]) {
    const G = GRAPHICS[only];
    return <div className="fixed inset-0 z-50 overflow-hidden" style={{ background: "#0a0e18" }}><G s={s} social /></div>;
  }
  const M = s.method;
  return (
    <article ref={ref} className="wrap page">
      <ProgressBar value={progress} />
      <header>
        <div className="eyebrow">Stories</div>
        <h1 className="page-title anim-rise">{meta.title}</h1>
        <p className="page-intro">Men's ODIs, Jan 2025 - Dec 2026. {meta.summary}</p>
        <p className="text-[14px] text-steel mt-4 mb-0"><b className="text-ink">By Aryan Patel</b> · {meta.date} · {readingTime(COPY)} · Data: Cricsheet ball-by-ball</p>
        <ul className="grid sm:grid-cols-3 gap-4 md:gap-6 m-0 mt-8 p-0 list-none">
          {KEY.map((k) => (
            <li key={k.line} className="card card-key card-pad fit">
              <div className="big whitespace-nowrap" style={{ "--big": "52px" }}>{k.big}</div>
              <p className="text-[15px] leading-snug text-steel mt-3 mb-0">{k.line}</p>
            </li>))}
        </ul>
      </header>

      <ChapterJump chapters={CHAPTERS} current={current} />
      <div className="lg:grid lg:grid-cols-[190px_minmax(0,1fr)] lg:gap-14 lg:mt-16">
        <ChapterNav chapters={CHAPTERS} current={current} />
        <div className="min-w-0">
          {CHAPTERS.map((c, i) => {
            const G = GRAPHICS[c.g];
            return (
              <Fragment key={c.id}>
                {c.id === "big-start" ? <PullQuote>{QUOTE}</PullQuote> : null}
                <Chapter n={i + 1} id={c.id} title={c.title}>
                  <Copy id={c.copy} />
                  <StoryGraphic slug={s.slug} g={c.g} name={c.title} share={c.share}><G s={s} /></StoryGraphic>
                </Chapter>
              </Fragment>);
          })}

          <ShareRow slug={s.slug} text={CHAPTERS[1].share} />
          <AboutAnalysis />

      <details className="card card-pad mt-10">
        <summary className="font-bold cursor-pointer">Methodology</summary>
        <Copy id="COPY_METHOD" />
        <ul className="text-[15px] leading-relaxed max-w-[75ch] pl-5">
          <li><b>Matches:</b> men's ODIs, {M.window}, from Cricsheet ball-by-ball data. {M.total_innings} innings across {Object.keys(M.innings).length} teams:{" "}
            {Object.entries(M.innings).map(([t, n]) => `${t} ${n}`).join(", ")}.</li>
          <li><b>Afghanistan</b> are not included: Cricsheet withholds every Afghanistan men's match.</li>
          <li><b>Positions:</b> batting order by first appearance at the crease. Top order 1-3, middle order 4-7.</li>
          <li><b>Top-order groups:</b> the top three's combined runs. A big start = 150+ (India n {M.fires_n}); an ordinary day = 60-149 (India n {M.avg_n}).</li>
          <li><b>Rates:</b> runs per 100 balls = runs off the bat per 100 balls faced (wides are not balls faced). Balls per dismissal = balls faced / times out.</li>
          <li><b>Why rates, not runs per innings:</b> when India's top three make 150+, India's 4-7 face {M.fair_india_balls} balls an innings against
            an average of {M.fair_avg_balls} for the other teams ({M.fair_gap_pct}% fewer). Fewer balls means fewer runs whatever the quality, so totals would be unfair to them.</li>
          <li><b>Handover:</b> the first ball a number-4 (or lower) batter is at the crease, counted when the top order has batted 10+ overs.</li>
          <li><b>Exclusions:</b> no-result and abandoned matches, and {M.excluded_reduced} reduced-overs innings for these teams. India's:{" "}
            {M.excluded_india.map((e) => `${e.score} v ${e.opponent}, ${fmtDate(e.date)}`).join("; ")}.</li>
          <li><b>Visakhapatnam, {fmtDate(s.g1.match.date)}, and Bengaluru, {fmtDate(s.g7.matches[1].date)}</b> fall after the window: they are shown only in the opening graphic and the Bengaluru chapter, and are in none of the other numbers.</li>
          <li><b>Before and after Rohit:</b> all runs an over, extras included. Before = the 60 legal balls up to and including his dismissal; after = every ball that followed.</li>
          <li><b>The {s.g7.reference.rr} line:</b> India's overs 41-50 in the window when none of Rohit, Kohli or Gill was batting at the start of over 41 ({s.g7.reference.n} innings).</li>
          <li><b>Small samples:</b> teams with fewer than 5 innings in a group are marked and shaded lighter (G3: {s.g3.filter((r) => r.small).map((r) => r.team).join(", ") || "none"}).</li>
          <li><b>Lord's</b> was a chase of {s.g4.target}: {s.g4.need_at_handover} needed at {s.g4.rrr_at_handover} an over at the handover, so wickets were part of the risk.</li>
        </ul>
        <p className="text-[13px] text-steel">India at a glance: big start {india(s.g3).sr} per 100 balls ({india(s.g3).rank} of {s.g3.length}); ordinary day {india(s.g5.rows).sr} ({india(s.g5.rows).rank} of {s.g5.rows.length}).</p>
      </details>

      <p className="mt-10 border-t-2 border-ink pt-4 font-bold">Next: India's bowling <span className="text-steel font-normal">(coming soon)</span></p>
      <p className="text-[14px]"><Link to="/stories" className="underline">All stories</Link></p>
        </div>
      </div>
    </article>
  );
}
