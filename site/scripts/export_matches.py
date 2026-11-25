"""
Match result pages (docs/site-ia-plan.md, stage 3) -> site/public/data/matches/<id>.json + index.json (fetched, not bundled).
Scope (Aryan, 24 Nov 2026): matches from 2025-01-01; every league we carry; internationals between full members, plus
associate matches only when the opponent is a full member.
Blocks: result, toss, player of the match; top 3 batters + bowlers per innings; worm (limited overs); phase table (T20, ODI,
Hundred); win-chance line, turning point and top 3 swingers ONLY for IPL, WPL and full-member T20Is (the competitions with a
calibrated look-up, analysis/match_swingers); unique facts = ground records set in this match (labelled with the period).
Matches in source_gaps.csv get the scorecard only, tagged. Incremental: a match file is rewritten only when its inputs change
(manifest of hashes), so a refresh writes only new or corrected matches.
"""
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.path.insert(0, str(ROOT))
from packs.data import deliveries, matches, player_names, result_text  # noqa: E402

OUT = SITE / "public" / "data" / "matches"
OUT.mkdir(parents=True, exist_ok=True)
MAN = OUT / "_manifest.json"
FULL = {"India", "Australia", "England", "South Africa", "New Zealand", "Pakistan", "Sri Lanka", "West Indies", "Bangladesh",
        "Afghanistan", "Zimbabwe", "Ireland"}
LEAGUES = {"ipl", "wpl", "bbl", "wbbl", "sa20", "hundred_m", "hundred_w", "cpl", "wcpl", "mlc", "ilt20"}
INTL = {"t20i_m", "t20i_w", "odi_m", "odi_w", "test_m", "test_w"}
LABEL = {"t20i_m": "Men's T20I", "t20i_w": "Women's T20I", "odi_m": "Men's ODI", "odi_w": "Women's ODI", "test_m": "Men's Test",
         "test_w": "Women's Test", "ipl": "IPL", "wpl": "WPL", "bbl": "BBL", "wbbl": "WBBL", "sa20": "SA20", "hundred_m": "The Hundred (men)",
         "hundred_w": "The Hundred (women)", "cpl": "CPL", "wcpl": "WCPL", "mlc": "MLC", "ilt20": "ILT20"}
HUB = {"ipl": "ipl", "wpl": "wpl", "bbl": "bbl", "sa20": "sa20", "ilt20": "ilt20"}
MS = ROOT / "analysis" / "match_swingers" / "outputs"
NAMES = player_names()
GAPS = set(pd.read_csv(ROOT / "data" / "processed" / "source_gaps.csv").match_id) if (ROOT / "data" / "processed" / "source_gaps.csv").exists() else set()

M = matches()
M = M[M.date >= "2025-01-01"]
keep = M.comp.isin(LEAGUES) | (M.comp.isin(INTL) & (M.team1.isin(FULL) | M.team2.isin(FULL)))
M = M[keep].sort_values(["date", "match_id"])
WL = pd.read_parquet(MS / "winlines.parquet")
WL = WL[WL.comp.isin(["ipl", "wpl", "t20i_m_full", "t20i_w_full"])]
WL_IDS = set(WL.match_id)
CR = pd.read_parquet(MS / "credits.parquet")
CR = CR[CR.comp.isin(["ipl", "wpl", "t20i_m_full", "t20i_w_full"]) & CR.match_id.isin(WL_IDS)]
TP = pd.read_csv(MS / "turning_points.csv")
TP = TP[TP.comp.isin(["ipl", "wpl", "t20i_m_full", "t20i_w_full"])]
man = json.loads(MAN.read_text(encoding="utf-8")) if MAN.exists() else {}
VERSION = "2"  # bump to force a full rewrite when the page schema changes


def ov(balls, bpo=6):
    return f"{int(balls) // bpo}.{int(balls) % bpo}"


def nm(pid):
    return NAMES.get(pid, pid)


def innings_block(x, bpo):
    lg = x[x.is_legal]
    bat = x.groupby("batter_id", sort=False).agg(runs=("batter_runs", "sum"), balls=("ball_faced", "sum"),
                                                 fours=("is_four", "sum"), sixes=("is_six", "sum"))
    outs = x[x.player_dismissed_id.notna()].set_index("player_dismissed_id").wicket_type.to_dict()
    bowl = x.groupby("bowler_id", sort=False).agg(runs=("bowler_runs", "sum"), wkts=("is_bowler_wicket", "sum"), balls=("is_legal", "sum"))
    top_b = bat.sort_values(["runs", "balls"], ascending=[False, True]).head(3)
    top_w = bowl.sort_values(["wkts", "runs"], ascending=[False, True]).head(3)
    return {"team": x.batting_team.iloc[0], "runs": int(x.total_runs.sum()), "wkts": int(x.is_wicket.sum() - x.wicket_type.isin(["retired hurt", "retired not out"]).sum()),
            "overs": ov(len(lg), bpo), "extras": int(x.extras.sum()),
            "bat": [{"name": nm(p), "runs": int(r.runs), "balls": int(r.balls), "4s": int(r.fours), "6s": int(r.sixes),
                     "out": outs.get(p, "not out")} for p, r in top_b.iterrows()],
            "bowl": [{"name": nm(p), "overs": ov(r.balls, bpo), "runs": int(r.runs), "wkts": int(r.wkts)} for p, r in top_w.iterrows()]}


def worm(x, bpo):
    lg = x.assign(o=x.over).groupby("o").agg(runs=("total_runs", "sum"), w=("is_wicket", "sum"))
    return {"runs": lg.runs.cumsum().astype(int).tolist(), "wkts": [int(o) for o, r in lg.iterrows() for _ in range(int(r.w))]}


def phases(x):
    lg = x[x.is_legal]
    out = []
    for p in ("powerplay", "middle", "death"):
        y = x[x.phase == p]
        b = int((lg.phase == p).sum())
        if b:
            out.append({"phase": p, "runs": int(y.total_runs.sum()), "wkts": int(y.is_wicket.sum()), "balls": b, "rpo": round(6 * y.total_runs.sum() / b, 2)})
    return out


def ground_facts(r, d_comp, m_comp):
    """Records set in this match at this ground, against every earlier match there in the same competition in the data."""
    before = m_comp[(m_comp.venue == r.venue) & (m_comp.date < r.date)]
    if len(before) < 5:
        return []
    db = d_comp[d_comp.match_id.isin(before.match_id)]
    dm = d_comp[d_comp.match_id == r.match_id]
    since = f"{before.date.min():%Y}"
    lab = LABEL[r.comp]
    out = []
    tot = dm.groupby(["innings", "batting_team"]).total_runs.sum()
    prev_tot = db.groupby(["match_id", "innings"]).total_runs.sum().max()
    for (inn, team), v in tot.items():
        if v > prev_tot:
            out.append(f"{team}'s {int(v)} is the highest total at {r.venue} in {lab} matches in the data (since {since}, {len(before)} earlier matches; previous best {int(prev_tot)}).")
    ind = dm.groupby("batter_id").batter_runs.sum()
    prev_ind = db.groupby(["match_id", "batter_id"]).batter_runs.sum().max()
    for p, v in ind.items():
        if v > prev_ind:
            out.append(f"{nm(p)}'s {int(v)} is the highest score at {r.venue} in {lab} matches in the data (since {since}; previous best {int(prev_ind)}).")
    bw = dm.groupby("bowler_id").is_bowler_wicket.sum()
    prev_w = db.groupby(["match_id", "bowler_id"]).is_bowler_wicket.sum().max()
    for p, v in bw.items():
        if v > prev_w:
            out.append(f"{nm(p)}'s {int(v)} wickets are the most in an innings at {r.venue} in {lab} matches in the data (since {since}; previous most {int(prev_w)}).")
    return out


def win_block(mid):
    w = WL[WL.match_id == mid]  # already in ball order
    if not len(w):
        return None
    line = [round(100 * w.p_bat1_before.iloc[0], 1)] + [round(100 * v, 1) for v in w.p_bat1]
    inn2 = int((w.innings == 1).sum())
    # Over ticks for the x-axis (0/5/10/15/20): index in `line` where each over starts, per innings. Counts every delivery,
    # so wides and no-balls are placed correctly.
    ov = w.ball.astype(str).str.split(".").str[0].astype(int).to_numpy()
    inn = w.innings.to_numpy()
    ticks = []
    for k, start in ((1, 0), (2, inn2)):
        o = ov[inn == k]
        for t in (0, 5, 10, 15, 20):
            if t == 0 or (o >= t).any():
                ticks.append([start + int((o < t).sum()), t, k])
    t = TP[TP.match_id == mid]
    tp = None
    if len(t):
        x = t.loc[t.swing.abs().idxmax()]
        tp = {"innings": int(x.innings), "ball": str(x.ball), "batter": nm(x.batter) if x.batter in NAMES else x.batter, "bowler": nm(x.bowler) if x.bowler in NAMES else x.bowler,
              "battingTeam": x.batting_team, "runs": int(x.batter_runs + x.extras), "wicket": bool(x.is_wicket), "how": x.wicket_type if isinstance(x.wicket_type, str) else None,
              "before": round(100 * x.p0, 1), "after": round(100 * x.pA, 1), "swing": round(100 * x.swing, 1)}
    c = CR[CR.match_id == mid].groupby(["pid", "team"]).v.sum().sort_values(ascending=False)
    sw = [{"name": nm(p), "team": tm, "wins": round(float(v), 2)} for (p, tm), v in c.head(3).items()]
    comp = w.comp.iloc[0]
    return {"line": line, "inn2": inn2, "ticks": ticks, "turning": tp, "swingers": sw, "lookup": {"ipl": "IPL", "wpl": "WPL (+WBBL look-up; indicative)",
            "t20i_m_full": "men's full-member T20Is", "t20i_w_full": "women's full-member T20Is"}[comp]}


# "What the notes said before the match": a published pack whose fixture is now this match (packs/fixture_state.py).
_pidx = json.loads((SITE / "src" / "data" / "packs" / "index.json").read_text(encoding="utf-8"))
PACKS = {x["resultId"]: x["slug"] for x in _pidx
         if x.get("resultId") and x.get("published") and (SITE / "src" / "data" / "packs" / f"{x['slug']}.json").exists()}
index = []
written = 0
for comp in sorted(M.comp.unique()):
    mc = M[M.comp == comp]
    d = deliveries(comp)
    d = d[~d.is_super_over]
    m_all = matches()
    m_comp = m_all[m_all.comp == comp]
    dc = d[d.match_id.isin(mc.match_id)]
    for r in mc.itertuples():
        mid = int(r.match_id)
        x = dc[dc.match_id == r.match_id]
        bpo = int(r.balls_per_over) if pd.notna(r.balls_per_over) else 6
        fmt = "Test" if comp.startswith("test") else "ODI" if comp.startswith("odi") else "100" if comp.startswith("hundred") else "T20"
        title = f"{r.team1} v {r.team2}"
        idx = {"id": mid, "date": f"{r.date:%Y-%m-%d}", "comp": comp, "compLabel": LABEL[comp], "teams": [r.team1, r.team2], "event": r.event,
               "matchNo": None if pd.isna(r.match_number) else str(r.match_number), "result": result_text(r), "venue": r.venue, "season": str(r.season)}
        index.append(idx)
        h = hashlib.md5((VERSION + str(len(x)) + str(int(x.total_runs.sum())) + idx["result"] + str(mid in WL_IDS) + str(PACKS.get(mid))).encode()).hexdigest()
        if man.get(str(mid)) == h and (OUT / f"{mid}.json").exists():
            continue
        page = {**idx, "format": fmt, "city": r.city, "toss": f"{r.toss_winner} won the toss and chose to {r.toss_decision}" if isinstance(r.toss_winner, str) else None,
                "pom": r.player_of_match if isinstance(r.player_of_match, str) else None, "hub": HUB.get(comp),
                "sourceGap": r.match_id in GAPS, "pack": PACKS.get(mid), "cricinfo": f"https://www.espncricinfo.com/ci/engine/match/{mid}.html",
                "innings": [innings_block(x[x.innings == i], bpo) for i in sorted(x.innings.unique())] if len(x) else []}
        if not page["sourceGap"] and len(x):
            if fmt != "Test":
                page["worm"] = [dict(team=x[x.innings == i].batting_team.iloc[0], **worm(x[x.innings == i], bpo)) for i in sorted(x.innings.unique())]
                page["phases"] = [{"team": x[x.innings == i].batting_team.iloc[0], "rows": phases(x[x.innings == i])} for i in sorted(x.innings.unique())]
            page["facts"] = ground_facts(r, d, m_comp)
            page["win"] = win_block(r.match_id)
        (OUT / f"{mid}.json").write_text(json.dumps(page, ensure_ascii=False, default=str), encoding="utf-8")
        man[str(mid)] = h
        written += 1
# Scorecard-only pages from data/recent_results.csv (25 Nov 2026). Same match ids as Cricsheet, so when the ball-by-ball
# data arrives the page above overwrites this one (its hash differs) and the supplement row is ignored.
from packs.recent import rows as recent_rows  # noqa: E402
import re  # noqa: E402
for x in recent_rows()[0].itertuples():
    if not (x.competition in LEAGUES or x.team1 in FULL or x.team2 in FULL):
        continue
    mid = int(x.cricinfo_id)
    y = int(x.date[:4])
    idx = {"id": mid, "date": x.date, "comp": x.competition, "compLabel": LABEL[x.competition], "teams": [x.team1, x.team2], "event": x.match_no,
           "matchNo": None, "result": x.result, "venue": x.venue, "season": f"{y}/{(y + 1) % 100:02d}", "basic": True}
    index.append(idx)
    inns = [dict(zip(("team", "score"), re.match(r"(.+?) (\d.*)$", s).groups())) for s in x.innings.split("; ") if s]
    page = {**idx, "format": {"T20I": "T20"}.get(x.format, x.format), "city": x.city, "toss": x.toss or None, "pom": None, "hub": HUB.get(x.competition),
            "sourceGap": False, "pack": PACKS.get(mid), "cricinfo": f"https://www.espncricinfo.com/ci/engine/match/{mid}.html", "innings": [],
            "basicInnings": inns, "batters": [b for b in x.batters.split("; ") if b], "bowlers": [b for b in x.bowlers.split("; ") if b],
            "source": x.source_url, "retrieved": x.retrieved, "endDate": x.end_date or None}
    h = hashlib.md5((VERSION + "basic" + json.dumps(page, sort_keys=True)).encode()).hexdigest()
    if man.get(str(mid)) == h and (OUT / f"{mid}.json").exists():
        continue
    (OUT / f"{mid}.json").write_text(json.dumps(page, ensure_ascii=False), encoding="utf-8")
    man[str(mid)] = h
    written += 1
index.sort(key=lambda i: (i["date"], i["id"]), reverse=True)
(OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
MAN.write_text(json.dumps(man), encoding="utf-8")
print(f"  matches: {len(index)} in scope, {written} written (others unchanged)")
