"""
CAPTAIN'S CALL for /captains-call, from analysis/captains_call/outputs (run analysis.py and calls.py first).
Writes src/data/captains.json (summary, team table, match list, lead) and src/data/captains/<match_id>.json (every
over of one match, loaded on demand). EXPECTED VALUES ONLY: no output says what another bowler would have done.
"""
import json
import sys
from pathlib import Path

import pandas as pd

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.path.insert(0, str(ROOT))
from packs.data import matches, player_names, result_text  # noqa: E402

A = ROOT / "analysis" / "captains_call" / "outputs"
D = SITE / "src" / "data"
if not (A / "calls.parquet").exists():
    print("  captains: analysis outputs missing, skipped")
    raise SystemExit(0)
C = pd.read_parquet(A / "calls.parquet")
X = pd.read_parquet(A / "options.parquet")
summ = json.loads((A / "summary.json").read_text(encoding="utf-8"))
M = matches().set_index("match_id")
names = player_names()
nm = lambda p: names.get(p, p)
LAB = {"ipl": "IPL", "t20i_m_full": "Men's T20I"}
PH = {"powerplay": "powerplay", "middle": "middle-overs", "death": "death"}
MIN_PHASE = 60
pts = lambda v: round(100 * float(v), 1)


def reason(r):
    k, a = nm(r.keep_call), nm(r.actual)
    if r.keep_call == r.actual:
        return f"{k}: the best expected option ({PH[r.phase]} {6 * r.keep_rpb:.1f} runs and {6 * r.keep_wpb:.2f} wickets an over, {int(r.keep_n)} balls)."
    s = (f"{k}: {PH[r.phase]} {6 * r.keep_rpb:.1f} runs and {6 * r.keep_wpb:.2f} wickets an over ({int(r.keep_n)} balls); "
         f"{a}: {6 * r.act_rpb:.1f} and {6 * r.act_wpb:.2f} ({int(r.act_n)} balls{'' if r.act_role_ok else ', outside the usual role for this over'})")
    if abs(r.keep_hf - 1) > 0.05 or abs(r.act_hf - 1) > 0.05:
        s += f". Against these batters' hands: {k} x{r.keep_hf:.2f} runs, {a} x{r.act_hf:.2f}"
    if abs(r.keep_fr - 1) > 0.08 or abs(r.act_fr - 1) > 0.08:
        s += f". These batters in this situation ({r.sit}): x{r.keep_fr:.2f} runs v {k}, x{r.act_fr:.2f} v {a}"
    return s + "."


(D / "captains").mkdir(exist_ok=True)
for f in (D / "captains").glob("*.json"):
    f.unlink()
mlist = []
for (comp, mid), g in C.groupby(["comp", "match_id"]):
    m = M.loc[mid]
    opts = X[(X.comp == comp) & (X.match_id == mid)]
    overs = []
    for r in g.sort_values(["innings", "over"]).itertuples():
        o = opts[(opts.innings == r.innings) & (opts.over == r.over)].sort_values("exp_swing_bowl", ascending=False)
        overs.append({
            "inn": int(r.innings), "over": int(r.over), "phase": r.phase, "bowl": r.bowl_team, "bat": r.bat_team,
            "score": f"{int(r.s)}/{int(r.w)}", "need": None if r.innings == 1 else int(r.target - r.s), "balls": int(r.b),
            "actual": nm(r.actual), "actualExp": pts(r.actual_exp), "call": nm(r.keep_call), "callExp": pts(r.keep_exp),
            "verdict": r.verdict, "gap": pts(r.gap), "margin": pts(r.margin), "reason": reason(r),
            "runs": None if pd.isna(r.runs) else int(r.runs), "wkts": None if pd.isna(r.wkts) else int(r.wkts),
            "actualSwing": None if pd.isna(r.actual_bowl_swing) else pts(r.actual_bowl_swing),
            "unusual": None if r.unusual is None or pd.isna(r.unusual) else nm(r.unusual),
            "unusualExp": None if r.unusual_exp is None or pd.isna(r.unusual_exp) else pts(r.unusual_exp),
            "sit": r.sit,
            "options": [{"name": nm(p.bowler), "exp": pts(p.exp_swing_bowl), "outside": not bool(p.role_ok),
                         "chosen": bool(p.is_actual), "unusual": (not pd.isna(r.unusual)) and p.bowler == r.unusual} for p in o.itertuples()],
        })
    (D / "captains" / f"{mid}.json").write_text(json.dumps({"id": int(mid), "overs": overs}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    vc = g.verdict.value_counts()
    mlist.append({"id": int(mid), "comp": LAB[comp], "date": f"{m.date:%Y-%m-%d}", "teams": [m.team1, m.team2],
                  "series": m.event, "venue": m.venue, "result": result_text(m), "overs": len(g),
                  "dataCalls": int(vc.get("data's call", 0)), "agree": int(vc.get("agree", 0))})
mlist.sort(key=lambda x: (x["date"], x["id"]), reverse=True)

teams = []
for (comp, team), g in C.groupby(["comp", "bowl_team"]):
    if len(g) < 100:
        continue
    teams.append({"comp": LAB[comp], "team": team, "overs": len(g), "options": round(float(g.n_options.mean()), 1),
                  "agree": round(100 * float((g.verdict == "agree").mean()), 1),
                  "close": round(100 * float((g.verdict == "close call").mean()), 1),
                  "dataCall": round(100 * float((g.verdict == "data's call").mean()), 1),
                  "chosenExp": pts(g.actual_exp.mean()), "chosenActual": pts(g.actual_bowl_swing.mean())})
teams.sort(key=lambda x: (x["comp"], -x["agree"]))

# lead: the biggest "data's call" of 2026 (gap beyond its margin and 2+ points)
L = C[(C.date >= "2026-01-01") & (C.verdict == "data's call")].sort_values("gap", ascending=False).iloc[0]
lm = M.loc[L.match_id]
lead = {"id": int(L.match_id), "comp": LAB[L.comp], "date": f"{lm.date:%Y-%m-%d}", "teams": [lm.team1, lm.team2],
        "result": result_text(lm), "inn": int(L.innings), "over": int(L.over), "phase": L.phase, "bowl": L.bowl_team,
        "bat": L.bat_team, "score": f"{int(L.s)}/{int(L.w)}", "need": None if L.innings == 1 else int(L.target - L.s),
        "balls": int(L.b), "actual": nm(L.actual), "actualExp": pts(L.actual_exp), "call": nm(L.keep_call),
        "callExp": pts(L.keep_exp), "gap": pts(L.gap), "margin": pts(L.margin), "reason": reason(L),
        "runs": int(L.runs), "wkts": int(L.wkts), "actualSwing": pts(L.actual_bowl_swing)}
# storyline from the selection-bias check (analysis/captains_call/bias.py)
B = pd.read_csv(A / "bias.csv")
bias = []
for r in B[B.group.isin(["pace regular", "spinner"])].itertuples():
    bias.append({"comp": LAB[r.comp], "group": r.group, "overs": int(r.overs), "chaseOvers": int(round(r.overs * r.chase_share_pct / 100)),
                 "rrr": round(float(r.chase_rrr_median), 1), "under10": round(float(r.chase_rrr_under_10_pct)), "newBatter": round(float(r.new_batter_pct)),
                 "batQuality": round(float(r.bat_quality), 2)})
comps = {LAB[k]: {"overs": v["overs"], "matches": v["matches"], "verdicts": v["verdicts"], "byPhase": v["by_phase_agree_keep"],
                  "options": v["median_options"], "unusual": v.get("unusual_pct")} for k, v in summ["comps"].items()}
(D / "captains.json").write_text(json.dumps({"since": "2023", "comps": comps, "teams": teams, "matches": mlist, "lead": lead, "bias": bias,
                                             "wicketWorth": summ["wicket_worth_runs_death"]}, ensure_ascii=False), encoding="utf-8")
print(f"  captains.json: {len(mlist)} matches; lead {lead['call']} v {lead['actual']} ({lead['date']}), gap {lead['gap']}")
