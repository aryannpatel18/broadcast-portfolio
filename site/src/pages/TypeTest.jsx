// /type-test: hidden preview (not in the nav, noindex). Three font pairings on the same real content, light and dark.
// Fonts for B and C load only in this lazy chunk. Nothing here changes the site's fonts.
import { useEffect } from "react";
import "@fontsource/barlow-condensed/600.css";
import "@fontsource/barlow-condensed/700.css";
import "@fontsource/barlow/400.css";
import "@fontsource/barlow/600.css";
import "@fontsource/barlow/700.css";
import "@fontsource/archivo/400.css";
import "@fontsource/archivo/600.css";
import "@fontsource/archivo/800.css";
import "@fontsource/archivo/900.css";
import S from "../data/stories.json";
import { H2HCard, LowerThird, StatCard, StatTable, h2hProps } from "../components/stats.jsx";

const PAIRS = [
  { k: "A", name: "Anton + Inter Tight (current)", vars: {} },
  { k: "B", name: "Barlow Condensed + Barlow", vars: { "--font-big": '"Barlow Condensed", sans-serif', "--font-head": '"Barlow Condensed", sans-serif', "--font-display": '"Barlow", sans-serif', "--font-body": '"Barlow", sans-serif', "--font-mono": '"Barlow", sans-serif' } },
  { k: "C", name: "Archivo", vars: { "--font-big": '"Archivo", sans-serif', "--font-head": '"Archivo", sans-serif', "--font-display": '"Archivo", sans-serif', "--font-body": '"Archivo", sans-serif', "--font-mono": '"Archivo", sans-serif' } },
];

function Sample() {
  const h = S.hero;
  const mo = (S.moments || []).slice(0, 4);
  const star = S.h2h?.star;
  return (
    <div style={{ fontFamily: "var(--font-body)" }}>
      <div className="label !text-live">{h.kicker}</div>
      <h2 className="head text-[2rem] md:text-[3rem] mt-2 max-w-[20ch]">{h.headline}</h2>
      <div className="grid sm:grid-cols-2 gap-4 mt-6">
        <StatCard value={h.big} label={h.bigLabel} accent />
        <LowerThird kicker={h.series} name={h.title} line={h.situation} value={`${h.after}%`} valueLabel="after" />
      </div>
      {mo.length ? (
        <div className="mt-6">
          <StatTable caption="Big moments" cols={[{ h: "Moment" }, { h: "Match" }, { h: "Before", num: true }, { h: "After", num: true }]}
            rows={mo.map((m) => ({ key: String(m.id), cells: [m.title, `${m.teams[0]} v ${m.teams[1]}`, `${m.before}%`, `${m.after}%`] }))} min={420} />
        </div>) : null}
      {star ? <H2HCard className="mt-6" m={h2hProps(star)} /> : null}
    </div>
  );
}

export default function TypeTest() {
  useEffect(() => {
    const m = document.createElement("meta");
    m.name = "robots"; m.content = "noindex";
    document.head.appendChild(m);
    return () => m.remove();
  }, []);
  return (
    <div className="mx-auto max-w-[1200px] px-4 mt-8 pb-8">
      <h1 className="head text-[2rem]">Type test</h1>
      <p className="text-[15px] text-steel mt-1">Hidden preview: the same content in three pairings, light and dark. The site keeps pairing A until one is chosen.</p>
      {PAIRS.map((p) => (
        <section key={p.k} className="mt-12" aria-labelledby={`tt-${p.k}`}>
          <h2 id={`tt-${p.k}`} className="display text-[16px] border-b border-rule pb-1">{p.k}) {p.name}</h2>
          <div className="grid lg:grid-cols-2 gap-4 mt-4">
            <div className="tt-light min-w-0 p-4 md:p-6" style={p.vars}><Sample /></div>
            <div className="onair-band min-w-0 p-4 md:p-6" style={p.vars}><Sample /></div>
          </div>
        </section>))}
    </div>
  );
}
