/* On-air graphic templates. Each takes one entry from src/data/graphics.json; every number comes from that JSON. */
import { StageTitle, Strap } from "./Stage.jsx";
import { fmtDate } from "../lib/format.js";

// Studio palette (design brief v2): panels are dark navy, key numbers gold.
const BONE = "#141d36", INK = "#F5F3EE", LIVE = "#E8B04B", STEEL = "#8b93a7", LINE = "#F5F3EE";
const fmt = (v, d = "–") => (v === null || v === undefined ? d : v);

function Panel({ children, style }) {
  return <div style={{ background: BONE, color: INK, ...style }}>{children}</div>;
}

function Stat({ v, l, big = 120 }) {
  return (
    <div>
      <div className="num leading-none" style={{ fontSize: big }}>{v}</div>
      <div className="display tracking-wider mt-2" style={{ fontSize: 28, opacity: 0.7 }}>{l}</div>
    </div>
  );
}

export function Matchup({ g }) {
  const lines = Object.entries(g.lines);
  return (
    <>
      <StageTitle kicker="Matchup" title={<>{g.bowler} <span style={{ color: STEEL }}>v</span> {g.batter}</>}
        sub="Bowler v batter · balls faced exclude wides · dismissals credited to the bowler" />
      <div className="absolute left-[72px] right-[72px] top-[400px] flex flex-col gap-6">
        {lines.map(([label, l], i) => (
          <div key={label} className="flex items-stretch">
            <div className="display flex flex-col justify-center px-8 w-[480px] shrink-0"
              style={{ background: i === 0 ? LIVE : "#1d2740", color: i === 0 ? "#05070d" : "#fff" }}>
              <span className="text-[40px] leading-none">{label}</span>
              <span className="text-[22px] mt-2 opacity-80">{l.comps.join(" · ")}{l.since ? ` · since ${l.since}` : ""}</span>
            </div>
            <Panel style={{ flex: 1, display: "flex", gap: 90, padding: "26px 48px" }}>
              <Stat v={l.balls} l="Balls" big={96} />
              <Stat v={l.runs} l="Runs" big={96} />
              <Stat v={l.outs} l="Dismissals" big={96} />
              <Stat v={fmt(l.sr)} l="Strike rate" big={96} />
              <Stat v={l.dots != null ? `${l.dots}%` : "–"} l="Dot balls" big={96} />
            </Panel>
          </div>
        ))}
      </div>
    </>
  );
}

// One-line star matchup (series sets): the two names, then the numbers filling the frame. Dismissals are the key number.
export function StarMatchup({ g }) {
  const [label, l] = Object.entries(g.lines)[0];
  const league = label.startsWith("All");
  return (
    <>
      <StageTitle kicker={`Star matchup · ${label}`} title={<>{g.bowler} <span style={{ color: STEEL }}>v</span> {g.batter}</>}
        sub={`${g.teams[0]} v ${g.teams[1]} · first met ${l.since} · ${l.matches} matches${league ? ` (${l.comps.join(", ")})` : ""}`} />
      <div className="absolute left-[72px] right-[72px] top-[400px] bottom-[140px] flex gap-6">
        <div className="flex flex-col justify-center px-14" style={{ background: LIVE, color: "#05070d", width: 520 }}>
          <div className="num leading-none" style={{ fontSize: 280 }}>{l.outs}</div>
          <div className="display tracking-wider text-[44px] mt-4">{l.outs === 1 ? "Dismissal" : "Dismissals"}</div>
        </div>
        <div className="grid grid-cols-2 grid-rows-2 gap-6 flex-1">
          {[[l.balls, "Balls"], [l.runs, "Runs"], [fmt(l.sr), "Strike rate"], [l.dots != null ? `${l.dots}%` : "–", "Dot balls"]].map(([v, t]) => (
            <Panel key={t} style={{ padding: "0 52px", display: "flex", flexDirection: "column", justifyContent: "center" }}><Stat v={v} l={t} big={116} /></Panel>))}
        </div>
      </div>
    </>
  );
}

export function DidYouKnow({ g }) {
  return (
    <>
      <StageTitle kicker={g.fixture} title="" />
      <div className="absolute left-[72px] right-[72px] bottom-[150px]">
        <Strap>Did you know</Strap>
        <Panel style={{ padding: "40px 56px" }}>
          <div className="text-[64px] font-semibold leading-[1.15]">{g.fact}</div>
        </Panel>
      </div>
    </>
  );
}

export function Form({ g }) {
  const max = Math.max(...g.items.map((i) => i.runs), 50);
  return (
    <>
      <StageTitle kicker={`${g.team}${g.captain ? " · captain" : ""} · form`} title={g.title}
        sub={`${g.totals.runs} runs off ${g.totals.balls} balls · SR ${g.totals.sr}`} />
      <div className="absolute left-[72px] right-[72px] top-[380px] bottom-[110px] flex items-end gap-6">
        {g.items.map((i, k) => (
          <div key={k} className="flex-1 flex flex-col items-center justify-end h-full">
            <div className="num text-[52px] leading-none mb-3">{i.runs}{i.out ? "" : "*"}</div>
            <div style={{ height: `${(i.runs / max) * 62}%`, width: "100%", background: i.runs >= 50 ? LIVE : LINE, minHeight: 6 }} />
            <div className="text-[22px] mt-3" style={{ color: STEEL }}>{i.balls}b</div>
            <div className="display text-[22px] text-center leading-tight" style={{ color: STEEL }}>v {i.opp}</div>
          </div>
        ))}
      </div>
    </>
  );
}

// Last five bowling spells (innings bowled).
export function Spells({ g }) {
  const max = Math.max(...g.items.map((i) => i.wkts), 4);
  return (
    <>
      <StageTitle kicker={`${g.team}${g.captain ? " · captain" : ""} · form`} title={g.title}
        sub={`${g.totals.wkts} wickets for ${g.totals.runs} runs · economy ${fmt(g.totals.econ)}`} />
      <div className="absolute left-[72px] right-[72px] top-[400px] bottom-[130px] flex items-end gap-8">
        {g.items.map((i, k) => (
          <div key={k} className="flex-1 flex flex-col items-center justify-end h-full">
            <div className="num text-[60px] leading-none mb-3">{i.wkts}-{i.runs}</div>
            <div style={{ height: `${(i.wkts / max) * 50}%`, width: "100%", background: i.wkts >= 3 ? LIVE : LINE, minHeight: 6 }} />
            <div className="text-[24px] mt-3" style={{ color: STEEL }}>{i.overs} overs · {i.comp}</div>
            <div className="display text-[26px] text-center leading-tight" style={{ color: STEEL }}>v {i.opp}</div>
            <div className="text-[22px] whitespace-nowrap" style={{ color: STEEL }}>{fmtDate(i.date)}</div>
          </div>
        ))}
      </div>
    </>
  );
}

// Series opener: head to head + the first match's ground.
export function Opener({ g }) {
  const [a, b] = g.teams, v = g.v;
  const cells = !v ? [] : g.format === "Test"
    ? [[v.matches, "Tests here"], [v.avg_first_innings, "Avg 1st innings"], [`${v.bat_first.won}-${v.bat_first.lost}-${v.bat_first.drawn}`, "Bat first W-L-D"]]
    : [[v.matches, "matches here"], [v.avg_first_innings, "Avg 1st innings"], [`${v.results.bat_first_won}-${v.results.chase_won}`, "Bat first v chase"]];
  return (
    <>
      <StageTitle kicker={`First up · ${fmtDate(g.date)}`} title={g.title} />
      <div className="absolute left-[72px] right-[72px] top-[330px]">
        <div className="display text-[30px] mb-3" style={{ color: STEEL }}>Head to head{g.h2h.since ? ` · in the data since ${g.h2h.since.slice(0, 4)} · ${g.h2h.matches} matches` : ""}</div>
        {g.h2h.matches ? (
          <div className="flex gap-6">
            {[[g.h2h.wins[a], `${a} wins`], [g.h2h.wins[b], `${b} wins`], [g.h2h.other, g.format === "Test" ? "Drawn / tied" : "Tied / no result"]].map(([n, l]) => (
              <Panel key={l} style={{ padding: "24px 40px", flex: 1 }}><Stat v={n} l={l} big={110} /></Panel>))}
          </div>) : <div className="text-[40px]">No meetings in the data.</div>}
        <div className="display text-[30px] mt-10 mb-3" style={{ color: STEEL }}>The ground · {g.venue}{v ? ` · since ${v.first.slice(0, 4)}` : ""}</div>
        {v ? (
          <div className="flex gap-6">
            {cells.map(([n, l]) => <Panel key={l} style={{ padding: "24px 40px", flex: 1 }}><Stat v={n} l={l} big={84} /></Panel>)}
          </div>) : <div className="text-[40px]">No match in this competition here in the data.</div>}
      </div>
    </>
  );
}

export function Phases({ g }) {
  const teams = Object.keys(g.teams);
  const phases = Object.keys(g.labels);
  const max = Math.max(...teams.flatMap((t) => phases.map((p) => g.teams[t].batting[p]?.rr || 0)));
  return (
    <>
      <StageTitle kicker={g.fixture} title="Batting run rate by phase" sub={`Each team's last ${g.teams[teams[0]].matches} T20Is · wickets lost in brackets`} />
      <div className="absolute left-[72px] right-[72px] top-[400px] grid grid-cols-3 gap-14">
        {phases.map((p) => (
          <div key={p}>
            <div className="display text-[36px] mb-5" style={{ color: STEEL }}>{g.labels[p]}</div>
            {teams.map((t, i) => {
              const v = g.teams[t].batting[p];
              return (
                <div key={t} className="mb-6">
                  <div className="display text-[30px]">{t}</div>
                  <div className="flex items-center gap-4">
                    <div style={{ height: 54, width: `${((v?.rr || 0) / max) * 78}%`, background: i ? LINE : LIVE }} />
                    <span className="num text-[48px]">{fmt(v?.rr)}</span>
                    <span className="text-[26px]" style={{ color: STEEL }}>({v?.wkts ?? "–"})</span>
                  </div>
                </div>
              );
            })}
          </div>
        ))}
      </div>
    </>
  );
}

export function Venue({ g }) {
  const v = g.venue;
  const cells = g.format === "Test"
    ? [[v.matches, "Tests here"], [v.avg_first_innings, "Avg 1st innings"], [`${v.bat_first.won}-${v.bat_first.lost}-${v.bat_first.drawn}`, "Batting first W-L-D"],
       [`${v.fourth_innings.won_by_side_batting_4th}/${v.fourth_innings.n}`, "4th-innings chases won"]]
    : [[v.matches, `${g.format}s here`], [v.avg_first_innings, "Avg 1st innings"], [`${v.results.bat_first_won}-${v.results.chase_won}`, "Bat first v chase wins"],
       [v.highest_chase ? v.highest_chase.runs : "–", "Highest chase"]];
  return (
    <>
      <StageTitle kicker={`Venue · ${g.format}`} title={g.title} sub={`In the data since ${v.first.slice(0, 4)}`} />
      <div className="absolute left-[72px] right-[72px] top-[420px] grid grid-cols-4 gap-6">
        {cells.map(([val, l]) => <Panel key={l} style={{ padding: "36px 40px" }}><Stat v={val} l={l} /></Panel>)}
      </div>
      <div className="absolute left-[72px] right-[72px] top-[720px] text-[32px] flex gap-12">
        <span>Highest total: <b className="num">{v.highest.runs}/{v.highest.wkts}</b> by {v.highest.team} ({v.highest.date.slice(0, 4)})</span>
        {Object.entries(v.teams).map(([t, r]) => <span key={t}>{t} here: won <b className="num">{r.won}</b> of {r.played}</span>)}
      </div>
    </>
  );
}

export function H2H({ g }) {
  const [a, b] = g.teams;
  return (
    <>
      <StageTitle kicker="Head to head" title={g.title} sub={`In the data since ${g.h2h.since.slice(0, 4)} · ${g.h2h.matches} matches`} />
      <div className="absolute left-[72px] right-[72px] top-[400px] flex gap-6">
        <Panel style={{ padding: "36px 48px", flex: 1 }}><Stat v={g.h2h.wins[a]} l={`${a} wins`} big={150} /></Panel>
        <Panel style={{ padding: "36px 48px", flex: 1 }}><Stat v={g.h2h.wins[b]} l={`${b} wins`} big={150} /></Panel>
        <Panel style={{ padding: "36px 48px", flex: 1 }}><Stat v={g.h2h.other} l="Tied / no result" big={150} /></Panel>
      </div>
      <div className="absolute left-[72px] right-[72px] top-[720px] grid grid-cols-2 gap-10 text-[30px]">
        <div>
          <div className="display" style={{ color: STEEL }}>Last 5</div>
          {g.h2h.last5.map((r) => <div key={r.date}>{fmtDate(r.date)} · {r.result}</div>)}
        </div>
        <div>
          <div className="display" style={{ color: STEEL }}>Top performers in these matches</div>
          <div>{g.top.bat.name} ({g.top.bat.team}): <b className="num">{g.top.bat.runs}</b> runs</div>
          <div>{g.top.bowl.name} ({g.top.bowl.team}): <b className="num">{g.top.bowl.wkts}</b> wickets</div>
        </div>
      </div>
    </>
  );
}

export function Chase({ g }) {
  const W = 1776, H = 400, x = (o) => 110 + (o / 20) * (W - 130), y = (p) => H - 40 - (p / 100) * (H - 60);
  const hi = g.points.find((p) => p.over === g.highlight);
  return (
    <>
      <StageTitle kicker="Chase meter" title={g.title} />
      <div className="absolute left-[72px] right-[72px] top-[300px]">
        <Strap>{g.line}</Strap>
      </div>
      <svg className="absolute left-[72px] top-[440px]" width={W} height={H}>
        {[0, 50, 100].map((v) => (
          <g key={v}><line x1={110} x2={W} y1={y(v)} y2={y(v)} stroke="#1d2740" strokeWidth="2" />
            <text x={96} y={y(v) + 10} textAnchor="end" fontSize="28" fill={STEEL}>{v}%</text></g>
        ))}
        <path d={g.points.map((p, i) => `${i ? "L" : "M"}${x(p.over)},${y(p.pct)}`).join(" ")} fill="none" stroke={LIVE} strokeWidth="8" />
        {hi && <circle cx={x(hi.over)} cy={y(hi.pct)} r="18" fill={LIVE} stroke={BONE} strokeWidth="6" />}
        {g.points.map((p) => <text key={p.over} x={x(p.over)} y={H} textAnchor="middle" fontSize="24" fill={STEEL}>{p.over}</text>)}
      </svg>
      <div className="absolute left-[72px] right-[72px] top-[860px] text-[22px] leading-snug" style={{ color: STEEL }}>{g.method}</div>
    </>
  );
}

export function Worm({ g }) {
  // Two panels with their own axes: the worm (cumulative runs v par) and the Manhattan (runs per over).
  const W = 1776, H1 = 420, H2 = 230;
  const max = Math.max(g.target || 0, ...g.overs.map((o) => o.cum)) + 10;
  const x = (o) => 70 + (o / 20) * (W - 90), y = (r) => H1 - 30 - (r / max) * (H1 - 40);
  const inn = (n) => [[0, 0], ...g.overs.filter((o) => o.innings === n).map((o) => [o.over, o.cum])];
  const par = [[0, 0], ...g.overs.filter((o) => o.innings === 1 && o.par).map((o) => [o.over, o.par])];
  const path = (pts) => pts.map((p, i) => `${i ? "L" : "M"}${x(p[0])},${y(p[1])}`).join(" ");
  const maxOver = Math.max(...g.overs.map((o) => o.runs), 10);
  const bw = (W - 90) / 20 / 2 - 5;
  const yb = (r) => H2 - 34 - (r / maxOver) * (H2 - 50);
  return (
    <>
      <StageTitle kicker="Worm and Manhattan" title={g.title} />
      <svg className="absolute left-[72px] top-[215px]" width={W} height={H1}>
        {[0, 50, 100, 150, 200].map((v) => v <= max && (
          <g key={v}><line x1={70} x2={W} y1={y(v)} y2={y(v)} stroke="#1d2740" strokeWidth="2" />
            <text x={60} y={y(v) + 9} textAnchor="end" fontSize="26" fill={STEEL}>{v}</text></g>
        ))}
        {g.target && <g><line x1={70} x2={W} y1={y(g.target)} y2={y(g.target)} stroke={LIVE} strokeWidth="2" strokeDasharray="4 8" />
          <text x={W} y={y(g.target) - 10} textAnchor="end" fontSize="24" fill={LIVE}>target {g.target}</text></g>}
        <path d={path(par)} fill="none" stroke={STEEL} strokeWidth="4" strokeDasharray="14 10" />
        <path d={path(inn(1))} fill="none" stroke={LINE} strokeWidth="8" />
        <path d={path(inn(2))} fill="none" stroke={LIVE} strokeWidth="8" />
      </svg>
      <svg className="absolute left-[72px] top-[640px]" width={W} height={H2}>
        {[0, 10, 20].filter((v) => v <= maxOver).map((v) => (
          <g key={v}><line x1={70} x2={W} y1={yb(v)} y2={yb(v)} stroke="#1d2740" strokeWidth="2" />
            <text x={60} y={yb(v) + 9} textAnchor="end" fontSize="24" fill={STEEL}>{v}</text></g>
        ))}
        {g.overs.map((o) => {
          const bx = x(o.over - 1) + 6 + (o.innings - 1) * (bw + 3);
          return (
            <g key={`${o.innings}-${o.over}`}>
              <rect x={bx} width={bw} y={yb(o.runs)} height={yb(0) - yb(o.runs)} fill={o.innings === 1 ? LINE : LIVE} />
              {Array.from({ length: o.wkts }).map((_, k) => (
                <circle key={k} cx={bx + bw / 2} cy={yb(o.runs) - 14 - k * 22} r="8" fill={o.innings === 1 ? LINE : LIVE} stroke="#05070d" strokeWidth="3" />
              ))}
            </g>
          );
        })}
        {[0, 5, 10, 15, 20].map((v) => <text key={v} x={x(v)} y={H2 - 4} textAnchor="middle" fontSize="24" fill={STEEL}>{v}</text>)}
      </svg>
      <div className="absolute left-[72px] top-[878px] flex gap-10 text-[24px]" style={{ color: STEEL }}>
        <span><b style={{ color: LINE }}>━</b> {g.teams[0]}</span><span><b style={{ color: LIVE }}>━</b> {g.teams[1]}</span>
        <span>- - par (1st innings, full-member T20Is since 2019)</span><span>bars: runs per over · dots: wickets</span>
      </div>
    </>
  );
}

export function Leaders({ g }) {
  return (
    <>
      <StageTitle kicker={`Series leaders · ${g.asOf}`} title={g.title} />
      <div className="absolute left-[72px] right-[72px] top-[330px] grid grid-cols-2 gap-10">
        {[["Runs", g.bat, (r) => r.runs, (r) => `${r.balls}b · SR ${r.sr}`], ["Wickets", g.bowl, (r) => r.wkts, (r) => `econ ${r.econ}`]].map(([h, rows, v, s]) => (
          <div key={h}>
            <Strap style={{ fontSize: 34 }}>{h}</Strap>
            <Panel style={{ padding: "8px 32px" }}>
              {rows.map((r, i) => (
                <div key={r.name} className="flex items-center gap-6 py-[14px]" style={{ borderTop: i ? "2px solid #d9d3c4" : "none" }}>
                  <span className="text-[34px] font-semibold flex-1">{r.name}<span className="text-[24px] ml-3 opacity-60">{r.team}</span></span>
                  <span className="text-[26px] opacity-70">{s(r)}</span>
                  <span className="num text-[56px] w-[120px] text-right">{v(r)}</span>
                </div>
              ))}
            </Panel>
          </div>
        ))}
      </div>
    </>
  );
}

export function Milestones({ g }) {
  return (
    <>
      <StageTitle kicker="Milestone watch" title={g.title} sub={g.fixture} />
      <div className="absolute left-[72px] right-[72px] top-[420px] flex flex-col gap-6">
        {g.items.map((m) => (
          <div key={m.player + m.what} className="flex items-stretch">
            <div className="display flex items-center px-8 text-[44px] w-[560px]" style={{ background: LIVE, color: "#05070d" }}>{m.player}</div>
            <Panel style={{ flex: 1, padding: "24px 44px", display: "flex", alignItems: "center", gap: 40 }}>
              <span className="num text-[110px] leading-none">{m.needs}</span>
              <span className="text-[40px]">to reach <b>{m.what}</b><br /><span className="text-[26px] opacity-70">{m.now.toLocaleString("en-IN")} now · official total to {m.as_of}{m.later === false ? "" : " + later matches"}</span></span>
            </Panel>
          </div>
        ))}
        {!g.items.length && <Panel style={{ padding: 40 }}><span className="text-[44px]">No milestones within reach.</span></Panel>}
      </div>
    </>
  );
}

export function Video({ g }) {
  return (
    <>
      <StageTitle kicker="From tagged video" title={g.title} />
      <div className="absolute left-[72px] right-[72px] top-[330px] bottom-[110px] flex items-center justify-center"
        style={{ border: `4px dashed ${STEEL}` }}>
        <span className="display text-[56px]" style={{ color: STEEL }}>Graphic from tagged video: coming</span>
      </div>
    </>
  );
}

// The Chennai file (BBL|16 opener at Chepauk): ground profile since 2023 + squad players who know Indian conditions.
export function ChennaiFile({ g }) {
  const r = g.recent;
  const cells = [[r.avg_first, "Avg 1st innings"], [`${r.chases_won}/${r.chases}`, "Chases won"], [`${r.spin_wkt_share}%`, "Wickets to spin"], [r.rr_death, "Death run rate"]];
  return (
    <>
      <StageTitle kicker={`The Chennai file · ${g.fixture}`} title="Chepauk in T20s" sub={`IPL and men's T20Is since ${g.since} · ${r.matches} matches`} />
      <div className="absolute left-[72px] right-[72px] top-[400px] grid grid-cols-4 gap-6">
        {cells.map(([v, l]) => <Panel key={l} style={{ padding: "30px 36px" }}><Stat v={fmt(v)} l={l} big={96} /></Panel>)}
      </div>
      <div className="absolute left-[72px] right-[72px] top-[680px]">
        <div className="display text-[30px] mb-4" style={{ color: STEEL }}>Who knows Indian conditions · T20s in India</div>
        <div className="grid grid-cols-2 gap-x-16 gap-y-3">
          {g.players.map((p) => (
            <div key={p.name} className="flex items-baseline gap-5 text-[34px]">
              <span className="font-bold flex-1 truncate">{p.name}</span>
              <span className="num" style={{ color: LIVE }}>{p.matches}</span><span className="text-[24px]" style={{ color: STEEL }}>matches</span>
              <span className="num">{p.stat}</span>
            </div>))}
        </div>
      </div>
    </>
  );
}

export const TEMPLATES = { chennai: ChennaiFile, star: StarMatchup, spells: Spells, opener: Opener, matchup: Matchup, dyk: DidYouKnow, form: Form, phases: Phases, venue: Venue, h2h: H2H,
  chase: Chase, worm: Worm, leaders: Leaders, milestones: Milestones, video: Video };

/* Match Swinger card (/swingers). x = one player row from swingers.json; every number from that JSON. */
export function SwingerCard({ x, comp }) {
  const statName = x.roleKind === "bat" ? "runs" : "wickets";
  const pos = x.adj >= 0;
  return (
    <>
      <StageTitle kicker={`Match swinger · ${comp}`} title={x.name}
        sub={`${x.team} · ${x.role} · ${x.matches} matches since 2023 · ${x.roleKind === "bat" ? "batting" : "bowling"}`} />
      <div className="absolute left-[72px] right-[72px] top-[420px] flex gap-8">
        <Panel style={{ flex: 1.3, padding: "36px 48px" }}>
          <div className="display text-[30px]" style={{ color: STEEL }}>Role-adjusted swing (wins)</div>
          <div className="num leading-none mt-3" style={{ fontSize: 210, color: LIVE }}>{pos ? "+" : ""}{x.adj.toFixed(2)}</div>
          <div className="text-[30px] mt-2" style={{ color: STEEL }}>± {x.adjMargin.toFixed(2)} (95%) · {x.verdict}</div>
        </Panel>
        <Panel style={{ flex: 1, padding: "36px 48px", display: "grid", gap: 26 }}>
          <div><div className="num leading-none" style={{ fontSize: 96 }}>{x.rank}<span style={{ fontSize: 44, color: STEEL }}> of {x.n}</span></div>
            <div className="display text-[26px] mt-1" style={{ color: STEEL }}>on match swing</div></div>
          <div><div className="num leading-none" style={{ fontSize: 96 }}>{x.statRank}<span style={{ fontSize: 44, color: STEEL }}> · {fmt(x.stat)} {statName}</span></div>
            <div className="display text-[26px] mt-1" style={{ color: STEEL }}>on {statName}</div></div>
        </Panel>
      </div>
    </>
  );
}

/* Turning Point v2 (/analysis/turning-points): the moment, with time left, that moved where the match was heading, and the
   win-chance line for the whole match. x = one row of turning.json; line = its entry in turning_lines.json (side batting
   first's chance after every ball; start/end = the moment, finish = the finish ball, decided = when a one-sided match was decided). */
export function TurningPoint({ x, line }) {
  const W = 1776, H = 270, X0 = 72, Y0 = 560;
  const n = line.p.length - 1;
  const px = (i) => X0 + (i / n) * W, py = (v) => Y0 + H - (v / 100) * H;
  const bat2 = x.teams.find((t) => t !== line.bat1);
  const has = !!x.kind;
  return (
    <>
      <StageTitle kicker={`${has ? "Turning point" : "No turning point"} · ${x.comp} · ${fmtDate(x.date)}`}
        title={has ? x.title : "Decided early"}
        sub={has ? `${x.innings === 1 ? "1st" : "2nd"} innings (${x.phase}), ${x.what} · ${x.situation}` : (x.decided ? x.decided.line : "")} />
      {has ? (
        <div className="absolute left-[72px] top-[400px] flex items-baseline gap-8">
          <span className="display text-[44px]">{x.battingTeam} win chance</span>
          <span className="num text-[110px] leading-none" style={{ color: STEEL }}>{x.before}%</span>
          <span className="display text-[60px]" style={{ color: STEEL }}>to</span>
          <span className="num text-[110px] leading-none" style={{ color: LIVE }}>{x.after}%</span>
          {x.nextBalls ? <span className="text-[30px]" style={{ color: STEEL }}>{x.laterLabel}: <span className="num" style={{ color: INK }}>{x.later}%</span></span> : null}
        </div>
      ) : null}
      <svg className="absolute left-0 top-0" width="1920" height="1080">
        {[0, 50, 100].map((v) => (
          <g key={v}><line x1={X0} x2={X0 + W} y1={py(v)} y2={py(v)} stroke="#1d2740" strokeWidth="2" />
            <text x={X0 - 12} y={py(v) + 8} textAnchor="end" fontSize="22" fill={STEEL}>{v}%</text></g>
        ))}
        <line x1={px(line.inn2)} x2={px(line.inn2)} y1={Y0} y2={Y0 + H} stroke="#1d2740" strokeWidth="2" strokeDasharray="6 8" />
        <text x={px(line.inn2) + 10} y={Y0 + 26} fontSize="22" fill={STEEL}>2nd innings</text>
        {has ? <rect x={px(line.start)} y={Y0} width={Math.max(6, px(line.end) - px(line.start))} height={H} fill={LIVE} opacity="0.18" /> : null}
        <polyline fill="none" stroke={LINE} strokeWidth="5" points={line.p.map((v, i) => `${px(i)},${py(v)}`).join(" ")} />
        {has ? <polyline fill="none" stroke={LIVE} strokeWidth="12" strokeLinecap="round"
          points={line.p.slice(line.start, line.end + 1).map((v, k) => `${px(line.start + k)},${py(v)}`).join(" ")} /> : null}
        {has ? <circle cx={px(line.end)} cy={py(line.p[line.end])} r="16" fill={LIVE} stroke="#05070d" strokeWidth="5" /> : null}
        {!has && line.decided != null ? <circle cx={px(line.decided)} cy={py(line.p[line.decided])} r="16" fill={LIVE} stroke="#05070d" strokeWidth="5" /> : null}
        {line.finish != null ? <g><circle cx={px(line.finish)} cy={py(line.p[line.finish])} r="11" fill="none" stroke={STEEL} strokeWidth="4" />
          <text x={px(line.finish) - 14} y={Y0 - 14} textAnchor="end" fontSize="22" fill={STEEL}>the finish</text></g> : null}
        <text x={X0} y={Y0 + H + 44} fontSize="26" fill={STEEL}>Line: {line.bat1}'s chance of winning after every ball ({bat2} = the gap above it){has ? "; shaded = the moment" : ""}</text>
      </svg>
      <div className="absolute left-[72px] right-[72px] top-[905px] display text-[34px]" style={{ color: INK }}>Result: {x.result}</div>
    </>
  );
}

/* Captain's Call (/captains-call): one over, the captain's choice v the data's call, on expected values only.
   x = an over from captains.json / captains/<id>.json (plus teams/comp/date for the title). */
export function CaptainsCall({ x }) {
  const sit = x.need != null ? `${x.bat} ${x.score}, needing ${x.need} off ${x.balls}` : `${x.bat} ${x.score}, ${x.balls} balls left`;
  const Col = ({ label, name, exp, hot }) => (
    <Panel style={{ flex: 1, padding: "34px 44px" }}>
      <div className="display text-[30px]" style={{ color: STEEL }}>{label}</div>
      <div className="display text-[64px] leading-none mt-3">{name}</div>
      <div className="num leading-none mt-6" style={{ fontSize: 150, color: hot ? LIVE : INK }}>{exp > 0 ? "+" : ""}{exp.toFixed(1)}</div>
      <div className="text-[26px] mt-2" style={{ color: STEEL }}>expected win-chance points for {x.bowl}</div>
    </Panel>
  );
  return (
    <>
      <StageTitle kicker={`Captain's call · ${x.comp} · ${fmtDate(x.date)} · over ${x.over}`} title={`${x.bowl} v ${x.bat}`}
        sub={`${sit} · ${x.phase} overs`} />
      <div className="absolute left-[72px] right-[72px] top-[380px] flex gap-8">
        <Col label="Captain's choice" name={x.actual} exp={x.actualExp} />
        <Col label="Data's call" name={x.call} exp={x.callExp} hot />
      </div>
      <div className="absolute left-[72px] right-[72px] top-[800px] text-[28px] leading-snug" style={{ color: INK }}>
        Gap {x.gap.toFixed(1)} ± {x.margin.toFixed(1)} points. The over went {x.runs} run{x.runs === 1 ? "" : "s"}, {x.wkts} wicket{x.wkts === 1 ? "" : "s"}.
        <span style={{ color: STEEL }}> Expected values only: this does not say what {x.call} would have done.</span>
      </div>
    </>
  );
}

/* BBL Power Surge (/bbl): runs an over in the two overs before, the two surge overs and the two after. x = bbl.json surge. */
export function PowerSurgeCard({ x, seasons }) {
  const rows = x.window, max = Math.max(...rows.map((r) => r.runs));
  const lab = (r) => (r.rel < 0 ? `${-r.rel} before` : r.rel <= 1 ? `surge ${r.rel + 1}` : `${r.rel - 1} after`);
  const before = rows.find((r) => r.rel === -1), s1 = rows.find((r) => r.rel === 0);
  return (
    <>
      <StageTitle kicker={`Power Surge · BBL ${seasons}`} title="Two overs that change the innings"
        sub={`${x.innings} complete two-over surges · runs and wickets an over, around the surge`} />
      <div className="absolute left-[72px] right-[72px] top-[400px] bottom-[150px] flex items-end gap-8">
        {rows.map((r) => {
          const hot = r.rel === 0 || r.rel === 1;
          return (
            <div key={r.rel} className="flex-1 flex flex-col items-center justify-end h-full">
              <div className="num leading-none" style={{ fontSize: 64, color: hot ? LIVE : INK }}>{r.runs.toFixed(1)}</div>
              <div className="w-full mt-3" style={{ height: `${(r.runs / max) * 330}px`, background: hot ? LIVE : "#2a3552" }} />
              <div className="display text-[30px] mt-4" style={{ color: hot ? LIVE : STEEL }}>{lab(r)}</div>
              <div className="text-[24px]" style={{ color: STEEL }}>{r.wkts.toFixed(2)} wkts · {r.overs} overs</div>
            </div>
          );
        })}
      </div>
      <div className="absolute left-[72px] right-[72px] top-[945px] text-[26px]" style={{ color: INK }}>
        First surge over: {s1.runs.toFixed(1)} runs, {s1.wkts.toFixed(2)} wickets, against {before.runs.toFixed(1)} and {before.wkts.toFixed(2)} in the over before.
      </div>
    </>
  );
}

/* BBL team card (/bbl): last season's record and phase run rates (batting v bowling) in BBL phases. t = one bbl.json team. */
const BBL_PHASES = [["powerplay", "Powerplay 1-4"], ["surge", "Power Surge"], ["middle", "Middle"], ["death", "Death 17-20"]];
export function TeamCard({ t, season, league, comp = "BBL", P = BBL_PHASES, foot }) {
  return (
    <>
      <StageTitle kicker={`${comp} ${season} · team card`} title={t.team}
        sub={`Won ${t.won} of ${t.played}${t.nr ? `, ${t.nr} no result` : ""}${t.champion ? " · champions" : ""} · titles: ${t.titles.length}`} />
      <div className={`absolute left-[72px] right-[72px] top-[400px] grid gap-6 ${P.length === 3 ? "grid-cols-3" : "grid-cols-4"}`}>
        {P.map(([k, l]) => {
          const p = t.phases[k];
          return (
            <Panel key={k} style={{ padding: "28px 32px" }}>
              <div className="display text-[30px]" style={{ color: STEEL }}>{l}</div>
              <div className="num leading-none mt-4" style={{ fontSize: 88, color: k === "surge" ? LIVE : INK }}>{fmt(p.bat?.toFixed(1))}</div>
              <div className="text-[24px] mt-1" style={{ color: STEEL }}>scored an over · {p.batBalls} balls</div>
              <div className="num leading-none mt-5" style={{ fontSize: 60 }}>{fmt(p.bowl?.toFixed(1))}</div>
              <div className="text-[24px] mt-1" style={{ color: STEEL }}>conceded · {p.bowlBalls} balls</div>
              <div className="text-[24px] mt-3" style={{ color: STEEL }}>league {fmt(league[k]?.toFixed(1))}</div>
            </Panel>
          );
        })}
      </div>
      <div className="absolute left-[72px] right-[72px] top-[905px] text-[28px]" style={{ color: INK }}>
        {foot || <>Batting first: won {t.batFirst[0]} of {t.batFirst[1]} · chasing: won {t.chase[0]} of {t.chase[1]}</>}
        {t.surge ? <> · surge: {t.surge.runsLast} runs from its two overs on average, median start over {t.surge.startLast}</> : null}
      </div>
    </>
  );
}

/* WPL v men's IPL phase gap (/wpl). Two competitions side by side, never one mixed stat. x = wpl.json gap. */
export function PhaseGapCard({ x }) {
  const L = { powerplay: "Powerplay 1-6", middle: "Middle 7-15", death: "Death 16-20" };
  const max = Math.max(...x.rows.map((r) => r.ipl));
  return (
    <>
      <StageTitle kicker={`WPL v men's IPL · ${x.season} · runs an over`} title="The gap closes at the death"
        sub={`Two competitions compared phase by phase · WPL ${x.wplMatches} matches, IPL ${x.iplMatches} matches`} />
      <div className="absolute left-[72px] right-[72px] top-[390px] grid grid-cols-3 gap-10">
        {x.rows.map((r) => (
          <div key={r.phase}>
            <div className="display text-[32px]" style={{ color: STEEL }}>{L[r.phase]}</div>
            {[["WPL", r.wpl, r.wplBalls, LIVE], ["IPL (men)", r.ipl, r.iplBalls, INK]].map(([c, v, b, col]) => (
              <div key={c} className="mt-5">
                <div className="flex items-baseline justify-between text-[26px]" style={{ color: STEEL }}>
                  <span className="display">{c}</span><span>{b} balls</span>
                </div>
                <div className="flex items-center gap-4 mt-1">
                  <div style={{ height: 34, width: `${(v / max) * 78}%`, background: col === LIVE ? LIVE : "#2a3552" }} />
                  <span className="num text-[48px]" style={{ color: col }}>{v.toFixed(2)}</span>
                </div>
              </div>
            ))}
            <div className="mt-6 text-[30px]" style={{ color: INK }}>gap <span className="num" style={{ color: LIVE, fontSize: 64 }}>{r.gap.toFixed(2)}</span></div>
          </div>
        ))}
      </div>
      <div className="absolute left-[72px] right-[72px] top-[930px] text-[26px]" style={{ color: INK }}>
        Powerplay gap {x.first.pp.toFixed(2)} in {x.first.season}, {x.last.pp.toFixed(2)} in {x.season} · death gap {x.first.death.toFixed(2)}, then {x.last.death.toFixed(2)}
      </div>
    </>
  );
}

/* Head-to-head face-off (Home showcase): bowler and batter in team colours (role colours when the data has none), monograms,
   the dismissals or runs as the one big number, mirrored bars against the batter's record v everyone else, the on-air verdict.
   g = one matchup from public/data/matchups.json. */
export function FaceOff({ g }) {
  const L = g.line || Object.values(g.lines || {})[0] || {};
  const bat = g.h2h?.edge === "batter";
  const rows = (g.h2h?.compare || []).filter((r) => r.a != null && r.b != null).slice(0, 3);
  const ini = (n) => n.split(/\s+/).filter(Boolean).map((t, i, a) => (i === 0 || i === a.length - 1 ? t[0] : "")).join("").toUpperCase();
  const side = (name, role, team, col, right) => (
    <div className="flex items-center gap-8 px-[56px]" style={{ flex: 1, height: 200, background: col || (right ? "#2459D6" : "#C8102E"), flexDirection: right ? "row-reverse" : "row", textAlign: right ? "right" : "left" }}>
      <div className="flex items-center justify-center shrink-0" style={{ width: 130, height: 130, borderRadius: 999, border: "6px solid #fff", fontFamily: "Anton", fontSize: 58 }}>{ini(name)}</div>
      <div>
        <div className="display text-[30px] tracking-wider" style={{ opacity: 0.85 }}>{role}{team ? ` · ${team}` : ""}</div>
        <div className="font-extrabold text-[64px] leading-[1.02] uppercase">{name}</div>
      </div>
    </div>
  );
  return (
    <>
      <div className="absolute left-[72px] top-[56px] display text-[34px] tracking-wider" style={{ color: LIVE }}>Head to head · {g.format} · since {L.since}</div>
      <div className="absolute left-[72px] right-[72px] top-[120px] flex items-stretch">
        {side(g.bowler, "Bowler", g.teams?.[0], g.colors?.[0], false)}
        <div className="flex items-center justify-center" style={{ width: 120, background: "#05070d", fontFamily: "Anton", fontSize: 72 }}>V</div>
        {side(g.batter, "Batter", g.teams?.[1], g.colors?.[1], true)}
      </div>
      <div className="absolute left-[72px] top-[380px] w-[620px] flex flex-col items-start">
        <Strap>{bat ? "Batter on top" : g.h2h?.edge === "bowler" ? "Bowler on top" : "Even contest"}</Strap>
        <div className="flex items-baseline gap-6 mt-6"><span className="leading-none" style={{ fontFamily: "Anton", fontSize: 240, color: LIVE }}>{bat ? L.runs : L.outs}</span>
          <span style={{ fontFamily: "Anton", fontSize: 80 }}>{bat ? "RUNS" : L.outs === 1 ? "OUT" : "OUTS"}</span></div>
        <div className="text-[34px]" style={{ color: STEEL }}>{bat ? `off ${L.balls} balls · ${L.outs} out` : `in ${L.balls} balls · strike rate ${Math.round(L.sr)}`}</div>
      </div>
      <div className="absolute left-[760px] right-[72px] top-[420px]">
        <div className="grid grid-cols-2 text-[26px] mb-4" style={{ color: STEEL }}><span>v {g.bowler.split(" ").slice(-1)[0]}</span><span className="text-right">v everyone else</span></div>
        {rows.map((r) => {
          const mx = Math.max(r.a, r.b) || 1;
          return (
            <div key={r.label} className="grid items-center gap-4 mb-6" style={{ gridTemplateColumns: "110px 1fr 220px 1fr 110px" }}>
              <span className="num text-[38px] text-right">{r.a}{r.unit}</span>
              <span className="flex justify-end h-[34px]"><span style={{ width: `${(r.a / mx) * 100}%`, background: LIVE }} /></span>
              <span className="text-[26px] text-center font-semibold leading-tight">{r.label}</span>
              <span className="flex h-[34px]"><span style={{ width: `${(r.b / mx) * 100}%`, background: "#5b6b8f" }} /></span>
              <span className="num text-[38px]">{r.b}{r.unit}</span>
            </div>);
        })}
      </div>
      <div className="absolute left-[72px] right-[72px] top-[850px] text-[36px] leading-snug" style={{ color: INK }}>{g.h2h?.verdict}</div>
    </>
  );
}

/* Notes-pack preview (Home showcase): the fixture, head to head, the ground's record in the data, three top facts.
   x = stories.json showcase entry of kind "pack" (from the published pack JSON). */
export function PackPreview({ x }) {
  const [a, b] = x.teams;
  return (
    <>
      <StageTitle kicker={`Notes pack · ${x.series} · ${x.match}`} title={<>{a} <span style={{ color: STEEL }}>v</span> {b}</>}
        sub={`${x.venue}${x.city && !String(x.venue).includes(x.city) ? `, ${x.city}` : ""} · ${fmtDate(x.date)}`} />
      <div className="absolute left-[72px] right-[72px] top-[400px] flex gap-6">
        {x.h2h ? <Panel style={{ padding: "28px 40px", width: 520 }}>
          <div className="display text-[28px]" style={{ color: STEEL }}>Head to head · {x.h2h.matches} matches since {x.h2h.since?.slice(0, 4)}</div>
          <div className="flex gap-12 mt-3">{[a, b].map((t) => <div key={t}><div className="num leading-none text-[110px]" style={{ color: t === a ? LIVE : INK }}>{x.h2h.wins?.[t] ?? 0}</div>
            <div className="display text-[24px] mt-1" style={{ color: STEEL }}>{t} wins</div></div>)}</div>
        </Panel> : null}
        <Panel style={{ padding: "28px 40px", flex: 1 }}>
          <div className="display text-[28px]" style={{ color: LIVE }}>Top facts</div>
          {x.facts.map((f, i) => <div key={i} className="text-[30px] leading-snug mt-4">{f.text}{f.check ? <span style={{ color: LIVE }}> · check before air</span> : null}</div>)}
        </Panel>
      </div>
    </>
  );
}
