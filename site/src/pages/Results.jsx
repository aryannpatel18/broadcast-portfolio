// Results index (/matches/results): every match with a result page (2025 on; leagues, full members, associates v a full
// member). Data: /data/matches/index.json, fetched on open. Filters: competition, season, team; 40 per page.
import { useEffect, useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { Btn } from "../components/hub.jsx";
import { fmtDate } from "../lib/format.js";

const PER = 40;

export default function Results() {
  const [all, setAll] = useState(null);
  const [q, setQ] = useSearchParams();
  const comp = q.get("comp") || "", season = q.get("season") || "", team = q.get("team") || "";
  const page = Number(q.get("page") || 1);
  useEffect(() => { fetch("/data/matches/index.json").then((r) => r.json()).then(setAll); }, []);
  const set = (k, v) => { const n = new URLSearchParams(q); v ? n.set(k, v) : n.delete(k); if (k !== "page") n.delete("page"); setQ(n, { replace: true }); };
  const comps = useMemo(() => (all ? [...new Map(all.map((m) => [m.comp, m.compLabel])).entries()].sort((a, b) => a[1].localeCompare(b[1])) : []), [all]);
  const seasons = useMemo(() => (all ? [...new Set(all.filter((m) => !comp || m.comp === comp).map((m) => m.season))].sort().reverse() : []), [all, comp]);
  const list = useMemo(() => (all || []).filter((m) => (!comp || m.comp === comp) && (!season || m.season === season)
    && (!team || m.teams.some((t) => t.toLowerCase().includes(team.toLowerCase())))), [all, comp, season, team]);
  const pages = Math.max(1, Math.ceil(list.length / PER));
  const shown = list.slice((page - 1) * PER, page * PER);
  return (
    <section className="mx-auto max-w-[1200px] px-4 pt-8 pb-16">
      <div className="display text-sm text-live">Matches</div>
      <h1 className="head text-[2.4rem] md:text-[3.6rem] mt-2 anim-rise">Results</h1>
      <p className="mt-3 text-lg max-w-[65ch]">A page for every match from 2025: leagues, full members, and associate teams when they play a full member.</p>
      <div className="flex flex-wrap gap-3 mt-6 items-end">
        <label className="display text-[12px]">Competition<br />
          <select className="mt-1 border border-rule bg-studio px-2 py-1.5 text-[14px] font-sans" value={comp} onChange={(e) => set("comp", e.target.value)}>
            <option value="">All</option>{comps.map(([k, l]) => <option key={k} value={k}>{l}</option>)}
          </select></label>
        <label className="display text-[12px]">Season<br />
          <select className="mt-1 border border-rule bg-studio px-2 py-1.5 text-[14px]" value={season} onChange={(e) => set("season", e.target.value)}>
            <option value="">All</option>{seasons.map((s) => <option key={s} value={s}>{s}</option>)}
          </select></label>
        <label className="display text-[12px]">Team<br />
          <input className="mt-1 border border-rule bg-studio px-2 py-1.5 text-[14px] w-[200px]" value={team} placeholder="e.g. India" onChange={(e) => set("team", e.target.value)} /></label>
        <span className="text-[13px] text-steel ml-auto">{all ? `${list.length.toLocaleString("en-IN")} matches` : "Loading…"}</span>
      </div>
      <ul className="mt-6">
        {shown.map((m) => (
          <li key={m.id} className="border-t border-rule">
            <Link to={`/matches/${m.id}`} className="grid grid-cols-12 gap-x-3 gap-y-1 py-2.5 items-baseline group">
              <span className="col-span-4 sm:col-span-2 num text-[14px]">{fmtDate(m.date)}</span>
              <span className="col-span-8 sm:col-span-2 display text-[12px] text-steel">{m.compLabel}</span>
              <span className="col-span-12 sm:col-span-4 display text-[13px] group-hover:text-live">{m.teams.join(" v ")}</span>
              <span className="col-span-12 sm:col-span-4 text-[14px]">{m.result}{m.basic ? <span className="block text-[12px] text-steel">Scorecard summary; ball-by-ball data pending</span> : null}</span>
            </Link>
          </li>))}
      </ul>
      {pages > 1 && (
        <div className="flex items-center gap-2 mt-4">
          <Btn on={false} onClick={() => set("page", String(Math.max(1, page - 1)))} disabled={page <= 1}>← Newer</Btn>
          <span className="text-[13px] text-steel">Page {page} of {pages}</span>
          <Btn on={false} onClick={() => set("page", String(Math.min(pages, page + 1)))} disabled={page >= pages}>Older →</Btn>
        </div>)}
    </section>
  );
}
