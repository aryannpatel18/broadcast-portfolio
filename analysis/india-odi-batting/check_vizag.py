"""Cross-check output/vizag.json against the Cricsheet file for India v Sri Lanka, 13 Dec 2026 (match 1529235).
Prints every batter, extras by type, fall of wickets and differences. Read-only. Run with -I:
  data\\.venv\\Scripts\\python -I analysis\\india-odi-batting\\check_vizag.py [folder with the json files]
Balls faced exclude wides and include no-balls. Over "38.2" = 2nd legal ball of over 39.
"""
import json, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "data" / "odis_male_json"
m = json.loads((SRC / "1529235.json").read_text(encoding="utf-8"))
viz = json.loads((HERE / "output" / "vizag.json").read_text(encoding="utf-8"))
info = m["info"]
print(info["dates"], info["teams"], info["venue"], info["outcome"], info.get("event"), "toss", info["toss"])
print("SL XI:", info["players"]["Sri Lanka"])
print("IND XI:", info["players"]["India"])


def innings(inn):
    order, bat, ex, fow, score, wk, legal = [], {}, Counter(), [], 0, 0, 0
    states = []
    for ov in inn["overs"]:
        lb = 0
        for d in ov["deliveries"]:
            for p in (d["batter"], d["non_striker"]):
                if p not in order:
                    order.append(p)
            e = d.get("extras", {})
            ok = not ("wides" in e or "noballs" in e)
            lb += ok; legal += ok
            b = bat.setdefault(d["batter"], [0, 0])
            b[0] += d["runs"]["batter"]
            b[1] += "wides" not in e
            ex.update(e)
            score += d["runs"]["total"]
            for w in d.get("wickets", []):
                counts = w["kind"] not in ("retired hurt", "retired not out")
                wk += counts
                fow.append((wk, score, w["player_out"], f"{ov['over']}.{lb}", w["kind"],
                            [f.get("name") for f in w.get("fielders", [])], d["bowler"], counts))
            states.append((f"{ov['over']}.{lb}", score, wk, d["batter"], d["runs"]["total"]))
    return order, bat, ex, fow, score, wk, legal, states


order, bat, ex, fow, score, wk, legal, states = innings(m["innings"][0])
print(f"\nINDIA {score}/{wk}, {legal // 6}.{legal % 6} ov; extras {dict(ex)} = {sum(ex.values())}; batters' runs {sum(b[0] for b in bat.values())}")
how = {f[2]: f for f in fow if f[7]}
for i, p in enumerate(order, 1):
    r, b = bat.get(p, [0, 0]); v = viz["batting"][i - 1]
    same = (v["runs"], v["balls"]) == (r, b)
    f = how.get(p)
    print(f"{i:2} {p:22} {r:3} ({b}) | file: {v['name']} {v['runs']} ({v['balls']}) [{v['how_out']}] {'OK' if same else '<<< DIFF'} | cricsheet: {f[4:7] if f else 'not out'}")
print("\nFALL OF WICKETS (cricsheet)")
for f in fow:
    print("  ", f)
print("file:", [(w["wkt"], w["score"], w["player"], w["over"]) for w in viz["fall_of_wickets"]])
print("\nballs 37.4 to 39.0:", [s for s in states if "37.4" <= s[0] <= "39.0"])
o2 = innings(m["innings"][1])
print(f"\nSRI LANKA {o2[4]}/{o2[5]}, {o2[6] // 6}.{o2[6] % 6} ov; balls left {300 - o2[6]}; target {m['innings'][1].get('target')}")
