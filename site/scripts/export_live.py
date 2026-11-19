"""Copies the live-notes analysis (analysis/live_notes/outputs/overs.json) to src/data/live.json for the /live page."""
import json
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
src = SITE.parent / "analysis" / "live_notes" / "outputs" / "overs.json"
data = json.loads(src.read_text(encoding="utf-8"))
for o in data["overs"]:
    o["note"].pop("other_candidates", None)     # page shows the chosen note only
(SITE / "src" / "data" / "live.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
print(f"  live.json ({len(data['overs'])} overs)")
