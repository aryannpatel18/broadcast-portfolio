"""
CAPTAIN'S CALL: before every over, which available bowler did the data favour, and did the captain agree?
IPL and men's T20Is between full members, 2023-26. Analysis only (findings.md for Aryan's review).

NO HINDSIGHT: everything about a bowler or batter comes from matches played before the 1st of the match's month
(last 3 years); the state of the match is the score at the start of the over.

1. Options before an over: players in the bowling side's XI (match info) who have bowled at least MIN_BALLS legal balls
   in men's T20 in the data before the month, with overs left (< 4) and not the bowler of the previous over. The bowler
   who actually bowled the over is always an option (even with little history).
2. Expected over for each option, in plain words:
   - his runs per ball and wickets per ball in this phase (powerplay 1-6, middle 7-15, death 16-20), pulled toward his
     own overall record scaled to the phase when he has few balls there (runs: as if 120 such balls were added;
     wickets: 300). Not toward the phase average: that is made of bowlers captains picked for the phase (found 21 Nov:
     part-timers with a handful of death balls looked like death specialists);
   - adjusted for the two batters at the crease: each batter's record against this bowler if they have met for 30+
     balls, otherwise against his type (pace / spin, from bowler_types.csv), as a ratio to the average batter, pulled
     toward "average" when the sample is small (60 balls for runs, 120 for wickets); the two batters count equally;
   - six balls of that = expected runs and wickets for the over;
   - turned into the expected change in the batting side's win chance with the Match Swingers look-up (state at the
     start of the over -> state after the expected runs, for 0, 1 or 2 wickets weighted by their chance).
3. Data's call = the option with the best expected change for the bowling side. A second version keeps overs for
   later: if the call would leave the death overs (16-20) with fewer overs from the side's 3 best death bowlers than
   death overs remaining, the best option that doesn't is taken instead.
4. Compared with the captain's choice: agreement, and the chosen over's actual change in win chance v its expectation.
   EXPECTED VALUES ONLY: nothing here says what another bowler would actually have done.

    ../../data/.venv/Scripts/python analysis.py   -> outputs/overs.parquet, outputs/*.csv, outputs/summary.json
"""
import json
import sys
import time
from math import exp, factorial
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from packs.data import deliveries, info_players, player_names  # noqa: E402

# Reuse the Match Swingers look-up (same win chances everywhere on the site): its functions, not its main run.
_src = (ROOT / "analysis" / "match_swingers" / "analysis.py").read_text(encoding="utf-8")
_ns = {"__file__": str(ROOT / "analysis" / "match_swingers" / "analysis.py")}
exec(_src[:_src.index("# --------------------------------------------------------------------------- main")], _ns)
usable, balls_for, history_rows, lookup, FULL, M = _ns["usable"], _ns["balls"], _ns["history_rows"], _ns["lookup"], _ns["FULL"], _ns["M"]

OUT = HERE / "outputs"
OUT.mkdir(exist_ok=True)
SCORE_FROM = "2023-01-01"
MIN_BALLS = 120            # an XI player is a bowling option with at least this many T20 balls before the month
K_RUNS, K_WKTS = 120, 300  # shrink a bowler's phase rate toward the phase average
K_MR, K_MW = 60, 120       # shrink a batter's ratio toward 1
DIRECT_MIN = 30            # balls batter v this bowler before the head-to-head is used instead of v type
HIST_YEARS = 3
T20_MEN = ["t20i_m", "ipl", "bbl", "sa20", "cpl", "mlc", "ilt20"]   # bowler/batter records: all men's T20 (Hundred out)
COMPS = {"ipl": {"label": "IPL", "lookup_hist": ["ipl"], "window": 3, "raw": "ipl"},
         "t20i_m_full": {"label": "Men's T20Is between full members", "lookup_hist": ["t20i_m"], "window": 5, "raw": "t20i_m", "full": True}}
PHASE = lambda o: "powerplay" if o <= 6 else ("middle" if o <= 15 else "death")
names = player_names()
bt = pd.read_csv(ROOT / "data" / "bowler_types.csv")
_bk = pd.read_csv(ROOT / "data" / "bowler_kind.csv").dropna(subset=["kind"])
TYPE = dict(zip(_bk.player_id, _bk.kind))      # pace / spin for every bowler we can source (analysis/names/bowler_kind.py)
MIN_PHASE_SHARE = 0.25                          # a regular in the phase: 25%+ of his balls there (Aryan, 21 Nov)
MIN_TYPE_SHARE = 0.15                           # his type bowls 15%+ of this over-number in this league (Aryan, 21 Nov)
STYLE = dict(zip(bt.player_id, bt["style"]))
_bh = pd.read_csv(ROOT / "data" / "batting_hand.csv").dropna(subset=["hand"])
HAND = dict(zip(_bh.player_id, _bh.hand))       # batting hand from the hackathon players file (analysis/names/batting_hand.py)
SD_OVER = 5.6                                   # sd of runs in a last over (IPL + T20Is in the data)
K_HAND = 120                                    # shrink a bowler's left/right split toward "no difference"

t0 = time.time()
D = pd.concat([deliveries(c).assign(comp=c) for c in T20_MEN])
D = D[~D.is_super_over]
D["phase"] = D.over.map(PHASE)
D["month"] = D.date.values.astype("datetime64[M]")
D["btype"] = D.bowler_id.map(TYPE)
D["bhand"] = D.batter_id.map(HAND)
print(f"history loaded {len(D):,} balls in {time.time() - t0:.0f}s")


def records(month):
    """Bowler, batter and league records from men's T20 before `month`, last HIST_YEARS years.
    LEAGUE-RELATIVE (found 21 Nov: BBL death overs at 141/5 made a part-timer look like an IPL death bowler): every ball
    is compared with the average for its own competition and phase (bowlers) or competition and bowler type (batters);
    records are ratios to that, and are scaled to the scored competition's own averages when used."""
    h = D[(D.month < month) & (D.month >= month - np.timedelta64(12 * HIST_YEARS, "M"))].copy()
    lg = h[h.is_legal]
    cp = lg.groupby(["comp", "phase"]).agg(w=("is_bowler_wicket", "sum"), n=("is_legal", "size"))
    cp["rpb"] = h.groupby(["comp", "phase"]).bowler_runs.sum() / cp.n      # wides/no-balls included ([RULE 3])
    cp["wpb"] = cp.w / cp.n
    key = list(zip(h.comp, h.phase))
    h["er"] = np.where(h.is_legal, cp.rpb.reindex(key).to_numpy(), 0.0)
    h["ew"] = np.where(h.is_legal, cp.wpb.reindex(key).to_numpy(), 0.0)
    bw = h.groupby(["bowler_id", "phase"]).agg(r=("bowler_runs", "sum"), w=("is_bowler_wicket", "sum"), er=("er", "sum"),
                                               ew=("ew", "sum"), n=("is_legal", "sum"))
    btot = bw.groupby(level=0).n.sum()
    ball_all = bw.groupby(level=0)[["r", "w", "er", "ew", "n"]].sum()
    bf = h[h.ball_faced].copy()
    ct = bf.groupby(["comp", "btype"]).agg(r=("batter_runs", "mean"), w=("is_bowler_wicket", "mean"))
    k2 = list(zip(bf.comp, bf.btype))
    bf["ebr"] = ct.r.reindex(k2).to_numpy()
    bf["ebw"] = ct.w.reindex(k2).to_numpy()
    v_type = bf[bf.btype.notna()].groupby(["batter_id", "btype"]).agg(r=("batter_runs", "sum"), w=("is_bowler_wicket", "sum"),
                                                                       er=("ebr", "sum"), ew=("ebw", "sum"), n=("ball_faced", "size"))
    # pace / spin averages per league and phase (the prior for thin samples) and each type's share of each over
    lk = lg.dropna(subset=["btype"])
    cpt = lk.groupby(["comp", "phase", "btype"]).agg(w=("is_bowler_wicket", "sum"), n=("is_legal", "size"))
    cpt["rpb"] = h.dropna(subset=["btype"]).groupby(["comp", "phase", "btype"]).bowler_runs.sum() / cpt.n
    cpt["wpb"] = cpt.w / cpt.n
    tshare = lk.groupby(["comp", "over", "btype"]).size()
    tshare = tshare / tshare.groupby(level=[0, 1]).transform("sum")
    # each batter's runs and dismissals in this phase, league-relative
    cpb = bf.groupby(["comp", "phase"]).agg(r=("batter_runs", "mean"), w=("is_bowler_wicket", "mean"))
    k3 = list(zip(bf.comp, bf.phase))
    bf["eqr"], bf["eqw"] = cpb.r.reindex(k3).to_numpy(), cpb.w.reindex(k3).to_numpy()
    bq = bf.groupby(["batter_id", "phase"]).agg(r=("batter_runs", "sum"), w=("is_bowler_wicket", "sum"), er=("eqr", "sum"), ew=("eqw", "sum"), n=("ball_faced", "size"))
    ball_all_b = bf.groupby("batter_id").agg(r=("batter_runs", "sum"), w=("is_bowler_wicket", "sum"), er=("eqr", "sum"), ew=("eqw", "sum"), n=("ball_faced", "size"))
    hh = bf[bf.bhand.notna()]
    v_hand = hh.groupby(["bowler_id", "bhand"]).agg(r=("batter_runs", "sum"), w=("is_bowler_wicket", "sum"), n=("ball_faced", "size"))
    v_bowl = bf.groupby(["batter_id", "bowler_id"]).agg(r=("batter_runs", "sum"), w=("is_bowler_wicket", "sum"), n=("ball_faced", "size"))
    return {"cpt": cpt, "tshare": tshare, "bq": bq, "ball_all_b": ball_all_b, "cp": cp, "bw": bw, "btot": btot, "ball_all": ball_all, "v_hand": v_hand, "v_type": v_type, "v_bowl": v_bowl}


def _ratio(r, e, n, k, prior=1.0):
    """r / e (actual over the league-and-phase expectation), pulled toward `prior` as if k average balls were added."""
    m = e / n if n > 0 else 0.0
    if m <= 0:
        return prior
    return (r + k * m * prior) / (e + k * m)


def bowler_rates(R, pid, phase, tcomp):
    """His runs and wickets per ball in this phase for the scored competition `tcomp`: his phase record over the
    league-and-phase average where he bowled it (league-relative), pulled toward the average for HIS BOWLING TYPE IN THIS
    PHASE in `tcomp` (e.g. spin at the death in the IPL) when the sample is thin (Aryan, 21 Nov); times tcomp's phase
    average. Also returns his share of balls in this phase (a regular?) and his type."""
    tr, tw = R["cp"].loc[(tcomp, phase), "rpb"], R["cp"].loc[(tcomp, phase), "wpb"]
    k = TYPE.get(pid)
    if k is not None and (tcomp, phase, k) in R["cpt"].index:
        pr, pw = R["cpt"].loc[(tcomp, phase, k), "rpb"] / tr, R["cpt"].loc[(tcomp, phase, k), "wpb"] / tw
    else:
        pr = pw = 1.0
    try:
        x = R["bw"].loc[(pid, phase)]
        n = x.n
        ph_r, ph_w = _ratio(x.r, x.er, x.n, K_RUNS, pr), _ratio(x.w, x.ew, x.n, K_WKTS, pw)
    except KeyError:
        n, ph_r, ph_w = 0, pr, pw
    tot = R["btot"].get(pid, 0)
    share = (n / tot) if tot else 0.0
    return ph_r * tr, ph_w * tw, int(n), share, k


def batter_factor(R, batter, bowler):
    """(runs factor, wicket factor, how): batter's record v this bowler (30+ balls) or v his type, as a ratio to the
    average batter, shrunk toward 1."""
    try:
        x = R["v_bowl"].loc[(batter, bowler)]
        if x.n >= DIRECT_MIN:
            # ratio of his runs/ball v this bowler to this bowler's overall runs/ball, shrunk toward 1
            if bowler in R["ball_all"].index:
                a = R["ball_all"].loc[bowler]
                base_r, base_w = a.r / max(a.n, 1), a.w / max(a.n, 1)
            else:
                base_r, base_w = R["cp"].rpb.mean(), R["cp"].wpb.mean()
            fr = (x.r + K_MR * base_r) / (x.n + K_MR) / max(base_r, 1e-6)
            fw = (x.w + K_MW * base_w) / (x.n + K_MW) / max(base_w, 1e-6)
            return fr, fw, f"{int(x.n)} balls v this bowler"
    except KeyError:
        pass
    t = TYPE.get(bowler)
    if t is None:
        return 1.0, 1.0, "type unknown"
    try:
        x = R["v_type"].loc[(batter, t)]
    except KeyError:
        return 1.0, 1.0, f"no record v {t}"
    return _ratio(x.r, x.er, x.n, K_MR), _ratio(x.w, x.ew, x.n, K_MW), f"{int(x.n)} balls v {t}"


def batter_quality(R, batter, phase):
    """Batter's runs and dismissals per ball in this phase over the league-and-phase average (shrunk toward 1)."""
    try:
        x = R["bq"].loc[(batter, phase)]
    except KeyError:
        return 1.0, 1.0, 0
    return _ratio(x.r, x.er, x.n, K_MR * 2), _ratio(x.w, x.ew, x.n, K_MW * 2), int(x.n)


def batter_overall(R, batter):
    try:
        x = R["ball_all_b"].loc[batter]
    except KeyError:
        return 1.0, 1.0
    return _ratio(x.r, x.er, x.n, K_MR), _ratio(x.w, x.ew, x.n, K_MW)


def _situation_tables():
    """Set or new batter, and the match situation: multipliers measured from 2019-22 (before the scored period)."""
    h = D[(D.date >= "2019-01-01") & (D.date < "2023-01-01") & D.ball_faced].copy()
    h["faced"] = h.groupby(["match_id", "innings", "batter_id"]).cumcount()
    h["setb"] = pd.cut(h.faced, [-1, 5, 15, 30, 999], labels=["new (0-5)", "6-15", "16-30", "set (31+)"])
    ph = h.groupby("phase").agg(r=("batter_runs", "mean"), w=("is_bowler_wicket", "mean"))
    st = h.groupby(["phase", "setb"], observed=True).agg(r=("batter_runs", "mean"), w=("is_bowler_wicket", "mean"))
    st = st.div(ph, level="phase")
    c = h[h.innings == 2].copy()
    bl = (120 - c.legal_balls_before).clip(lower=1)
    c["rrr"] = pd.cut(6 * c.runs_required / bl, [-99, 6, 8, 10, 12, 999], labels=["<6", "6-8", "8-10", "10-12", "12+"])
    c["wih"] = pd.cut(10 - c.team_wkts_before, [-1, 3, 6, 10], labels=["1-3", "4-6", "7-10"])
    sit2 = c.groupby(["phase", "rrr", "wih"], observed=True).agg(r=("batter_runs", "mean"), w=("is_bowler_wicket", "mean"), n=("batter_runs", "size"))
    sit2[["r", "w"]] = sit2[["r", "w"]].div(ph, level="phase")
    f = h[h.innings == 1].copy()
    f["wih"] = pd.cut(10 - f.team_wkts_before, [-1, 3, 6, 10], labels=["1-3", "4-6", "7-10"])
    sit1 = f.groupby(["phase", "wih"], observed=True).agg(r=("batter_runs", "mean"), w=("is_bowler_wicket", "mean"), n=("batter_runs", "size"))
    sit1[["r", "w"]] = sit1[["r", "w"]].div(ph, level="phase")
    return st, sit1, sit2


SET_T, SIT1, SIT2 = _situation_tables()


def set_factor(phase, faced):
    b = "new (0-5)" if faced <= 5 else "6-15" if faced <= 15 else "16-30" if faced <= 30 else "set (31+)"
    x = SET_T.loc[(phase, b)]
    return float(x.r), float(x.w), b


def situation_factor(inn, phase, need, balls, wkts_down):
    wih = "1-3" if 10 - wkts_down <= 3 else "4-6" if 10 - wkts_down <= 6 else "7-10"
    if inn == 2:
        rrr = 6 * need / max(balls, 1)
        rb = "<6" if rrr < 6 else "6-8" if rrr < 8 else "8-10" if rrr < 10 else "10-12" if rrr < 12 else "12+"
        key, T, lab = (phase, rb, wih), SIT2, f"required {rrr:.1f} an over, {10 - wkts_down} wickets in hand"
    else:
        key, T, lab = (phase, wih), SIT1, f"{10 - wkts_down} wickets in hand"
    if key in T.index and T.loc[key, "n"] >= 300:
        return float(np.clip(T.loc[key, "r"], 0.6, 1.6)), float(np.clip(T.loc[key, "w"], 0.6, 1.8)), lab
    return 1.0, 1.0, lab


def hand_factor(R, batter, bowler):
    """Bowler's record against this batter's hand (left / right), relative to his record against everyone, shrunk
    toward 1 with K_HAND balls. Unknown hand -> 1."""
    h = HAND.get(batter)
    if h is None:
        return 1.0, 1.0, "hand unknown"
    try:
        x = R["v_hand"].loc[(bowler, h)]
        both = R["v_hand"].loc[bowler]
    except KeyError:
        return 1.0, 1.0, f"{'left' if h == 'L' else 'right'}-hander; bowler no split"
    base_r = both.r.sum() / max(both.n.sum(), 1)
    base_w = both.w.sum() / max(both.n.sum(), 1)
    fr = (x.r + K_HAND * base_r) / (x.n + K_HAND) / max(base_r, 1e-6)
    fw = (x.w + K_HAND * base_w) / (x.n + K_HAND) / max(base_w, 1e-6)
    return fr, fw, f"{'left' if h == 'L' else 'right'}-hander ({int(x.n)} balls v that hand)"


def pois(k, lam):
    return exp(-lam) * lam ** k / factorial(k)


# --------------------------------------------------------------------------- build decisions
rows, queries = [], []
for comp, cfg in COMPS.items():
    m = usable(M[M.comp == cfg["raw"]])
    if cfg.get("full"):
        m = m[m.team1.isin(FULL) & m.team2.isin(FULL)]
    m = m[m.date >= SCORE_FROM].sort_values("date")
    dd = deliveries(cfg["raw"])
    dd = dd[dd.match_id.isin(m.match_id) & ~dd.is_super_over & dd.innings.isin([1, 2])]
    info = m.set_index("match_id")
    cache = {}
    for mid, g in dd.groupby("match_id", sort=False):
        month = np.datetime64(info.loc[mid, "date"], "M")
        if month not in cache:
            cache = {month: records(month)}
        R = cache[month]
        xi = info_players(cfg["raw"], mid)
        target = info.loc[mid, "target_runs"]
        for inn, gi in g.groupby("innings"):
            bowl_team = gi.bowling_team.iloc[0]
            pool = [pid for _, pid in xi.get(bowl_team, []) if R["btot"].get(pid, 0) >= MIN_BALLS]
            overs_done, prev, faced = {}, None, {}
            for ov, go in gi.groupby("over"):
                first = go.iloc[0]
                actual = first.bowler_id
                s, w, b = int(first.team_runs_before), int(first.team_wkts_before), 120 - int(first.legal_balls_before)
                options = [p for p in set(pool) | {actual} if overs_done.get(p, 0) < 4 and p != prev]
                ph = PHASE(ov)
                # match situation (same for every option): set/new batters, their phase quality, required rate, wickets
                q1, q2 = batter_quality(R, first.batter_id, ph), batter_quality(R, first.non_striker_id, ph)
                o1, o2 = batter_overall(R, first.batter_id), batter_overall(R, first.non_striker_id)
                s1, s2 = set_factor(ph, faced.get(first.batter_id, 0)), set_factor(ph, faced.get(first.non_striker_id, 0))
                sit = situation_factor(inn, ph, (target - s) if inn == 2 else 0, b, w)
                ts = R["tshare"]
                for p in options:
                    rpb, wpb, n_ph, share, kind = bowler_rates(R, p, ph, cfg["raw"])
                    f1 = batter_factor(R, first.batter_id, p)
                    f2 = batter_factor(R, first.non_striker_id, p)
                    h1 = hand_factor(R, first.batter_id, p)
                    h2 = hand_factor(R, first.non_striker_id, p)
                    # batter: phase quality x (his record v this type or bowler / his overall record) x hand x set or new
                    t1r, t2r = f1[0] / max(o1[0], 1e-6), f2[0] / max(o2[0], 1e-6)
                    t1w, t2w = f1[1] / max(o1[1], 1e-6), f2[1] / max(o2[1], 1e-6)
                    fr = (q1[0] * t1r * h1[0] * s1[0] + q2[0] * t2r * h2[0] * s2[0]) / 2 * sit[0]
                    fw = (q1[1] * t1w * h1[1] * s1[1] + q2[1] * t2w * h2[1] * s2[1]) / 2 * sit[1]
                    exp_r, exp_w = 6 * rpb * fr, 6 * wpb * fw
                    tsh = float(ts.get((cfg["raw"], ov, kind), 0.0)) if kind else 0.0
                    rows.append({"comp": comp, "match_id": mid, "date": info.loc[mid, "date"], "innings": inn, "over": ov,
                                 "phase": ph, "bowl_team": bowl_team, "bat_team": first.batting_team, "s": s, "w": w, "b": b,
                                 "target": target, "bowler": p, "actual": actual, "is_actual": p == actual,
                                 "exp_runs": exp_r, "exp_wkts": exp_w, "phase_balls": n_ph, "rpb": rpb, "wpb": wpb,
                                 "f_runs": fr, "f_wkts": fw, "how1": f1[2], "how2": f2[2], "hand1": h1[2], "hand2": h2[2],
                                 "hf1": h1[0], "hf2": h2[0], "kind": kind, "phase_share": share, "type_share": tsh,
                                 "role_ok": bool(n_ph >= 60 and share >= MIN_PHASE_SHARE and kind is not None and tsh >= MIN_TYPE_SHARE),
                                 "q1": q1[0], "q2": q2[0], "set1": s1[2], "set2": s2[2], "sit": sit[2], "sit_r": sit[0],
                                 "striker": first.batter_id, "non_striker": first.non_striker_id,
                                 "death_overs_after": sum(1 for o in range(ov + 1, 21) if o >= 16),
                                 "overs_done": json.dumps(overs_done), "pool": json.dumps(sorted(set(pool) | {actual}))})
                # actual over outcome; balls faced so far by each batter
                for bid in go.loc[go.ball_faced, "batter_id"]:
                    faced[bid] = faced.get(bid, 0) + 1
                overs_done[actual] = overs_done.get(actual, 0) + 1
                prev = actual
    print(f"  {cfg['label']}: {m.match_id.nunique()} matches, {len(rows):,} option rows so far ({time.time() - t0:.0f}s)")

X = pd.DataFrame(rows)
X["month"] = pd.to_datetime(X.date).values.astype("datetime64[M]")


# --------------------------------------------------------------------------- expected change in win chance
def states(x, k):
    """State after the expected over with k wickets (runs rounded down/up, weighted), batting side's view."""
    b1 = x.b - 6
    w1 = np.minimum(x.w + k, 10)
    lo, frac = np.floor(x.exp_runs), x.exp_runs - np.floor(x.exp_runs)
    return b1, w1, lo, frac


evals = []
for comp, cfg in COMPS.items():
    hm = usable(M[M.comp.isin(cfg["lookup_hist"])])
    if cfg.get("full"):
        hm = hm[hm.team1.isin(FULL) & hm.team2.isin(FULL)]
    hist = history_rows(balls_for(cfg["lookup_hist"], hm), hm)
    x = X[X.comp == comp]
    day = pd.to_datetime(x.date).values.astype("datetime64[D]").astype(np.int64)
    q = []
    # before the over
    q.append(pd.DataFrame({"inn": x.innings, "b": x.b, "r": np.where(x.innings == 1, x.s, x.target - x.s), "w": x.w, "day": day}))
    for k in (0, 1, 2):
        b1, w1, lo, _ = states(x, k)
        for add in (0, 1):
            runs = x.s + lo + add
            q.append(pd.DataFrame({"inn": x.innings, "b": np.maximum(b1, 1), "r": np.where(x.innings == 1, runs, x.target - runs),
                                   "w": np.minimum(w1, 9), "day": day}))
    # last over of the 1st innings ends it: the chase starts at target = score + 1, 120 balls, no wickets
    last1 = (x.innings == 1) & (x.b == 6)
    for add in (0, 1, 2):
        runs = x.s + np.floor(x.exp_runs) + add
        q.append(pd.DataFrame({"inn": 2, "b": 120, "r": runs + 1, "w": 0, "day": day})[last1.to_numpy()])
    qq = pd.concat(q)
    qq = qq[(qq.r > 0) | (qq.inn == 1)].astype(np.int64).drop_duplicates()
    lu = lookup(hist, qq, cfg["window"], 25, cfg.get("half_life")).set_index(["inn", "b", "r", "w", "day"]).p
    print(f"  look-up {cfg['label']}: {len(qq):,} states ({time.time() - t0:.0f}s)")

    def wp(inn, b, r, w, d):
        """batting side's win chance; terminal states handled by rule, 1st-innings end -> chase start not modelled:
        the 20th over of the 1st innings uses the state with 1 ball left (small approximation, noted)."""
        out = np.empty(len(inn))
        for i, key in enumerate(zip(*(np.asarray(v).astype(np.int64) for v in (inn, b, r, w, d)))):
            if key[0] == 2 and key[2] <= 0:
                out[i] = 1.0
            elif key[3] >= 10:
                out[i] = 0.0 if key[0] == 2 else np.nan
            else:
                out[i] = lu.get(key, np.nan)
        return out

    inn, b0, w0 = x.innings.to_numpy(), x.b.to_numpy(), x.w.to_numpy()
    r0 = np.where(inn == 1, x.s, x.target - x.s)
    p0 = wp(inn, b0, r0, w0, day)
    pe = np.zeros(len(x))
    lam = x.exp_wkts.to_numpy()
    wsum = np.zeros(len(x))
    for k in (0, 1, 2):
        b1, w1, lo, frac = states(x, k)
        pk = np.array([pois(k, l) for l in lam]) if k < 2 else 1 - np.array([pois(0, l) + pois(1, l) for l in lam])
        vals = 0
        for add, wt in ((0, 1 - frac), (1, frac)):
            runs = x.s + lo + add
            rr = np.where(inn == 1, runs, x.target - runs)
            v = wp(inn, np.maximum(b1, 1).to_numpy(), rr.astype(int), np.minimum(w1, 9).to_numpy(), day)
            vals = vals + np.nan_to_num(v, nan=np.nan) * wt.to_numpy()
        pe += pk * vals
        wsum += pk
    # sensitivity, for the error margin: change in win chance per extra run, and for a wicket, around the expectation
    b1, w1, lo, frac = states(x, 0)
    runs_lo = x.s + lo
    pA = wp(inn, np.maximum(b1, 1).to_numpy(), np.where(inn == 1, runs_lo, x.target - runs_lo).astype(int), np.minimum(w1, 9).to_numpy(), day)
    pB = wp(inn, np.maximum(b1, 1).to_numpy(), np.where(inn == 1, runs_lo + 1, x.target - runs_lo - 1).astype(int), np.minimum(w1, 9).to_numpy(), day)
    b1w, w1w, _, _ = states(x, 1)
    pW = wp(inn, np.maximum(b1w, 1).to_numpy(), np.where(inn == 1, runs_lo, x.target - runs_lo).astype(int), np.minimum(w1w, 9).to_numpy(), day)
    pafter = pe / wsum
    per_run, per_wkt = pB - pA, pW - pA
    # LAST OVER (found 21 Nov: valuing it at "1 ball left" made last-over gaps far too big)
    # chase: the batting side wins if the over goes for at least the runs needed; over runs spread around the expected
    # runs with the spread of real last overs (sd SD_OVER, IPL + T20Is); wickets in the last over are not modelled.
    erf = np.vectorize(__import__("math").erf)
    last2 = ((x.innings == 2) & (x.b == 6)).to_numpy()
    need = (x.target - x.s).to_numpy()
    z = (need - 0.5 - x.exp_runs.to_numpy()) / SD_OVER
    p_win = 0.5 * (1 - erf(z / np.sqrt(2)))
    dens = np.exp(-z ** 2 / 2) / np.sqrt(2 * np.pi) / SD_OVER
    pafter = np.where(last2, p_win, pafter)
    per_run = np.where(last2, dens, per_run)
    per_wkt = np.where(last2, 0.0, per_wkt)
    # 1st innings: side batting first's chance = 1 - the chase's starting chance (interpolated between runs)
    l1 = last1.to_numpy()
    lo = np.floor(x.exp_runs.to_numpy())
    fr = x.exp_runs.to_numpy() - lo
    c0 = wp(np.full(len(x), 2), np.full(len(x), 120), (x.s.to_numpy() + lo + 1).astype(int), np.zeros(len(x)), day)
    c1 = wp(np.full(len(x), 2), np.full(len(x), 120), (x.s.to_numpy() + lo + 2).astype(int), np.zeros(len(x)), day)
    pafter = np.where(l1, 1 - (c0 * (1 - fr) + c1 * fr), pafter)
    per_run = np.where(l1, -(c1 - c0), per_run)
    per_wkt = np.where(l1, 0.0, per_wkt)
    x = x.assign(p_before=p0, p_after_exp=pafter, per_run=per_run, per_wkt=per_wkt)
    x["exp_swing_bowl"] = -(x.p_after_exp - x.p_before)   # bowling side's expected gain (win-chance points / 100)
    # standard error of the expected over: uncertainty in his runs/ball and wickets/ball (binomial-style, with the
    # shrinkage balls counted), times how much a run and a wicket move the win chance here
    n_eff = x.phase_balls + K_RUNS
    se_r = 6 * 1.67 / np.sqrt(n_eff) * x.f_runs         # sd of runs per ball = 1.67 (IPL legal balls)
    se_w = 6 * np.sqrt(x.wpb * (1 - x.wpb) / (x.phase_balls + K_WKTS)) * x.f_wkts
    x["se_swing"] = np.sqrt((se_r * x.per_run.abs()) ** 2 + (se_w * x.per_wkt.abs()) ** 2)
    evals.append(x)
X = pd.concat(evals)
X = X[X.exp_swing_bowl.notna()]
X.to_parquet(OUT / "options.parquet")
print(f"options with expected values: {len(X):,} ({time.time() - t0:.0f}s)")
