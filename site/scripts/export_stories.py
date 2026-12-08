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
from datetime import date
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

# ---- Match Swingers (the page's lead; Home uses the best marquee player marked clearly positive instead)
def sw_story(L):
    comp = next(c for c in SW["comps"] if c["key"] == L["comp"])
    tb = comp["tables"][L["period"]][L["roleKind"]]
    rows = [r for r in tb["best"] if r["verdict"] == "clearly positive"][:6]
    if not any(r["name"] == L["name"] for r in rows):
        rows.append({k: L[k] for k in ("name", "team", "adj", "adjMargin", "stat", "statRank", "rank", "matches", "verdict")})
    stat_word = L["statName"]
    who = "bowlers" if L["roleKind"] == "bowl" else "batters"
    where = f"{comp['label']} ({comp['view'].lower()})" if comp.get("view") else comp["label"]
    swingers_story = {
        "key": "swingers", "to": "/analysis/swingers", "kicker": "Match Swingers",
        "title": f"{L['name']}: more wins than {stat_word} suggest",
        "question": f"Which {who} in {where} swing more matches than their {stat_word} show, once you compare them with players "
                    f"doing the same job?",
        "bars": [{"label": r["name"], "note": f"{r['team']} · {ordinal(r['statRank'])} for {stat_word}" if r.get("statRank") else r["team"],
                  "v": r["adj"], "text": sgn(r["adj"], 2), "key": r["name"] == L["name"]} for r in rows],
        "barsTitle": f"Wins added, role-adjusted · {where} · {L['period']} · {'bowlers' if L['roleKind'] == 'bowl' else 'batters'}",
        "moment": f"{L['name']} ({L['team']}, {L['role']}): {sgn(L['adj'], 2)} wins over {L['matches']} matches (± {L['adjMargin']:.2f}), "
                  f"{ordinal(L['rank'])} of {L['n']} for wins added but {ordinal(L['statRank'])} for {stat_word} ({L['stat']}).",
        "onAir": f"When the scorecard undersells a player: \"{L['name']} is {ordinal(L['statRank'])} for {stat_word} among {who} in "
                 f"{where} since {SW['since']}, but {ordinal(L['rank'])} for wins added.\" Swing is an estimate: "
                 f"say \"about {L['adj']:.1f} wins\", and only for players marked clearly positive.",
        "lead": {"name": L["name"], "team": L["team"], "adj": sgn(L["adj"], 2), "line": f"{L['team']} · {ordinal(L['rank'])} of {L['n']} for wins added, {ordinal(L['statRank'])} for {stat_word}", "rank": L["rank"], "statRank": L["statRank"], "n": L["n"]},
    }
    return swingers_story


swingers_story = sw_story(SW["lead"])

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

# ---- Big moments: turning points (T20 only: the win-chance model covers T20s) that involve a marquee player
# (data/marquee_players.csv) in a big match, tagged only with what the data says (no stage column: nothing is called a final).
# Big match, in order: World Cup proper (not a qualifier); India v Australia / England / Pakistan; England v Australia;
# IPL, WPL, BBL with a marquee player. Since 2022, swing 15+ pts, one per match. Variety: caps per tag (CAP; rivalries 2 each,
# 6 together), 2 per series,
# 2 per player. 12 at most.
import csv
PUB = DATA.parents[1] / "public" / "data" / "turning"
ROOT = DATA.parents[2]
MQ = list(csv.DictReader(open(ROOT / "data" / "marquee_players.csv", encoding="utf-8")))
MQN = {r["name"] for r in MQ} | {r["scorecard"] for r in MQ}
IDX = json.loads((PUB / "index.json").read_text(encoding="utf-8"))["matches"]
RIVAL = {frozenset({"India", "Australia"}): "India v Australia", frozenset({"India", "England"}): "India v England",
         frozenset({"India", "Pakistan"}): "India v Pakistan", frozenset({"England", "Australia"}): "England v Australia"}
CAP = {"World Cup": 3, "IPL": 2, "WPL": 1, "BBL": 1}          # per tag; each rivalry 2, all rivalries together 6


def tier(m):
    sr, t = m["series"] or "", set(m["teams"])
    if "World Cup" in sr and "Qualifier" not in sr and "Region" not in sr:
        return 0, "World Cup"
    if m["compKey"].startswith("t20i") and frozenset(t) in RIVAL:
        return 1, RIVAL[frozenset(t)]
    if m["compKey"] in ("ipl", "wpl", "bbl"):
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


def star_of(m):
    """The player who MADE the moment: the batter for an over that went for runs, the bowler for a wicket or a tight over.
    Only a marquee maker counts (a marquee player who conceded never titles a card). Run outs have no maker."""
    if m["kind"] == "wicket" and "run out" in (m.get("what") or ""):
        return None
    maker = m["batter"] if m["kind"] in ("big over", "boundary cluster") else m["bowler"]
    return maker if maker in MQN else None


cands = []
for m in IDX:
    if not m["kind"] or not m["major"] or m["date"] < "2022-01-01" or abs(m["swing"]) < 15 or m["id"] == lead["id"]:
        continue
    t, tag = tier(m)
    who = star_of(m)
    if t is None or not who:
        continue
    cands.append((t, -abs(m["swing"]), m, tag, who))
cands.sort(key=lambda x: (x[0], x[1]))
moments, per_tag, per_series, per_player = [], {}, {}, {}
for t, _, m, tag, who in cands:
    if per_tag.get(tag, 0) >= CAP.get(tag, 2) or (t == 1 and sum(v for k, v in per_tag.items() if k in RIVAL.values()) >= 6) or per_series.get(m["series"], 0) >= 2 or per_player.get(who, 0) >= 2:
        continue
    ml = mini(m)
    if not ml:
        continue
    per_tag[tag] = per_tag.get(tag, 0) + 1
    per_series[m["series"]] = per_series.get(m["series"], 0) + 1
    per_player[who] = per_player.get(who, 0) + 1
    moments.append({"id": m["id"], "tag": tag, "tier": t, "title": m["title"], "player": who, "batter": m["batter"], "bowler": m["bowler"],
                    "battingTeam": m["battingTeam"], "teams": m["teams"], "comp": m["comp"], "date": m["date"], "series": m["series"],
                    "situation": m["situation"], "before": m["before"], "after": m["after"], "swing": m["swing"], "result": m["result"], "line": ml})
    if len(moments) == 12:
        break

# ---- Home versions of the three stories, each with a marquee player as the example
mq_rows = []
for c in SW["comps"]:
    for per, tbs in c["tables"].items():
        for rk, tb in tbs.items():
            for r in tb["best"]:
                if r["name"] in MQN and r["verdict"] == "clearly positive":
                    mq_rows.append((c.get("view") == "Full members", r["adj"], {**r, "comp": c["key"], "compLabel": c["label"], "view": c.get("view", ""), "roleKind": rk,
                                                                         "n": tb["n"], "period": per, "statName": "wickets" if rk == "bowl" else "runs"}))
# Home is for broadcasters in India first: the men's full-member T20I table, then the rest
mq_rows.sort(key=lambda x: (not (x[0] and x[2]["comp"].startswith("t20i_m")), not x[0], -x[1]))
mq_rows = [r for r in mq_rows if r[2]["name"] != CA["lead"]["call"]] or mq_rows      # a different player from the Captain's Call example
swingers_home = sw_story(mq_rows[0][2]) if mq_rows else swingers_story

tm_home = next((m for m in IDX if moments and m["id"] == moments[0]["id"]), top)
turning_home = {**turning_story, "match": turning_card(tm_home),
                "moment": f"{tm_home['title']} ({tm_home['comp']}, {tm_home['teams'][0]} v {tm_home['teams'][1]}): {tm_home['what']}. {poss(tm_home['battingTeam'])} chance went "
                          f"from {tm_home['before']}% to {tm_home['after']}% ({sgn(tm_home['after'] - tm_home['before'], 0)} pts); {tm_home['laterLabel']}: {tm_home['later']}%."}
home_star = moments[0]["player"] if moments else tm_home["batter"]
turning_home["title"] = f"{home_star}: {tm_home['title']}"
captains_home = {**captains_story, "title": f"{C['call']}: the data's pick for over {C['over']}, {C['teams'][0]} v {C['teams'][1]}"}
# ---- Home showcase carousel (4 on-air graphics): marquee head to head, big moment + win line, Match Swinger, BBL opener notes pack
def full_line(mid):
    w = json.loads((PUB / f"{mid}.json").read_text(encoding="utf-8"))
    return {k: w.get(k) for k in ("p", "inn2", "bat1", "start", "end", "finish", "decided")}


moments_all = list(moments)
show_moment = moments[1] if len(moments) > 1 else None
sw_pick = next((r[2] for r in mq_rows if r[2]["name"] != swingers_home["lead"]["name"]), None)
moments = moments[2:] if show_moment else moments[1:]   # [0] = Home turning story, [1] = carousel, the strip shows the rest

# ---- Home hero: who I am + proof stats from the data + a featured on-air graphic (a marquee head to head)
META = J("meta.json")
_pk = [j["fixture"] for j in (json.loads(f.read_text(encoding="utf-8")) for f in (DATA / "packs").glob("*.json")) if isinstance(j, dict) and "fixture" in j]
packs_n = len(_pk)
_up = [f for f in _pk if f["date"] > META["dataThrough"]]
# the note only when it is true: every published pack is for a fixture after the data ends
packs_note = f"upcoming fixtures across {len({f['competition'] for f in _up})} competitions" if _up and len(_up) == packs_n else None
players_n = len([f for f in (DATA.parents[1] / "public" / "data" / "players").glob("*.json") if f.stem != "index"])
MU = json.loads((DATA.parents[1] / "public" / "data" / "matchups.json").read_text(encoding="utf-8"))
feat = next((g for t in MU["tabs"] for g in t["bowler"] + t["batter"] if g["marquee"] == 2), None)
intro = {"line": "I turn ball-by-ball data into pre-match notes, on-air graphics and live lines for cricket broadcasts.",
         "proof": [{"value": f"{META['nMatches']:,}", "label": "matches in the data", "sample": f"{len(META['competitions'])} competitions, through {date.fromisoformat(META['dataThrough']).day} {date.fromisoformat(META['dataThrough']):%b %Y}"},
                   {"value": f"{packs_n}", "label": "notes packs published", "sample": packs_note},
                   {"value": f"{players_n:,}", "label": "player profiles", "sample": "batted or bowled since 2023"}],
         "featured": feat}

showcase = []
if feat:
    showcase.append({"kind": "h2h", "label": f"Head to head · {feat['format']}", "g": feat})
if show_moment:
    x = next(m for m in IDX if m["id"] == show_moment["id"])
    showcase.append({"kind": "moment", "label": f"Big moment · {show_moment['tag']}", "player": show_moment["player"], "x": x, "line": full_line(x["id"])})
if sw_pick:
    comp_l = f"{sw_pick['compLabel']}{', ' + sw_pick['view'].lower() if sw_pick['view'] else ''}"
    showcase.append({"kind": "swinger", "label": "Match Swingers", "x": sw_pick, "comp": comp_l, "period": sw_pick["period"]})
BBL1 = next((f for f in sorted((DATA / "packs").glob("*.json")) if json.loads(f.read_text(encoding="utf-8"))["fixture"].get("competition") == "bbl"
             and json.loads(f.read_text(encoding="utf-8"))["fixture"].get("match_no") == "Match 1"), None)
if BBL1:
    P = json.loads(BBL1.read_text(encoding="utf-8"))
    F = P["fixture"]
    facts = [f for f in P["facts"]["top"] if f.get("coverage") == "clear" and not f.get("to_verify")] or P["facts"]["top"]
    showcase.append({"kind": "pack", "label": "Notes pack preview", "slug": P["slug"], "teams": [F["team1"], F["team2"]], "date": F["date"],
                     "match": F["match_no"], "series": F["series"], "venue": F.get("venue"), "city": F.get("city"),
                     "h2h": P.get("h2h"), "venueStats": {k: P["venue"].get(k) for k in ("matches", "first")} if P.get("venue") else None,
                     "facts": [{"text": f["text"], "sample": f.get("sample"), "check": bool(f.get("to_verify")) or f.get("coverage") != "clear"} for f in facts[:3]]})

# ---- Home hero: 4 full-screen stories, each a different analysis and a different marquee player (Aryan, 9 Dec 2026)
def pct(v):
    return f"{v}%"


def headline_of(m, who):
    move = f"{m['battingTeam']} went from {m['before']}% to {m['after']}%"
    if m["kind"] == "big over":
        return f"{who} took {m['title']} and {move}"
    if m["kind"] == "boundary cluster":
        return f"{who} hit {m['title']} and {move}"
    if m["kind"] == "tight over":
        return f"{m['title']} took {m['battingTeam']} from {m['before']}% to {m['after']}%"
    return f"{who}: {m['title']}; {move}"


def line_story(kind, m, to):
    L = full_line(m["id"])
    who = next(r["player"] for r in [{"player": star_of(m)}] if r["player"]) if star_of(m) else m["batter"]
    gain = m["after"] - m["before"]
    return {"kind": kind, "player": who, "to": to,
            "eyebrow": [{"turning": "Turning Point", "moment": "Big moment"}[kind], m["series"] if "World Cup" in (m["series"] or "") else m["comp"], f"{m['teams'][0]} v {m['teams'][1]}", m["date"]],
            "headline": headline_of(m, who),
            "stats": [{"value": pct(m["before"]), "label": "win chance before"}, {"value": pct(m["after"]), "label": "after", "key": True},
                      {"value": sgn(gain, 0), "label": "points of swing"}],
            "chart": {"type": "line", **L, "team": m["battingTeam"]},
            "onAir": f"\"{m['battingTeam']} were {m['before']}% before that over and {m['after']}% after it.\" {m['situation']}; {m['result']}."}


used = set()
hero_stories = []
tp = next((m for m in IDX if moments_all and m["id"] == moments_all[0]["id"]), None)
if tp:
    hero_stories.append(line_story("turning", tp, "/analysis/turning-points")); used.add(hero_stories[-1]["player"])
bm = min((m for m in moments_all[1:] if m["player"] not in used),
         key=lambda m: (next(x for x in IDX if x["id"] == m["id"])["kind"] not in ("big over", "boundary cluster"), m["tier"], -abs(m["swing"])), default=None)
if bm:
    hero_stories.append(line_story("moment", next(m for m in IDX if m["id"] == bm["id"]), "/analysis/turning-points")); used.add(hero_stories[-1]["player"])
if C["call"] in MQN and C["call"] not in used:
    hero_stories.append({"kind": "captains", "player": C["call"], "to": "/analysis/captains-call",
        "eyebrow": ["Captain's Call", C["comp"], f"{C['teams'][0]} v {C['teams'][1]}", C["date"]],
        "headline": f"{C['bowl']} kept {C['call']} back for over {C['over']}; {C['actual']}'s over went for {C['runs']}",
        "stats": [{"value": sgn(C["callExp"]), "label": f"expected pts, {C['call']}", "key": True},
                  {"value": sgn(C["actualExp"]), "label": f"expected pts, {C['actual']}"},
                  {"value": sgn(C["actualSwing"]), "label": "what the over cost"}],
        "chart": {"type": "bars", "title": f"Expected change in {poss(C['bowl'])} win chance, over {C['over']} (pts)",
                  "rows": [{"label": C["call"], "note": "the data's call", "v": C["callExp"], "text": sgn(C["callExp"]), "key": True},
                           {"label": C["actual"], "note": "bowled the over", "v": C["actualExp"], "text": sgn(C["actualExp"])}]},
        "onAir": f"Before the over: \"The numbers would bowl {C['call']} here.\" {C['bat']} {C['score']}, needing {C['need']} off {C['balls']}; gap {C['gap']:.1f} ± {C['margin']:.1f} pts."})
    used.add(C["call"])
sw_h = next((r[2] for r in mq_rows if r[2]["name"] not in used), None)
if sw_h:
    st = sw_story(sw_h)
    hero_stories.append({"kind": "swingers", "player": sw_h["name"], "to": "/analysis/swingers",
        "eyebrow": ["Match Swingers", f"{sw_h['compLabel']}{', ' + sw_h['view'].lower() if sw_h['view'] else ''}", sw_h["team"], sw_h["period"]],
        "headline": f"{sw_h['name']} is {ordinal(sw_h['statRank'])} for {sw_h['statName']} but {ordinal(sw_h['rank'])} for wins added",
        "stats": [{"value": sgn(sw_h["adj"], 2), "label": "wins added, role-adjusted", "key": True},
                  {"value": ordinal(sw_h["rank"]), "label": f"of {sw_h['n']} on match swing"},
                  {"value": ordinal(sw_h["statRank"]), "label": f"on {sw_h['statName']}"}],
        "chart": {"type": "bars", "title": st["barsTitle"], "rows": st["bars"]},
        "onAir": st["onAir"]})
    used.add(sw_h["name"])
# order on the page: Turning Point, Big moment, Match Swingers, Captain's Call
hero_stories.sort(key=lambda h: ["turning", "moment", "swingers", "captains"].index(h["kind"]))

out = {"dataThrough": SW["dataThrough"], "hero": hero, "intro": intro, "showcase": showcase, "heroStories": hero_stories, "moments": moments, "home": [swingers_home, captains_home, turning_home], "stories": [swingers_story, captains_story, turning_story],
       "arcs": {"turning": turning_story,
                "swingers": swingers_story, "captains": captains_story, "storylines": storylines_arc}}
(DATA / "stories.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, allow_nan=False), encoding="utf-8")
print("stories.json: hero", lead["id"], "| moments", len(moments), "| home swinger", swingers_home["lead"]["name"], "| home turning", tm_home["id"], "| stories", [s["key"] for s in out["stories"]], "| turning story match", top["id"])
