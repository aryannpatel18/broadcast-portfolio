"""India's ODI batting: is it too dependent on Rohit, Kohli and Gill?  Chapters 1, 1B, 2, 3, 4.

Reads output/balls.parquet + output/innings.parquet (from load.py). Writes output/chapter*.json and
output/tables.txt (all printed tables, read by FINDINGS.md). Run with -I.

Window convention: every delivery gets a slot = the legal ball it belongs to (a wide/no-ball belongs to
the next legal ball). "30 balls before" = slots s-29..s (dismissal ball included); "30 after" = s+1..s+30.
Run rate = all runs (extras included) per 6 legal balls. Dot = legal ball with 0 total runs.
Boundary = 4 or 6 off the bat.
"""
import json, random
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "output"
B = pd.read_parquet(OUT / "balls.parquet")
I = pd.read_parquet(OUT / "innings.parquet")
BIG3 = {"RG Sharma": "Rohit Sharma", "V Kohli": "Virat Kohli", "Shubman Gill": "Shubman Gill"}
TEAMS = ["India", "Australia", "England", "South Africa", "New Zealand", "Pakistan", "Sri Lanka",
         "Afghanistan", "West Indies", "Bangladesh"]
LOG = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


def stage(over):
    return min((over - 1) // 10 + 1, 5)


def group(over):
    return "Early (1-20)" if over <= 20 else ("Middle (21-35)" if over <= 35 else "Late (36-50)")


# ---------------------------------------------------------------- scope + exclusions
I["win"] = I.winner == I.bat
I["first"] = I.inn == 1
chase_overs = I[I.inn == 2].set_index("match_id").target_overs
I["chase_target_overs"] = I.match_id.map(chase_overs)
noresult = I.result.eq("no result")
reduced = (
    (I.sched_overs < 50)
    | ((I.inn == 2) & I.target_overs.lt(50))
    | ((I.inn == 1) & I.legal_balls.lt(300) & I.wkts.lt(10))
    | ((I.inn == 1) & I.chase_target_overs.lt(50) & I.legal_balls.lt(300))
)
excl_red = I[reduced & ~noresult]
I = I[~noresult & ~reduced & I.inn.le(2)].copy()
B = B.merge(I[["match_id", "inn"]], on=["match_id", "inn"])
B["slot"] = np.where(B.legal, B.legal_n, B.legal_n + 1)
B["isdot"] = B.legal & B.runs.eq(0)
B["bnd"] = B.four | B.six
ikey = lambda df: list(zip(df.match_id, df.inn))
inn_groups = {k: g.reset_index(drop=True) for k, g in B.groupby(["match_id", "inn"], sort=False)}
info = I.set_index(["match_id", "inn"])


def team_scope(t):
    return I[I.bat == t]


# ---------------------------------------------------------------- per-dismissal record
def window(g, lo, hi):
    w = g[(g.slot >= lo) & (g.slot <= hi)]
    lb = int(w.legal.sum())
    return dict(balls=lb, runs=int(w.runs.sum()), wkts=int((w.out != "").sum() + w.out.str.count(";").sum()),
                rr=round(w.runs.sum() / lb * 6, 2) if lb else None,
                dotp=round(w.isdot.sum() / lb * 100, 1) if lb else None,
                bnd=round(w.bnd.sum() / lb * 100, 1) if lb else None)


def dismissals(key, players=None, positions=None):
    g = inn_groups[key]
    meta = info.loc[key]
    order = json.loads(meta.order)
    rows = []
    for idx in g.index[g.out != ""]:
        d = g.loc[idx]
        for p in d.out.split(";"):
            pos = order.index(p) + 1 if p in order else None
            if players is not None and p not in players:
                continue
            if positions is not None and (pos is None or pos > positions):
                continue
            s = int(d.slot)
            upto = g.loc[:idx]
            faced = upto[(upto.batter == p) & ~upto.wides]
            seen = []
            for _, r in upto.iterrows():
                for q in (r.batter, r.non_striker):
                    if q not in seen:
                        seen.append(q)
            nxt = order[len(seen)] if len(seen) < len(order) else None
            bef, aft, aft60 = window(g, s - 29, s), window(g, s + 1, s + 30), window(g, s + 1, s + 60)
            over_no = int(d.over)
            ov = g.groupby("over").agg(runs=("runs", "sum"), wk=("out", lambda x: int((x != "").sum())))
            series = [dict(over=int(o), runs=int(ov.runs.get(o, 0)), wkts=int(ov.wk.get(o, 0)), rel=int(o - over_no))
                      for o in range(max(1, over_no - 10), min(50, over_no + 10) + 1) if o in ov.index]
            rows.append(dict(
                match_id=key[0], inn=key[1], date=meta.date, team=meta.bat, opponent=meta.opp, venue=meta.venue,
                batting="first" if key[1] == 1 else "second", batter=BIG3.get(p, p), cricsheet_name=p, position=pos,
                runs=int(faced.bat_runs.sum()), balls=len(faced), over=f"{over_no - 1}.{int(d.legal_n) - (over_no - 1) * 6}",
                over_no=over_no, score_at=f"{int(d.score)}/{int(d.wkts)}", stage=stage(over_no), group=group(over_no),
                next_in=BIG3.get(nxt, nxt), before=bef, after=aft, after60=aft60,
                rr_change=round(aft["rr"] - bef["rr"], 2) if aft["rr"] is not None and bef["rr"] is not None else None,
                short_window=bef["balls"] < 30 or aft["balls"] < 30,
                final_total=int(meta.total), final_wkts=int(meta.wkts), won=bool(meta.win), per_over=series))
    for r in rows:
        r["drop"] = bool((r["rr_change"] is not None and r["rr_change"] <= -1.5) or r["after"]["wkts"] >= 2)
    return rows


def summarise(rows, by):
    df = pd.DataFrame([dict(k=r[by] if by else "all", drop=r["drop"], rb=r["before"]["rr"], ra=r["after"]["rr"],
                            w30=r["after"]["wkts"], tot=r["final_total"], won=r["won"],
                            first=r["batting"] == "first") for r in rows])
    if df.empty:
        return []
    out = []
    for k, x in df.groupby("k"):
        out.append(dict(key=k, n=len(x), drops=int(x["drop"].sum()), drop_pct=round(x["drop"].mean() * 100, 1),
                        rr_before=round(x.rb.mean(), 2), rr_after=round(x.ra.dropna().mean(), 2),
                        wkts_next30=round(x.w30.mean(), 2),
                        avg_total_bat_first=round(x[x.first].tot.mean(), 1) if x.first.any() else None,
                        win_pct=round(x.won.mean() * 100, 1), small_sample=len(x) < 5))
    return out


def tbl(rows, cols):
    if not rows:
        return "(none)"
    return pd.DataFrame(rows)[cols].to_string(index=False)


# ================================================================ CHAPTER 1
say("=" * 30, "CHAPTER 1: After they go")
ind = I[I.bat == "India"]
c1 = []
for key in ikey(ind):
    c1 += dismissals(key, players=set(BIG3))
c1df = pd.DataFrame(c1)
say(f"India innings in scope: {len(ind)}; dismissals of the three: {len(c1)}")
say(c1df.groupby("batter").size().to_string())
ch1 = dict(n_innings=len(ind), dismissals=c1,
           per_player=summarise(c1, "batter"), overall=summarise(c1, None),
           by_stage={}, by_group={}, splits={})
for who in ["all"] + list(BIG3.values()):
    rows = c1 if who == "all" else [r for r in c1 if r["batter"] == who]
    ch1["by_stage"][who] = summarise(rows, "stage")
    ch1["by_group"][who] = summarise(rows, "group")
cols = ["key", "n", "drops", "drop_pct", "rr_before", "rr_after", "wkts_next30", "avg_total_bat_first", "win_pct", "small_sample"]
say("\nPer player:\n" + tbl(ch1["per_player"] + ch1["overall"], cols))
for who in ch1["by_stage"]:
    say(f"\nBy stage, {who}:\n" + tbl(ch1["by_stage"][who], cols))
    say(f"By group, {who}:\n" + tbl(ch1["by_group"][who], cols))
for name, f in [("batting", lambda r: r["batting"]), ("result", lambda r: "won" if r["won"] else "lost")]:
    for r in c1:
        r["_s"] = f(r)
    ch1["splits"][name] = summarise(c1, "_s")
    say(f"\nSplit by {name}:\n" + tbl(ch1["splits"][name], cols))
for r in c1:
    r.pop("_s", None)
drops = sorted([r for r in c1 if r["drop"]], key=lambda r: (r["rr_change"] if r["rr_change"] is not None else 0))
ch1["drop_list"] = [dict(date=r["date"], opponent=r["opponent"], batter=r["batter"], score=f'{r["runs"]} ({r["balls"]})',
                         over=r["over"], score_at=r["score_at"], stage=r["stage"], next_in=r["next_in"],
                         rr_before=r["before"]["rr"], rr_after=r["after"]["rr"], rr_change=r["rr_change"],
                         wkts_next30=r["after"]["wkts"], short_window=r["short_window"], total=r["final_total"],
                         result="won" if r["won"] else "lost") for r in drops]
say("\nMomentum drops, worst run-rate fall first:\n" + pd.DataFrame(ch1["drop_list"]).to_string(index=False))

# worst 5 = biggest combined damage: run-rate fall, then wickets
worst = sorted(c1, key=lambda r: ((r["rr_change"] or 0) - 1.5 * r["after"]["wkts"]))[:5]
ch1["worst5"] = []
for r in worst:
    a, b = r["after"], r["before"]
    cap = [f'{r["batter"]} out for {r["runs"]} ({r["balls"]}) at {r["score_at"]} in over {r["over_no"]}, '
           f'{"batting first" if r["batting"] == "first" else "chasing"} v {r["opponent"]}, {r["date"]}.',
           f'Run rate {b["rr"]} in the 30 balls before, {a["rr"]} in the {a["balls"]} after; '
           f'{a["wkts"]} wicket{"s" if a["wkts"] != 1 else ""} fell in those balls ({r["next_in"]} came in).',
           f'India made {r["final_total"]}/{r["final_wkts"]} and {"won" if r["won"] else "lost"}.']
    ch1["worst5"].append(dict(match_id=r["match_id"], batter=r["batter"], date=r["date"], captions=cap))
    say("\nWORST: " + "\n  ".join(cap))

# comparison: top-3 (positions 1-3) momentum-drop % per stage, all ten teams
comp = {}
for t in TEAMS:
    rows = []
    for key in ikey(team_scope(t)):
        rows += dismissals(key, positions=3)
    comp[t] = dict(innings=len(team_scope(t)), dismissals=len(rows),
                   by_stage={str(s["key"]): s for s in summarise(rows, "stage")},
                   overall=summarise(rows, None))
say("\nTop-3 (positions 1-3) momentum-drop % by stage, all teams (n in brackets):")
crow = []
for t in TEAMS:
    row = dict(team=t, innings=comp[t]["innings"], dismissals=comp[t]["dismissals"])
    for s in range(1, 6):
        x = comp[t]["by_stage"].get(str(s))
        row[f"S{s}"] = f'{x["drop_pct"]} ({x["n"]})' if x else "-"
        row[f"_s{s}"] = x["drop_pct"] if x and x["n"] >= 5 else None
    o = comp[t]["overall"]
    row["all"] = f'{o[0]["drop_pct"]} ({o[0]["n"]})' if o else "-"
    row["_all"] = o[0]["drop_pct"] if o else None
    crow.append(row)
cdf = pd.DataFrame(crow)
ranks = {}
for c in ["_s1", "_s2", "_s3", "_s4", "_s5", "_all"]:
    v = cdf[c].dropna()
    r = v.rank(ascending=True, method="min")  # 1 = least likely to stall
    ranks[c.strip("_")] = (int(r[cdf.team == "India"].iloc[0]) if (cdf.team == "India").any() and cdf.loc[cdf.team == "India", c].notna().iloc[0] else None, len(v))
say(cdf[["team", "innings", "dismissals", "S1", "S2", "S3", "S4", "S5", "all"]].to_string(index=False))
say("India rank (1 = lowest drop %, among teams with 5+ dismissals in that stage):", ranks)
ch1["comparison_top3_positions"] = dict(table=crow, india_rank=ranks)
# India by POSITION 1-3 (not just the big three), for a like-for-like line
ip = []
for key in ikey(ind):
    ip += dismissals(key, positions=3)
ch1["india_positions_1_3"] = summarise(ip, None) + summarise(ip, "stage")
say("India positions 1-3 (any player):\n" + tbl(ch1["india_positions_1_3"], cols))
json.dump(ch1, open(OUT / "chapter1.json", "w"), indent=1, default=str)


# ================================================================ CHAPTER 1B: last 10 overs
say("\n" + "=" * 30, "CHAPTER 1B: overs 41-50")


def last10(key):
    g = inn_groups[key]
    pre = g[g.slot <= 240]
    if pre.legal.sum() < 240 or (len(pre) and pre.wkts.iloc[-1] >= 10):
        return None
    w = g[g.slot >= 241]
    if w.empty:
        return None
    lb = int(w.legal.sum())
    first = w.iloc[0]
    at = {first.batter, first.non_striker}
    sc = {p: int(pre[pre.batter == p].bat_runs.sum()) for p in at}
    m = info.loc[key]
    return dict(match_id=key[0], inn=key[1], date=m.date, team=m.bat, opponent=m.opp,
                batting="first" if key[1] == 1 else "second", score_at_40=f"{int(pre.score.iloc[-1])}/{int(pre.wkts.iloc[-1])}",
                runs=int(w.runs.sum()), balls=lb, rr=round(w.runs.sum() / lb * 6, 2) if lb else None,
                wkts=int(w.out.ne("").sum()), dotp=round(w.isdot.sum() / lb * 100, 1), bnd=round(w.bnd.sum() / lb * 100, 1),
                big3_in=bool(at & set(BIG3)), batters_at_41=[f"{BIG3.get(p, p)} {sc[p]}" for p in at],
                set_batter_in=any(v >= 30 for v in sc.values()), total=int(m.total), won=bool(m.win))


L10 = [x for t in TEAMS for k in ikey(team_scope(t)) if (x := last10(k))]
l10 = pd.DataFrame(L10)
agg = lambda d: dict(n=len(d), runs=round(d.runs.mean(), 1), rr=round(d.runs.sum() / d.balls.sum() * 6, 2),
                     wkts=round(d.wkts.mean(), 2), dot=round(d["dotp"].mean(), 1), bnd=round(d.bnd.mean(), 1),
                     small_sample=len(d) < 5)
rankt = []
for t in TEAMS:
    d = l10[l10.team == t]
    if len(d):
        rankt.append(dict(team=t, **agg(d)))
    d1 = d[d.batting == "first"]
rt = pd.DataFrame(rankt).sort_values("rr", ascending=False)
rt["rank_rr"] = range(1, len(rt) + 1)
say("All innings reaching over 41 with wickets in hand (both batting first and chasing):\n" + rt.to_string(index=False))
bf = pd.DataFrame([dict(team=t, **agg(l10[(l10.team == t) & (l10.batting == "first")]))
                   for t in TEAMS if len(l10[(l10.team == t) & (l10.batting == "first")])]).sort_values("rr", ascending=False)
bf["rank_rr"] = range(1, len(bf) + 1)
say("Batting first only (chases end early and bias the last-10 figures):\n" + bf.to_string(index=False))
il = l10[l10.team == "India"]
splits1b = {}
for name, col in [("Rohit/Kohli/Gill batting at start of over 41", "big3_in"), ("a set batter (30+) in", "set_batter_in")]:
    splits1b[name] = {("yes" if v else "no"): agg(il[il[col] == v]) for v in (True, False) if len(il[il[col] == v])}
    say(f"India split, {name}: {splits1b[name]}")
bad = il[(il.runs < 60) | (il.wkts >= 5)]
say("India innings with <60 runs or 5+ wickets in overs 41-50:\n" +
    (bad[["date", "opponent", "batting", "score_at_40", "runs", "balls", "wkts", "batters_at_41", "total", "won"]].to_string(index=False) if len(bad) else "(none)"))
json.dump(dict(innings=L10, all_innings_rank=rankt, batting_first_rank=bf.to_dict("records"),
               india_splits=splits1b, india_low=bad.to_dict("records")), open(OUT / "chapter1b.json", "w"), indent=1, default=str)


# ================================================================ CHAPTER 2: last of the top 3
say("\n" + "=" * 30, "CHAPTER 2: when the last of the top 3 goes")


def exit3(key):
    g = inn_groups[key]
    m = info.loc[key]
    top = set(json.loads(m.order)[:3])
    gone, row = set(), None
    for idx in g.index[g.out != ""]:
        d = g.loc[idx]
        gone |= set(d.out.split(";")) & top
        if len(gone) == 3:
            row = d
            break
    base = dict(match_id=key[0], inn=key[1], date=m.date, team=m.bat, opponent=m.opp,
                batting="first" if key[1] == 1 else "second", total=int(m.total), wkts=int(m.wkts), won=bool(m.win))
    if row is None:
        return dict(base, all_out=False, stage="top 3 not all out", group="top 3 not all out")
    sc, lb = int(row.score), int(row.legal_n)
    left_balls = 300 - lb
    rr = sc / lb * 6 if lb else 0
    after_b = int(m.legal_balls) - lb
    proj = sc + rr * left_balls / 6
    return dict(base, all_out=True, over=int(row.over), stage=stage(int(row.over)), group=group(int(row.over)),
                score_at=f"{sc}/{int(row.wkts)}", rr_at=round(rr, 2), runs_after=int(m.total) - sc,
                rr_after=round((int(m.total) - sc) / after_b * 6, 2) if after_b else None, wkts_after=int(m.wkts - row.wkts),
                balls_unused=300 - int(m.legal_balls), projected=round(proj), gap=round(int(m.total) - proj),
                chase_won_early=bool(key[1] == 2 and m.win and m.legal_balls < 300))


E = pd.DataFrame([exit3(k) for t in TEAMS for k in ikey(team_scope(t))])
# Gap is only fair where the innings could run its course: batting first, or chases that were lost.
E["gap_fair"] = E.all_out & ~E.chase_won_early.fillna(False).astype(bool)
per = []
for t in TEAMS:
    for s, d in E[E.team == t].groupby("stage"):
        f = d[d.gap_fair] if s != "top 3 not all out" else d
        per.append(dict(team=t, stage=s, n=len(d), n_gap=int(d.gap_fair.sum()) if s != "top 3 not all out" else None,
                        avg_gap=round(f.gap.mean(), 1) if s != "top 3 not all out" and len(f) else None,
                        rr_after=round(d.rr_after.mean(), 2) if "rr_after" in d and d.rr_after.notna().any() else None,
                        wkts_after=round(d.wkts_after.mean(), 2) if d.wkts_after.notna().any() else None,
                        avg_total_bat_first=round(d[d.batting == "first"].total.mean(), 1) if (d.batting == "first").any() else None,
                        win_pct=round(d.won.mean() * 100, 1), small_sample=len(d) < 5))
P = pd.DataFrame(per)
ranks2 = {}
for s in [1, 2, 3, 4, 5]:
    x = P[(P.stage == s) & (P.n_gap.fillna(0) >= 5)].sort_values("avg_gap", ascending=False)
    ranks2[s] = (int(np.where(x.team.values == "India")[0][0]) + 1 if "India" in x.team.values else None, len(x))
say(P[P.team == "India"].to_string(index=False))
say("India rank on average gap (1 = best, teams with 5+ fair innings in that stage):", ranks2)
say("All teams, average gap by stage:\n" + P.pivot(index="team", columns="stage", values="avg_gap").to_string())
say("All teams, n by stage:\n" + P.pivot(index="team", columns="stage", values="n").to_string())
ie = E[E.team == "India"].sort_values("date")
say("India innings:\n" + ie[["date", "opponent", "batting", "stage", "over", "score_at", "rr_at", "runs_after", "rr_after",
                             "wkts_after", "total", "balls_unused", "projected", "gap", "gap_fair", "won"]].to_string(index=False))
json.dump(dict(per_stage=per, india_rank=ranks2, india=ie.to_dict("records"), all=E.to_dict("records")),
          open(OUT / "chapter2.json", "w"), indent=1, default=str)


# ================================================================ CHAPTER 3: top-order failure
say("\n" + "=" * 30, "CHAPTER 3: top-order failure")
PB = {"middle 4-5": (4, 5), "lower-middle 6-7": (6, 7), "tail 8-11": (8, 11)}


def bat_card(key):
    g = inn_groups[key]
    m = info.loc[key]
    order = json.loads(m.order)
    outs = set(";".join(g.out[g.out != ""]).split(";")) - {""}
    card = []
    for pos, p in enumerate(order, 1):
        f = g[(g.batter == p) & ~g.wides]
        card.append(dict(pos=pos, player=p, runs=int(f.bat_runs.sum()), balls=len(f), out=p in outs))
    return card


def inn3(key):
    m = info.loc[key]
    card = bat_card(key)
    top = card[:3]
    fail = sum(c["runs"] for c in top) < 60 or sum(1 for c in top if c["out"] and c["runs"] < 20) >= 2
    r = dict(match_id=key[0], date=m.date, team=m.bat, opponent=m.opp, batting="first" if key[1] == 1 else "second",
             total=int(m.total), won=bool(m.win), fail=fail, top3=sum(c["runs"] for c in top))
    for lab, (a, b) in PB.items():
        sel = [c for c in card if a <= c["pos"] <= b]
        r[lab + " runs"] = sum(c["runs"] for c in sel)
        r[lab + " balls"] = sum(c["balls"] for c in sel)
    r["rescue"] = (r["batting"] == "first" and r["total"] >= 250) or (r["batting"] == "second" and r["won"])
    tops = max(card, key=lambda c: c["runs"])
    r["top_scorer"] = f'{BIG3.get(tops["player"], tops["player"])} {tops["runs"]} ({tops["balls"]}) at {tops["pos"]}'
    r["fifties_4_8"] = [f'{BIG3.get(c["player"], c["player"])} {c["runs"]} at {c["pos"]}' for c in card if 4 <= c["pos"] <= 8 and c["runs"] >= 50]
    r["_card"] = card
    return r


T3 = pd.DataFrame([inn3(k) for t in TEAMS for k in ikey(team_scope(t))])


def s3(d):
    out = dict(n=len(d), small_sample=len(d) < 5, avg_total=round(d.total.mean(), 1),
               win_pct=round(d.won.mean() * 100, 1), rescue_pct=round(d.rescue.mean() * 100, 1))
    for lab in PB:
        out[lab + " avg"] = round(d[lab + " runs"].mean(), 1)
        bl = d[lab + " balls"].sum()
        out[lab + " SR"] = round(d[lab + " runs"].sum() / bl * 100, 1) if bl else None
    out["middle+lower avg"] = round((d["middle 4-5 runs"] + d["lower-middle 6-7 runs"]).mean(), 1)
    return out


rows3 = []
for t in TEAMS:
    d = T3[T3.team == t]
    for f in (True, False):
        x = d[d.fail == f]
        if len(x):
            rows3.append(dict(team=t, innings="failure" if f else "other", **s3(x)))
R3 = pd.DataFrame(rows3)
say(R3.to_string(index=False))
fr = R3[(R3.innings == "failure") & (R3.n >= 5)]
rk_res = fr.sort_values("rescue_pct", ascending=False).team.tolist()
rk_mid = fr.sort_values("middle+lower avg", ascending=False).team.tolist()
say("Rescue-rate ranking (failure innings, n>=5):", rk_res)
say("Middle + lower-middle runs ranking (failure innings, n>=5):", rk_mid)
fi = T3[(T3.team == "India") & T3.fail]
say("India failure innings:\n" + fi[["date", "opponent", "batting", "top3", "total", "won", "rescue", "top_scorer", "fifties_4_8"]].to_string(index=False))
allI = T3[T3.team == "India"]
f50 = {}
for _, r in allI.iterrows():
    for c in r["_card"]:
        if 4 <= c["pos"] <= 8:
            k = BIG3.get(c["player"], c["player"])
            f50.setdefault(k, dict(inns_4_8=0, fifties=0, in_failures=0))
            f50[k]["inns_4_8"] += 1
            f50[k]["fifties"] += c["runs"] >= 50
            f50[k]["in_failures"] += bool(r.fail and c["runs"] >= 50)
f50 = dict(sorted(f50.items(), key=lambda kv: -kv[1]["fifties"]))
say("India 50+ scores from positions 4-8 (all innings / in failure innings):", {k: v for k, v in f50.items() if v["fifties"]})
json.dump(dict(summary=rows3, rescue_rank=rk_res, middle_rank=rk_mid,
               india_failures=fi.drop(columns=["_card"]).to_dict("records"), india_fifties_4_8=f50),
          open(OUT / "chapter3.json", "w"), indent=1, default=str)


# ================================================================ CHAPTER 4: the tail
say("\n" + "=" * 30, "CHAPTER 4: tail (positions 8-11)")


def wkt_score(key, n):
    g = inn_groups[key]
    hit = g[g.wkts >= n]
    return int(hit.score.iloc[0]) if len(hit) else None


rows4 = []
for t in TEAMS:
    d = T3[T3.team == t]
    tail_runs = d["tail 8-11 runs"]
    tail_balls = d["tail 8-11 balls"].sum()
    keys = list(zip(d.match_id, I.set_index("match_id").loc[d.match_id].reset_index().groupby("match_id").cumcount()))
    after7, last5 = [], []
    for _, r in d.iterrows():
        k = (r.match_id, 1 if r.batting == "first" else 2)
        m = info.loc[k]
        s7 = wkt_score(k, 7)
        if s7 is not None:
            after7.append(int(m.total) - s7)
        if m.wkts >= 10:
            last5.append(int(m.total) - wkt_score(k, 5))
    rows4.append(dict(team=t, innings=len(d), tail_runs_per_inns=round(tail_runs.mean(), 1),
                      tail_SR=round(tail_runs.sum() / tail_balls * 100, 1) if tail_balls else None,
                      tail_share_pct=round(tail_runs.sum() / d.total.sum() * 100, 1),
                      n_7down=len(after7), added_after_7th=round(np.mean(after7), 1) if after7 else None,
                      n_all_out=len(last5), last5_under40=sum(x < 40 for x in last5),
                      last5_under40_pct=round(np.mean([x < 40 for x in last5]) * 100, 1) if last5 else None,
                      small_sample=len(d) < 5))
R4 = pd.DataFrame(rows4)
say(R4.to_string(index=False))
r4rank = {}
for c, asc in [("tail_runs_per_inns", False), ("tail_SR", False), ("tail_share_pct", False),
               ("added_after_7th", False), ("last5_under40_pct", True)]:
    x = R4.dropna(subset=[c]).sort_values(c, ascending=asc).team.tolist()
    r4rank[c] = (x.index("India") + 1 if "India" in x else None, len(x))
say("India rank (1 = best tail):", r4rank)
json.dump(dict(table=rows4, india_rank=r4rank), open(OUT / "chapter4.json", "w"), indent=1, default=str)


# ================================================================ sanity
say("\n" + "=" * 30, "SANITY")
say("Excluded no-result matches:", sorted(set(info.reset_index().match_id)) and None)
say("Reduced-overs innings left out (all teams):")
say(excl_red.sort_values("date")[["date", "bat", "opp", "inn", "total", "wkts", "legal_balls", "target_overs"]].to_string(index=False))
nr = pd.read_parquet(OUT / "innings.parquet")
nr = nr[nr.result.eq("no result")]
say("No-result innings left out:", len(nr), nr[["date", "bat", "opp"]].drop_duplicates().to_dict("records"))
say("Innings per comparison team:", {t: int((I.bat == t).sum()) for t in TEAMS})
say("\nIndia innings in scope:")
say(ind.sort_values("date").assign(res=lambda d: np.where(d.win, "won", np.where(d.winner.isna(), d.result.fillna("-"), "lost")))
    [["date", "opp", "venue", "inn", "total", "wkts", "res"]].to_string(index=False))
random.seed(13)
for r in random.sample(c1, 3):
    g = inn_groups[(r["match_id"], r["inn"])]
    say(f'\nWALK-THROUGH {r["batter"]} v {r["opponent"]} {r["date"]} (match {r["match_id"]}):')
    say(f'  out for {r["runs"]} ({r["balls"]}) at {r["score_at"]}, over {r["over"]} (over {r["over_no"]} -> stage {r["stage"]}, {r["group"]}); next in {r["next_in"]}')
    b, a = r["before"], r["after"]
    say(f'  30 balls before: {b["runs"]} runs off {b["balls"]} legal balls = {b["rr"]} rpo; dots {b["dotp"]}%, boundaries {b["bnd"]}%')
    say(f'  30 balls after: {a["runs"]} runs off {a["balls"]} legal balls = {a["rr"]} rpo; {a["wkts"]} wkts; dots {a["dotp"]}%, boundaries {a["bnd"]}%')
    say(f'  change {r["rr_change"]} rpo -> drop={r["drop"]} (rule: <= -1.5 or 2+ wkts); 60 after: {r["after60"]["rr"]} rpo, {r["after60"]["wkts"]} wkts')
    say(f'  per over around it: ' + ", ".join(f'{p["over"]}:{p["runs"]}{"w" * p["wkts"]}' for p in r["per_over"]))
(OUT / "tables.txt").write_text("\n".join(LOG), encoding="utf-8")
