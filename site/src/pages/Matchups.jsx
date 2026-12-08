// /analysis/matchups: bowler v batter rivalries in 7 tabs (components/Matchups.jsx, public/data/matchups.json).
import MatchupTabs, { useMatchups } from "../components/Matchups.jsx";

export default function Matchups() {
  const d = useMatchups();
  const n = d ? d.tabs.reduce((a, t) => a + t.bowler.length + t.batter.length, 0) : null;
  return (
    <div className="wrap page">
      <div className="eyebrow">Matchups</div>
      <h1 className="page-title">Who has the edge, bowler or batter?</h1>
      <p className="page-intro">The rivalries commentators come back to: each one set against the batter&rsquo;s record against everyone else, with the balls behind it.{n ? ` ${n} matchups across ${d.tabs.length} rivalries and leagues, from matches since ${d.since}.` : ""}</p>
      <MatchupTabs data={d} className="mt-12" />
    </div>
  );
}
