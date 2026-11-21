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
TYPE = dict(zip(bt.player_id, bt["type"]))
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
    hh = bf[bf.bhand.notna()]
    v_hand = hh.groupby(["bowler_id", "bhand"]).agg(r=("batter_runs", "sum"), w=("is_bowler_wicket", "sum"), n=("ball_faced", "size"))
    v_bowl = bf.groupby(["batter_id", "bowler_id"]).agg(r=("batter_runs", "sum"), w=("is_bowler_wicket", "sum"), n=("ball_faced", "size"))
    return {"cp": cp, "bw": bw, "btot": btot, "ball_all": ball_all, "v_hand": v_hand, "v_type": v_type, "v_bowl": v_bowl}


def _ratio(r, e, n, k, prior=1.0):
    """r / e (actual over the league-and-phase expectation), pulled toward `prior` as if k average balls were added."""
    m = e / n if n > 0 else 0.0
    if m <= 0:
        return prior
    return (r + k * m * prior) / (e + k * m)


def bowler_rates(R, pid, phase, tcomp):
    """His runs and wickets per ball in this phase for the scored competition `tcomp`:
    (his phase record / the league-and-phase average where he bowled), pulled toward his overall ratio when he has few
    balls in the phase, which is itself pulled toward 1 (average); times tcomp's own phase average."""
    tr, tw = R["cp"].loc[(tcomp, phase), "rpb"], R["cp"].loc[(tcomp, phase), "wpb"]
    if pid in R["ball_all"].index:
        a = R["ball_all"].loc[pid]
        all_r, all_w = _ratio(a.r, a.er, a.n, K_RUNS), _ratio(a.w, a.ew, a.n, K_WKTS)
    else:
        all_r = all_w = 1.0
    try:
        x = R["bw"].loc[(pid, phase)]
        n = x.n
        ph_r, ph_w = _ratio(x.r, x.er, x.n, K_RUNS, all_r), _ratio(x.w, x.ew, x.n, K_WKTS, all_w)
    except KeyError:
        n, ph_r, ph_w = 0, all_r, all_w
    return ph_r * tr, ph_w * tw, int(n)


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
            overs_done, prev = {}, None
            for ov, go in gi.groupby("over"):
                first = go.iloc[0]
                actual = first.bowler_id
                s, w, b = int(first.team_runs_before), int(first.team_wkts_before), 120 - int(first.legal_balls_before)
                options = [p for p in set(pool) | {actual} if overs_done.get(p, 0) < 4 and p != prev]
                ph = PHASE(ov)
                for p in options:
                    rpb, wpb, n_ph = bowler_rates(R, p, ph, cfg["raw"])
                    f1 = batter_factor(R, first.batter_id, p)
                    f2 = batter_factor(R, first.non_striker_id, p)
                    h1 = hand_factor(R, first.batter_id, p)
                    h2 = hand_factor(R, first.non_striker_id, p)
                    fr = (f1[0] * h1[0] + f2[0] * h2[0]) / 2
                    fw = (f1[1] * h1[1] + f2[1] * h2[1]) / 2
                    exp_r, exp_w = 6 * rpb * fr, 6 * wpb * fw
                    rows.append({"comp": comp, "match_id": mid, "date": info.loc[mid, "date"], "innings": inn, "over": ov,
                                 "phase": ph, "bowl_team": bowl_team, "bat_team": first.batting_team, "s": s, "w": w, "b": b,
                                 "target": target, "bowler": p, "actual": actual, "is_actual": p == actual,
                                 "exp_runs": exp_r, "exp_wkts": exp_w, "phase_balls": n_ph, "rpb": rpb, "wpb": wpb,
                                 "f_runs": fr, "f_wkts": fw, "how1": f1[2], "how2": f2[2], "hand1": h1[2], "hand2": h2[2],
                                 "hf1": h1[0], "hf2": h2[0],
                                 "striker": first.batter_id, "non_striker": first.non_striker_id,
                                 "death_overs_after": sum(1 for o in range(ov + 1, 21) if o >= 16),
                                 "overs_done": json.dumps(overs_done), "pool": json.dumps(sorted(set(pool) | {actual}))})
                # actual over outcome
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
    lu = lookup(hist, qq, cfg["window"], 25).set_index(["inn", "b", "r", "w", "day"]).p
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
