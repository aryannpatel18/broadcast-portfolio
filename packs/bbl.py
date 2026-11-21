"""
BBL phases. The BBL does not use the standard T20 phases (rules checked 21 Nov 2026, cricket.com.au):
  powerplay    overs 1-4 (four-over opening powerplay, since BBL|10 2020-21; confirmed for 2026-27)
  Power Surge  the two overs the batting side chose (callable from the 11th over), read per innings from Cricsheet's
               JSON "batting" powerplay (data/processed/bbl_powerplays.csv, built by build_powerplays())
  middle       overs 5-16 outside the surge
  death        overs 17-20 outside the surge
Seasons before 2020/21 had a six-over powerplay and no surge: they get "pre-2020 format" and are left out of phase stats.
Sources: https://www.cricket.com.au/news/4568917/ (31 Aug 2026: four-over Powerplay, two-over Power Surge, 84-minute
innings timer) and https://www.cricket.com.au/news/3305336/power-surges-bash-boosts-new-bbl-rules-revealed (16 Nov
2020: surge callable from the 11th over).
"""
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
FIRST_SURGE_SEASON = "2020/21"
LABELS = {"powerplay": "Powerplay (1-4)", "middle": "Middle (5-16)", "surge": "Power Surge (2 overs)", "death": "Death (17-20)"}


def build_powerplays():
    """Read every BBL JSON file (data/raw_json/bbl) and write data/processed/bbl_powerplays.csv."""
    rows = []
    for f in sorted((DATA / "raw_json" / "bbl").glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        for i, inn in enumerate(d.get("innings", [])[:2], 1):
            for p in inn.get("powerplays", []):
                rows.append({"match_id": int(f.stem), "season": d["info"].get("season"), "innings": i,
                             "type": p.get("type"), "from": p.get("from"), "to": p.get("to")})
    out = pd.DataFrame(rows)
    out.to_csv(DATA / "processed" / "bbl_powerplays.csv", index=False)
    return out


@lru_cache(None)
def surges():
    """{(match_id, innings): set of surge overs (1-based)} from the batting powerplays."""
    pp = pd.read_csv(DATA / "processed" / "bbl_powerplays.csv")
    pp = pp[pp.type == "batting"]
    out = {}
    for r in pp.itertuples():
        a = int(str(getattr(r, "_5")).split(".")[0]) + 1     # "from" (a Python keyword, so positional name _5)
        b = int(str(r.to).split(".")[0]) + 1
        out.setdefault((int(r.match_id), int(r.innings)), set()).update(range(a, b + 1))
    return out


def add_phase(d):
    """Add `bbl_phase` to a BBL deliveries frame (needs match_id, innings, over, season)."""
    s = surges()
    surge = np.array([o in s.get((m, i), ()) for m, i, o in zip(d.match_id, d.innings, d.over)])
    new = d.season.astype(str) >= FIRST_SURGE_SEASON
    ph = np.where(~new, "pre-2020 format",
                  np.where(d.over <= 4, "powerplay", np.where(surge, "surge", np.where(d.over >= 17, "death", "middle"))))
    return d.assign(bbl_phase=ph, surge_recorded=[(m, i) in s for m, i in zip(d.match_id, d.innings)])
