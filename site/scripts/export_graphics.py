"""
Builds src/data/graphics.json: the data behind every on-air graphic template on /graphics.
Every number comes from processed data, the published packs, the live notes or career_totals.csv; nothing typed.
Run via `node scripts/data.mjs` (after make_packs.py and the live-notes analysis).
"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pandas as pd

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.path.insert(0, str(ROOT))
from packs import sections as S  # noqa: E402
from packs.data import coverage, deliveries, grounds, matches, player_names  # noqa: E402

PACKS = SITE / "src" / "data" / "packs"
nm = player_names()
M = matches()
THROUGH = f"{M.date.max():%Y-%m-%d}"
# "All T20" = T20Is + the T20 leagues we hold. The Hundred (100-ball) is left out (Aryan, 20 Nov 2026).
ALL_T20 = {"male": ["t20i_m", "ipl", "bbl", "sa20", "cpl", "mlc", "ilt20"], "female": ["t20i_w", "wpl", "wbbl", "wcpl"]}
LABEL = {"t20i_m": "T20I", "t20i_w": "T20I", "ipl": "IPL", "bbl": "BBL", "sa20": "SA20", "cpl": "CPL", "mlc": "MLC",
         "ilt20": "ILT20", "wpl": "WPL", "wbbl": "WBBL", "wcpl": "WCPL"}


def pid(name):
    ids = [p for p, n in nm.items() if n == name]
    assert len(ids) == 1, f"{name}: {len(ids)} ids"
    return ids[0]


def pack(slug):
    return json.loads((PACKS / f"{slug}.json").read_text(encoding="utf-8"))


def matchup_line(comps, bat, bowl):
    rows = []
    for c in comps:
        d = deliveries(c)
        rows.append(d[(d.batter_id == bat) & (d.bowler_id == bowl)].assign(comp=c))
    x = pd.concat(rows)
    balls = int(x.ball_faced.sum())
    outs = int(((x.is_bowler_wicket > 0) & (x.player_dismissed == x.batter)).sum())
    runs = int(x.batter_runs.sum())
    return {"balls": balls, "runs": runs, "outs": outs, "sr": round(100 * runs / balls, 2) if balls else None,
            "dots": round(100 * ((x.batter_runs == 0) & x.ball_faced).sum() / balls, 1) if balls else None,
            "since": int(x.date.min().year) if len(x) else None,
            "comps": [LABEL[c] for c in comps if (x.comp == c).any()], "matches": int(x.match_id.nunique())}


def matchup(bowler, batter, gender, team_bat, team_bowl, label):
    b, w = pid(batter), pid(bowler)
    t20i = ALL_T20[gender][0]
    first = matchup_line([t20i], b, w)
    allt = matchup_line(ALL_T20[gender], b, w)
    cov = coverage(t20i, (team_bat, team_bowl), True, f"{first['since'] or 2005}-01-01", M.date.max()) if first["balls"] else {"status": "unchecked", "note": ""}
    return {"id": f"matchup-{label}", "template": "matchup", "title": f"{bowler} v {batter}",
            "bowler": bowler, "batter": batter, "lines": {"T20Is": first, "All T20 in the data": allt},
            "footer": {"sample": f"{allt['balls']} balls, {allt['matches']} matches",
                       "coverage": f"T20I line: {cov['status']}; league lines: not checked",
                       "note": "All T20 = T20Is + " + ", ".join(LABEL[c] for c in ALL_T20[gender][1:]) + ". The Hundred left out (100-ball format)."},
            "caption": f"{bowler} v {batter}: {allt['outs']} dismissals in {allt['balls']} balls in all T20 in the data "
                       f"({first['balls']} balls in T20Is)."}


def form_strip(player, comp):
    p = pid(player)
    d = deliveries(comp)
    b = d[d.batter_id == p]
    inns = b.groupby("match_id").agg(runs=("batter_runs", "sum"), balls=("ball_faced", "sum"), date=("date", "first"),
                                     opp=("bowling_team", "first")).sort_values("date").tail(10)
    outs = set(d[(d.player_dismissed == player) & d.match_id.isin(inns.index)].match_id)
    team = b.batting_team.iloc[-1]
    cov = coverage(comp, (team,), False, inns.date.min(), inns.date.max())
    items = [{"date": f"{r.date:%Y-%m-%d}", "opp": r.opp, "runs": int(r.runs), "balls": int(r.balls), "out": mid in outs}
             for mid, r in inns.iterrows()]
    tot_r, tot_b = sum(i["runs"] for i in items), sum(i["balls"] for i in items)
    return {"id": "form-strip", "template": "form", "title": f"{player}: last {len(items)} T20I innings", "player": player,
            "team": team, "items": items, "totals": {"runs": tot_r, "balls": tot_b, "sr": round(100 * tot_r / tot_b, 2)},
            "footer": {"sample": f"{len(items)} innings, {items[0]['date']} to {items[-1]['date']}", "coverage": cov["status"]},
            "caption": f"{player}, last {len(items)} T20I innings: {tot_r} runs off {tot_b} balls (SR {round(100 * tot_r / tot_b, 2)})."}


def phases(slug):
    p = pack(slug)
    fx = p["fixture"]
    ph = p["phases"]
    return {"id": "phases", "template": "phases", "title": f"{fx['team1']} v {fx['team2']}: phase by phase",
            "labels": ph["labels"], "teams": ph["teams"], "fixture": f"{fx['match_no']}, {fx['city']}, {fx['date']}",
            "footer": {"sample": f"each team's last {ph['teams'][fx['team1']]['matches']} T20Is", "coverage": "not checked"},
            "caption": f"Run rate by phase, last {ph['teams'][fx['team1']]['matches']} T20Is: {fx['team1']} v {fx['team2']}."}


def venue(ground, comp, t1, t2, fmt):
    fx = SimpleNamespace(team1=t1, team2=t2, format=fmt)
    m = M[M.comp == comp]
    v = S.venue(fx, m, deliveries(comp), grounds()[ground])
    cov = coverage(comp, (t1, t2), True, v["first"], M.date.max())
    cap = (f"{ground} {fmt}s: batting first has won {v['results']['bat_first_won']} of {v['results']['n']} results."
           if fmt != "Test" else f"{ground} Tests: side batting first {v['bat_first']['won']} won, {v['bat_first']['lost']} lost, {v['bat_first']['drawn']} drawn.")
    return {"id": f"venue-{fmt.lower()}", "template": "venue", "title": ground, "format": fmt, "venue": v,
            "footer": {"sample": f"{v['matches']} {fmt}s since {v['first'][:4]}; source-gap matches left out", "coverage": cov["status"]},
            "caption": cap}


def h2h(slug):
    p = pack(slug)
    fx = p["fixture"]
    m = M[M.comp == fx["competition"]]
    h = m[m[["team1", "team2"]].apply(frozenset, axis=1) == frozenset((fx["team1"], fx["team2"]))]
    d = deliveries(fx["competition"])
    hd = d[d.match_id.isin(h.match_id)]
    bat = hd.groupby("batter").agg(runs=("batter_runs", "sum"), team=("batting_team", "last")).nlargest(1, "runs")
    bowl = hd.groupby("bowler").agg(w=("is_bowler_wicket", "sum"), team=("bowling_team", "last")).nlargest(1, "w")
    cov = coverage(fx["competition"], (fx["team1"], fx["team2"]), True, h.date.min(), h.date.max())
    x = p["h2h"]
    return {"id": "h2h", "template": "h2h", "title": f"{fx['team1']} v {fx['team2']}: ODIs", "h2h": x,
            "teams": [fx["team1"], fx["team2"]],
            "top": {"bat": {"name": bat.index[0], "team": bat.team.iloc[0], "runs": int(bat.runs.iloc[0])},
                    "bowl": {"name": bowl.index[0], "team": bowl.team.iloc[0], "wkts": int(bowl.w.iloc[0])}},
            "footer": {"sample": f"{x['matches']} ODIs since {x['since'][:4]}", "coverage": cov["status"]},
            "caption": f"{fx['team1']} v {fx['team2']} ODIs since {x['since'][:4]}: {fx['team1']} {x['wins'][fx['team1']]}, "
                       f"{fx['team2']} {x['wins'][fx['team2']]}, {x['other']} other ({x['matches']})."}


def live_graphics():
    lv = json.loads((SITE / "src" / "data" / "live.json").read_text(encoding="utf-8"))
    overs, meta = lv["overs"], lv["meta"]
    per = []
    prev = {1: (0, 0), 2: (0, 0)}
    for o in overs:
        r0, w0 = prev[o["innings"]]
        per.append({"innings": o["innings"], "over": o["over"], "runs": o["runs"] - r0, "wkts": o["wkts"] - w0,
                    "cum": o["runs"], "par": o["par"]["full_members"]["avg"]})
        prev[o["innings"]] = (o["runs"], o["wkts"])
    teams = [next(o["team"] for o in overs if o["innings"] == i) for i in (1, 2)]
    finals = [next(o for o in reversed(overs) if o["innings"] == i) for i in (1, 2)]
    chase = [{"over": o["over"], "pct": o["chase"]["pct"], "won": o["chase"]["won"], "n": o["chase"]["n"]}
             for o in overs if o["innings"] == 2 and o.get("chase")]
    pick = next(c for c in chase if c["over"] == 12)
    return [
        {"id": "chase-meter", "template": "chase", "title": f"{teams[1]} chasing {finals[1]['target']}", "points": chase,
         "highlight": 12, "line": f"Teams in this spot have won {pick['won']} of {pick['n']} chases ({pick['pct']}%).",
         "method": meta["chase_method"],
         "footer": {"sample": f"{pick['n']} similar chases at over 12", "coverage": "par (count over many matches)"},
         "caption": f"Teams in this spot have won {pick['won']} of {pick['n']} chases ({pick['pct']}%)."},
        {"id": "worm-manhattan", "template": "worm", "title": f"{teams[0]} v {teams[1]}, {meta['match_no']}th T20I",
         "overs": per, "teams": teams, "target": finals[1]["target"],
         "footer": {"sample": "complete match; par from full-member T20Is since 2019", "coverage": "match data"},
         "caption": f"{teams[0]} {finals[0]['score']}, {teams[1]} {finals[1]['score']} in {finals[1]['over']} overs."},
    ]


def did_you_know(slug):
    p = pack(slug)
    f = p["facts"]["top"][0]
    lab = {"clear": "clear", "gap": "may be incomplete", "unchecked": "not checked"}[f["coverage"]]
    return {"id": "did-you-know", "template": "dyk", "title": "Did you know", "fact": f["text"],
            "fixture": f"{p['fixture']['series']}, {p['fixture']['match_no']}",
            "footer": {"sample": f["sample"], "coverage": lab + (" · to verify" if f["to_verify"] else "")},
            "caption": f["text"]}


def series_leaders():
    n = json.loads((ROOT / "analysis" / "pre_match" / "outputs" / "notes.json").read_text(encoding="utf-8"))
    s = n["series"]
    bat = [{"name": r["batter"], "team": r["team"], "runs": r["runs"], "balls": r["balls"], "sr": r["sr"]} for r in s["top_bat"]]
    bowl = [{"name": r["bowler"], "team": r["team"], "wkts": r["wkts"], "econ": r["econ"], "balls": r["lb"]} for r in s["top_bowl"]]
    cov = coverage("t20i_m", tuple(n["match"]["teams"]), True, s["games"][0]["date"], s["games"][-1]["date"])
    return {"id": "series-leaders", "template": "leaders", "title": f"{n['match']['event']}: series leaders",
            "asOf": f"after game {len(s['games'])}", "bat": bat, "bowl": bowl,
            "footer": {"sample": f"{len(s['games'])} T20Is, {s['games'][0]['date']} to {s['games'][-1]['date']}", "coverage": cov["status"]},
            "caption": f"Series leaders after game {len(s['games'])}: {bat[0]['name']} {bat[0]['runs']} runs (SR {bat[0]['sr']}), "
                       f"{bowl[0]['name']} {bowl[0]['wkts']} wickets (econ {bowl[0]['econ']})."}


def milestones(slug):
    p = pack(slug)
    fx = p["fixture"]
    items = p["milestones"]
    return {"id": "milestone-watch", "template": "milestones", "title": f"{fx['team1']} v {fx['team2']}",
            "fixture": f"{fx['series']}, {fx['match_no']}", "items": items, "dropped": p.get("milestonesDropped", []),
            "footer": {"sample": "official career totals (career_totals.csv) + later matches in the data",
                       "coverage": "official totals · to verify"},
            "caption": "; ".join(f"{m['player']} needs {m['needs']} for {m['what']}" for m in items) or "No milestones within reach."}


def video_slots():
    return [{"id": f"video-{k}", "template": "video", "title": t, "empty": True,
             "footer": {"source": "Aryan's video tagging tool", "sample": "no balls tagged yet", "coverage": "own tagging"},
             "caption": "Graphic from tagged video: coming."}
            for k, t in (("pitch-map", "Pitch map"), ("beehive", "Beehive"), ("wagon-wheel", "Wagon wheel"))]


def main():
    g = [
        matchup("MJ Santner", "SV Samson", "male", "India", "New Zealand", "men"),
        matchup("M Kapp", "S Mandhana", "female", "India", "South Africa", "wpl"),
        form_strip("GD Phillips", "t20i_m"),
        phases("2026-12-22-india-v-sri-lanka-1st-t20i"),
        venue("Seddon Park", "t20i_m", "New Zealand", "India", "T20I"),
        venue("Vidarbha Cricket Association Stadium", "test_m", "India", "Australia", "Test"),
        h2h("2026-12-13-india-v-sri-lanka-1st-odi"),
        *live_graphics(),
        did_you_know("2027-01-21-india-v-australia-1st-test"),
        series_leaders(),
        milestones("2027-01-21-india-v-australia-1st-test"),
        *video_slots(),
    ]
    # One wording for coverage everywhere (same as the packs).
    words = {"clear": "clear", "gap": "may be incomplete", "unchecked": "not checked"}
    for x in g:
        c = x["footer"]["coverage"]
        for k, v in words.items():
            c = c.replace(f": {k}", f": {v}") if ": " in c else (v if c == k else c)
        x["footer"]["coverage"] = c
    out = {"dataThrough": THROUGH, "graphics": g}
    (SITE / "src" / "data" / "graphics.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    print(f"  graphics.json ({len(g)} graphics)")
    for x in g:
        print("   ", x["id"], "|", x["caption"])


if __name__ == "__main__":
    main()
