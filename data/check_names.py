"""
Lists every ball-file name with no registry id in its match, for all competitions,
next to that team's squad names that never appear in the ball file (the likely match).
Used to fill name_fixes.csv; pipeline.py stops when a name is not covered.

    python check_names.py
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from competitions import COMPETITIONS  # noqa: E402

fixes = pd.read_csv(ROOT / "name_fixes.csv")
fixed = set(zip(fixes["comp"], fixes["ball_name"]))
found = defaultdict(list)
for comp in COMPETITIONS:
    for info in sorted((ROOT / "raw" / comp["key"]).glob("*_info.csv")):
        reg, squad = set(), defaultdict(list)
        for p in csv.reader(open(info, encoding="utf-8", newline="")):
            if len(p) > 4 and p[1] == "registry" and p[2] == "people":
                reg.add(p[3])
            elif len(p) > 3 and p[1] == "player":
                squad[p[2]].append(p[3])
        d = pd.read_csv(info.with_name(info.name.replace("_info", "")),
                        usecols=["batting_team", "bowling_team", "striker", "non_striker", "bowler"])
        used = set(d.striker) | set(d.non_striker) | set(d.bowler)
        for col, tcol in (("striker", "batting_team"), ("non_striker", "batting_team"), ("bowler", "bowling_team")):
            for name, team in d[[col, tcol]].drop_duplicates().itertuples(index=False):
                if name not in reg and (comp["key"], name) not in fixed:
                    unused = [n for n in squad.get(team, []) if n not in used]
                    found[(comp["key"], name, team)].append((info.name.split("_")[0], tuple(unused)))
for (k, name, team), rows in sorted(found.items()):
    rows = sorted(set(rows))
    print(f"{k:<8} {name!r:<26} {team:<24} matches {[r[0] for r in rows]}  unused squad {sorted({u for r in rows for u in r[1]})}")
print(f"{len(found)} unresolved names")
