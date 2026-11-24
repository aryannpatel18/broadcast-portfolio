"""One rule for when a fixture leaves "Upcoming" (Aryan, 24 Nov 2026).

state(fixture) -> ("upcoming", None) while the last day (end_date, else date) is today or later;
                  ("result", match_id) once it has passed and the match is in the data (same competition, date, both teams);
                  ("awaiting", None) once it has passed but the match isn't in the data yet (hidden on the site, counted).
"""
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
_M = None


def _matches():
    global _M
    if _M is None:
        m = pd.read_parquet(ROOT / "data" / "processed" / "matches.parquet", columns=["match_id", "comp", "date", "team1", "team2"])
        m["d"] = m.date.dt.strftime("%Y-%m-%d")
        _M = m
    return _M


def state(comp, day, end_day, team1, team2, today=None):
    today = today or date.today().isoformat()
    last = end_day if isinstance(end_day, str) and end_day else day
    if last >= today:
        return "upcoming", None
    m = _matches()
    hit = m[(m.comp == comp) & (m.d == day) & (((m.team1 == team1) & (m.team2 == team2)) | ((m.team1 == team2) & (m.team2 == team1)))]
    return ("result", int(hit.match_id.iloc[0])) if len(hit) else ("awaiting", None)
