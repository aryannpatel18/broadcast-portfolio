"""
Turning points v2, shared by export_turning.py and export_matches.py. Reads analysis/turning_points/outputs
(moments.csv, matches.csv from moments.py). One dict per match:
  turning  = the moment with the biggest lasting swing (None when the match was decided early)
  finish   = the biggest ball of the chase's last 2 overs when the match was still open entering them ("The finish")
  decided  = when a match with no turning point was decided (first ball after which the chance stayed outside 10-90%)
Every sentence is built here from the data.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
O = ROOT / "analysis" / "turning_points" / "outputs"
NONBOWLER = {"run out", "retired out", "obstructing the field", "timed out", "handled the ball"}
METHOD = ("A turning point is a moment with time left (a wicket, a 15+ run over, a tight over of 4 or fewer, or 2+ boundaries "
          "in an over), in either innings, that came while the match was open (batting side 25-75%). It is ranked by its own "
          "swing: the batting side's win chance just before the moment v just after it (the wicket ball, or the whole over), "
          "10 points or more. It must last: 12 legal balls later the chance may have given back no more than half of that "
          "swing. The last over of the first innings and the last 2 overs of the chase are left out: what happens there is "
          "the finish, shown separately.")


def _pl(n, w):
    return f"{n} {w if n == 1 else {'six': 'sixes'}.get(w, w + 's')}"


def _sit(inn, team, s, w, b, need):
    if inn == 2:
        return f"{team} {s}/{w}, needing {need} off {_pl(b, 'ball')}"
    return f"{team} {s}/{w} with {_pl(b, 'ball')} left"


def _turning(r):
    ov = f"over {int(r.over)}"
    if r.kind == "wicket":
        who = r.player_dismissed
        how = r.wicket_type
        title = f"{who} {'run out' if how == 'run out' else 'out'}"
        what = f"{who} {how}" + ("" if how in NONBOWLER else f", bowled by {r.bowler}") + f" (ball {r.ball})"
        if how in NONBOWLER:
            title = f"{who} {how}"
    elif r.kind == "big over":
        title = f"{r.runs} off {r.bowler}'s over"
        what = f"{ov}: {r.runs} runs off {r.bowler} ({_pl(int(r.fours), 'four')}, {_pl(int(r.sixes), 'six')}; {r.batter} top scorer)"
    elif r.kind == "tight over":
        title = f"{r.bowler}'s {'maiden' if r.runs == 0 else f'{r.runs}-run over'}"
        what = f"{ov}: {r.bowler} gave {_pl(int(r.runs), 'run')}" + (f" and took {_pl(int(r.wkts), 'wicket')}" if r.wkts else "")
    else:
        nb = int(r.fours + r.sixes)
        title = f"{nb} boundaries off {r.bowler}"
        what = f"{ov}: {nb} boundaries off {r.bowler}, {r.runs} runs ({r.batter} top scorer)"
    nb = int(r.next_legal)
    return {"kind": r.kind, "title": title, "what": what, "innings": int(r.innings), "over": int(r.over),
            "ball": str(r.ball), "ballEnd": str(r.ball_end), "batter": r.batter, "bowler": r.bowler,
            "battingTeam": r.batting_team, "bowlingTeam": r.bowling_team,
            "situation": _sit(r.innings, r.batting_team, r.s0, r.w0, r.b0, None if pd.isna(r.need) else int(r.need)),
            "before": round(100 * r.p0), "after": round(100 * r.p_end), "later": round(100 * r.p_next),
            "swing": round(100 * r.swing, 1), "nextBalls": nb, "phase": r.phase, "major": bool(r.major),
            "laterLabel": f"{_pl(nb, 'legal ball')} later" if nb else "nothing followed"}


def _finish(m):
    if pd.isna(m.fin_ball):
        return None
    if m.fin_wicket:
        what = f"{m.fin_dismissed} {m.fin_how}" + ("" if m.fin_how in NONBOWLER else f", bowled by {m.fin_bowler}")
    else:
        t = int(m.fin_total)
        what = {6: f"{m.fin_batter} six off {m.fin_bowler}", 4: f"{m.fin_batter} four off {m.fin_bowler}"}.get(int(m.fin_runs)) \
            or (f"{_pl(t, 'run')} off {m.fin_bowler}" if t else f"dot ball, {m.fin_bowler} to {m.fin_batter}")
    return {"ball": str(m.fin_ball), "what": what, "battingTeam": m.fin_bat,
            "situation": _sit(2, m.fin_bat, int(m.fin_s0), int(m.fin_w0), int(m.fin_b0), int(m.fin_need)),
            "before": round(100 * m.fin_p0), "after": round(100 * m.fin_p1), "swing": round(100 * (m.fin_p1 - m.fin_p0), 1)}


def _decided(m, first):
    if pd.isna(m.decided_ball):
        return None
    inn = int(m.decided_inn)
    p_bat1 = m.decided_pb if inn == 1 else 1 - m.decided_pb
    lead = first if p_bat1 > 0.5 else None
    return {"innings": inn, "ball": str(m.decided_ball), "battingTeam": m.decided_bat,
            "score": f"{int(m.decided_s)}/{int(m.decided_w)}", "chanceBat1": round(100 * p_bat1), "leaderIsBat1": lead is not None,
            "line": f"Decided by ball {m.decided_ball} of the {'first' if inn == 1 else 'second'} innings "
                    f"({m.decided_bat} {int(m.decided_s)}/{int(m.decided_w)}): from there the win chance never came back inside 10-90%."}


def load():
    """match_id -> {turning, finish, decided, line: {start, end} (indices into the win line are added by the caller)}."""
    if not (O / "moments.csv").exists():
        return None
    mo = pd.read_csv(O / "moments.csv")
    mo = mo[mo["rank"] == 1].set_index("match_id")
    pm = pd.read_csv(O / "matches.csv")
    out = {}
    for m in pm.itertuples():
        t = _turning(mo.loc[m.match_id]) if m.match_id in mo.index else None
        out[int(m.match_id)] = {"comp": m.comp, "bat1": m.bat1, "turning": t, "finish": _finish(m),
                                "decided": None if t else _decided(m, None)}
    return out
