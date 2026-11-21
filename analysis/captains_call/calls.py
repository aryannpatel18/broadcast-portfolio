"""
Captain's Call, step 2 (after analysis.py): the data's call per over, the saving-overs check, agreement with the captain
and how the chosen over went v its expectation. EXPECTED VALUES ONLY: nothing says what another bowler would have done.

Saving overs, in plain words: before over 16, if the data's best option would leave the side's three best death bowlers
(by their death-overs record before the match) with fewer overs between them than there are death overs left, while
another option would not, the "keeping overs" call is the best option that doesn't. Death bowlers are ranked by runs per
ball plus the runs a wicket is worth at the death (measured from past matches: how many fewer runs sides scored in overs
16-20 for each extra wicket down at the start of over 16).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from packs.data import deliveries, player_names  # noqa: E402
from packs.display import full_name  # noqa: E402

O = HERE / "outputs"
MIN_PHASE = 60      # balls in this phase (previous 3 years) before a bowler can be the data's call (Aryan, 21 Nov)
MIN_GAP = 0.02      # a call is shown only if the expected gap is >= 2 win-chance points AND beyond its margin
X = pd.read_parquet(O / "options.parquet")
names = player_names()
nm = lambda p: full_name(names.get(p, p))
T20_MEN = ["t20i_m", "ipl", "bbl", "sa20", "cpl", "mlc", "ilt20"]
D = pd.concat([deliveries(c) for c in T20_MEN])
D = D[~D.is_super_over]

# runs a wicket is worth at the death: 1st innings, start of over 16, runs in overs 16-20 by wickets down (2019-22,
# before the scored period)
h = D[(D.innings == 1) & (D.date >= "2019-01-01") & (D.date < "2023-01-01")]
start16 = h[h.over == 16].drop_duplicates(["match_id"])[["match_id", "team_wkts_before"]]
death_runs = h[h.over >= 16].groupby("match_id").total_runs.sum()
s16 = start16.assign(runs=start16.match_id.map(death_runs)).dropna()
s16 = s16[s16.team_wkts_before.between(2, 7)]
WR = float(-np.polyfit(s16.team_wkts_before, s16.runs, 1)[0])
print(f"a wicket at the start of the death overs is worth {WR:.1f} runs over overs 16-20 ({len(s16)} innings, 2019-22)")

# each bowler's death record before the month, league-relative (as analysis.py): his death runs and wickets over the
# average for the competitions where he bowled them, scaled to the scored competition's death average
dd = D[D.over >= 16].copy()
dd["month"] = dd.date.values.astype("datetime64[M]")
COMP_OF = {}
for c in T20_MEN:
    for mid in deliveries(c).match_id.unique():
        COMP_OF[mid] = c
dd["comp"] = dd.match_id.map(COMP_OF)


def death_value(month, pids, tcomp):
    h = dd[(dd.month < month) & (dd.month >= month - np.timedelta64(36, "M"))]
    lg = h[h.is_legal].groupby("comp").agg(n=("is_legal", "size"), w=("is_bowler_wicket", "sum"))
    lg["rpb"] = h.groupby("comp").bowler_runs.sum() / lg.n
    lg["wpb"] = lg.w / lg.n
    x = h[h.bowler_id.isin(pids)].copy()
    x["er"] = np.where(x.is_legal, x.comp.map(lg.rpb), 0.0)
    x["ew"] = np.where(x.is_legal, x.comp.map(lg.wpb), 0.0)
    g = x.groupby("bowler_id").agg(r=("bowler_runs", "sum"), w=("is_bowler_wicket", "sum"), er=("er", "sum"), ew=("ew", "sum"), n=("is_legal", "sum"))
    tr, tw = lg.loc[tcomp, "rpb"], lg.loc[tcomp, "wpb"]
    out = {}
    for p in pids:
        if p in g.index and g.loc[p].n > 0:
            a = g.loc[p]
            mr, mw = a.er / a.n, a.ew / a.n
            rr = (a.r + 120 * mr) / (a.er + 120 * mr)
            rw = (a.w + 300 * mw) / (a.ew + 300 * mw)
        else:
            rr = rw = 1.0
        out[p] = -(6 * rr * tr) + 6 * rw * tw * WR    # higher = better death over, in runs
    return out


# --------------------------------------------------------------------------- calls
X["key"] = list(zip(X.comp, X.match_id, X.innings, X.over))
dec = []
dv_cache = {}
for key, g in X.groupby("key", sort=False):
    g = g.sort_values("exp_swing_bowl", ascending=False)
    allg = g
    act = g[g.is_actual]
    if act.empty:
        continue
    act = act.iloc[0]
    # ROLE RULES (Aryan, 21 Nov): 60+ balls in the phase, 25%+ of his balls in the phase, a known type that bowls 15%+ of
    # this over-number in this league. Others stay listed as options; never the call.
    eligible = g[g.role_ok]
    if eligible.empty:
        eligible = g.iloc[:0]
    best = eligible.iloc[0] if len(eligible) else act
    g = eligible if len(eligible) else g
    keep = best
    short_flag = False
    if best.over < 16:
        pool = json.loads(best.pool)
        done = json.loads(best.overs_done)
        mkey = (str(best.month)[:7], tuple(pool))
        if mkey not in dv_cache:
            dv_cache[mkey] = death_value(np.datetime64(best.month, "M"), pool, "ipl" if best.comp == "ipl" else "t20i_m")
        dv = dv_cache[mkey]
        top3 = sorted(pool, key=lambda p: -dv[p])[:3]
        before = sum(4 - done.get(p, 0) for p in top3)
        need = int(best.death_overs_after)

        def short(p):
            return before >= need and before - (1 if p in top3 else 0) < need
        if short(best.bowler):
            short_flag = True
            ok = g[[not short(p) for p in g.bowler]]
            if len(ok):
                keep = ok.iloc[0]
    gap = keep.exp_swing_bowl - act.exp_swing_bowl
    # a bowler outside the normal role who rates clearly better than the call: "unusual option worth considering"
    outside = allg[~allg.role_ok]
    unusual = None
    if len(outside) and len(eligible):
        u = outside.iloc[0]
        if u.exp_swing_bowl - keep.exp_swing_bowl >= MIN_GAP and u.exp_swing_bowl - keep.exp_swing_bowl > 1.96 * float(np.hypot(u.se_swing, keep.se_swing)):
            unusual = u
    margin = 1.96 * float(np.hypot(keep.se_swing, act.se_swing))
    if keep.bowler == act.bowler:
        verdict = "agree"
    elif gap >= MIN_GAP and gap > margin:
        verdict = "data's call"
    else:
        verdict = "close call"
    dec.append({"unusual": None if unusual is None else unusual.bowler, "unusual_exp": None if unusual is None else unusual.exp_swing_bowl,
                "keep_kind": keep.kind, "act_kind": act.kind, "act_role_ok": bool(act.role_ok), "act_share": act.phase_share,
                "act_type_share": act.type_share, "sit": best.sit, "q1": best.q1, "q2": best.q2,
                "verdict": verdict, "margin": margin, "no_eligible": len(eligible) == 0,
                "little_data": json.dumps(sorted(allg.loc[~allg.role_ok, "bowler"])),
                "actual_little_data": bool(act.phase_balls < MIN_PHASE),
                "keep_hand": f"{keep.hand1}; {keep.hand2}", "act_hand": f"{act.hand1}; {act.hand2}",
                "keep_hf": (keep.hf1 + keep.hf2) / 2, "act_hf": (act.hf1 + act.hf2) / 2,
                "comp": best.comp, "match_id": best.match_id, "date": best.date, "innings": best.innings, "over": best.over,
                "phase": best.phase, "bowl_team": best.bowl_team, "bat_team": best.bat_team, "s": best.s, "w": best.w,
                "b": best.b, "target": best.target, "n_options": len(g),
                "actual": act.bowler, "actual_exp": act.exp_swing_bowl, "actual_exp_runs": act.exp_runs, "actual_exp_wkts": act.exp_wkts,
                "call": best.bowler, "call_exp": best.exp_swing_bowl, "keep_call": keep.bowler, "keep_exp": keep.exp_swing_bowl,
                "saving_flag": short_flag, "agree": act.bowler == best.bowler, "agree_keep": act.bowler == keep.bowler,
                "gap": keep.exp_swing_bowl - act.exp_swing_bowl,
                "keep_rpb": keep.rpb, "keep_wpb": keep.wpb, "keep_n": keep.phase_balls, "keep_how": f"{keep.how1}; {keep.how2}",
                "keep_fr": keep.f_runs, "act_rpb": act.rpb, "act_wpb": act.wpb, "act_n": act.phase_balls, "act_fr": act.f_runs,
                "act_how": f"{act.how1}; {act.how2}", "striker": best.striker, "non_striker": best.non_striker})
C = pd.DataFrame(dec)

# actual over: runs, wickets and change in win chance (from Match Swingers' win-chance line)
WL = pd.read_parquet(ROOT / "analysis" / "match_swingers" / "outputs" / "winlines.parquet")
WL = WL[WL.comp.isin(["ipl", "t20i_m_full"])]
fb = WL.groupby(["comp", "match_id", "innings", "over"]).agg(p0=("p_bat1_before", "first"), p1=("p_bat1", "last")).reset_index()
fb["bat_swing"] = np.where(fb.innings == 1, fb.p1 - fb.p0, (1 - fb.p1) - (1 - fb.p0))
C = C.merge(fb[["comp", "match_id", "innings", "over", "bat_swing"]], on=["comp", "match_id", "innings", "over"], how="left")
C["actual_bowl_swing"] = -C.bat_swing
ov = pd.concat([deliveries("ipl"), deliveries("t20i_m")])
ov = ov[~ov.is_super_over].groupby(["match_id", "innings", "over"]).agg(runs=("total_runs", "sum"), wkts=("is_wicket", "sum")).reset_index()
C = C.merge(ov, on=["match_id", "innings", "over"], how="left")
C.to_parquet(O / "calls.parquet")

# --------------------------------------------------------------------------- summaries
LAB = {"ipl": "IPL", "t20i_m_full": "Men's T20Is between full members"}
summ = {"wicket_worth_runs_death": round(WR, 2), "comps": {}}
for comp, g in C.groupby("comp"):
    summ["comps"][comp] = {
        "label": LAB[comp], "matches": int(g.match_id.nunique()), "overs": int(len(g)),
        "agree_pct": round(100 * g.agree.mean(), 1), "agree_keep_pct": round(100 * g.agree_keep.mean(), 1),
        "verdicts": {k: round(100 * v, 1) for k, v in g.verdict.value_counts(normalize=True).items()},
        "no_eligible_pct": round(100 * g.no_eligible.mean(), 1),
        "near_pct": round(100 * (g.gap <= 0.005).mean(), 1),
        "saving_flag_pct": round(100 * g.saving_flag.mean(), 1),
        "unusual_pct": round(100 * g.unusual.notna().mean(), 1),
        "median_options": float(g.n_options.median()),
        "chosen_exp_pts": round(100 * g.actual_exp.mean(), 2), "chosen_actual_pts": round(100 * g.actual_bowl_swing.mean(), 2),
        "by_phase_agree_keep": {ph: round(100 * x.agree_keep.mean(), 1) for ph, x in g.groupby("phase")},
    }
team = C.groupby(["comp", "bowl_team"]).agg(overs=("agree", "size"), agree=("agree_keep", "mean"),
                                            datacall=("verdict", lambda s: (s == "data's call").mean()), near=("gap", lambda s: (s <= 0.005).mean()),
                                            gap=("gap", "mean"), exp=("actual_exp", "mean"), act=("actual_bowl_swing", "mean")).reset_index()
team = team[team.overs >= 100]
for c in ("agree", "near"):
    team[c] = (100 * team[c]).round(1)
for c in ("gap", "exp", "act"):
    team[c] = (100 * team[c]).round(2)
team.to_csv(O / "teams.csv", index=False)

# 10 biggest disagreements of 2026 (keeping-overs call v captain's choice)
big = C[(C.date >= "2026-01-01") & (C.verdict == "data's call")].sort_values("gap", ascending=False).head(10).copy()
PH = {"powerplay": "powerplay", "middle": "middle-overs", "death": "death"}


def reason(r):
    a, k = nm(r.actual), nm(r.keep_call)
    s = (f"{k}: {PH[r.phase]} {6 * r.keep_rpb:.1f} runs and {6 * r.keep_wpb:.2f} wickets an over ({int(r.keep_n)} balls); "
         f"{a}: {6 * r.act_rpb:.1f} and {6 * r.act_wpb:.2f} ({int(r.act_n)} balls)")
    if abs(r.keep_hf - 1) > 0.05 or abs(r.act_hf - 1) > 0.05:
        s += f". Batting hand: {k} x{r.keep_hf:.2f} runs v these batters' hands ({r.keep_hand}); {a} x{r.act_hf:.2f}"
    if abs(r.keep_fr - 1) > 0.08 or abs(r.act_fr - 1) > 0.08:
        s += f". These batters in this situation: x{r.keep_fr:.2f} runs v {k}, x{r.act_fr:.2f} v {a} (phase record, set or new, record v type, required rate)"
    return s


big["reason"] = big.apply(reason, axis=1)
big["text"] = big.apply(lambda r: (
    f"{r.date:%d %b %Y}, {r.bowl_team} bowling to {r.bat_team}, over {r.over} ({'chasing ' + str(int(r.target)) + ', ' if r.innings == 2 else ''}"
    f"{int(r.s)}/{int(r.w)}): captain chose {nm(r.actual)} (expected {100 * r.actual_exp:+.1f} pts for the bowling side), "
    f"data's call {nm(r.keep_call)} ({100 * r.keep_exp:+.1f} pts; gap {100 * r.gap:.1f} ± {100 * r.margin:.1f}). The over went {int(r.runs)} runs, {int(r.wkts)} wkt; "
    f"bowling side's win chance moved {100 * r.actual_bowl_swing:+.1f} pts."), axis=1)
big.to_csv(O / "biggest_2026.csv", index=False)
summ["biggest_2026"] = big[["comp", "text", "reason"]].to_dict("records")
(O / "summary.json").write_text(json.dumps(summ, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
print(json.dumps({k: v for k, v in summ["comps"].items()}, indent=1))
print(big[["text"]].to_string())
