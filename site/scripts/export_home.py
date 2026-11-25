"""
Builds src/data/home.json for the Home page.
- hero: the featured series with the lowest priority still to be played (series.json), with its star graphic and 3 star facts
- others: the remaining featured series, soonest first
- next: the next published pack of each featured series, by date (other competitions: All fixtures)
- samplePar: the live-notes sample's score v par (from live.json), shown lower on the page
Nothing typed: every number comes from series.json, the packs or live.json.
"""
import datetime
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "src" / "data"
S = json.loads((DATA / "series.json").read_text(encoding="utf-8"))
today = f"{datetime.date.today():%Y-%m-%d}"


def card(s):
    return {k: s[k] for k in ("key", "title", "kind", "start", "end", "matches", "confirmed", "played", "next", "teams")} | {
        "star": s["starGraphic"]["title"] if s["starGraphic"] else None, "cards": sum(len(x["matchups"]) + len(x["forms"]) + bool(x["opener"]) + bool(x["milestones"]) for x in s["legs"])}


ss = sorted(S["series"], key=lambda s: s["priority"])
hero = ss[0] if ss else None
out_hero = ({**card(hero), "graphic": hero["starGraphic"], "facts": hero["facts"], "captains": hero["captains"], "flagged": hero["flagged"]} if hero else None)
others = sorted([card(s) for s in ss[1:]], key=lambda s: s["next"]["date"])
idx = json.loads((DATA / "packs" / "index.json").read_text(encoding="utf-8"))
up = sorted([p for p in idx if p.get("published") and (p.get("endDate") or p["date"]) >= today], key=lambda p: p["date"])
nxt = sorted([q for s in ss if (q := next((p for p in up if p["series"] == s["fixtureSeries"]), None))], key=lambda p: p["date"])
nxt = [{k: p.get(k) for k in ("slug", "date", "teams", "match", "series", "venue", "venueFull", "endDate")} for p in nxt]

live = json.loads((DATA / "live.json").read_text(encoding="utf-8"))
ends = {}
for o in live["overs"]:
    ends[o["innings"]] = o
par = [{"team": o["team"], "score": o["score"], "over": o["over"], "run_rate": o["run_rate"],
        "par": o["par"]["full_members"]["avg"], "par_n": o["par"]["full_members"]["n"], "par_since": o["par"]["full_members"]["since"],
        "par_rr": round(o["par"]["full_members"]["avg"] / o["over"], 2)} for o in ends.values()]
(DATA / "home.json").write_text(json.dumps({"dataThrough": S["dataThrough"], "hero": out_hero, "others": others, "next": nxt, "samplePar": par}, ensure_ascii=False, indent=1, allow_nan=False), encoding="utf-8")
print("home.json: hero", out_hero and out_hero["key"], "| others", [o["key"] for o in others])
