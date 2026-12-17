"""Vizag (13 Dec 2026) and Bengaluru (16 Dec 2026), ball by ball from Cricsheet -> output/two_matches.json (graphic G7).
1. Checks output/bengaluru.json against Cricsheet match 1529236 (every batter, extras, fall of wickets, result); prints differences.
2. For both matches: India's run rate in the 60 legal balls before Rohit's dismissal and from his dismissal to the end, wickets
   lost after it, score after 40 overs, overs 41-50, and who was batting at the start of over 41.
3. Reads India's overs 41-50 rate with none of Rohit, Kohli or Gill in, from output/chapter1b.json (the story window).
Run with -I:  data\\.venv\\Scripts\\python -I analysis\\india-odi-batting\\two_matches.py <folder with the json files>

Rates = all runs (extras too) per six legal balls. The dismissal ball closes the "before" part: "before" = the 60 legal balls up to
and including it, "after" = every ball that follows. Over "35.4" = 4th legal ball of over 36.
"""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1])
OUT = HERE / "output"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
BIG3 = {"RG Sharma", "V Kohli", "Shubman Gill"}
NOT_OUT = ("retired hurt", "retired not out")


def balls(inn):
    """One row per delivery, with the score, wickets and legal-ball count after it."""
    rows, score, wk, n = [], 0, 0, 0
    for ov in inn["overs"]:
        lb = 0
        for d in ov["deliveries"]:
            e = d.get("extras", {})
            legal = not ("wides" in e or "noballs" in e)
            lb += legal; n += legal; score += d["runs"]["total"]
            outs = [w for w in d.get("wickets", []) if w["kind"] not in NOT_OUT]
            wk += len(outs)
            rows.append(dict(over=ov["over"], label=f"{ov['over']}.{lb}", legal=legal, n=n, runs=d["runs"]["total"], bat=d["runs"]["batter"], extras=e,
                             batter=d["batter"], non=d["non_striker"], bowler=d["bowler"], outs=outs, retired=[w["player_out"] for w in d.get("wickets", []) if w not in outs],
                             score=score, wkts=wk))
    return rows


def part(rows):
    r, b = sum(x["runs"] for x in rows), sum(x["legal"] for x in rows)
    return dict(runs=r, balls=b, rr=round(r / b * 6, 2), wkts=sum(len(x["outs"]) for x in rows))


def shape(mid):
    m = load(SRC / f"{mid}.json")
    inn = next(i for i in m["innings"] if i["team"] == "India")
    b = balls(inn)
    k = next(i for i, x in enumerate(b) if any(w["player_out"] == "RG Sharma" for w in x["outs"]))
    before = [x for x in b[:k + 1] if x["n"] > b[k]["n"] - 60 or (x["n"] == b[k]["n"] - 60 and not x["legal"])]
    at40 = [x for x in b if x["over"] < 40][-1]
    last10 = [x for x in b if x["over"] >= 40]
    start41 = [last10[0]["batter"], last10[0]["non"]]
    alt = [x for x in b[:k] if x["n"] > b[k]["n"] - 61 or (x["n"] == b[k]["n"] - 61 and not x["legal"])]     # 60 legal balls not counting the wicket ball
    return dict(match_id=str(mid), date=m["info"]["dates"][0], venue=m["info"].get("city"), opponent="Sri Lanka", total=f"{b[-1]['score']}/{b[-1]['wkts']}",
                rohit_out=dict(over=b[k]["label"], score=b[k]["score"], wkts=b[k]["wkts"], balls_bowled=b[k]["n"]),
                before60=part(before), before60_excl_wicket_ball=part(alt), after=part(b[k + 1:]),
                at40=dict(score=at40["score"], wkts=at40["wkts"]), last10=part(last10), start41=start41, big3_in=bool(BIG3 & set(start41))), m, b


beng, m, b = shape(1529236)
viz = shape(1529235)[0]

# ---- 1. scorecard check
F = load(OUT / "bengaluru.json")
diffs = []
def same(what, ours, theirs):
    print(f"  {'ok  ' if ours == theirs else 'DIFF'} {what}: file {ours} | Cricsheet {theirs}")
    if ours != theirs:
        diffs.append(what)
print("BENGALURU v Cricsheet", m["info"]["dates"], m["info"]["venue"], m["info"]["outcome"])
order, runs, faced, ex, fow = [], Counter(), Counter(), Counter(), []
for x in b:
    for p in (x["batter"], x["non"]):
        if p not in order:
            order.append(p)
    runs[x["batter"]] += x["bat"]; faced[x["batter"]] += "wides" not in x["extras"]; ex.update(x["extras"])
    for w in x["outs"]:
        fow.append((x["score"], x["label"], w["player_out"], w["kind"], [f.get("name") for f in w.get("fielders", [])], x["bowler"]))
how = {f[2]: f for f in fow}
for i, p in enumerate(order):
    f = F["batting"][i]
    same(f"{f['pos']} {f['name']} = {p}", (f["runs"], f["balls"]), (runs[p], faced[p]))
    print(f"         {f['how_out']:34} | {how[p][3] + ' ' + str(how[p][4]) + ' b ' + how[p][5] if p in how else 'not out'}")
same("did not bat", [x["name"] for x in F["batting"][len(order):]], [x["name"] for x in F["batting"] if x["runs"] is None])
same("extras", F["extras"], sum(ex.values())); same("extras by type", F["extras_by_type"], dict(ex))
same("total", (F["match"]["total"], F["match"]["wickets"], 300), (b[-1]["score"], b[-1]["wkts"], b[-1]["n"]))
same("wickets listed", len(F["fall_of_wickets"]), len(fow))
for w, f in zip(F["fall_of_wickets"], fow):
    same(f"wicket {w['wkt']} {w['player']} = {f[2]}", (w["score"], w["over"]), (f[0], f[1]))
sl = balls(m["innings"][1])
same("Sri Lanka", (F["chase"]["score"], F["chase"]["wickets"], F["chase"]["overs"]), (sl[-1]["score"], sl[-1]["wkts"], f"{sl[-1]['n'] // 6}.{sl[-1]['n'] % 6}"))
print("retired:", [x["retired"] for x in b if x["retired"]], "| DIFFERENCES:", diffs or "none")

# ---- 3. the reference line
c1b = load(OUT / "chapter1b.json")
print("\nchapter1b keys:", {k: (list(v)[:8] if isinstance(v, dict) else f"list {len(v)}") for k, v in c1b.items()})
rows = [r for r in c1b["innings"] if r["team"] == "India" and not r["big3_in"]]
R, Bl = sum(r["runs"] for r in rows), sum(r["balls"] for r in rows)
ref = dict(runs=R, balls=Bl, rr=round(R / Bl * 6, 2), n=len(rows), first=min(r["date"] for r in rows), last=max(r["date"] for r in rows))
print("India overs 41-50, none of the three in, summed from innings:", ref)
for k, v in c1b.items():
    if k != "innings":
        print(k, json.dumps(v)[:1500])

out = dict(_note="Generated by two_matches.py from Cricsheet (1529235, 1529236) and chapter1b.json. Do not edit.", matches=[viz, beng], reference=ref, scorecard_differences=diffs)
(OUT / "two_matches.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out["matches"], indent=1))
# Copy check: from Kohli's wicket to Rohit's, and the rest of the innings
k2 = next(x for x in b if any(w["player_out"] == "V Kohli" for w in x["outs"])); k3 = next(x for x in b if any(w["player_out"] == "RG Sharma" for w in x["outs"]))
print("Kohli out to Rohit out:", k3["n"] - k2["n"], "balls", k3["score"] - k2["score"], "runs | after:", 300 - k3["n"], "balls", b[-1]["score"] - k3["score"], "runs", b[-1]["wkts"] - k3["wkts"], "wkts")
