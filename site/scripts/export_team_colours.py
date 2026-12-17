"""data/team_colours.csv -> src/data/teamColours.json: {competition: {team: primary}}, for pages that draw a team's line."""
import json
from pathlib import Path
import pandas as pd

SITE = Path(__file__).resolve().parents[1]
tc = pd.read_csv(SITE.parent / "data" / "team_colours.csv")
out = {c: dict(zip(g.team, g.primary)) for c, g in tc.groupby("competition", sort=False)}
(SITE / "src" / "data" / "teamColours.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print("team colours:", {c: len(v) for c, v in out.items()})
