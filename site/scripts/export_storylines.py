"""
Stat Storylines for /storylines. Runs analysis/storylines/analysis.py (which reads the JSON exported just before this script,
so every number is the one on its source page), then:
- milestones: rebuilt from the CURRENT pack each refresh; hidden once passed (needs <= 0) or when the pack/milestone is gone;
- verify list: analysis/verify/storylines.md, one line per dismissal with its ESPNcricinfo scorecard. Aryan ticks lines;
  a "to verify" story becomes verified only when every one of its lines is ticked. Ticks are kept when the file is rewritten.
Writes src/data/storylines.json. Must run after the other exports (data.mjs order) and before export_display.py.
"""
import json
import re
import runpy
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
AN = ROOT / "analysis" / "storylines"
sys.path.insert(0, str(ROOT))
from packs.display import apply  # noqa: E402  (packs are read before export_display.py runs)
runpy.run_path(str(AN / "analysis.py"), run_name="__main__")
data = json.loads((AN / "outputs" / "stories.json").read_text(encoding="utf-8"))
S = data["stories"]

# ------------------------------------------------------------------ verify list (keep existing ticks)
VF = ROOT / "analysis" / "verify" / "storylines.md"
ticked = set()
if VF.exists():
    for line in VF.read_text(encoding="utf-8").splitlines():
        m = re.match(r"- \[(x|X)\] `([a-z_]+):(\d+):(\d+):([\d.]+)`", line)
        if m:
            ticked.add(":".join(m.groups()[1:]))
lines = ["# Verify: Stat Storylines", "",
         f"Data through {data['dataThrough']}. Rewritten on every refresh; ticks are kept. Tick a line (`[x]`) once the dismissal is on the",
         "ESPNcricinfo scorecard (bowler, batter, how out). A story loses its \"to verify\" tag only when ALL its lines are ticked.", ""]
for s in S:
    if "dismissals" not in s:
        continue
    lines += [f"## {s['rank']}. {s['headline']}", ""]
    done = 0
    for d in s["dismissals"]:
        k = f"{s['key']}:{d['match_id']}:{d['innings']}:{d['ball']}"
        t = k in ticked
        done += t
        lines.append(f"- [{'x' if t else ' '}] `{k}` {d['date']}, innings {d['innings']}, ball {d['ball']}, {d['how']} [scorecard]({d['url']})")
    s["verify"] = {"lines": len(s["dismissals"]), "ticked": done, "verified": done == len(s["dismissals"]) and done > 0}
    lines.append("")
VF.write_text("\n".join(lines), encoding="utf-8")

# ------------------------------------------------------------------ milestones: current pack, hide once passed
out = []
for s in S:
    m = s.get("milestone")
    if m:
        p = SITE / "src" / "data" / "packs" / f"{m['pack']}.json"
        cur = None
        if p.exists():
            pk = apply(json.loads(p.read_text(encoding="utf-8")))
            cur = next((x for x in pk.get("milestones", []) if m["player"] in x["player"] and x["what"] == m["what"]), None)
        if cur is None or cur["needs"] <= 0:
            print(f"  storylines: milestone hidden ({m['player']} {m['what']}: passed or no longer in the pack)")
            continue
        unit = cur["unit"]
        s["milestone"] = {**m, "now": cur["now"], "needs": cur["needs"], "asOf": cur["as_of"], "source": cur["basis"]}
        s["headline"] = f"{m['player']} is {cur['needs']} away from {m['what']}"
        s["onair"] = f"{m['player']} needs {cur['needs']} {unit} for {m['what']}. He could get there in the Sri Lanka series."
        s["numbers"] = f"{cur['now']:,} now (as of {cur['as_of']}, official total{' + later matches in the data' if 'later' in cur['basis'] else ''})"
    if s["key"] in ("jadeja_cummins", "smith_jadeja", "siraj_mendis"):
        bowl, bat = {"jadeja_cummins": ("Ravindra Jadeja", "Pat Cummins"), "smith_jadeja": ("Ravindra Jadeja", "Steven Smith"),
                     "siraj_mendis": ("Mohammed Siraj", "Kusal Mendis")}[s["key"]]
        x = s["duel"]
        s["g"] = {"bowler": bowl, "batter": bat, "lines": {x["format"]: {"balls": x["balls"], "runs": x["runs"], "outs": x["outs"],
                  "sr": round(100 * x["runs"] / x["balls"], 1), "dots": None, "comps": [x["format"]], "since": x["since"]}}}
    elif s["key"] == "tilak":
        mm = s["milestone"]
        fx = json.loads((SITE / "src" / "data" / "packs" / f"{mm['pack']}.json").read_text(encoding="utf-8"))["fixture"]
        s["g"] = {"title": f"{fx['team1']} v {fx['team2']}", "fixture": f"{fx['match_no']}, {fx['date']}, {fx.get('venue_full') or fx['venue']}", "items": [{"player": mm["player"], "what": mm["what"], "needs": mm["needs"],
                  "now": mm["now"], "as_of": mm["asOf"], "later": "later" in mm["source"]}]}
    elif s["key"] == "spin_death":
        s["g"] = {"fixture": "IPL 2023-26 · death overs in chases", "fact": s["headline"]}
    out.append(s)

AUD = {"australia": "Australia", "india": "India", "wpl": "WPL"}
res = {"dataThrough": data["dataThrough"], "audiences": AUD, "stories": out}
(SITE / "src" / "data" / "storylines.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"  storylines: {len(out)} stories; to verify: " + ", ".join(f"{s['key']} {s['verify']['ticked']}/{s['verify']['lines']}" for s in out if "verify" in s))
