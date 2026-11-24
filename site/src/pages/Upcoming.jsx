// /matches/upcoming: notes packs organised by tournament (Aryan, 24 Nov 2026). Tabs (only those with fixtures) in the URL
// (?for=bbl). "All" = the next fixture of each tournament first, then the series cards. Played fixtures leave this page
// (lib/format.js fixtureState): to Results once in the data, otherwise counted as awaiting data.
import { Link, useSearchParams } from "react-router-dom";
import index from "../data/packs/index.json";
import meta from "../data/meta.json";
import { fixtureState, fmtDate } from "../lib/format.js";
import { Caveat } from "../components/Dot.jsx";
import { FixtureRow, SeriesCards, groupSeries } from "../components/Series.jsx";

const INTL = /^(test|odi|t20i)_[mw]$/;
const has = (p, team) => p.teams.split(" v ").includes(team);
const isIndiaM = (p) => /_m$/.test(p.competition) && INTL.test(p.competition) && has(p, "India");
const isIndiaW = (p) => /_w$/.test(p.competition) && INTL.test(p.competition) && has(p, "India");
const isAusM = (p) => /_m$/.test(p.competition) && INTL.test(p.competition) && has(p, "Australia") && !has(p, "India");
const TABS = [
  ["india-men", "India men", isIndiaM],
  ["india-women", "India women", isIndiaW],
  ["australia-men", "Australia men", isAusM],
  ["bbl", "BBL", (p) => p.competition === "bbl"],
  ["wpl", "WPL", (p) => p.competition === "wpl"],
  ["ilt20", "ILT20", (p) => p.competition === "ilt20"],
  ["sa20", "SA20", (p) => p.competition === "sa20"],
  ["other", "Other internationals", (p) => INTL.test(p.competition) && !isIndiaM(p) && !isIndiaW(p) && !isAusM(p)],
];
const ALIAS = { india: "india-men" }; // old ?for=india links

const toRow = (p) => ({ date: p.date, endDate: p.endDate, t1: p.teams.split(" v ")[0], t2: p.teams.split(" v ")[1], match: p.match,
  venue: p.venue || "", venueFull: p.venueFull, series: p.series, slug: p.slug, hasPack: p.published, comp: p.competition });

export default function Upcoming() {
  const [q, setQ] = useSearchParams();
  const official = index.filter((p) => p.status === "official");
  const ahead = official.filter((p) => fixtureState(p) === "upcoming");
  const tabs = TABS.filter(([, , t]) => ahead.some(t));
  const want = ALIAS[q.get("for")] || q.get("for");
  const tab = tabs.find(([k]) => k === want) || null;
  const rows = (tab ? ahead.filter(tab[2]) : ahead).map(toRow);
  const provisional = index.filter((p) => p.status !== "official" && fixtureState(p) === "upcoming").length;
  const awaiting = official.filter((p) => fixtureState(p) === "awaiting").length;
  const played = official.filter((p) => p.published && fixtureState(p) === "result");
  const nextUp = groupSeries(rows).map((s) => s.rows[0]).sort((a, b) => a.date.localeCompare(b.date));

  return (
    <section className="mx-auto max-w-[1200px] px-4 pt-8 pb-16">
      <div className="display text-sm text-live">Upcoming</div>
      <h1 className="head text-[2.6rem] md:text-[4rem] mt-2 anim-rise">{tab ? tab[1] : "Notes packs for every fixture"}</h1>
      <p className="mt-3 text-lg max-w-[65ch]">Head to head, form, venue, matchups and the facts worth saying on air, for every confirmed fixture.</p>

      <div className="flex gap-2 mt-6 overflow-x-auto -mx-4 px-4 pb-1 [scrollbar-width:none]" role="tablist" aria-label="Tournaments">
        {[[null, "All"], ...tabs.map(([k, l]) => [k, l])].map(([k, l]) => {
          const on = (tab?.[0] ?? null) === k;
          return <button key={l} role="tab" aria-selected={on} onClick={() => setQ(k ? { for: k } : {}, { replace: true })}
            className={`display text-xs px-3 py-2 border whitespace-nowrap ${on ? "bg-panel text-panel-ink border-acc" : "border-rule hover:text-live"}`}>{l}</button>;
        })}
      </div>
      <Caveat className="mt-4" label="How packs are checked">
        Built from data through {fmtDate(meta.dataThrough)} and rebuilt on every refresh. A pack is published when its fixture is official
        and every automated check passes ("Checked automatically"); "Verified by hand" means every line was ticked against ESPNcricinfo.
        {provisional ? ` ${provisional} provisional fixtures have packs built and appear once confirmed.` : ""}
        {awaiting ? ` ${awaiting} played ${awaiting === 1 ? "fixture is" : "fixtures are"} awaiting data and move to Results once Cricsheet adds them.` : ""}
      </Caveat>

      {!tab && nextUp.length > 0 && (
        <div className="mt-12">
          <h2 className="display text-[13px] text-live">Next up in each tournament</h2>
          <div className="mt-2 max-w-[860px]">{nextUp.map((r) => <FixtureRow key={r.slug} r={r} showSeries />)}</div>
        </div>)}

      <div className="mt-14">
        <h2 className="display text-[13px] text-live">{tab ? "Series" : "All series and tournaments"}</h2>
        <SeriesCards rows={rows} />
      </div>

      {!tab && played.length > 0 && (
        <div className="mt-16">
          <h2 className="display text-[13px] text-steel">Played: now in Results</h2>
          <ul className="mt-2">
            {played.map((p) => (
              <li key={p.slug} className="py-1"><Link className="underline" to={`/matches/${p.resultId}`}>{fmtDate(p.date)} · {p.teams}, {p.match}</Link>
                {" · "}<Link className="underline text-steel" to={`/matches/upcoming/${p.slug}`}>what the notes said</Link></li>))}
          </ul>
        </div>)}
    </section>
  );
}
