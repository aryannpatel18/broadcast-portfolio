"""Refinements 2-4 on top of analysis.py (reruns it to reuse its scope and helpers).
Writes output/refinements.json + output/refinements.txt. Run with -I.
"""
import json, runpy
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ns = runpy.run_path(str(HERE / "analysis.py"))
I, B, info, inn_groups = ns["I"], ns["B"], ns["info"], ns["inn_groups"]
TEAMS = [t for t in ns["TEAMS"] if t != "Afghanistan"]  # absent from the download (see FINDINGS)
dismissals, summarise, bat_card, ikey, BIG3 = ns["dismissals"], ns["summarise"], ns["bat_card"], ns["ikey"], ns["BIG3"]
LOG, R = [], {}


def say(*a):
    s = " ".join(str(x) for x in a); print(s); LOG.append(s)


def rank_of(df, col, asc=False, team="India"):
    x = df.dropna(subset=[col]).sort_values(col, ascending=asc).team.tolist()
    return (x.index(team) + 1 if team in x else None, len(x))


# ------------------------------------------------ 3. momentum drop without controlled chase finishes
def tag_controlled(rows):
    for r in rows:
        r["controlled"] = False
        if r["inn"] != 2:
            continue
        m = info.loc[(r["match_id"], 2)]
        score = int(r["score_at"].split("/")[0])
        # legal balls bowled at dismissal: from the over string "o.b"
        o, b = r["over"].split(".")
        lb = int(o) * 6 + int(b)
        need = int(m.target_runs) - score
        left = 300 - lb
        r["need"], r["rrr"] = need, round(need / left * 6, 2) if left else None
        r["controlled"] = need < 30 or (r["rrr"] is not None and r["rrr"] < 5.0)
    return rows


say("=" * 20, "3. MOMENTUM DROP, controlled chase finishes removed")
ind = I[I.bat == "India"]
c1 = tag_controlled(sum((dismissals(k, players=set(BIG3)) for k in ikey(ind)), []))
exc = [r for r in c1 if r["controlled"]]
say(f"Excluded {len(exc)} of {len(c1)} India big-3 dismissals:")
say(pd.DataFrame([dict(date=r["date"], v=r["opponent"], batter=r["batter"], score=f'{r["runs"]} ({r["balls"]})',
                       at=r["score_at"], over=r["over"], need=r["need"], rrr=r["rrr"], drop=r["drop"]) for r in exc]).to_string(index=False))
keep = [r for r in c1 if not r["controlled"]]


def side(old, new, keyname):
    o = {x["key"]: x for x in old}; n = {x["key"]: x for x in new}
    rows = []
    for k in o:
        rows.append({keyname: k, "old n": o[k]["n"], "old drop%": o[k]["drop_pct"],
                     "new n": n.get(k, {}).get("n", 0), "new drop%": n.get(k, {}).get("drop_pct"),
                     "new rr before->after": f'{n[k]["rr_before"]}->{n[k]["rr_after"]}' if k in n else "-",
                     "new wk next30": n.get(k, {}).get("wkts_next30"), "small": n.get(k, {}).get("n", 0) < 5})
    return rows


pp = side(summarise(c1, "batter") + summarise(c1, None), summarise(keep, "batter") + summarise(keep, None), "player")
st = side(summarise(c1, "stage"), summarise(keep, "stage"), "stage")
gp = side(summarise(c1, "group"), summarise(keep, "group"), "group")
for lab, t in [("per player", pp), ("per stage", st), ("per group", gp)]:
    say(f"\nIndia big 3, {lab}:\n" + pd.DataFrame(t).to_string(index=False))
comp = []
for t in TEAMS:
    rows = tag_controlled(sum((dismissals(k, positions=3) for k in ikey(I[I.bat == t])), []))
    kept = [r for r in rows if not r["controlled"]]
    row = dict(team=t, old_n=len(rows), old_pct=round(np.mean([r["drop"] for r in rows]) * 100, 1),
               new_n=len(kept), new_pct=round(np.mean([r["drop"] for r in kept]) * 100, 1), excluded=len(rows) - len(kept))
    for s in range(1, 6):
        o = [r["drop"] for r in rows if r["stage"] == s]; n = [r["drop"] for r in kept if r["stage"] == s]
        row[f"S{s} old"] = round(np.mean(o) * 100, 1) if len(o) >= 5 else None
        row[f"S{s} new"] = round(np.mean(n) * 100, 1) if len(n) >= 5 else None
        row[f"S{s} n"] = len(n)
    comp.append(row)
C = pd.DataFrame(comp)
say("\nPositions 1-3, all teams, old v new (stage cells need 5+ dismissals):\n" + C.to_string(index=False))
cr = {c: (rank_of(C, f"{c} old", asc=True), rank_of(C, f"{c} new", asc=True)) for c in ["S1", "S2", "S3", "S4", "S5"]}
cr["all"] = (rank_of(C, "old_pct", asc=True), rank_of(C, "new_pct", asc=True))
say("India rank old -> new (1 = lowest drop %):", cr)
R["momentum"] = dict(excluded=[{k: r[k] for k in ("date", "opponent", "batter", "runs", "balls", "score_at", "over", "need", "rrr", "drop")} for r in exc],
                     per_player=pp, per_stage=st, per_group=gp, teams=comp, india_rank_old_new=cr)

# ------------------------------------------------ 2. fairer tail metrics
say("\n" + "=" * 20, "2. FAIRER TAIL METRICS")


def wkt_score(key, n):
    g = inn_groups[key]; h = g[g.wkts >= n]
    return int(h.score.iloc[0]) if len(h) else None


rows = []
for t in TEAMS:
    tail, low, after7 = [], [], []
    for k in ikey(I[I.bat == t]):
        card = bat_card(k)
        tl = [c for c in card if c["pos"] >= 8]; lm = [c for c in card if c["pos"] in (6, 7)]
        if sum(c["balls"] for c in tl) > 0:
            tail.append((sum(c["runs"] for c in tl), sum(c["balls"] for c in tl)))
        if sum(c["balls"] for c in lm) > 0:
            low.append((sum(c["runs"] for c in lm), sum(c["balls"] for c in lm)))
        s7 = wkt_score(k, 7)
        if s7 is not None:
            after7.append(int(info.loc[k].total) - s7)
    n_inn = int((I.bat == t).sum())
    tr = np.array(tail) if tail else np.zeros((0, 2)); lr = np.array(low) if low else np.zeros((0, 2))
    rows.append(dict(team=t, innings=n_inn, tail_batted=len(tail),
                     tail_runs_per_batted=round(tr[:, 0].mean(), 1), tail_per100=round(tr[:, 0].sum() / tr[:, 1].sum() * 100, 1),
                     tail_balls_per_batted=round(tr[:, 1].mean(), 1),
                     n_7down=len(after7), added_after_7th=round(np.mean(after7), 1) if after7 else None,
                     lm_batted=len(low), lm_runs_per_batted=round(lr[:, 0].mean(), 1), lm_SR=round(lr[:, 0].sum() / lr[:, 1].sum() * 100, 1)))
T = pd.DataFrame(rows)
say(T.to_string(index=False))
tr_ = {c: rank_of(T, c) for c in ["tail_runs_per_batted", "tail_per100", "tail_balls_per_batted", "added_after_7th", "lm_runs_per_batted", "lm_SR"]}
say("India rank (1 = highest):", tr_)
R["tail"] = dict(table=rows, india_rank=tr_)

# ------------------------------------------------ 4. last 10 overs, batting first, by wickets lost at 40
say("\n" + "=" * 20, "4. OVERS 41-50 BATTING FIRST, by wickets lost after 40 overs")
SPL = [("0-3 lost", 0, 3), ("4-5 lost", 4, 5), ("6+ lost", 6, 9)]
L = []
for t in TEAMS:
    for k in ikey(I[(I.bat == t) & (I.inn == 1)]):
        g = inn_groups[k]; pre = g[g.slot <= 240]
        if pre.legal.sum() < 240 or pre.wkts.iloc[-1] >= 10:
            continue
        w = g[g.slot >= 241]; lost = int(pre.wkts.iloc[-1])
        L.append(dict(team=t, match_id=k[0], date=info.loc[k].date, opp=info.loc[k].opp, lost40=lost,
                      split=next(s for s, a, b in SPL if a <= lost <= b), runs=int(w.runs.sum()), balls=int(w.legal.sum()),
                      wkts=int(w.out.ne("").sum()), dots=int(w.isdot.sum()), bnd=int(w.bnd.sum())))
L = pd.DataFrame(L)
sp = []
for (t, s), d in L.groupby(["team", "split"]):
    sp.append(dict(team=t, split=s, n=len(d), runs=round(d.runs.mean(), 1), rr=round(d.runs.sum() / d.balls.sum() * 6, 2),
                   wkts=round(d.wkts.mean(), 2), dot=round(d.dots.sum() / d.balls.sum() * 100, 1),
                   bnd=round(d.bnd.sum() / d.balls.sum() * 100, 1), small=len(d) < 3))
S = pd.DataFrame(sp)
extra, r4 = {}, {}
for s, _, _ in SPL:
    x = S[S.split == s].sort_values("rr", ascending=False)
    say(f"\n{s}:\n" + x.to_string(index=False))
    q = x[x.n >= 3]
    r4[s] = rank_of(q, "rr")
    best = q.iloc[0] if len(q) else None
    ii = L[(L.team == "India") & (L.split == s)]
    if best is not None and len(ii):
        add = (best.rr * ii.balls / 6 - ii.runs)
        extra[s] = dict(best=best.team, best_rr=best.rr, india_n=len(ii), india_rr=round(ii.runs.sum() / ii.balls.sum() * 6, 2),
                        extra_per_innings=round(add.mean(), 1))
say("\nIndia rank per split (teams with 3+ innings):", r4)
say("Extra runs per innings if India matched the best side's rate in the same split:", extra)
il = L[L.team == "India"]
tot_extra = sum(extra[s]["extra_per_innings"] * extra[s]["india_n"] for s in extra) / len(il)
say(f"Across all {len(il)} India batting-first innings: {tot_extra:.1f} extra runs per innings")
say("India's innings:\n" + il[["date", "opp", "lost40", "split", "runs", "balls", "wkts"]].to_string(index=False))
# India batters in overs 41-50, all India innings in scope (both batting first and chasing)
ib = B[(B.bat == "India") & (B.slot >= 241) & ~B.wides]
bb = ib.groupby("batter").agg(balls=("bat_runs", "size"), runs=("bat_runs", "sum"),
                              dots=("bat_runs", lambda x: int((x == 0).sum())),
                              bnd=("four", "sum"), six=("six", "sum")).reset_index()
bb["bnd"] = bb.bnd + bb.six
bb["SR"] = (bb.runs / bb.balls * 100).round(1); bb["dot%"] = (bb.dots / bb.balls * 100).round(1)
bb["bnd%"] = (bb.bnd / bb.balls * 100).round(1)
bb["batter"] = bb.batter.map(lambda p: BIG3.get(p, p))
bb = bb.sort_values("balls", ascending=False)[["batter", "runs", "balls", "SR", "dot%", "bnd%"]]
say("\nIndia batters in overs 41-50 (all innings in scope; dot = 0 off the bat):\n" + bb.to_string(index=False))
R["last10"] = dict(splits=sp, india_rank=r4, extra=extra, extra_all=round(tot_extra, 1),
                   india_innings=il.to_dict("records"), india_batters=bb.to_dict("records"))

json.dump(R, open(HERE / "output" / "refinements.json", "w"), indent=1, default=str)
(HERE / "output" / "refinements.txt").write_text("\n".join(LOG), encoding="utf-8")
