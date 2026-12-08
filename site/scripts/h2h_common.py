"""
Shared head-to-head maths and verdict wording (export_matchups.py, export_series.py).

A pair = one bowler v one batter in one competition (one format, one gender). "Everyone else" = the batter's balls against
every other bowler in the same competition and period, so the comparison is like for like.
Balls faced exclude wides (RULE 1); runs are off the bat (RULE 2); dismissals credited to the bowler only (RULE 6).

Verdicts (thresholds written once, here, and printed on the page):
- bowler on top: he needs at least a quarter fewer balls per dismissal than the batter's record against everyone else
  (2+ dismissals), OR he holds the batter's strike rate to 85% or less of his usual while dismissing him at least as
  often as everyone else does (balls per dismissal no more than 20% worse)
- batter on top: strike rate 15%+ above his usual with at most one dismissal (or 33%+ more balls per dismissal than usual),
  OR (2+ dismissals) 50%+ more balls per dismissal than usual at no lower a strike rate
- otherwise: even contest
"""

DISMISSAL_WORD = {"caught": "caught", "bowled": "bowled", "lbw": "lbw", "stumped": "stumped", "caught and bowled": "caught and bowled",
                  "hit wicket": "hit wicket"}


def stats(g, b):
    """balls, runs, outs, dots for batter b in deliveries g."""
    n = int(g.ball_faced.sum())
    runs = int(g.batter_runs.sum())
    outs = int(((g.is_bowler_wicket > 0) & (g.player_dismissed_id == b)).sum())
    dots = int(((g.batter_runs == 0) & g.ball_faced).sum())
    return n, runs, outs, dots


def pair(d, b, w, bn, wn, min_rest=60):
    """Everything an H2H card needs for batter b (name bn) v bowler w (name wn), from competition deliveries d."""
    g = d[(d.batter_id == b) & (d.bowler_id == w)]
    rest = d[(d.batter_id == b) & (d.bowler_id != w)]
    n, runs, outs, dots = stats(g, b)
    rn, rr, ro, rd = stats(rest, b)
    sr = round(100 * runs / n, 1)
    bsr = round(100 * rr / rn, 1) if rn else None
    how = {DISMISSAL_WORD.get(k, k): int(v) for k, v in g[(g.is_bowler_wicket > 0) & (g.player_dismissed_id == b)].wicket_type.value_counts().items()}
    compare = []
    if rn >= min_rest:
        compare = [{"label": "Strike rate", "a": sr, "b": bsr},
                   {"label": "Dot balls", "a": round(100 * dots / n, 1), "b": round(100 * rd / rn, 1), "unit": "%"}]
        if outs and ro:
            compare.append({"label": "Balls per dismissal", "a": round(n / outs, 1), "b": round(rn / ro, 1)})
    bpd, rbpd = (n / outs if outs else None), (rn / ro if ro else None)
    rs = sr / bsr if bsr else None                       # strike-rate ratio (<1 = slower than usual)
    rdis = (bpd / rbpd) if (bpd and rbpd) else None      # balls-per-dismissal ratio (<1 = out more often than usual)
    edge, verdict, strength = "even", None, 0.0
    if rn >= min_rest and rs:
        if outs >= 2 and rdis and rdis <= 0.75:
            edge, strength = "bowler", 1 / rdis
            verdict = f"{wn} has the edge: a dismissal every {bpd:.0f} balls against {bn}; other bowlers need {rbpd:.0f}."
        elif rs <= 0.85 and outs and rdis and rdis <= 1.2:
            edge, strength = "bowler", 1 / rs
            verdict = f"{wn} keeps {bn} quiet: strike rate {sr:.0f} in this matchup, {bsr:.0f} against everyone else."
        elif rs >= 1.15 and (outs <= 1 or (rdis and rdis >= 1.33)):
            edge, strength = "batter", rs
            verdict = f"{bn} has the edge: strike rate {sr:.0f} against {wn}, {bsr:.0f} against everyone else" + \
                      (f", and {outs} dismissal{'s' if outs != 1 else ''} in {n} balls." if outs <= 1 else f", out every {bpd:.0f} balls against {rbpd:.0f}.")
        elif outs >= 2 and rdis and rdis >= 1.5 and rs >= 1.0:
            edge, strength = "batter", rdis
            verdict = f"{bn} has the edge: out every {bpd:.0f} balls against {wn}, every {rbpd:.0f} against everyone else."
    if verdict is None:
        verdict = f"Even contest: {runs} runs off {n} balls, {outs} dismissal{'s' if outs != 1 else ''}, strike rate {sr:.0f}" + \
                  (f" against {bsr:.0f} against everyone else." if bsr else ".")
    return {"line": {"balls": n, "runs": runs, "outs": outs, "sr": sr, "dots": round(100 * dots / n, 1) if n else 0,
                     "since": int(g.date.min().year), "matches": int(g.match_id.nunique())},
            "h2h": {"how": how, "compare": compare, "verdict": verdict, "edge": edge, "restBalls": rn, "strength": round(strength, 3)}}


# ---- Team colours (data/team_colours.csv): league rows by competition, national sides under "intl" (any format, either gender).
import pandas as _pd
from pathlib import Path as _Path
_TC = _pd.read_csv(_Path(__file__).resolve().parents[2] / "data" / "team_colours.csv")
_PRI = {(r.competition, r.team): r.primary for r in _TC.itertuples()}
_SEC = {(r.competition, r.team): r.secondary for r in _TC.itertuples()}


def _rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def _key(comp, team):
    return (comp, team) if (comp, team) in _PRI else ("intl", team)


def colour_pair(comp, a, b):
    """Primary colours for teams a and b; when they clash (close in RGB), b gets its secondary colour."""
    ka, kb = _key(comp, a), _key(comp, b)
    ca, cb = _PRI.get(ka), _PRI.get(kb)
    if ca and cb and sum((x - y) ** 2 for x, y in zip(_rgb(ca), _rgb(cb))) ** 0.5 < 90 and _SEC.get(kb) not in (None, "#FFFFFF"):
        cb = _SEC[kb]
    return [ca, cb]


def team_colour(comp, team):
    """One team's primary colour: league row when the competition has one, else the national ("intl") row."""
    c = str(comp).lower()
    league = "bbl" if c.startswith(("wbbl", "wbb")) else next((k for k in ("ipl", "wpl", "bbl") if c.startswith(k)), None)   # WBBL clubs wear the BBL colours
    return _PRI.get((league, team)) if league and (league, team) in _PRI else _PRI.get(("intl", team))
