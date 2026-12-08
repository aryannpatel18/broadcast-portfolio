// Matchup tabs (Home section + /analysis/matchups). Data: public/data/matchups.json (scripts/export_matchups.py), fetched.
// Each matchup is a compact H2H card; clicking opens the full card below its row. Thresholds come from the data file.
import { useEffect, useState } from "react";
import { H2HCard, H2HMini, h2hProps } from "./stats.jsx";
import { fmtDate } from "../lib/format.js";

export function useMatchups() {
  const [d, setD] = useState(null);
  useEffect(() => {
    let live = true;
    fetch("/data/matchups.json").then((r) => (r.ok ? r.json() : null)).then((j) => { if (live) setD(j); }).catch(() => {});
    return () => { live = false; };
  }, []);
  return d;
}

function Group({ title, list, openId, setOpen }) {
  if (!list.length) return null;
  const open = list.find((g) => g.id === openId);
  return (
    <div className="mt-8">
      <h3 className="label !text-[color:var(--ink)]">{title}</h3>
      <ul className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4 md:gap-6 mt-4">
        {list.map((g) => <li key={g.id} className="min-w-0"><H2HMini g={g} open={openId === g.id} onToggle={() => setOpen(openId === g.id ? null : g.id)} /></li>)}
      </ul>
      {open ? <H2HCard className="mt-6" m={h2hProps(open)} /> : null}
    </div>
  );
}

export default function MatchupTabs({ data, perSide = 6, className = "" }) {
  const [tab, setTab] = useState(0);
  const [openId, setOpen] = useState(null);
  if (!data) return <div className={`h-[420px] bg-track ${className}`} aria-hidden="true" />;
  const t = data.tabs[tab];
  const mins = Object.entries(t.min).map(([f, n]) => `${f} ${n}+`).join(", ");
  const pick = (k) => {
    setTab(k);
    setOpen(null);
  };
  return (
    <div className={className}>
      <div className="flex gap-2 overflow-x-auto -mx-5 px-5 md:mx-0 md:px-0 pb-2 [scrollbar-width:none]" role="tablist" aria-label="Rivalries">
        {data.tabs.map((x, k) => (
          <button key={x.key} type="button" role="tab" aria-selected={k === tab} onClick={() => pick(k)}
            className={`btn whitespace-nowrap ${k === tab ? "" : "btn-line"}`}>{x.label}</button>))}
      </div>
      <div role="tabpanel" aria-label={t.label}>
        <Group title={`Bowler on top · ${t.label}`} list={t.bowler.slice(0, perSide)} openId={openId} setOpen={setOpen} />
        <Group title={`Batter on top · ${t.label}`} list={t.batter.slice(0, perSide)} openId={openId} setOpen={setOpen} />
        {t.short ? <p className="mt-6 text-[15px]">{t.short}</p> : null}
        {t.held.length ? <p className="mt-4 text-[13px] text-steel">Held back by the data gap: {t.held.join("; ")}.</p> : null}
        <p className="mt-6 text-[13px] text-steel max-w-[65ch]">
          Minimum balls faced in the pair: {mins}. Current players only (both played since {data.current}); batters who usually bat in the top seven,
          bowlers with a full workload. Marquee players first. &ldquo;Everyone else&rdquo; is the batter&rsquo;s record against every other bowler in the same
          competition. {t.note ? `${t.note} ` : ""}Data through {fmtDate(data.dataThrough)}.
        </p>
      </div>
    </div>
  );
}
