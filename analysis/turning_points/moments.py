"""
TURNING POINTS v2 (Aryan, 27 Nov 2026): a turning point is a cricket moment, with time left, that changed where the match
was heading and stayed changed. A last-ball finish decides a match, it doesn't turn it.

Input: analysis/match_swingers/outputs/winlines.parquet (win chance before/after every ball, same look-up as Match
Swingers) + data/processed deliveries (what happened on each ball). Scope: IPL, WPL, full-member T20Is, 2023-26.

1. Candidates are moments: a wicket (one ball); a big over (15+ runs); a tight over (<= 4 runs, complete over of 6 legal
   balls); a boundary cluster (2+ fours/sixes in an over, under 15 runs). Over moments run from the over's first ball to its last.
2. Open: the batting side's win chance before the moment is between 25% and 75%.
3. Time left: not in the last over of the first innings, nor the last 2 overs of the chase (scheduled overs; reduced
   chases use target_overs).
4. Lasting swing = average win chance over the next 12 legal balls after the moment (to the innings end if sooner; the
   moment's own end value if nothing follows) minus the chance before it. Batting side's view. Ranked by size; it must be 10+ points to count.
5. The finish: the biggest single ball in the chase's last 2 overs, when the match was still open (10-90%) entering them.
   Shown in its own box, never called the turning point.
7. THIN LOOK-UP (Aryan, 8 Dec 2026): first-innings moments are not scored when they start 8+ wickets down (few past
   matches reach that state, e.g. SRH 125/8 read 61% -> 0% with 24 balls left), or when either end reads under 2% or over
   98% (a side batting first with balls left is never settled).
6. No qualifying moment: "decided early" at the first ball after which the batting-first side's chance stays outside 10-90%.
Writes outputs/moments.csv (every qualifying moment), outputs/matches.csv (one row per match), findings.md.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).parent / "outputs"
OUT.mkdir(exist_ok=True)
SRC = {"ipl": "ipl", "wpl": "wpl", "t20i_m_full": "t20i_m", "t20i_w_full": "t20i_w", "t20i_m": "t20i_m", "t20i_w": "t20i_w", "bbl": "bbl", "wbbl": "wbbl"}
MAJOR = {"ipl", "wpl", "t20i_m_full", "t20i_w_full", "bbl", "wbbl"}
# BBL: the BBL-only look-up from the BBL preview (analysis/bbl_preview/swingers.py, 8-season window).
# WBBL: built the same way (wbbl_lookup.py). Both are read here when present.
EXTRA = {"bbl": ROOT / "analysis/bbl_preview/outputs/swingers", "wbbl": Path(__file__).parent / "outputs/wbbl"}
LO, HI, EARLY_LO, EARLY_HI, NEXT, MIN = 0.25, 0.75, 0.10, 0.90, 12, 0.10   # MIN: a moment must move the chance 10+ points to count

wl = pd.concat([pd.read_parquet(ROOT / "analysis/match_swingers/outputs/winlines.parquet")]
               + [pd.read_parquet(d / "winlines.parquet") for d in EXTRA.values() if (d / "winlines.parquet").exists()])
# BBL Power Surge: the two batting-powerplay overs per innings (Cricsheet JSON powerplays, processed/bbl_powerplays.csv)
_pp = pd.read_csv(ROOT / "data/processed/bbl_powerplays.csv")
_pp = _pp[_pp.type == "batting"]
SURGE = {(int(x.match_id), int(x.innings)): set(range(int(float(x["from"])) + 1, int(float(x.to)) + 2)) for _, x in _pp.iterrows()}


def phase(comp, mid, inn, over):
    """T20 phases 1-6 / 7-15 / 16-20. BBL and WBBL: powerplay 1-4, the Power Surge overs (BBL, from the powerplay records),
    middle, death 17-20. WBBL surge overs are not in our data, so WBBL has no surge phase (said on the page)."""
    if comp in ("bbl", "wbbl"):
        if over <= 4:
            return "powerplay"
        if comp == "bbl" and over in SURGE.get((int(mid), int(inn)), ()):
            return "power surge"
        return "death" if over >= 17 else "middle"
    return "powerplay" if over <= 6 else "middle" if over <= 15 else "death"


wl = wl[wl.comp.isin(SRC)]
# a full-member T20I is scored twice (full-member look-up and all-teams look-up): keep the full-member one
wl = wl[~(wl.comp.isin(["t20i_m", "t20i_w"]) & wl.match_id.isin(set(wl.match_id[wl.comp.isin(["t20i_m_full", "t20i_w_full"])])))]
M = pd.read_parquet(ROOT / "data/processed/matches.parquet").set_index("match_id")
COLS = ["match_id", "innings", "ball", "batter", "bowler", "batter_runs", "total_runs", "is_wicket", "wicket_type",
        "player_dismissed", "is_legal", "is_four", "is_six", "team_runs_before", "team_wkts_before", "balls_remaining",
        "runs_required", "batting_team", "bowling_team", "legal_balls_before"]
dl = pd.concat([pd.read_parquet(ROOT / f"data/processed/deliveries_{s}.parquet", columns=COLS + ["is_super_over"])
                for s in set(SRC.values())])
dl = dl[~dl.is_super_over & dl.match_id.isin(set(wl.match_id))].drop(columns="is_super_over").drop_duplicates(["match_id", "innings", "ball"])
X = wl.merge(dl, on=["match_id", "innings", "ball"], how="left", validate="one_to_one")
assert X.batter.notna().all(), "winline ball without a delivery row"
X["pb0"] = np.where(X.innings == 1, X.p_bat1_before, 1 - X.p_bat1_before)    # batting side, before the ball
X["pb1"] = np.where(X.innings == 1, X.p_bat1, 1 - X.p_bat1)                  # batting side, after the ball


def sched(mid, inn):
    m = M.loc[mid]
    if inn == 2 and pd.notna(m.target_overs):
        return float(m.target_overs)
    return float(m.overs) if pd.notna(m.overs) else 20.0


def lasting(g, end_pos):
    """Batting-side chance after the NEXT-th legal ball after row end_pos (innings end if sooner; the moment's own end if nothing follows)."""
    after = g.iloc[end_pos + 1:]
    leg = np.flatnonzero(after.is_legal.to_numpy())
    if not len(leg):
        return float(g.pb1.iloc[end_pos]), 0
    after = after.iloc[: leg[min(NEXT, len(leg)) - 1] + 1]
    return float(after.pb1.iloc[-1]), int(after.is_legal.sum())


moments, per_match = [], []
for (comp, mid), gm in X.groupby(["comp", "match_id"], sort=False):
    for inn, g in gm.groupby("innings", sort=True):
        g = g.reset_index(drop=True)
        so = sched(mid, inn)
        last_ok = so - (1 if inn == 1 else 2)            # moments must end in an over number <= last_ok
        cands = []
        for i, r in g[g.is_wicket.astype(bool) & ~g.wicket_type.isin(["retired hurt", "retired not out"])].iterrows():
            cands.append(("wicket", i, i))
        for ov, o in g.groupby("over"):
            idx = o.index
            runs, bnd = int(o.total_runs.sum()), int((o.is_four | o.is_six).sum())
            full = int(o.is_legal.sum()) >= 6
            if runs >= 15:
                cands.append(("big over", idx[0], idx[-1]))
            elif bnd >= 2:
                cands.append(("boundary cluster", idx[0], idx[-1]))
            if full and runs <= 4:
                cands.append(("tight over", idx[0], idx[-1]))
        for kind, a, b in cands:
            r0, r1 = g.iloc[a], g.iloc[b]
            if r1.over > last_ok or not (LO <= r0.pb0 <= HI):
                continue
            if inn == 1 and (int(r0.team_wkts_before) >= 8 or min(r0.pb0, r1.pb1) < 0.02 or max(r0.pb0, r1.pb1) > 0.98):
                continue                                  # rule 7: thin look-up
            swing = r1.pb1 - r0.pb0                       # the moment's OWN swing: just before -> just after
            if abs(swing) < MIN:
                continue
            avg, nleg = lasting(g, b)
            stood = avg - r0.pb0                          # lasting check: no more than half of it given back 12 legal balls later
            if np.sign(stood) != np.sign(swing) or abs(stood) < abs(swing) / 2:
                continue
            o = g.iloc[a:b + 1]
            top = o.groupby("batter").batter_runs.sum().sort_values(ascending=False)
            moments.append({
                "comp": comp, "match_id": mid, "innings": inn, "kind": kind, "over": int(r0.over),
                "ball": r0.ball, "ball_end": r1.ball, "batter": r0.batter if kind == "wicket" else top.index[0],
                "bowler": r0.bowler, "batting_team": r0.batting_team, "bowling_team": r0.bowling_team,
                "player_dismissed": r0.player_dismissed if kind == "wicket" else None,
                "wicket_type": r0.wicket_type if kind == "wicket" else None,
                "runs": int(o.total_runs.sum()), "wkts": int(o.is_wicket.sum()), "fours": int(o.is_four.sum()), "sixes": int(o.is_six.sum()),
                "s0": int(r0.team_runs_before), "w0": int(r0.team_wkts_before), "b0": int(round(so * 6 - r0.legal_balls_before)),
                "need": None if inn == 1 or pd.isna(r0.runs_required) else int(r0.runs_required),
                "p0": r0.pb0, "p_end": r1.pb1, "p_next": avg, "next_legal": nleg, "swing": swing, "lasting": stood,
                "phase": phase(comp, mid, inn, int(r1.over)) if kind != "wicket" else phase(comp, mid, inn, int(r0.over)), "major": comp in MAJOR,
                "pos0": int(gm.index.get_loc(g.index[0]) if False else 0), "row_a": a, "row_b": b,
            })
    # The finish and "decided early"
    c = gm[gm.innings == 2].reset_index(drop=True)
    fin = None
    if len(c):
        so = sched(mid, 2)
        z = c[c.over > so - 2]
        if len(z) and EARLY_LO <= z.pb0.iloc[0] <= EARLY_HI:
            k = (z.pb1 - z.pb0).abs().idxmax()
            fin = c.iloc[k]
    p = np.r_[gm.p_bat1_before.iloc[0], gm.p_bat1.to_numpy()]
    inside = (p >= EARLY_LO) & (p <= EARLY_HI)
    last_in = np.flatnonzero(inside)
    dec = None
    if len(last_in) and last_in[-1] < len(p) - 1:
        r = gm.iloc[last_in[-1]]          # the ball after which the chance left 10-90% for good
        dec = r
    per_match.append({"comp": comp, "match_id": mid, "bat1": gm.batting_team.iloc[0], "decided_inn": None if dec is None else int(dec.innings),
                      "decided_ball": None if dec is None else dec.ball,
                      "decided_bat": None if dec is None else dec.batting_team,
                      "decided_pb": None if dec is None else float(dec.pb1),
                      "decided_s": None if dec is None else int(dec.team_runs_before + dec.total_runs),
                      "decided_w": None if dec is None else int(dec.team_wkts_before + dec.is_wicket),
                      "fin_ball": None if fin is None else fin.ball, "fin_batter": None if fin is None else fin.batter,
                      "fin_bowler": None if fin is None else fin.bowler, "fin_bat": None if fin is None else fin.batting_team,
                      "fin_runs": None if fin is None else int(fin.batter_runs), "fin_total": None if fin is None else int(fin.total_runs),
                      "fin_wicket": None if fin is None else bool(fin.is_wicket),
                      "fin_dismissed": None if fin is None or not fin.is_wicket else fin.player_dismissed,
                      "fin_how": None if fin is None or not fin.is_wicket else fin.wicket_type,
                      "fin_s0": None if fin is None else int(fin.team_runs_before), "fin_w0": None if fin is None else int(fin.team_wkts_before),
                      "fin_need": None if fin is None or pd.isna(fin.runs_required) else int(fin.runs_required), "fin_b0": None if fin is None else int(fin.balls_remaining),
                      "fin_p0": None if fin is None else float(fin.pb0), "fin_p1": None if fin is None else float(fin.pb1)})

mo = pd.DataFrame(moments).drop(columns=["pos0"])
mo["abs"] = mo.swing.abs()
mo = mo.sort_values(["match_id", "abs"], ascending=[True, False])
mo["rank"] = mo.groupby("match_id").cumcount() + 1
mo.to_csv(OUT / "moments.csv", index=False)
pm = pd.DataFrame(per_match)
pm["has_turning"] = pm.match_id.isin(set(mo.match_id))
pm.to_csv(OUT / "matches.csv", index=False)

top = mo[mo["rank"] == 1].merge(M[["date"]].reset_index(), on="match_id")
y = top[(top.date.astype(str) >= "2026") & top.major].sort_values("abs", ascending=False)


def row(i, r):
    m = M.loc[r.match_id]
    what = f"{r.player_dismissed} out ({r.wicket_type}), b {r.bowler}" if r.kind == "wicket" else f"{r.kind}: {r.bowler}'s over {r.over}, {r.runs} runs"
    return (f"| {i} | {str(r.date)[:10]} | {r.comp} | {m.team1} v {m.team2} | inns {r.innings}, {r.phase}, ball {r.ball}: {what} | "
            f"{r.batting_team} {r.p0:.0%} -> {r.p_end:.0%} ({100 * r.swing:+.1f}) | {r.p_next:.0%} after {r.next_legal} legal |")


H = ["| # | Date | Comp | Match | Moment | Moment swing | 12 balls later |", "|---|---|---|---|---|---|---|"]
L = ["# Turning points v3: findings", "",
     f"- Matches scored: {len(pm)} ({int(pm.comp.isin(MAJOR).sum())} major); with a turning point: {int(pm.has_turning.sum())}; decided early: {int((~pm.has_turning).sum())}.",
     f"- Matches with a 'finish' box: {int(pm.fin_ball.notna().sum())}.",
     "- Turning point by kind: " + ", ".join(f"{k} {v}" for k, v in top.kind.value_counts().items()) + ".",
     "- By innings: " + ", ".join(f"{k} {v}" for k, v in top.innings.value_counts().sort_index().items()) + "; by phase: "
     + ", ".join(f"{k} {v}" for k, v in top.phase.value_counts().items()) + ".", "",
     "## Top 10 of 2026, major cricket (IPL, WPL indicative, full-member T20Is)", ""] + H
L += [row(i, r) for i, r in enumerate(y.head(10).itertuples(), 1)]
for c in ("bbl", "wbbl"):
    f = EXTRA[c] / "calibration.csv"
    if f.exists():
        cal = pd.read_csv(f)
        L += ["", f"## {c.upper()} look-up calibration (every ball since 2023; predicted v actual win rate)", "",
              "| Predicted | Actual | Balls | Matches |", "|---|---|---|---|"]
        L += [f"| {x.predicted:.0%} | {x.actual:.0%} | {x.balls} | {x.matches} |" for x in cal.itertuples()]
        L += [f"", f"Largest gap: {100 * (cal.actual - cal.predicted).abs().max():.1f} pts."]
    t = top[top.comp == c].sort_values("abs", ascending=False)
    L += ["", f"## {c.upper()} top 5 (all scored seasons)", ""] + H + [row(i, x) for i, x in enumerate(t.head(5).itertuples(), 1)]
for ph in ("powerplay", "power surge", "middle", "death"):
    L += ["", f"## Biggest {ph} turning point of 2026 (major)", ""] + H
    L += [row(1, r) for r in y[y.phase == ph].head(1).itertuples()]
(Path(__file__).parent / "findings.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
