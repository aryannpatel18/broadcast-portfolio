"""
MATCH SWINGERS: how much each ball, batter and bowler moved a T20 match's win chance.

WIN CHANCE (a plain look-up of past results, no fitted model):
  Before every ball we describe the match "state" and look up past matches that were in a similar state, then report
  the share of them the batting side went on to win (ties count as half a win; no-results are left out).
  - Chasing side (2nd innings): runs still needed, legal balls left, wickets lost.
    Similar = the SAME balls left, wickets lost within 1, runs needed as close as possible: we widen the runs window
    (0, 1, 2, ... runs either side) until at least MIN_N past matches are included. This is the live-notes chase
    look-up made automatic.
  - Side batting first (1st innings): score, legal balls left, wickets lost; same rule with the score in place of
    runs needed; the outcome is whether the side batting first won.
  - Only matches played BEFORE the match being scored are used (strictly earlier dates; no match uses itself), and
    only the last WINDOW_YEARS years of them, so the look-up follows how scoring has changed.
  - Only full-length matches with a result: no D/L, no reduced overs, no matches flagged in source_gaps.csv.
  - Where fewer than MIN_N past matches exist with those wickets, all that do are used and the state is flagged thin.

SWING per ball = batting side's win chance after the ball minus before it. Who gets it (see findings.md):
  nobody    byes, leg-byes and penalty runs (not the batter's, not the bowler's; [RULE 2]/[RULE 3])
  dismissed batter only   run outs and other non-bowler dismissals ([RULE 6]); the bowler isn't charged
  bowler    minus everything else, including wides and no-ball runs
  striker   everything else except wide/no-ball runs (runs off the bat, the ball used up, bowler wickets)

    ../../data/.venv/Scripts/python analysis.py   -> outputs/*.csv, outputs/summary.json
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from packs.data import deliveries, matches, player_names  # noqa: E402

OUT = Path(__file__).parent / "outputs"
if __import__("os").environ.get("SW_OUT"): OUT = Path(__import__("os").environ["SW_OUT"]); OUT.mkdir(parents=True, exist_ok=True)
OUT.mkdir(exist_ok=True)
MIN_N = 25            # past matches per look-up
WINDOW_YEARS = 5
SCORE_FROM = "2023-01-01"
BIG = 10_000
# Each scored competition and the competitions whose past matches feed its look-up.
COMPS = {
    "t20i_m": {"label": "Men's T20Is", "hist": ["t20i_m"]},
    # IPL: 3-year window (impact-player era from 2023 raised scores; 5 years overrated big totals, see findings)
    "ipl": {"label": "IPL", "hist": ["ipl"], "window": 3},
    # 88 WPL matches since 2023 is too few for a WPL-only look-up (see findings): women's franchise T20 (WPL + WBBL).
    "wpl": {"label": "WPL", "hist": ["wpl", "wbbl"]},
    "t20i_w": {"label": "Women's T20Is", "hist": ["t20i_w"]},
    # Matches between full members, scored with a look-up built only from past full-member matches (as the live-notes
    # headline par): the all-teams look-up carries associate scoring levels and biases full-member swings.
    "t20i_m_full": {"label": "Men's T20Is between full members", "hist": ["t20i_m"], "base": "t20i_m", "full": True},
    "t20i_w_full": {"label": "Women's T20Is between full members", "hist": ["t20i_w"], "base": "t20i_w", "full": True},
}
FULL = {"India", "Australia", "England", "South Africa", "New Zealand", "Pakistan", "Sri Lanka", "West Indies",
        "Bangladesh", "Zimbabwe", "Ireland", "Afghanistan"}
M = matches()
gaps = set(pd.read_csv(ROOT / "data" / "processed" / "source_gaps.csv").match_id)
names = player_names()


def usable(m):
    return m[(m.dl_method.fillna("") == "") & (m.target_overs.fillna(20) == 20) & m.outcome.isin(["result", "tie"])
             & ~m.match_id.isin(gaps) & (m.balls_per_over.fillna(6) == 6)]


def balls(comps, mm):
    d = pd.concat([deliveries(c) for c in comps])
    d = d[d.match_id.isin(mm.match_id) & ~d.is_super_over & d.innings.isin([1, 2])].copy()
    return d.sort_values(["match_id", "innings", "legal_balls_before"], kind="stable")


# --------------------------------------------------------------------------- look-up tables
def history_rows(d, mm):
    """One row per past match, innings and legal-balls-left: the state before that ball, and whether the batting side won."""
    first_bat = d[d.innings == 1].drop_duplicates("match_id").set_index("match_id").batting_team
    info = mm.set_index("match_id")
    won1 = pd.Series(np.where(info.outcome == "tie", 0.5, (info.winner == first_bat.reindex(info.index)).astype(float)), info.index)
    target = info.target_runs
    s = d.drop_duplicates(["match_id", "innings", "legal_balls_before"])[["match_id", "innings", "legal_balls_before", "team_runs_before", "team_wkts_before"]].copy()
    s["b"] = 120 - s.legal_balls_before
    s["w"] = s.team_wkts_before
    s["r"] = np.where(s.innings == 1, s.team_runs_before, s.match_id.map(target) - s.team_runs_before)
    s["won"] = np.where(s.innings == 1, s.match_id.map(won1), 1 - s.match_id.map(won1))
    s["day"] = s.match_id.map(info.date).values.astype("datetime64[D]").astype(np.int64)
    s = s[(s.b > 0) & (s.w < 10) & ((s.innings == 1) | (s.r > 0))]
    return s[["innings", "b", "w", "r", "won", "day"]].rename(columns={"innings": "inn"}).astype(float)


RUN_BAND = float(__import__("os").environ.get("SW_BAND", 5))   # runs: a state RUN_BAND runs away counts ~60% as much
BALL_SPAN = int(__import__("os").environ.get("SW_SPAN", 3))   # balls left: up to 3 balls either side, counting less
WKT_WEIGHT = {0: 1.0, 1: 0.5, 2: 0.15}                        # wickets: same = full, 1 apart = half, 2 apart = 15%


RMAX = 400
SMALL_N = 3   # fewest past matches accepted (unwidened) before a state is called thin


def _shift(a, k, axis):
    """a shifted by k along axis, zero-filled (no wrap-around)."""
    out = np.zeros_like(a)
    src = [slice(None)] * a.ndim
    dst = [slice(None)] * a.ndim
    n = a.shape[axis]
    if k >= 0:
        src[axis], dst[axis] = slice(0, n - k), slice(k, n)
    else:
        src[axis], dst[axis] = slice(-k, n), slice(0, n + k)
    out[tuple(dst)] = a[tuple(src)]
    return out


# SHRINKAGE (Aryan, 8 Dec 2026): a state seen in few past matches is pulled toward a simpler, broader reading of the same
# state (same wickets and balls left, runs within ~15 either side), and that broader reading toward the competition's
# average result for the innings. figure = (n x exact + K x broad) / (n + K): with K past matches' worth of pull, a state
# behind 300 past matches barely moves; one behind 10 moves most of the way. WIN_SHRINK=0 switches it off (audit).
SHRINK = __import__("os").environ.get("WIN_SHRINK", "1") != "0"
K_BROAD = 30      # pull of the broad reading, in past matches
K_BASE = 10       # pull of the average result on the broad reading
BROAD_RUNS = 15   # runs spread of the broad reading (chases: narrower near the end)


def _bands(wide=1, broad=False):
    """Spread per innings and balls-left value b, as arrays [innings 1, innings 2] x 121.
    Chase (2nd innings): the runs window narrows at the end, where one run decides the match: RUN_BAND (5) until 15
    balls left, 2 runs at 6 balls, 1 in the last 3; balls-left span up to 3 either side, exact in the last 3 balls.
    Batting first: one run late on changes little, so RUN_BAND and BALL_SPAN throughout.
    wide multiplies the balls-left span only (never the runs window)."""
    b = np.arange(121)
    if broad:
        return (np.vstack([np.full(121, float(BROAD_RUNS)), np.clip(np.round(b / 2), 1, BROAD_RUNS)]),
                np.vstack([np.full(121, 6), np.minimum(6, b // 4)]))
    band = np.vstack([np.full(121, float(RUN_BAND)), np.clip(b / 3, 1, RUN_BAND)])
    span = np.vstack([np.full(121, BALL_SPAN), np.minimum(BALL_SPAN, b // 4)]) * wide
    return band, span


def _smooth(a, power=1, wide=1, any_wkts=False, broad=False):
    """Spread each count to nearby states (closer = counts more); power=2 squares the weights (effective sample size)."""
    band, span = _bands(wide, broad)
    # runs axis: a different bell curve for each innings and balls-left value
    out = np.zeros_like(a)
    for i in range(a.shape[0]):
        for bw in np.unique(band[i]):
            rows = band[i] == bw
            ker = [(d, np.exp(-0.5 * (d / bw) ** 2) ** power) for d in range(-int(3 * bw), int(3 * bw) + 1)]
            sub = a[i, rows]
            out[i, rows] = sum(wt * _shift(sub, d, 2) for d, wt in ker)
    a = out
    # balls-left axis: target b takes from b+d with weight (1 - |d|/(span+1)) for |d| <= span
    out = np.zeros_like(a)
    for d in range(-int(span.max()), int(span.max()) + 1):
        wgt = np.where(np.abs(d) <= span, (1 - np.abs(d) / (span + 1)) ** power, 0.0)
        out += _shift(a, d, 1) * wgt[:, :, None, None]
    a = out
    if any_wkts:   # every wickets value counts the same (fallback for late states)
        tot = a.sum(axis=2, keepdims=True)
        return np.repeat(tot, a.shape[2], axis=2)
    kw = [(d, WKT_WEIGHT[abs(d)] ** power) for d in (-2, -1, 0, 1, 2)]
    return sum(wt * _shift(a, d, 2) for d, wt in kw)


def _pav(y, w, increasing):
    """Weighted pool-adjacent-violators: the closest monotone sequence to y (weights w)."""
    if not increasing:
        return -_pav(-y, w, True)
    vals, wts, cnt = [], [], []
    for yi, wi in zip(y, w):
        vals.append(yi); wts.append(wi); cnt.append(1)
        while len(vals) > 1 and vals[-2] > vals[-1]:
            v2, w2, c2 = vals.pop(), wts.pop(), cnt.pop()
            tw = wts[-1] + w2
            vals[-1] = (vals[-1] * wts[-1] + v2 * w2) / tw
            wts[-1] = tw
            cnt[-1] += c2
    return np.repeat(vals, cnt)


def _ratio(S, SW, S2):
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(S > 0, SW / S, np.nan), np.where(S2 > 0, S ** 2 / S2, 0.0)


def lookup(hist, q, window_years, min_n, half_life=None):
    """Win chance for each state in q (inn, b, r, w, day) from past matches, as month-by-month tables.
    Every match played before the 1st of the scored match's month (and within window_years) is counted into a grid of
    states; each count is spread to nearby states (closer = counts more) and the batting side's win share read off.
    Rare states fall back, in order, to: the same spread with as few as SMALL_N past matches; any number of wickets;
    a 3x wider balls-left span; any close past match at all. The runs window is never widened.
    Then one plain rule is enforced on every row of the table (same innings, balls left, wickets): a chasing side needing
    fewer runs never has a lower chance, and a side batting first with more runs never has a lower chance. Where noisy
    thin cells break that rule they are pooled with their neighbours, weighted by the past matches behind each cell.
    n = effective number of past matches behind the figure; k = -1 marks a state with no close past match."""
    win = window_years * 365.25
    q = q.copy()
    q["month"] = pd.to_datetime(q.day, unit="D").dt.to_period("M").dt.start_time.values.astype("datetime64[D]").astype(np.int64)
    out = []
    hi, hb, hw, hr = hist.inn.to_numpy(int) - 1, hist.b.to_numpy(int), hist.w.to_numpy(int), np.clip(hist.r.to_numpy(int), 0, RMAX)
    dead = np.zeros((2, 121, 11, RMAX + 1), bool)
    dead[1] = (np.arange(RMAX + 1)[None, None, :] > 6 * np.arange(121)[:, None, None])
    for month, g in q.groupby("month"):
        sel = (hist.day.to_numpy() < month) & (hist.day.to_numpy() >= month - win)
        N = np.zeros((2, 121, 11, RMAX + 1))
        W = np.zeros_like(N)
        # RECENCY (Aryan, 9 Dec 2026): in the leagues a past match counts less the older it is (weight halves every
        # half_life years), so a league's current bat-first / chase lean sets the level. None = every match counts the same.
        wt = 0.5 ** ((month - hist.day.to_numpy()[sel]) / (half_life * 365.25)) if half_life else np.ones(int(sel.sum()))
        N2 = np.zeros_like(N)
        np.add.at(N, (hi[sel], hb[sel], hw[sel], hr[sel]), wt)
        np.add.at(N2, (hi[sel], hb[sel], hw[sel], hr[sel]), wt ** 2)
        np.add.at(W, (hi[sel], hb[sel], hw[sel], hr[sel]), wt * hist.won.to_numpy()[sel])
        P, n = _ratio(_smooth(N, 1, 1), _smooth(W, 1, 1), _smooth(N2, 2, 1))
        how = np.where(n >= min_n, 1, np.where(n >= SMALL_N, 2, 0))
        for kw_any, wide, tag in ((True, 1, 3), (True, 3, 5)):
            P3, n3 = _ratio(_smooth(N, 1, wide, kw_any), _smooth(W, 1, wide, kw_any), _smooth(N2, 2, wide, kw_any))
            use = (how == 0) & (n3 >= SMALL_N)
            P, n, how = np.where(use, P3, P), np.where(use, n3, n), np.where(use, tag, how)
        S6, SW6 = _smooth(N, 1, 3, True), _smooth(W, 1, 3, True)
        use = (how == 0) & (S6 > 0)
        P, n, how = np.where(use, SW6 / np.where(S6 > 0, S6, 1), P), np.where(use, 0.5, n), np.where(use, 6, how)
        if SHRINK:
            base = np.array([W[i].sum() / max(N[i].sum(), 1) for i in (0, 1)])[:, None, None, None]
            Sb, SWb = _smooth(N, 1, 1, broad=True), _smooth(W, 1, 1, broad=True)
            Pb = (SWb + K_BASE * base) / (Sb + K_BASE)
            nn = np.where(np.isnan(P), 0.0, n)
            P = (nn * np.nan_to_num(P) + K_BROAD * Pb) / (nn + K_BROAD)
        P, n, how = np.where(dead, 0.0, P), np.where(dead, float(min_n), n), np.where(dead, 4, how)
        # monotone in runs for every row the queries use
        ii, bb, ww, rr = g.inn.to_numpy(int) - 1, g.b.to_numpy(int), g.w.to_numpy(int), np.clip(g.r.to_numpy(int), 0, RMAX)
        for i, b, w in set(zip(ii, bb, ww)):
            row, wt = P[i, b, w], n[i, b, w]
            ok = ~np.isnan(row) & (wt > 0)
            if ok.sum() > 1:
                row = row.copy()
                row[ok] = _pav(row[ok], wt[ok], increasing=(i == 0))
                P[i, b, w] = row
        out.append(g.assign(p=P[ii, bb, ww, rr], n=n[ii, bb, ww, rr], k=np.where(how[ii, bb, ww, rr] > 0, 0, -1), ww=how[ii, bb, ww, rr]))
    return pd.concat(out).drop(columns="month")


# --------------------------------------------------------------------------- per-ball states
def ball_states(d, info):
    """Before-state and four after-states per delivery (actual, and with parts removed for crediting)."""
    x = d.copy()
    x["day"] = x.match_id.map(info.date).values.astype("datetime64[D]").astype(np.int64)
    x["target"] = x.match_id.map(info.target_runs)
    x["b0"] = 120 - x.legal_balls_before
    x["w0"] = x.team_wkts_before
    x["s0"] = x.team_runs_before
    nobody = x.byes.fillna(0) + x.legbyes.fillna(0) + x.penalty.fillna(0)
    wnb = x.wides.fillna(0) + x.noballs.fillna(0)
    nonbowler_w = (x.is_wicket.astype(int) - x.is_bowler_wicket.astype(int)).clip(lower=0)
    x["b1"] = x.b0 - x.is_legal.astype(int)
    x["w1"] = x.w0 + x.is_wicket.astype(int)
    x["s1"] = x.s0 + x.total_runs
    # A: actual. B: minus nobody's runs. C: B minus non-bowler wickets. D: C minus wide/no-ball runs.
    x["sB"] = x.s1 - nobody
    x["wC"] = x.w1 - nonbowler_w
    x["sD"] = x.sB - wnb
    x["last_in_inn"] = ~x.duplicated(["match_id", "innings"], keep="last")
    x["nobody_runs"], x["wnb_runs"], x["nonbowler_w"] = nobody, wnb, nonbowler_w
    return x


def evaluate(x, hist, window_years, min_n, half_life=None):
    """Win chance for the BATTING side before the ball and in each after-state."""
    rows = []
    cols = {"0": ("s0", "w0", "b0"), "A": ("s1", "w1", "b1"), "B": ("sB", "w1", "b1"), "C": ("sB", "wC", "b1"), "D": ("sD", "wC", "b1")}
    for tag, (sc, wc, bc) in cols.items():
        s, w, b = x[sc].to_numpy(), x[wc].to_numpy(), x[bc].to_numpy()
        inn, tgt = x.innings.to_numpy(), x.target.to_numpy()
        ended1 = (inn == 1) & ((b <= 0) | (w >= 10) | ((tag == "A") & x.last_in_inn.to_numpy()))
        need = tgt - s
        term2 = (inn == 2) & ((need <= 0) | (w >= 10) | (b <= 0) | ((tag == "A") & x.last_in_inn.to_numpy()))
        v2 = np.where(need <= 0, 1.0, np.where(need == 1, 0.5, 0.0))
        q = pd.DataFrame({"i": np.arange(len(x)), "day": x.day.to_numpy(), "tag": tag,
                          "inn": np.where(ended1, 2, inn), "b": np.where(ended1, 120, b),
                          "r": np.where(inn == 1, np.where(ended1, s + 1, s), need), "w": np.where(ended1, 0, w),
                          "flip": ended1, "term": np.where(term2, v2, np.nan)})
        rows.append(q)
    q = pd.concat(rows)
    need_lu = q[q.term.isna()]
    uq = need_lu[["inn", "b", "r", "w", "day"]].drop_duplicates()
    t0 = time.time()
    lu = lookup(hist, uq, window_years, min_n, half_life)
    print(f"    {len(uq):,} unique states looked up in {time.time() - t0:.0f}s")
    q = q.merge(lu, on=["inn", "b", "r", "w", "day"], how="left")
    p = np.where(q.term.notna(), q.term, q.p)
    q["val"] = np.where(q.flip, 1 - p, p)
    q["thin"] = q.term.isna() & (q.k < 0)
    wide = q.pivot(index="i", columns="tag", values="val")
    thin = q.pivot(index="i", columns="tag", values="thin").fillna(False)
    nn = q[q.tag == "0"].set_index("i").n
    return wide, thin.any(axis=1), nn


# --------------------------------------------------------------------------- main
summary = {"method": {"MIN_N": MIN_N, "WINDOW_YEARS": WINDOW_YEARS, "SCORE_FROM": SCORE_FROM}, "comps": {}}
all_player_rows, all_tp, all_cal, all_wl = [], [], [], []
ONLY = sys.argv[1:]
import os  # noqa: E402  (experiment overrides: SW_WINDOW years, SW_HIST comma list, SW_MIN)
for c in COMPS.values():
    if os.environ.get("SW_WINDOW"): c["window"] = float(os.environ["SW_WINDOW"])
    if os.environ.get("SW_HIST"): c["hist"] = os.environ["SW_HIST"].split(",")
    if os.environ.get("SW_MIN"): c["min_n"] = int(os.environ["SW_MIN"])
for comp, cfg in COMPS.items():
    if ONLY and comp not in ONLY:
        continue
    t0 = time.time()
    print(f"> {cfg['label']}")
    hm = usable(M[M.comp.isin(cfg["hist"])])
    if cfg.get("full"):
        hm = hm[hm.team1.isin(FULL) & hm.team2.isin(FULL)]
    base = cfg.get("base", comp)
    hd = balls(cfg["hist"], hm)
    hist = history_rows(hd, hm)
    sm = hm[(hm.comp == base) & (hm.date >= SCORE_FROM)]
    info = sm.set_index("match_id")
    d = hd[hd.match_id.isin(sm.match_id)]
    x = ball_states(d, info)
    wide, thin, n0 = evaluate(x.reset_index(drop=True), hist, cfg.get("window", WINDOW_YEARS), cfg.get("min_n", MIN_N), cfg.get("half_life"))
    x = x.reset_index(drop=True)
    for t in wide.columns:
        x[f"p{t}"] = wide[t].to_numpy()
    x["thin"] = thin.to_numpy()
    x["n_before"] = n0.reindex(range(len(x))).to_numpy()
    # matches with any thin or missing look-up are left out of the player tables (listed in summary)
    bad = set(x.loc[x.thin | x[["p0", "pA", "pB", "pC", "pD"]].isna().any(axis=1), "match_id"])
    good = x[~x.match_id.isin(bad)].copy()
    # swing and its parts (batting side's view)
    good["swing"] = good.pA - good.p0
    good["s_nobody"] = good.pA - good.pB
    good["s_nonbowler_w"] = good.pB - good.pC
    good["s_core"] = good.pC - good.p0
    good["s_wnb"] = good.pC - good.pD
    good["s_striker"] = good.s_core - good.s_wnb
    good["s_bowler"] = -good.s_core
    # calibration: every ball's before-chance v the batting side's actual result
    fb = good[good.innings == 1].drop_duplicates("match_id").set_index("match_id").batting_team
    w1 = np.where(info.outcome == "tie", 0.5, (info.winner == fb.reindex(info.index)).astype(float))
    w1 = pd.Series(w1, info.index)
    good["actual"] = np.where(good.innings == 1, good.match_id.map(w1), 1 - good.match_id.map(w1))
    good["bin"] = np.minimum((good.p0 * 10).astype(int), 9)
    cal = good.groupby("bin").agg(predicted=("p0", "mean"), actual=("actual", "mean"), balls=("p0", "size"),
                                  matches=("match_id", "nunique")).reset_index()
    cal["comp"] = cfg["label"]
    good[["match_id", "date", "innings", "b0", "w0", "s0", "n_before", "p0", "pA", "actual"]].assign(comp=comp).to_parquet(OUT / f"eval_{comp}.parquet")
    all_cal.append(cal)
    brier = float(((good.p0 - good.actual) ** 2).mean())
    base = float(((0.5 - good.actual) ** 2).mean())
    # Batting position: order in which batters first appear in the innings (striker or non-striker).
    ap = pd.concat([good[["match_id", "innings", "legal_balls_before", "batter_id"]].rename(columns={"batter_id": "pid"}),
                    good[["match_id", "innings", "legal_balls_before", "non_striker_id"]].rename(columns={"non_striker_id": "pid"})])
    ap = ap.reset_index().sort_values(["match_id", "innings", "index"]).drop_duplicates(["match_id", "innings", "pid"])
    ap["pos"] = ap.groupby(["match_id", "innings"]).cumcount() + 1
    # openers: both of the first two appear on ball one; cumcount order of striker/non-striker decides 1 v 2 (both "opener")
    good = good.merge(ap[["match_id", "innings", "pid", "pos"]].rename(columns={"pid": "batter_id"}), on=["match_id", "innings", "batter_id"], how="left")
    # credit rows: striker and bowler. Run outs and other non-bowler dismissals go to a "team / not credited" bucket
    # (Aryan, 21 Nov 2026), as do byes, leg-byes and penalty runs.
    cr = pd.concat([
        good.assign(pid=good.batter_id, role="bat", v=good.s_striker),
        good.assign(pid=good.bowler_id, role="bowl", v=good.s_bowler),
    ])[["match_id", "date", "pid", "role", "v", "batting_team", "bowling_team", "over", "pos"]]
    cr["team"] = np.where(cr.role == "bat", cr.batting_team, cr.bowling_team)
    cr["comp"] = comp
    bucket = {"not_credited_wickets_wins": round(float(good.s_nonbowler_w.sum()), 2),
              "not_credited_wickets_n": int((good.nonbowler_w > 0).sum()),
              "byes_legbyes_penalty_wins": round(float(good.s_nobody.sum()), 2),
              "per_match_not_credited_wickets": round(float(good.s_nonbowler_w.abs().groupby(good.match_id).sum().mean()), 3)}
    all_player_rows.append(cr)
    # win-chance line per match (for Turning Point): the side batting first's chance after every ball
    wl = good[["match_id", "innings", "ball", "over", "batting_team", "p0", "pA"]].copy()
    wl["p_bat1"] = np.where(wl.innings == 1, wl.pA, 1 - wl.pA)
    wl["p_bat1_before"] = np.where(wl.innings == 1, wl.p0, 1 - wl.p0)
    wl["comp"] = comp
    all_wl.append(wl[["comp", "match_id", "innings", "ball", "over", "p_bat1_before", "p_bat1"]])
    # biggest single-ball swings per match
    tp = good.assign(abs_swing=good.swing.abs()).sort_values("abs_swing", ascending=False).groupby("match_id").head(3)
    tp = tp[["match_id", "date", "innings", "ball", "batting_team", "bowling_team", "batter", "bowler", "batter_runs",
             "extras", "is_wicket", "wicket_type", "player_dismissed", "p0", "pA", "swing", "s0", "w0", "b0", "target"]]
    tp["comp"] = comp
    all_tp.append(tp.sort_values(["date", "match_id", "swing"]))
    # balance check: per match the batting-side swings should add up to the final result minus the start chance
    summary["comps"][comp] = {
        "label": cfg["label"], "history": cfg["hist"], "team_bucket": bucket, "history_matches": int(len(hm)),
        "scored_matches": int(sm.match_id.nunique()), "left_out_thin": int(len(bad)),
        "matches_in_tables": int(good.match_id.nunique()), "balls": int(len(good)),
        "brier": round(brier, 4), "brier_coin_flip": round(base, 4),
        # noise check: a dot ball (legal, no run, no wicket) should never raise the batting side's chance
        "dots_raising_chance_pct": round(100 * float((good.loc[good.is_legal & (good.total_runs == 0) & ~good.is_wicket, "swing"] > 0.005).mean()), 1),
        # edge-case check: biggest single-ball swings by innings (a 1st-innings ball rarely moves a match 30+ points)
        "max_abs_swing_1st_inns": round(float(good.loc[good.innings == 1, "swing"].abs().max()), 3),
        "p99_abs_swing_1st_inns": round(float(good.loc[good.innings == 1, "swing"].abs().quantile(.99)), 3),
        "p99_abs_swing_2nd_inns": round(float(good.loc[good.innings == 2, "swing"].abs().quantile(.99)), 3),
        "median_abs_swing_six": round(float(good.loc[good.is_six, "swing"].abs().median()), 3),
        "p95_abs_swing_six_1st_inns": round(float(good.loc[good.is_six & (good.innings == 1), "swing"].abs().quantile(.95)), 3),
        "median_past_matches_per_lookup": float(x.n_before.median()),
        "seconds": round(time.time() - t0)}
    print(f"    {summary['comps'][comp]}")

pd.concat(all_cal).to_csv(OUT / "calibration.csv", index=False)
pd.concat(all_tp).to_csv(OUT / "turning_points.csv", index=False)
pd.concat(all_wl).to_parquet(OUT / "winlines.parquet")
cr = pd.concat(all_player_rows)
cr.to_parquet(OUT / "credits.parquet")


# --------------------------------------------------------------------------- player tables
def table(cr, comp, role, start, end, min_matches):
    z = cr[(cr.comp == comp) & (cr.role == role) & (cr.date >= start) & (cr.date <= end)]
    pm = z.groupby(["pid", "match_id"]).v.sum().reset_index()
    g = pm.groupby("pid").v.agg(["sum", "mean", "std", "count"])
    g = g[g["count"] >= min_matches]
    g["total_margin"] = 1.96 * g["std"] * np.sqrt(g["count"])
    g["per_match_margin"] = 1.96 * g["std"] / np.sqrt(g["count"])
    g["team"] = z.groupby("pid").team.agg(lambda s: s.mode().iloc[0])
    g["player"] = g.index.map(lambda p: names.get(p, p))
    return g.rename(columns={"sum": "total_wins", "mean": "per_match", "count": "matches"}).reset_index()


PERIODS = {"2023-26": ("2023-01-01", "2026-12-31"), "2026": ("2026-01-01", "2026-12-31")}
MINS = {"2023-26": 15, "2026": 8}
tabs = []
for comp in COMPS:
    for role in ("bat", "bowl"):
        for per, (a, b) in PERIODS.items():
            mn = MINS[per] if comp != "wpl" else (10 if per == "2023-26" else 5)
            t = table(cr, comp, role, pd.Timestamp(a), pd.Timestamp(b), mn)
            t["comp"], t["role"], t["period"], t["min_matches"] = comp, role, per, mn
            tabs.append(t)
pt = pd.concat(tabs)
pt.to_csv(OUT / "players.csv", index=False)

# runs / wickets for the same players and periods (to compare rankings)
rw = []
for comp, cfg in COMPS.items():
    d = deliveries(cfg.get("base", comp))
    d = d[~d.is_super_over & (d.date >= SCORE_FROM)]
    if cfg.get("full"):
        d = d[d.batting_team.isin(FULL) & d.bowling_team.isin(FULL)]
    for per, (a, b) in PERIODS.items():
        z = d[(d.date >= a) & (d.date <= b)]
        r = z.groupby("batter_id").batter_runs.sum().rename("runs")
        w = z.groupby("bowler_id").is_bowler_wicket.sum().rename("wickets")
        rw.append(pd.concat([r, w], axis=1).assign(comp=comp, period=per).rename_axis("pid").reset_index())
pd.concat(rw).to_csv(OUT / "runs_wickets.csv", index=False)
(OUT / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
print("done")
