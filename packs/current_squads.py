"""
Current official squads for league seasons that have a squad file (Aryan, 8 Dec 2026: star matchups and star facts for a
fixture may only use players in the two actual squads). Returns {team: [player_id, ...]} plus a source label, or None when
the season has no squad file (internationals keep the pack's own rule: data/squads/<slug>.csv, else last 2 matches).

- BBL|16: data/bbl16_squads.csv (cricket.com.au full squads); rows with a registry id (match = unique) only.
- TATA WPL 2027: analysis/wpl_preview/outputs/squad_hits.csv (official squads PDF names matched to registry ids by
  analysis/wpl_preview/squads.py). Players with no id have no ball-by-ball data, so they can't be in a matchup anyway.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    ("bbl", "BBL|16"): (ROOT / "data" / "bbl16_squads.csv", "team", "player_id", "official BBL|16 squad (cricket.com.au)"),
    ("wpl", "TATA WPL 2027"): (ROOT / "analysis" / "wpl_preview" / "outputs" / "squad_hits.csv", "team", "pid", "official WPL 2027 squad (wplt20.com)"),
}


def current_squads(competition, series):
    spec = FILES.get((competition, series))
    if not spec or not spec[0].exists():
        return None, None
    path, tcol, icol, label = spec
    s = pd.read_csv(path, dtype=str).fillna("")
    s = s[s[icol] != ""]
    if "match" in s.columns:
        s = s[s["match"] == "unique"]
    return {t: list(dict.fromkeys(g[icol])) for t, g in s.groupby(tcol)}, label
