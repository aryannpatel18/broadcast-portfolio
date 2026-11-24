// Search box with a live grouped dropdown (players, competitions, teams, matches). Enter opens /search?q=.
// The index loads on first focus. "/" focuses the box from anywhere (except while typing in a field).
import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { hrefOf, labelOf, loadIndex, search, subOf } from "../lib/search.js";

export default function SearchBox({ autoFocus = false, onDone, wide = false, hotkey = false }) {
  const [q, setQ] = useState("");
  const [idx, setIdx] = useState(null);
  const [open, setOpen] = useState(false);
  const ref = useRef(null);
  const nav = useNavigate();
  const load = () => { if (!idx) loadIndex().then(setIdx); };
  useEffect(() => { if (autoFocus) { ref.current?.focus(); load(); } }, []);
  useEffect(() => {
    if (!hotkey) return;
    const k = (e) => { if (e.key === "/" && !/input|textarea|select/i.test(document.activeElement?.tagName)) { e.preventDefault(); ref.current?.focus(); load(); } };
    document.addEventListener("keydown", k);
    return () => document.removeEventListener("keydown", k);
  }, [idx]);
  const r = idx && q.trim() ? search(idx, q, 5) : null;
  const groups = r ? [["Competitions", r.comps], ["Players", r.players], ["Teams", r.teams], ["Matches", r.matches]].filter(([, l]) => l.length) : [];
  const done = () => { setOpen(false); setQ(""); onDone?.(); };
  return (
    <div className={`relative ${wide ? "w-full" : "w-[220px]"}`} onBlur={(e) => { if (!e.currentTarget.contains(e.relatedTarget)) setOpen(false); }}>
      <form role="search" onSubmit={(e) => { e.preventDefault(); if (q.trim()) { nav(`/search?q=${encodeURIComponent(q.trim())}`); done(); } }}>
        <label className="sr-only" htmlFor={wide ? "q-wide" : "q"}>Search players, teams, matches, competitions</label>
        <input id={wide ? "q-wide" : "q"} ref={ref} value={q} onFocus={() => { load(); setOpen(true); }} onChange={(e) => { setQ(e.target.value); setOpen(true); }}
          onKeyDown={(e) => { if (e.key === "Escape") { setOpen(false); ref.current?.blur(); } }}
          placeholder={hotkey ? "Search  ( / )" : "Search players, teams, matches"} autoComplete="off"
          className="w-full border border-rule bg-studio px-2.5 py-1.5 text-[14px] placeholder:text-steel" />
      </form>
      {open && q.trim() && (
        <div className="absolute right-0 top-full mt-1 z-[70] w-[min(92vw,420px)] bg-studio border border-rule shadow-none max-h-[70vh] overflow-y-auto">
          {!idx ? <p className="p-3 text-[13px] text-steel">Loading…</p> : !groups.length ? <p className="p-3 text-[13px] text-steel">No match for "{q}".</p> : groups.map(([g, l]) => (
            <div key={g} className="py-1">
              <div className="display text-[10px] text-live px-3 pt-2">{g}</div>
              {l.map((x) => (
                <Link key={x.t + (x.id || x.k || x.n)} to={hrefOf(x)} onClick={done} className="block px-3 py-1.5 hover:bg-[var(--rule-soft)] focus:bg-[var(--rule-soft)] focus:outline-none">
                  <span className="text-[14px]">{labelOf(x)}</span><span className="block text-[11px] text-steel">{subOf(x)}</span>
                </Link>))}
            </div>))}
          {groups.length ? <Link to={`/search?q=${encodeURIComponent(q.trim())}`} onClick={done} className="block px-3 py-2 border-t border-rule display text-[11px] hover:text-live">All results for "{q}" →</Link> : null}
        </div>)}
    </div>
  );
}
