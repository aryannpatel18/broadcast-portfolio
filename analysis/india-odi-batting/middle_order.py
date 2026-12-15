"""India's middle (4-5) and lower-middle (6-7) order in men's ODIs, 1 Jan 2025 - 12 Dec 2026.
Reuses analysis.py scope (no-result + reduced-overs innings out). Writes output/middle-order/part1..5.json + tables.txt.
Run with -I.

Definitions
- Position = order of first appearance in the innings. Batted = faced 1+ ball (wides not balls faced).
- Average = runs / times out (retired hurt / not out are not outs). Dot = ball faced with 0 off the bat.
- HANDOVER = the first delivery on which a position-4+ batter is at the crease (striker or non-striker),
  counted only when that happens after 60+ legal balls (top order batted 10+ overs). If #4 walked in before
  that, the innings has no handover ("early entry") and is counted separately.
- Before = the 30 legal balls before the handover delivery; after = the handover delivery and the next 59
  legal balls (60). Run rate = all runs per 6 legal balls. Momentum loss = after-rate 1.5+ below before-rate,
  or 2+ wickets in the 60 balls. Chases with required rate < 5.0 or < 30 needed at the handover are excluded.
"""
import json, runpy
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "output" / "middle-order"
OUT.mkdir(parents=True, exist_ok=True)
ns = runpy.run_path(str(HERE / "analysis.py"))
I, info, G, BIG3, excl_red = ns["I"], ns["info"], ns["inn_groups"], ns["BIG3"], ns["excl_red"]
I = I[I.date <= "2026-12-12"]
TEAMS = ["India", "Australia", "England", "South Africa", "New Zealand", "Pakistan", "Sri Lanka", "West Indies", "Bangladesh"]
NM = lambda p: BIG3.get(p, p)
LOG = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s); LOG.append(s)


def topgroup(r):
    return "TOP FIRES (150+)" if r >= 150 else ("TOP AVERAGE (60-149)" if r >= 60 else "TOP FAILS (<60)")


GROUPS = ["TOP FIRES (150+)", "TOP AVERAGE (60-149)", "TOP FAILS (<60)"]
BLOCKS = {"middle 4-5": (4, 5), "lower-middle 6-7": (6, 7), "block 4-7": (4, 7)}


def card(key):
    g = G[key]; order = json.loads(info.loc[key].order)
    outs = set(";".join(g.out[g.out != ""]).split(";")) - {""}
    rows = []
    for pos, p in enumerate(order, 1):
        f = g[(g.batter == p) & ~g.wides]
        rows.append(dict(pos=pos, player=p, runs=int(f.bat_runs.sum()), balls=len(f), out=p in outs,
                         dots=int((f.bat_runs == 0).sum()), bnd=int((f.four | f.six).sum())))
    return rows


def handover(key):
    g = G[key]; m = info.loc[key]; order = json.loads(m.order)
    later = set(order[3:])
    hit = g[g.batter.isin(later) | g.non_striker.isin(later)]
    if hit.empty:
        return dict(status="no #4 batted")
    h = hit.iloc[0]
    done = int(h.legal_n) - int(h.legal)  # legal balls completed before the handover delivery
    if done < 60:
        return dict(status="early entry", over=f"{done // 6}.{done % 6}", score=f"{int(h.score - h.runs)}/{int(h.wkts - (h.out != ''))}")
    s = int(h.slot)
    bef = g[(g.slot >= s - 30) & (g.slot <= s - 1)]
    aft = g[(g.slot >= s) & (g.slot <= s + 59)]
    sc = int(h.score - h.runs); wk = int(h.wkts - (h.out != ""))
    rb = bef.runs.sum() / bef.legal.sum() * 6
    ra = aft.runs.sum() / aft.legal.sum() * 6 if aft.legal.sum() else None
    w60 = int(aft.out.ne("").sum() + aft.out.str.count(";").sum())
    r = dict(status="handover", over=f"{done // 6}.{done % 6}", balls_done=done, score=f"{sc}/{wk}", in_bat=NM(order[3]),
             before_balls=int(bef.legal.sum()), before_runs=int(bef.runs.sum()), rr_before=round(rb, 2),
             after_balls=int(aft.legal.sum()), after_runs=int(aft.runs.sum()), rr_after=round(ra, 2) if ra is not None else None,
             wkts_after=w60)
    r["loss"] = bool((ra is not None and ra - rb <= -1.5) or w60 >= 2)
    r["controlled"] = False
    if key[1] == 2:
        need = int(m.target_runs) - sc; left = 300 - done
        r["need"], r["rrr"] = need, round(need / left * 6, 2)
        r["controlled"] = need < 30 or r["rrr"] < 5.0
    return r


rows = []
for t in TEAMS:
    for _, m in I[I.bat == t].iterrows():
        key = (m.match_id, m.inn)
        c = card(key)
        top = sum(x["runs"] for x in c if x["pos"] <= 3)
        r = dict(match_id=m.match_id, inn=m.inn, date=m.date, team=t, opp=m.opp, venue=m.venue,
                 batting="first" if m.inn == 1 else "second", total=int(m.total), wkts=int(m.wkts), won=bool(m.win),
                 result="won" if m.win else ("tied" if m.result == "tie" else "lost"), top3=top, group=topgroup(top),
                 tail=sum(x["runs"] for x in c if x["pos"] >= 8), card=c, ho=handover(key))
        for b, (lo, hi) in BLOCKS.items():
            sel = [x for x in c if lo <= x["pos"] <= hi]
            r[b] = dict(runs=sum(x["runs"] for x in sel), balls=sum(x["balls"] for x in sel), outs=sum(x["out"] for x in sel),
                        dots=sum(x["dots"] for x in sel), bnd=sum(x["bnd"] for x in sel), batted=any(x["balls"] > 0 for x in sel))
        r["top_balls"] = sum(x["balls"] for x in c if x["pos"] <= 3)
        rows.append(r)
D = rows


def blockstats(rs, b):
    bat = [r[b] for r in rs if r[b]["batted"]]
    if not bat:
        return dict(batted=0)
    R_ = sum(x["runs"] for x in bat); Bl = sum(x["balls"] for x in bat); O = sum(x["outs"] for x in bat)
    return dict(batted=len(bat), runs=R_, balls=Bl, outs=O, balls_per_dismissal=round(Bl / O, 1) if O else None, runs_per_inns=round(R_ / len(bat), 1), avg=round(R_ / O, 1) if O else None,
                SR=round(R_ / Bl * 100, 1), dot=round(sum(x["dots"] for x in bat) / Bl * 100, 1),
                bnd=round(sum(x["bnd"] for x in bat) / Bl * 100, 1))


# ============================================================ PART 1
say("=" * 20, "PART 1: top-order scenarios")
P1 = []
for t in TEAMS:
    for gname in GROUPS:
        rs = [r for r in D if r["team"] == t and r["group"] == gname]
        if not rs:
            P1.append(dict(team=t, group=gname, n=0)); continue
        row = dict(team=t, group=gname, n=len(rs), small=len(rs) < 5,
                   block_under50_pct=round(np.mean([r["block 4-7"]["runs"] < 50 for r in rs]) * 100, 1),
                   avg_total=round(np.mean([r["total"] for r in rs]), 1), win_pct=round(np.mean([r["won"] for r in rs]) * 100, 1))
        for b in BLOCKS:
            for k, v in blockstats(rs, b).items():
                row[f"{b} {k}"] = v
        P1.append(row)
P1d = pd.DataFrame(P1)
ranks1 = {}
for gname in GROUPS:
    x = P1d[(P1d.group == gname) & (P1d.n >= 3)]
    say(f"\n{gname}:\n" + x[["team", "n", "block 4-7 runs_per_inns", "block 4-7 avg", "block 4-7 SR", "block 4-7 dot", "block 4-7 bnd",
                            "middle 4-5 runs_per_inns", "middle 4-5 SR", "lower-middle 6-7 runs_per_inns", "lower-middle 6-7 SR",
                            "block_under50_pct", "avg_total", "win_pct"]].sort_values("block 4-7 runs_per_inns", ascending=False).to_string(index=False))
    rk = {}
    for c in ["block 4-7 runs_per_inns", "block 4-7 SR", "block 4-7 avg", "middle 4-5 runs_per_inns", "lower-middle 6-7 runs_per_inns"]:
        l = x.dropna(subset=[c]).sort_values(c, ascending=False).team.tolist()
        rk[c] = (l.index("India") + 1 if "India" in l else None, len(l))
    l = x.sort_values("block_under50_pct").team.tolist()
    rk["block_under50_pct (1 = fewest)"] = (l.index("India") + 1 if "India" in l else None, len(l))
    ranks1[gname] = rk
    say("India ranks (teams with 3+ innings):", rk)
json.dump(dict(table=P1, india_rank=ranks1), open(OUT / "part1.json", "w"), indent=1, default=str)

# ============================================================ PART 2
say("\n" + "=" * 20, "PART 2: the handover")
P2 = []
for t in TEAMS:
    rs = [r for r in D if r["team"] == t]
    for gname in ["ALL"] + GROUPS:
        g = rs if gname == "ALL" else [r for r in rs if r["group"] == gname]
        ho = [r["ho"] for r in g if r["ho"]["status"] == "handover"]
        kept = [h for h in ho if not h["controlled"]]
        P2.append(dict(team=t, group=gname, innings=len(g), early_entry=sum(r["ho"]["status"] == "early entry" for r in g),
                       handovers=len(ho), controlled_excluded=len(ho) - len(kept), n=len(kept),
                       loss=sum(h["loss"] for h in kept), loss_pct=round(np.mean([h["loss"] for h in kept]) * 100, 1) if kept else None,
                       rr_before=round(np.mean([h["rr_before"] for h in kept]), 2) if kept else None,
                       rr_after=round(np.mean([h["rr_after"] for h in kept if h["rr_after"] is not None]), 2) if kept else None,
                       wkts_after=round(np.mean([h["wkts_after"] for h in kept]), 2) if kept else None, small=len(kept) < 5))
    tb = sum(r["top_balls"] for r in rs); tr = sum(sum(x["runs"] for x in r["card"] if x["pos"] <= 3) for r in rs)
    bb = sum(r["block 4-7"]["balls"] for r in rs); br = sum(r["block 4-7"]["runs"] for r in rs)
    P2[-4].update(top3_rate=round(tr / tb * 6, 2), block_rate=round(br / bb * 6, 2), top3_SR=round(tr / tb * 100, 1), block_SR=round(br / bb * 100, 1))
P2d = pd.DataFrame(P2)
ranks2 = {}
for gname in ["ALL"] + GROUPS:
    x = P2d[P2d.group == gname]
    say(f"\n{gname}:\n" + x.drop(columns=["group"]).dropna(axis=1, how="all").sort_values("loss_pct").to_string(index=False))
    q = x[x.n >= 5].sort_values("loss_pct").team.tolist()
    ranks2[gname] = (q.index("India") + 1 if "India" in q else None, len(q))
say("India rank on momentum-loss % (1 = least loss; teams with 5+ handovers):", ranks2)
a = P2d[P2d.group == "ALL"][["team", "top3_rate", "block_rate", "top3_SR", "block_SR"]].assign(diff=lambda d: (d.block_rate - d.top3_rate).round(2))
say("\nRuns off the bat per 6 balls faced, top 3 v positions 4-7 (all innings):\n" + a.sort_values("block_rate", ascending=False).to_string(index=False))
json.dump(dict(table=P2, india_rank=ranks2, phase_rates=a.to_dict("records")), open(OUT / "part2.json", "w"), indent=1, default=str)

# ============================================================ PART 3
say("\n" + "=" * 20, "PART 3: India players at 4-7")
pl = {}
for r in [r for r in D if r["team"] == "India"]:
    for x in r["card"]:
        if 4 <= x["pos"] <= 7 and x["balls"] > 0:
            p = pl.setdefault(NM(x["player"]), dict(inns=[], ))
            p["inns"].append(dict(x, group=r["group"], date=r["date"], opp=r["opp"]))


def pstats(xs):
    R_ = sum(x["runs"] for x in xs); Bl = sum(x["balls"] for x in xs); O = sum(x["out"] for x in xs)
    return dict(inns=len(xs), runs=R_, avg=round(R_ / O, 1) if O else None, SR=round(R_ / Bl * 100, 1) if Bl else None,
                dot=round(sum(x["dots"] for x in xs) / Bl * 100, 1) if Bl else None,
                bnd=round(sum(x["bnd"] for x in xs) / Bl * 100, 1) if Bl else None,
                fifties=sum(x["runs"] >= 50 for x in xs), under15=sum(x["runs"] < 15 for x in xs))


P3 = []
for name, p in pl.items():
    xs = p["inns"]
    row = dict(player=name, positions=",".join(str(v) for v in sorted({x["pos"] for x in xs})), **pstats(xs), small=len(xs) < 5)
    for gname in GROUPS:
        g = [x for x in xs if x["group"] == gname]
        s = pstats(g) if g else {}
        row[gname] = f'{s["inns"]} inns, {s["runs"]} r, avg {s["avg"]}, SR {s["SR"]}' if g else "-"
        row["_" + gname] = s
    P3.append(row)
P3 = sorted(P3, key=lambda r: (-r["inns"], -r["runs"]))
say(pd.DataFrame(P3)[["player", "positions", "inns", "runs", "avg", "SR", "dot", "bnd", "fifties", "under15", "small"]].to_string(index=False))
say(pd.DataFrame(P3)[["player"] + GROUPS].to_string(index=False))
json.dump(P3, open(OUT / "part3.json", "w"), indent=1, default=str)


# ============================================================ PART 4 / 5 rows
def mrow(r):
    h = r["ho"]
    at47 = [f'{NM(x["player"])} {x["runs"]}{"" if x["out"] else "*"} ({x["balls"]}) at {x["pos"]}' for x in r["card"] if 4 <= x["pos"] <= 7]
    row = dict(match_id=r["match_id"], date=r["date"], opponent=r["opp"], venue=r["venue"], batting=r["batting"], result=r["result"],
               top3=r["top3"], block=r["block 4-7"]["runs"], block_balls=r["block 4-7"]["balls"], tail=r["tail"],
               total=f'{r["total"]}/{r["wkts"]}', group=r["group"], handover=h.get("status"),
               ho_at=f'{h.get("score")} after {h.get("over")} ov' if h.get("score") else "-",
               rr=f'{h.get("rr_before")} -> {h.get("rr_after")}' if h.get("status") == "handover" else "-",
               wkts60=h.get("wkts_after"), batters_4_7=at47)
    if h.get("status") != "handover":
        row["momentum_loss"] = "n/a (#4 in before over 10)" if h.get("status") == "early entry" else "n/a"
    elif h["controlled"]:
        row["momentum_loss"] = f'n/a (controlled chase: {h["need"]} needed at {h["rrr"]})'
    else:
        row["momentum_loss"] = "YES" if h["loss"] else "NO"
    row["caption"] = caption(r, row)
    return row


def caption(r, row):
    h = r["ho"]
    top = f'Top three made {r["top3"]}'
    best = max([x for x in r["card"] if 4 <= x["pos"] <= 7], key=lambda x: x["runs"], default=None)
    lead = f'{NM(best["player"])} top-scored in the middle with {best["runs"]} off {best["balls"]}' if best and best["runs"] else "nobody from 4-7 got going"
    if h.get("status") == "handover":
        mid = (f'{NM(json.loads(info.loc[(r["match_id"], r["inn"])].order)[3])} walked in at {h["score"]} after {h["over"]} overs; '
               f'the rate went from {h["rr_before"]} to {h["rr_after"]} an over with {h["wkts_after"]} wicket{"s" if h["wkts_after"] != 1 else ""} in the next 60 balls.')
    elif h.get("status") == "early entry":
        mid = f'The number 4 was in by {h["over"]} overs at {h["score"]}.'
    else:
        mid = "The top three batted through; the middle order barely batted."
    end = f'Positions 4-7 added {r["block 4-7"]["runs"]} off {r["block 4-7"]["balls"]}; India {"won" if r["won"] else "lost"} with {r["total"]}/{r["wkts"]}.'
    return [f"{top}. {mid}", f"{lead[0].upper() + lead[1:]}. {end}"]


IND = [r for r in D if r["team"] == "India"]
say("\n" + "=" * 20, "PART 4: India v South Africa and West Indies")
P4 = {}
ind_avg_block = np.mean([r["block 4-7"]["runs"] for r in IND])
ind_ho = [r["ho"] for r in IND if r["ho"].get("status") == "handover" and not r["ho"]["controlled"]]
for opp in ["South Africa", "West Indies"]:
    rs = sorted([r for r in IND if r["opp"] == opp], key=lambda r: r["date"])
    mr = [mrow(r) for r in rs]
    for x in mr:
        say(json.dumps({k: v for k, v in x.items() if k not in ("caption",)}, default=str))
        say("   " + " / ".join(x["caption"]))
    ho = [r["ho"] for r in rs if r["ho"].get("status") == "handover" and not r["ho"]["controlled"]]
    summ = dict(matches=len(rs), block_per_inns=round(np.mean([r["block 4-7"]["runs"] for r in rs]), 1),
                india_block_per_inns=round(ind_avg_block, 1), momentum_losses=sum(h["loss"] for h in ho), measurable=len(ho),
                india_loss_pct=round(np.mean([h["loss"] for h in ind_ho]) * 100, 1), india_measurable=len(ind_ho))
    say(f"SUMMARY v {opp}:", summ)
    P4[opp] = dict(matches=mr, summary=summ)
json.dump(P4, open(OUT / "part4.json", "w"), indent=1, default=str)

say("\n" + "=" * 20, "PART 5: India's defeats")


def verdict(r):
    tf = r["top3"] < 60
    mf = r["block 4-7"]["runs"] < 60 or (r["ho"].get("status") == "handover" and not r["ho"]["controlled"] and r["ho"]["loss"]
                                          and r["block 4-7"]["runs"] < 100)
    if tf and mf:
        return "mixed", f'top three {r["top3"]} and positions 4-7 {r["block 4-7"]["runs"]}: both failed'
    if tf:
        return "top-order failure", f'top three made {r["top3"]}; 4-7 added {r["block 4-7"]["runs"]}'
    if mf:
        return "middle-order failure", f'top three made {r["top3"]} but 4-7 added {r["block 4-7"]["runs"]} off {r["block 4-7"]["balls"]}' + \
            (f', momentum loss at the handover' if r["ho"].get("loss") else "")
    if r["batting"] == "first" and r["total"] >= 280:
        return "bowling/defence", f'{r["total"]} batting first (top three {r["top3"]}, 4-7 {r["block 4-7"]["runs"]}) was not defended'
    if r["batting"] == "first":
        return "mixed", f'{r["total"]}/{r["wkts"]} batting first, under 280, with neither top three ({r["top3"]}) nor 4-7 ({r["block 4-7"]["runs"]}) under 60'
    return "mixed", f'chasing: top three {r["top3"]}, 4-7 {r["block 4-7"]["runs"]}, fell short with {r["total"]}/{r["wkts"]}'


P5 = []
for r in sorted([r for r in IND if not r["won"]], key=lambda r: r["date"]):
    x = mrow(r); v, why = verdict(r); x.update(verdict=v, reason=why); P5.append(x)
    say(f'{x["date"]} v {x["opponent"]} ({x["batting"]}): {x["total"]}; top3 {x["top3"]}, 4-7 {x["block"]}, tail {x["tail"]}; '
        f'handover {x["ho_at"]} {x["rr"]} w60 {x["wkts60"]}; loss {x["momentum_loss"]} -> {v}: {why}')
cnt = pd.Series([x["verdict"] for x in P5]).value_counts().to_dict()
say("Verdict counts:", cnt)
json.dump(dict(defeats=P5, counts=cnt, rules=dict(
    top="top three under 60", middle="positions 4-7 under 60, or a momentum loss at the handover with 4-7 under 100",
    mixed="both, or a chase lost with neither", defence="batting first, 280+, neither failed")), open(OUT / "part5.json", "w"), indent=1, default=str)

# ============================================================ sanity
say("\n" + "=" * 20, "SANITY")
say("India innings in scope:", len(IND), "| per team:", {t: sum(r["team"] == t for r in D) for t in TEAMS})
say("Reduced-overs innings excluded for these 9 teams:")
say(excl_red[excl_red.bat.isin(TEAMS)][["date", "bat", "opp", "inn", "total", "wkts", "legal_balls", "target_overs"]].to_string(index=False))
for opp in ["South Africa", "West Indies"]:
    r = next(r for r in sorted(IND, key=lambda r: r["date"]) if r["opp"] == opp and r["ho"].get("status") == "handover"); dt = r["date"]
    g = G[(r["match_id"], r["inn"])]; h = r["ho"]; order = json.loads(info.loc[(r["match_id"], r["inn"])].order)
    hd = g[g.batter.isin(order[3:]) | g.non_striker.isin(order[3:])].iloc[0]
    s = int(hd.slot)
    say(f'\nWALK-THROUGH India v {opp}, {dt} (Cricsheet {r["match_id"]}), batting {r["batting"]}:')
    say(f'  batting order: ' + ", ".join(f"{i + 1} {NM(p)}" for i, p in enumerate(order)))
    say(f'  handover delivery: over {hd.over} (ball {int(hd.legal_n)} legal), {NM(order[3])} at the crease; score before it {h["score"]} after {h["over"]} overs')
    bef = g[(g.slot >= s - 30) & (g.slot <= s - 1)]; aft = g[(g.slot >= s) & (g.slot <= s + 59)]
    say(f'  before: legal balls {int(bef.legal_n.min())}-{int(bef.legal_n.max())}: {bef.runs.sum()} runs off {int(bef.legal.sum())} = {h["rr_before"]} rpo')
    say(f'  after:  legal balls {int(aft.legal_n.min())}-{int(aft.legal_n.max())}: {aft.runs.sum()} runs off {int(aft.legal.sum())} = {h["rr_after"]} rpo, '
        f'{h["wkts_after"]} wkts ({", ".join(NM(p) for p in aft.out[aft.out != ""])})')
    say(f'  score at end of after-window: {int(aft.score.iloc[-1])}/{int(aft.wkts.iloc[-1])} after {int(aft.legal_n.iloc[-1]) // 6}.{int(aft.legal_n.iloc[-1]) % 6} ov'
        f' -> momentum loss {h["loss"]}')
    ov = g.groupby("over").runs.sum()
    say("  runs per over: " + ", ".join(f"{o}:{v}" for o, v in ov.items()))
(OUT / "tables.txt").write_text("\n".join(LOG), encoding="utf-8")
