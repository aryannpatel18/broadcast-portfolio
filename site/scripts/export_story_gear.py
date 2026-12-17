"""Story: "India's middle order shifts down a gear" -> src/data/stories/india-middle-order-gear.json

Reads ONLY the analysis outputs in analysis/india-odi-batting/output/ (part0..part5 json, vizag.json, bengaluru.json, two_matches.json) plus
balls.parquet / innings.parquet for the Lord's timeline. Rate stats only (fairness check: part0_fairness.json).
Run with -I. Rebuild the analysis first: python -I analysis/india-odi-batting/fairness.py (reruns middle_order.py).
"""
import json
from pathlib import Path
import pandas as pd

SITE = Path(__file__).resolve().parents[1]
AN = SITE.parent / "analysis" / "india-odi-batting" / "output"
MO = AN / "middle-order"
OUT = SITE / "src" / "data" / "stories"
OUT.mkdir(parents=True, exist_ok=True)
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
p0, p1, p2, p5 = (load(MO / f) for f in ("part0_fairness.json", "part1.json", "part2.json", "part5.json"))
viz = load(AN / "vizag.json")
FIRES, AVG = "TOP FIRES (150+)", "TOP AVERAGE (60-149)"
B = "block 4-7"


def has_todo(x):
    if isinstance(x, str):
        return "TODO" in x
    if isinstance(x, dict):
        return any(has_todo(v) for k, v in x.items() if not k.startswith("_"))
    if isinstance(x, list):
        return any(has_todo(v) for v in x)
    return False


# G1 Vizag (the only hand-entered numbers, from vizag.json): scoring rate, top 3 v positions 4-7
def part(lo, hi):
    rows = [b for b in viz["batting"] if lo <= b["pos"] <= hi]
    known = [b for b in rows if isinstance(b["runs"], int) and isinstance(b["balls"], int)]
    r, bl = sum(b["runs"] for b in known), sum(b["balls"] for b in known)
    return dict(runs=r, balls=bl, per100=round(r / bl * 100, 1) if bl else None, complete=len(known) == len(rows),
                missing=[b["name"] for b in rows if b not in known])


T = viz["match"]["total"]
top, mid, tail = part(1, 3), part(4, 7), part(8, 11)
extras = viz["extras"] if isinstance(viz["extras"], int) else None
fow = [w for w in viz["fall_of_wickets"] if w["wkt"]]
checks = dict(
    adds_up=bool(tail["complete"] and extras is not None and top["runs"] + mid["runs"] + tail["runs"] + extras == T),
    fow_ends=fow[-1]["wkt"] == viz["match"]["wickets"] and fow[-1]["score"] == T and fow[-1]["over"] == viz["match"]["overs"],
    top_complete=top["complete"], mid_complete=mid["complete"])
g1 = dict(match=viz["match"], chase=viz.get("chase"), top3=[b for b in viz["batting"] if b["pos"] <= 3], top=top, mid=mid, tail=tail,
          extras=extras, unknown=T - top["runs"] - mid["runs"] - tail["runs"] - (extras or 0), checks=checks,
          verify=has_todo(viz) or not all(checks.values()))

# G2 gear change: runs per 100 balls, top 3 v 4-7, all innings (part2 phase_rates; n = innings, part2 ALL)
inns = {r["team"]: r["innings"] for r in p2["table"] if r["group"] == "ALL"}
g2 = sorted([dict(team=r["team"], top=r["top3_SR"], mid=r["block_SR"], change=round(r["block_SR"] - r["top3_SR"], 1), n=inns[r["team"]])
             for r in p2["phase_rates"]], key=lambda r: r["change"])
for i, r in enumerate(sorted(g2, key=lambda r: -r["mid"]), 1):
    r["mid_rank"] = i
faster = sum(r["change"] > 0 for r in g2)


def group_rows(gname, with_entry=False):
    left = {r["team"]: r["overs_left_at_entry"] for r in p0["table"]}
    rows = []
    for r in p1["table"]:
        if r["group"] != gname or not r.get("n"):
            continue
        rows.append(dict(team=r["team"], n=r["n"], sr=r[f"{B} SR"], bpd=r[f"{B} balls_per_dismissal"],
                         runs=r[f"{B} runs"], balls=r[f"{B} balls"], outs=r[f"{B} outs"], small=r["n"] < 5,
                         **({"overs_left": left.get(r["team"])} if with_entry else {})))
    rows.sort(key=lambda r: -r["sr"])
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    return rows


g3 = group_rows(FIRES, with_entry=True)
g5 = group_rows(AVG)
ind5 = next(r for r in g5 if r["team"] == "India")
g5_title = ("Fair play: on an ordinary day they're among the best" if ind5["rank"] <= 3
            else "Fair play: on an ordinary day they hold their own")

# G4 Lord's: the middle-order-failure defeat in part5, rebuilt ball by ball
lord = next(d for d in p5["defeats"] if d["verdict"] == "middle-order failure")
bl = pd.read_parquet(AN / "balls.parquet")
inn = pd.read_parquet(AN / "innings.parquet")
key = inn[(inn.match_id == lord["match_id"]) & (inn.bat == "India")].iloc[0]
g = bl[(bl.match_id == key.match_id) & (bl.inn == key.inn)].reset_index(drop=True)
order = json.loads(key.order)
later = set(order[3:])
h = g[g.batter.isin(later) | g.non_striker.isin(later)].iloc[0]
ho_ball = int(h.legal_n) - int(h.legal)          # legal balls done before the handover delivery
slot = lambda r: r.legal_n if r.legal else r.legal_n + 1
g["slot"] = g.apply(slot, axis=1)
s = int(h.slot) if "slot" in h else int(slot(h))
win = g[(g.slot >= s) & (g.slot <= s + 59)]
per_over = g.groupby("over").agg(score=("score", "last"), wkts=("wkts", "last")).reset_index()
wk = g[g.out != ""]
g4 = dict(match_id=lord["match_id"], date=lord["date"], opponent=lord["opponent"], venue=lord["venue"], total=lord["total"],
          target=int(key.target_runs), result=lord["result"], top3=lord["top3"], block=lord["block"], block_balls=lord["block_balls"],
          handover=dict(ball=ho_ball, over=f"{ho_ball // 6}.{ho_ball % 6}", score=int(h.score - h.runs),
                        wkts=int(h.wkts - (h.out != "")), batter=order[3]),
          window_end=dict(ball=int(win.legal_n.max()), score=int(win.score.iloc[-1]), wkts=int(win.wkts.iloc[-1])),
          window_wkts=int((win.out != "").sum()),
          overs=[dict(over=int(r.over), score=int(r.score), wkts=int(r.wkts)) for r in per_over.itertuples()],
          wickets=[dict(ball=int(r.legal_n), over=f"{(int(r.legal_n) - 1) // 6}.{(int(r.legal_n) - 1) % 6 + 1}", score=int(r.score),
                        wkts=int(r.wkts), player=r.out, in_window=bool(s <= r.slot <= s + 59)) for r in wk.itertuples()])

# G6 next: defeats with the bowling/defence verdict (runs on the board, not defended)
g6 = [dict(total=d["total"].split("/")[0], score=d["total"], opponent=d["opponent"], date=d["date"], venue=d["venue"])
      for d in sorted(p5["defeats"], key=lambda d: -int(d["total"].split("/")[0])) if d["verdict"] == "bowling/defence"]

# G7 Vizag and Bengaluru side by side (two_matches.py, ball by ball from Cricsheet) and the story window's overs 41-50 rate with
# none of Rohit, Kohli or Gill in at the start of over 41 (chapter1b.json, india_splits)
tm, beng = load(AN / "two_matches.json"), load(AN / "bengaluru.json")
split = load(AN / "chapter1b.json")["india_splits"]["Rohit/Kohli/Gill batting at start of over 41"]["no"]
assert (split["rr"], split["n"]) == (tm["reference"]["rr"], tm["reference"]["n"]), "reference rate: chapter1b.json and two_matches.json disagree"
PLACE = {"Visakhapatnam": "Vizag"}
cards = {viz["match"]["date"]: viz, beng["match"]["date"]: beng}
g7 = dict(matches=[dict(place=PLACE.get(m["venue"], m["venue"]), date=m["date"], opponent=m["opponent"], total=cards[m["date"]]["match"]["total"],
                        wickets=cards[m["date"]]["match"]["wickets"], result=cards[m["date"]]["chase"]["result"], rohit_out=m["rohit_out"],
                        before=m["before60"], after=m["after"], last10=m["last10"], at40=m["at40"]) for m in tm["matches"]],
          reference=dict(rr=split["rr"], n=split["n"]),
          verify=has_todo(beng) or has_todo(tm) or bool(tm["scorecard_differences"]))

# Methodology numbers: innings per team, exclusions (same rule as analysis.py)
excl = inn.copy()
chase_ov = excl[excl.inn == 2].set_index("match_id").target_overs
excl["cto"] = excl.match_id.map(chase_ov)
red = ((excl.sched_overs < 50) | ((excl.inn == 2) & excl.target_overs.lt(50)) | ((excl.inn == 1) & excl.legal_balls.lt(300) & excl.wkts.lt(10))
       | ((excl.inn == 1) & excl.cto.lt(50) & excl.legal_balls.lt(300)))
teams = [r["team"] for r in g2]
ex = excl[red & excl.bat.isin(teams) & ~excl.result.eq("no result") & (excl.date <= "2026-12-12")]
method = dict(window="1 Jan 2025 - 12 Dec 2026", innings=inns, total_innings=sum(inns.values()),
              excluded_reduced=len(ex), excluded_india=[dict(date=r.date, opponent=r.opp, score=f"{r.total}/{r.wkts}") for r in ex[ex.bat == "India"].itertuples()],
              fair_india_balls=next(r["balls_per_inns"] for r in p0["table"] if r["team"] == "India"),
              fair_avg_balls=p0["comparison_avg_balls"], fair_gap_pct=p0["india_balls_gap_pct"],
              fires_n=next(r["n"] for r in g3 if r["team"] == "India"), avg_n=ind5["n"])

# Display names: data/player_names.csv known_as (first row per scorecard name), scorecard name as fallback
pn = pd.read_csv(SITE.parent / "data" / "player_names.csv").drop_duplicates("player")
KNOWN = dict(zip(pn.player, pn.known_as.fillna(pn.full_name)))
KNOWN["Nithish Kumar Reddy"] = "Nitish Kumar Reddy"   # spelling used on the story page (Aryan, 15 Dec 2026)
g4["handover"]["batter"] = KNOWN.get(g4["handover"]["batter"], g4["handover"]["batter"])
for w in g4["wickets"]:
    w["player"] = KNOWN.get(w["player"], w["player"])
g4["need_at_handover"] = g4["target"] - g4["handover"]["score"]
g4["balls_left_at_handover"] = 300 - g4["handover"]["ball"]
g4["rrr_at_handover"] = round(g4["need_at_handover"] / g4["balls_left_at_handover"] * 6, 2)

story = dict(slug="india-middle-order-gear", footer="Data: Cricsheet | Men's ODIs, 1 Jan 2025 - 12 Dec 2026 | aryananalyst.com",
             g1=g1, g2=dict(rows=g2, faster=faster, teams=len(g2)), g3=g3, g4=g4,
             g5=dict(rows=g5, title=g5_title), g6=g6, g7=g7, method=method)
(OUT / "india-middle-order-gear.json").write_text(json.dumps(story, indent=1, default=str), encoding="utf-8")
print("story json:", OUT / "india-middle-order-gear.json", "| vizag verify:", g1["verify"], "| G7 verify:", g7["verify"], "| G5 title:", g5_title)
