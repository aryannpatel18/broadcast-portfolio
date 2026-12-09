"""The Chennai file (BBL|16 Match 1 at Chepauk): runs analysis/chennai_file/analysis.py, then
 - adds `chennai` to the opener's pack (src/data/packs/<slug>.json; shown at the top of the pack page),
 - adds a 16:9 `chennai` graphic to the BBL set in series.json (Graphics, BBL tab).
Player names go through packs/display.py here (the pack may already be display-processed). Run after export_series.py.
"""
import json
import subprocess
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.path.insert(0, str(ROOT))
from packs import display  # noqa: E402

SLUG = "2026-12-12-melbourne-renegades-v-perth-scorchers-match-1"
r = subprocess.run([sys.executable, str(ROOT / "analysis" / "chennai_file" / "analysis.py")], cwd=ROOT, capture_output=True,
                   text=True, encoding="utf-8")
if r.returncode:
    print(r.stderr[-2000:])
    raise SystemExit("chennai file failed")
c = json.loads((ROOT / "analysis" / "chennai_file" / "outputs" / "chennai.json").read_text(encoding="utf-8"))
c = display.apply(c)
c.pop("_display", None), c.pop("_known", None)
since = c["spin"]["since"]
c["since"] = since
c["squads"]["no_id_total"] = sum(c["squads"]["no_id"].values())

pf = SITE / "src" / "data" / "packs" / f"{SLUG}.json"
if pf.exists():
    p = json.loads(pf.read_text(encoding="utf-8"))
    p["chennai"] = c
    pf.write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")

sf = SITE / "src" / "data" / "series.json"
s = json.loads(sf.read_text(encoding="utf-8"))
top = sorted([pl for pl in c["players"] if not pl["thin"]], key=lambda pl: -pl["india"]["matches"])[:6]
g = {"id": "bbl-chennai-file", "template": "chennai", "title": "The Chennai file", "fixture": "Renegades v Scorchers, 12 Dec",
     "since": since, "recent": c["ground"]["recent"],
     "players": [{"name": pl["name"], "matches": pl["india"]["matches"],
                  "stat": (f"{pl['india']['runs']} runs, SR {pl['india']['sr']}" if pl["india"]["balls"] >= pl["india"]["balls_bowled"]
                           else f"{pl['india']['wkts']} wkts, econ {pl['india']['econ']}")} for pl in top],
     "footer": {"sample": f"{c['ground']['recent']['matches']} men's T20s at Chepauk since {since}; players: IPL and T20Is in India",
                "coverage": "bowler type known for " + str(c["ground"]["recent"]["type_known_pct"]) + "% of balls"}}
for x in s["series"]:
    if x["key"] == "bbl":
        x["chennai"] = g
sf.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"  chennai file: {len(c['players'])} squad players with T20s in India; lines: {[l['text'] for l in c['lines']]}")
