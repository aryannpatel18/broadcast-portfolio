// Story arcs shared by Home and the analysis pages: The question / What the data shows / The moment that proves it /
// Use it on air. Data: src/data/stories.json (scripts/export_stories.py); every number is generated there.
import S from "../data/stories.json";
import { CompareBars, GroupBars, LowerThird, StatCard, StoryArc, WinLine, sideLine, useWinLine } from "./stats.jsx";

function MomentLine({ text }) {
  return <p className="text-[15px] leading-relaxed">{text}</p>;
}

export function SwingersStory({ s }) {
  return <StoryArc id="story-swingers" kicker={s.kicker} title={s.title} question={s.question} to={s.to} linkLabel="All Match Swingers"
    chart={<CompareBars rows={s.bars} title={s.barsTitle} legend="Bar = wins added beyond a player in the same role; highlighted = the story." />}
    moment={<><LowerThird name={s.lead.name} line={s.lead.line} value={s.lead.adj} valueLabel="wins" />
      <div className="mt-3"><MomentLine text={s.moment} /></div></>}
    onAir={s.onAir} />;
}

export function CaptainsStory({ s }) {
  return <StoryArc id="story-captains" kicker={s.kicker} title={s.title} question={s.question} to={s.to} linkLabel="All of Captain's Call"
    chart={<GroupBars cats={s.cats} series={s.series} keyCat={s.keyCat} />}
    moment={<MomentLine text={s.moment} />}
    onAir={s.onAir} />;
}

export function TurningStory({ s }) {
  const line = useWinLine(s.match.id);
  return <StoryArc id="story-turning" kicker={s.kicker} title={s.title} question={s.question} to={s.to} linkLabel="All turning points"
    chart={<>
      {line ? <WinLine {...sideLine(line, s.match.battingTeam, s.match.teams)} split={line.inn2} mark={line.start} markEnd={line.end} height={180} />
        : <div className="aspect-[16/5] bg-track" aria-hidden="true" />}
      <div className="grid grid-cols-3 gap-3 mt-4">{s.stats.map((x, i) => <StatCard key={x.label} {...x} size="sm" accent={i === 0} />)}</div>
    </>}
    moment={<MomentLine text={s.moment} />}
    onAir={s.onAir} />;
}

export const STORY = { swingers: SwingersStory, captains: CaptainsStory, turning: TurningStory };

/* Storylines arc: the ranking chart and the #1 story's on-air line. */
export function StorylinesStory({ s }) {
  return <StoryArc id="arc-storylines" question={s.question}
    chart={<CompareBars rows={s.bars} max={s.max} title={s.barsTitle} />}
    moment={<><LowerThird kicker={s.moment.sample} name={s.moment.headline} /><p className="text-[15px] leading-relaxed mt-3">{s.moment.onair}</p></>}
    onAir={s.onAir} />;
}

/* Top-of-page arc for an analysis page (no title: the page has its own h1; no link: the detail is below). */
export function AnalysisArc({ k }) {
  const s = S.arcs[k];
  if (!s) return null;
  if (k === "storylines") return <StorylinesStory s={s} />;
  const C = STORY[k];
  return <C s={{ ...s, kicker: null, title: null, to: null }} />;
}
