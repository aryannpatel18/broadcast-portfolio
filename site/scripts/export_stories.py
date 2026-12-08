"""
Builds src/data/stories.json: the story-first Home (hero + three flagship stories) and the story arc at the top of each
analysis page (The question / What the data shows / The moment that proves it / Use it on air).
Reads ONLY generated site JSON (swingers.json, turning.json, captains.json, storylines.json); every number and name in
the output is copied or formatted from those files, and every sentence that quotes a number is a template string here,
so it changes when the data does. Runs after export_storylines.py and before export_display.py (scripts/data.mjs).

Choices (redesign, 8 Dec 2026):
- hero = Turning Points lead (the biggest 2026 turning point for the biggest audiences), shown as a big number + lower third
- stories = Match Swingers lead, Captain's Call lead, Turning Points #1 of the ranked top 10 (a different match from the hero)
"""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "src" / "data"
J = lambda n: json.loads((DATA / n).read_text(encoding="utf-8"))
SW, TU, CA, ST = J("swingers.json"), J("turning.json"), J("captains.json"), J("storylines.json")


def sgn(v, d=1):
    return f"{'+' if v > 0 else '−' if v < 0 else ''}{abs(v):.{d}f}"


def poss(name):
    return f"{name}'" if name.endswith("s") else f"{name}'s"


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


# ---- Turning Points
tm = {m["id"]: m for m in TU["matches"]}
lead = tm[TU["lead"][0]]
top = next(tm[i] for i in TU["top10"] if i != lead["id"])


def turning_card(m):
    return {"id": m["id"], "title": m["title"], "what": m["what"], "situation": m["situation"], "teams": m["teams"],
            "comp": m["comp"], "date": m["date"], "result": m["result"], "series": m["series"], "battingTeam": m["battingTeam"],
            "bowler": m["bowler"], "batter": m["batter"], "before": m["before"], "after": m["after"], "later": m["later"],
            "laterLabel": m["laterLabel"], "swing": m["swing"], "phase": m["phase"]}


hero = {
    **turning_card(lead),
    "kicker": f"Turning Points · {lead['comp']} · {lead['teams'][0]} v {lead['teams'][1]}",
    "headline": f"{lead['title']}: {lead['battingTeam']} went from {lead['before']}% to {lead['after']}%",
    "big": sgn(lead["swing"]), "bigLabel": "points of win chance",
    "line": f"{lead['situation']}. {lead['laterLabel'][0].upper() + lead['laterLabel'][1:]}: {lead['later']}%. {lead['result']}.",
    "sample": f"Win chance = look-up of how often sides in the same spot won before. {TU['count']:,} matches since {TU['since']} scored.",
}

turning_story = {
    "key": "turning", "to": "/analysis/turning-points", "kicker": "Turning Points",
    "title": "The moment each match turned",
    "question": "With time left in the match, which single over or wicket moved the win chance most, and did the swing hold?",
    "match": turning_card(top),
    "moment": f"{top['title']} ({top['comp']}, {top['teams'][0]} v {top['teams'][1]}): {top['what']}. {poss(top['battingTeam'])} chance went "
              f"from {top['before']}% to {top['after']}% ({sgn(top['after'] - top['before'], 0)} pts); {top['laterLabel']}: {top['later']}%.",
    "onAir": f"Call it as it happens: \"{top['battingTeam']} were {top['before']}% before that over and {top['after']}% after it.\" "
             f"Across {TU['count']:,} matches since {TU['since']}, {TU['turningCount']:,} had a turning point (a swing of 10+ pts that held); "
             f"{TU['decidedCount']:,} were decided early.",
    "stats": [{"value": f"{TU['count']:,}", "label": "matches scored", "sample": f"since {TU['since']}"},
              {"value": f"{TU['turningCount']:,}", "label": "had a turning point", "sample": "swing of 10+ pts that held"},
              {"value": f"{TU['decidedCount']:,}", "label": "decided early", "sample": "no moment inside 10-90%"}],
}

# ---- Match Swingers
L = SW["lead"]
comp = next(c for c in SW["comps"] if c["key"] == L["comp"])
tb = comp["tables"][L["period"]][L["roleKind"]]
rows = [r for r in tb["best"] if r["verdict"] == "clearly positive"][:6]
if not any(r["name"] == L["name"] for r in rows):
    rows.append({k: L[k] for k in ("name", "team", "adj", "adjMargin", "stat", "statRank", "rank", "matches", "verdict")})
stat_word = L["statName"]
who = "bowlers" if L["roleKind"] == "bowl" else "batters"
where = f"{comp['label']} ({comp['view'].lower()})"
swingers_story = {
    "key": "swingers", "to": "/analysis/swingers", "kicker": "Match Swingers",
    "title": f"{L['name']}: more wins than {stat_word} suggest",
    "question": f"Which {who} in {where} swing more matches than their {stat_word} show, once you compare them with players "
                f"doing the same job?",
    "bars": [{"label": r["name"], "note": f"{r['team']} · {ordinal(r['statRank'])} for {stat_word}" if r.get("statRank") else r["team"],
              "v": r["adj"], "text": sgn(r["adj"], 2), "key": r["name"] == L["name"]} for r in rows],
    "barsTitle": f"Wins added, role-adjusted · {comp['label']} ({comp['view'].lower()}) · {L['period']} · {'bowlers' if L['roleKind'] == 'bowl' else 'batters'}",
    "moment": f"{L['name']} ({L['team']}, {L['role']}): {sgn(L['adj'], 2)} wins over {L['matches']} matches (± {L['adjMargin']:.2f}), "
              f"{ordinal(L['rank'])} of {L['n']} for wins added but {ordinal(L['statRank'])} for {stat_word} ({L['stat']}).",
    "onAir": f"When the scorecard undersells a player: \"{L['name']} is {ordinal(L['statRank'])} for {stat_word} among {who} in "
             f"{where} since {SW['since']}, but {ordinal(L['rank'])} for wins added.\" Swing is an estimate: "
             f"say \"about {L['adj']:.1f} wins\", and only for players marked clearly positive.",
    "lead": {"name": L["name"], "team": L["team"], "adj": sgn(L["adj"], 2), "line": f"{L['team']} · {ordinal(L['rank'])} of {L['n']} for wins added, {ordinal(L['statRank'])} for {stat_word}", "rank": L["rank"], "statRank": L["statRank"], "n": L["n"]},
}

# ---- Captain's Call
C = CA["lead"]
cats = ["agree", "close call", "data's call"]
names = {"agree": "Agreed with the data", "close call": "Close call", "data's call": "Data favoured another bowler"}
captains_story = {
    "key": "captains", "to": "/analysis/captains-call", "kicker": "Captain's Call",
    "title": "Before every over: the captain's pick v the data's",
    "question": "Before each over, which bowler did the numbers favour, and how often did the captain pick someone else when it mattered?",
    "cats": [names[c] for c in cats], "keyCat": names["data's call"],
    "series": [{"name": f"{k} ({v['overs']:,} overs)", "values": {names[c]: v["verdicts"][c] for c in cats}} for k, v in CA["comps"].items()],
    "moment": f"{C['comp']} {C['date'][:4]}, {C['teams'][0]} v {C['teams'][1]}, over {C['over']}: {C['bat']} {C['score']}, needing {C['need']} "
              f"off {C['balls']}. {C['bowl']} bowled {C['actual']} (expected {sgn(C['actualExp'])} pts); the data's call was "
              f"{C['call']} ({sgn(C['callExp'])}), a gap of {C['gap']:.1f} ± {C['margin']:.1f}. The over went for {C['runs']} "
              f"and moved {poss(C['bowl'])} chance {sgn(C['actualSwing'])} pts.",
    "onAir": "Before the over, not after it: \"The numbers would bowl " + C["call"] + " here.\" Every figure is an expected value; "
             "a close call is said as one.",
}

# ---- Storylines (analysis page arc only)
top_st = sorted(ST["stories"], key=lambda s: s["rank"])
storylines_arc = {
    "question": "Which numbers can carry a line on air all season, not just for one ball?",
    "bars": [{"label": s["headline"], "note": f"#{s['rank']} · {s['rel_note']}", "v": s["score"], "text": str(s["score"]), "key": s["rank"] == 1}
             for s in top_st[:6]],
    "barsTitle": "Story score = surprise + relevance + strength of evidence (each 1-3)",
    "max": 9,
    "moment": {"headline": top_st[0]["headline"], "onair": top_st[0]["onair"], "sample": top_st[0]["sample"]},
    "onAir": "Each story below has a line written to be read out, the numbers behind it and a 16:9 graphic you can export.",
}

# ---- Big moments: turning points from high-profile matches, tagged only with what the data says (no stage column, so
# nothing is called a final). Tier: World Cup proper (not a qualifier) > the big four playing each other > IPL/WPL with
# an approved star player in the moment. Since 2024, swing 15+ points, one per match, at most 10.
import csv
PUB = DATA.parents[1] / "public" / "data" / "turning"
ROOT = DATA.parents[2]
BIG4 = {"India", "Australia", "England", "Pakistan"}
STARS = {r["player"] for r in csv.DictReader(open(ROOT / "data" / "star_players.csv", encoding="utf-8")) if r["approved"] == "yes"}
STARS |= {r["scorecard"] for r in csv.DictReader(open(ROOT / "data" / "star_players.csv", encoding="utf-8")) if r["approved"] == "yes"}
IDX = json.loads((PUB / "index.json").read_text(encoding="utf-8"))["matches"]


def tier(m):
    sr = m["series"] or ""
    if "World Cup" in sr and "Qualifier" not in sr and "Region" not in sr:
        return 0, "World Cup"
    if set(m["teams"]) <= BIG4 and m["compKey"] in ("t20i_m", "t20i_w"):
        return 1, f"{m['teams'][0]} v {m['teams'][1]}"
    if m["compKey"] in ("ipl", "wpl") and (m["batter"] in STARS or m["bowler"] in STARS):
        return 2, m["comp"]
    return None, None


def mini(m):
    f = PUB / f"{m['id']}.json"
    if not f.exists():
        return None
    w = json.loads(f.read_text(encoding="utf-8"))
    p = w["p"] if m["battingTeam"] == w["bat1"] else [100 - v for v in w["p"]]
    step = max(1, len(p) // 60)
    return {"p": p[::step], "mark": w["start"] // step, "markEnd": w["end"] // step}


moments = []
for m in sorted(IDX, key=lambda m: -abs(m["swing"] or 0)):
    if not m["kind"] or not m["major"] or m["date"] < "2024-01-01" or abs(m["swing"]) < 15 or m["id"] == lead["id"]:
        continue
    t, tag = tier(m)
    if t is None or not (ml := mini(m)):
        continue
    moments.append({"id": m["id"], "tag": tag, "tier": t, "title": m["title"], "player": m["batter"] if m["kind"] in ("big over", "boundary cluster") else m["bowler"],
                    "batter": m["batter"], "bowler": m["bowler"], "battingTeam": m["battingTeam"], "teams": m["teams"], "comp": m["comp"],
                    "date": m["date"], "series": m["series"], "situation": m["situation"], "before": m["before"], "after": m["after"],
                    "swing": m["swing"], "result": m["result"], "line": ml})
moments = sorted(moments, key=lambda x: (x["tier"], -abs(x["swing"])))[:10]

# ---- H2H for Home: the priority-1 series' star matchup + its best rivalries either way (series.json, export_series.py)
SE = J("series.json")["series"]
h2h = None
if SE:
    s0 = SE[0]
    leg = s0["legs"][0] if s0["legs"] else {}
    b = leg.get("best", {})
    h2h = {"series": s0["title"], "key": s0["key"], "next": s0["next"], "star": s0.get("starGraphic"),
           "best": {"min": b.get("min"), "bowler": [b["cards"][i] for i in b.get("bowler", [])], "batter": [b["cards"][i] for i in b.get("batter", [])]}}

out = {"dataThrough": SW["dataThrough"], "hero": hero, "moments": moments, "h2h": h2h, "stories": [swingers_story, captains_story, turning_story],
       "arcs": {"turning": turning_story,
                "swingers": swingers_story, "captains": captains_story, "storylines": storylines_arc}}
(DATA / "stories.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, allow_nan=False), encoding="utf-8")
print("stories.json: hero", lead["id"], "| moments", len(moments), "| h2h", bool(h2h), "| stories", [s["key"] for s in out["stories"]], "| turning story match", top["id"])
