"""Live notes for the match picker (/matches/live and the Home mini replay).

For each match in MATCHES: runs analysis/live_notes/analysis.py <id> <comp> (no hindsight: only matches before it and
the balls bowled so far), then adds per over the win chance of both sides (from the Turning Points win line,
public/data/turning/<id>.json, same look-up as Match Swingers) and a TURNING POINT card on the over of the match's
turning point (public/data/turning/index.json). Writes public/data/live/<id>.json (fetched by the page) and
src/data/live.json = the sample match in full (graphics, Home and prerender read it) + `matches` (the picker).
Run after export_turning.py.
"""
import json
import subprocess
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
PY = sys.executable
OUTS = ROOT / "analysis" / "live_notes" / "outputs"
PUB = SITE / "public" / "data" / "live"
PUB.mkdir(parents=True, exist_ok=True)
TURN = SITE / "public" / "data" / "turning"
sys.path.insert(0, str(SITE / "scripts"))
from h2h_common import colour_pair  # noqa: E402
HOME_MATCH = 1535465   # the Home mini replay (IPL 2026 final)

# Recent marquee matches (Aryan's brief, 8 Dec 2026): the sample first, then big games from India, Australia, England,
# the IPL, WPL and BBL. Add a row to add a match.
MATCHES = [
    (1539436, "t20i_m", "5th T20I"),
    (1528710, "t20i_m", "5th T20I"),
    (1535465, "ipl", "IPL 2026 final"),
    (1513703, "wpl", "WPL 2026 final"),
    (1493281, "bbl", "BBL|15 final"),
    (1490709, "t20i_w", "Women's T20 World Cup 2026 final"),
]
COMP_LABEL = {"t20i_m": "Men's T20I", "t20i_w": "Women's T20I", "ipl": "IPL", "wpl": "WPL", "bbl": "BBL"}

index = {}
ti = TURN / "index.json"
if ti.exists():
    index = {x["id"]: x for x in json.loads(ti.read_text(encoding="utf-8"))["matches"]}

picker, sample = [], None
for mid, comp, tag in MATCHES:
    r = subprocess.run([PY, str(ROOT / "analysis" / "live_notes" / "analysis.py"), str(mid), comp], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        print(r.stderr[-2000:])
        raise SystemExit(f"live notes failed for {mid}")
    data = json.loads((OUTS / f"{mid}.json").read_text(encoding="utf-8"))
    meta, overs = data["meta"], data["overs"]
    meta["comp_label"] = COMP_LABEL.get(comp, comp)
    meta["tag"] = tag
    meta["colours"] = dict(zip(meta["teams"], colour_pair(comp, *meta["teams"])))
    # win chance after each over, from the match's win line (side batting first, % after every delivery)
    wl = TURN / f"{mid}.json"
    if wl.exists():
        p = json.loads(wl.read_text(encoding="utf-8"))["p"]
        bat1 = overs[0]["team"]
        for o in overs:
            k = o["n_del"]          # p[0] = before the first ball
            if 0 <= k < len(p):
                o["win"] = {"bat1": bat1, "p": p[k]}
        meta["win_note"] = ("Win chance from past matches in the same state (score, wickets, balls left), built only from "
                            "matches before this one; the same look-up as Turning Points.")
    t = index.get(mid)
    if t and t.get("kind"):
        meta["turning"] = t
        for o in overs:
            if o["innings"] == t["innings"] and o["over"] == t["over"]:
                o["cards"] = [{"type": "turning", "text": f"Turning point: {t['title']}. {t['battingTeam']} {t['before']}% before, "
                               f"{t['after']}% after.", "sample": "win chance from past matches in the same state"}] + o["cards"][:3]
    for o in overs:
        o["note"].pop("other_candidates", None)
    (PUB / f"{mid}.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    picker.append({"id": mid, "comp": comp, "label": meta["comp_label"], "tag": tag, "teams": meta["teams"],
                   "date": meta["date"], "result": meta["result"]})
    if sample is None:
        sample = data
    print(f"  live {mid} {meta['teams']} {meta['date']}: {len(overs)} overs, "
          f"{sum(len(o['cards']) for o in overs)} cards, win chance {'yes' if 'win' in overs[0] else 'no'}")

sample["matches"] = picker
(SITE / "src" / "data" / "liveIndex.json").write_text(json.dumps({"matches": picker, "home": HOME_MATCH}, ensure_ascii=False, indent=1), encoding="utf-8")
(SITE / "src" / "data" / "live.json").write_text(json.dumps(sample, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"  live.json + {len(picker)} match files")
