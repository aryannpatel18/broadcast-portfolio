// "The Chennai file" (BBL|16 Match 1 at Chepauk): ground profile by season, squad players who have played T20s in India,
// each side's spinners v those who did well here, and three on-air lines. Data: pack.chennai (scripts/export_chennai.py).
import { StatCard, StatTable } from "./stats.jsx";
import { Note } from "./Dot.jsx";

const v = (x, d = "–") => (x === null || x === undefined ? d : x);

export default function ChennaiFile({ c }) {
  const r = c.ground.recent;
  const thin = (on) => (on ? <span className="ml-1 text-[13px] text-steel">(small sample)</span> : null);
  return (
    <section id="chennai" className="chennai-file sec break-inside-avoid scroll-mt-20" aria-labelledby="chennai-h">
      <p className="eyebrow">First BBL match outside Australia</p>
      <h2 id="chennai-h" className="sec-title mt-2">The Chennai file<Note label="Method">{c.method}</Note></h2>
      <p className="text-[15px] text-steel mt-2 max-w-[65ch]">Chepauk in men's T20s ({c.ground.comps}), {c.ground.first} to {c.ground.last.slice(0, 4)}. Recent seasons first.</p>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mt-6">
        <StatCard value={r.avg_first} label="average first innings" sample={`${r.n_first} matches since ${c.since}`} size="sm" accent />
        <StatCard value={`${r.chases_won}/${r.chases}`} label="chases won" sample={`since ${c.since}`} size="sm" />
        <StatCard value={`${r.spin_wkt_share}%`} label="wickets to spin" sample={`spin ${r.econ_spin} v pace ${r.econ_pace} an over`} size="sm" />
        <StatCard value={`${r.rr_pp} / ${r.rr_death}`} label="powerplay / death run rate" sample={`${r.matches} matches`} size="sm" />
      </div>

      <h3 className="text-[17px] font-bold mt-8">By season</h3>
      <StatTable className="mt-2" stack min={640}
        cols={[{ h: "Season" }, { h: "Matches", num: true }, { h: "Avg 1st inns", num: true }, { h: "Chases won", num: true }, { h: "Spin wkts", num: true },
               { h: "Econ spin / pace", num: true }, { h: "PP RR", num: true }, { h: "Death RR", num: true }, { h: "Type known", num: true }]}
        rows={[...c.ground.seasons, c.ground.earlier].map((s, i) => ({ id: i, cells: [<>{s.label}{thin(s.thin)}</>, s.matches, v(s.avg_first), `${s.chases_won}/${s.chases}`,
          s.spin_wkt_share == null ? "–" : `${s.spin_wkt_share}%`, `${v(s.econ_spin)} / ${v(s.econ_pace)}`, v(s.rr_pp), v(s.rr_death), `${s.type_known_pct}%`] }))} />

      <h3 className="text-[17px] font-bold mt-8">Squad players who have played T20s in India</h3>
      <p className="text-[14px] text-steel mt-1">IPL and T20Is in India. {c.squads.no_id_total} squad players have no ball-by-ball record in the data.</p>
      <StatTable className="mt-2" stack min={640}
        cols={[{ h: "Player" }, { h: "Team" }, { h: "Matches", num: true }, { h: "Runs (SR)", num: true }, { h: "Wkts (econ)", num: true }, { h: "At Chepauk" }]}
        rows={c.players.map((p, i) => ({ id: i, cells: [<>{p.name}{thin(p.thin)}</>, p.team, p.india.matches,
          p.india.balls ? `${p.india.runs} (${p.india.sr})` : "–", p.india.balls_bowled ? `${p.india.wkts} (${p.india.econ})` : "–",
          p.chepauk ? `${p.chepauk.matches} m, ${p.chepauk.balls ? `${p.chepauk.runs} runs` : ""}${p.chepauk.balls && p.chepauk.balls_bowled ? ", " : ""}${p.chepauk.balls_bowled ? `${p.chepauk.wkts} wkts` : ""}` : "–"] }))} />

      <h3 className="text-[17px] font-bold mt-8">Spinners</h3>
      <p className="text-[14px] text-steel mt-1">
        At Chepauk since {c.spin.since}, spin went at {c.spin.ground.econ} an over with {c.spin.ground.dot}% dot balls ({c.spin.ground.balls.toLocaleString("en-IN")} balls).
        {c.spin.good_all ? ` The ${c.spin.good_n} spinners who did best here (120+ balls, below the ground's spin economy): ${c.spin.good_all.econ} an over, ${c.spin.good_all.dot}% dots.` : ""}
      </p>
      <StatTable className="mt-2" stack min={520}
        cols={[{ h: "Spinner" }, { h: "Where" }, { h: "Balls", num: true }, { h: "Econ", num: true }, { h: "Dot %", num: true }]}
        rows={[...c.spin.sides.map((s) => ({ ...s, where: `${s.team}: all T20s since ${c.spin.since}` })),
               ...c.spin.good.map((s) => ({ ...s, where: "at Chepauk" }))].map((s, i) => ({ id: i, cells: [<>{s.name}{thin(s.thin)}</>, s.where, s.balls, s.econ, `${s.dot}%`] }))} />
      {c.spin.untyped.length ? <p className="text-[13px] text-steel mt-2">Bowling type not yet in the data, so not counted as pace or spin: {c.spin.untyped.map((u) => `${u.name} (${u.team})`).join(", ")}.</p> : null}

      <h3 className="text-[17px] font-bold mt-8">On air</h3>
      <ol className="mt-3 grid gap-3">
        {c.lines.map((l, i) => (
          <li key={i} className="feed-card" data-t="stats">
            <p className="text-[17px] font-semibold leading-snug">{l.text}</p>
            <p className="text-[13px] text-steel mt-1">{l.sample}</p>
          </li>))}
      </ol>
    </section>
  );
}
