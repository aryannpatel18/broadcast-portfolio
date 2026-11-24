// /search?q= : grouped results from the site-wide index (lib/search.js). /players is the same page focused on players.
import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import SearchBox from "../components/SearchBox.jsx";
import { hrefOf, labelOf, loadIndex, search, subOf } from "../lib/search.js";

export default function Search({ players = false }) {
  const [q] = useSearchParams();
  const query = q.get("q") || "";
  const [idx, setIdx] = useState(null);
  useEffect(() => { loadIndex().then(setIdx); }, []);
  const r = idx && query ? search(idx, query, 40) : null;
  const groups = r ? (players ? [["Players", r.players]] : [["Competitions", r.comps], ["Players", r.players], ["Teams", r.teams], ["Matches", r.matches]]).filter(([, l]) => l.length) : [];
  return (
    <section className="mx-auto max-w-[1200px] px-4 pt-8 pb-16">
      <div className="display text-sm text-live">{players ? "Players" : "Search"}</div>
      <h1 className="head text-[2.4rem] md:text-[3.6rem] mt-2 anim-rise">{players ? "Find a player" : query ? `Results for "${query}"` : "Search"}</h1>
      <p className="mt-3 text-lg max-w-[65ch]">{players ? `Profiles for ${idx ? idx.players.length.toLocaleString("en-IN") : "every"} players who have played since 2023 for a full-member team or in a league we carry.`
        : "Players, teams, matches and competitions."}</p>
      <div className="mt-6 max-w-[560px]"><SearchBox wide autoFocus /></div>
      {query && idx && !groups.length ? <p className="mt-8 text-steel">Nothing matches "{query}".</p> : null}
      {groups.map(([g, l]) => (
        <div key={g} className="mt-8">
          <h2 className="display text-[13px] text-live">{g} ({l.length}{l.length === 40 ? "+" : ""})</h2>
          <ul className="mt-2 grid sm:grid-cols-2 lg:grid-cols-3 gap-x-6">
            {l.map((x) => (
              <li key={x.t + (x.id || x.k || x.n)} className="border-t border-rule">
                <Link to={hrefOf(x)} className="block py-2 hover:text-live"><span className="text-[15px]">{labelOf(x)}</span><span className="block text-[12px] text-steel">{subOf(x)}</span></Link>
              </li>))}
          </ul>
        </div>))}
      {players && !query && idx ? (
        <div className="mt-10">
          <h2 className="display text-[13px] text-live">Browse by team</h2>
          <ul className="mt-2 flex flex-wrap gap-2">
            {[...new Set(idx.players.flatMap((p) => p.tm))].sort().map((t) => <li key={t}><Link className="border border-rule px-2.5 py-1 inline-block text-[13px] hover:text-live" to={`/players?q=${encodeURIComponent(t)}`}>{t}</Link></li>)}
          </ul>
        </div>) : null}
    </section>
  );
}
