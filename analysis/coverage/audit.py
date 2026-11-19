"""
Coverage audit: which official international matches are missing from Cricsheet.

Two checks:
1. Numbering: every ODI/T20I/Test has an official sequence number (Cricsheet info: match_type_number). Gaps in the
   sequence since 2023 = matches missing from the data (all teams; cannot say which teams from the number alone).
2. Team lists: data/official_matches.csv (Wikipedia, source per row; partial) matched to the data by format, date
   (+-1 day) and both teams. Unmatched rows are missing matches for that team.

    ../../data/.venv/Scripts/python audit.py   -> data/coverage_gaps.csv + outputs/numbering.csv
"""
import csv
import glob
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "data"
OUT = Path(__file__).parent / "outputs"
OUT.mkdir(exist_ok=True)
COMP = {"ODI": "odi_m", "T20I": "t20i_m", "Test": "test_m"}

# --- 1. Numbering gaps -------------------------------------------------------
rows = []
for comp in ["odi_m", "odi_w", "t20i_m", "t20i_w", "test_m", "test_w"]:
    for f in glob.glob(str(D / "raw" / comp / "*_info.csv")):
        info = {}
        for p in csv.reader(open(f, encoding="utf-8")):
            if len(p) > 2 and p[1] in ("match_type_number", "date", "match_id") and p[1] not in info:
                info[p[1]] = p[2]
        rows.append((comp, int(info["match_id"]), info["date"].replace("/", "-"), int(info["match_type_number"])))
num = pd.DataFrame(rows, columns=["comp", "match_id", "date", "number"])
summ = []
for comp, g in num[num.date >= "2023-01-01"].groupby("comp"):
    have = set(g.number)
    lo, hi = min(have), max(have)
    miss = sorted(set(range(lo, hi + 1)) - have)
    summ.append({"comp": comp, "first_number": lo, "last_number": hi, "in_data": len(have), "missing_numbers": len(miss)})
pd.DataFrame(summ).to_csv(OUT / "numbering.csv", index=False)

# --- 2. Team lists -------------------------------------------------------------
m = pd.read_parquet(D / "processed" / "matches.parquet")
off = pd.read_csv(D / "official_matches.csv")
ALIAS = {"United States": "United States of America"}   # Wikipedia name -> Cricsheet name
off["team1"] = off["team1"].replace(ALIAS)
off["team2"] = off["team2"].replace(ALIAS)
gaps = []
for r in off.itertuples():
    c = m[m.comp == COMP[r.format]]
    day = pd.Timestamp(r.date)
    hit = c[((c.date - day).abs() <= pd.Timedelta(days=1))
            & (((c.team1 == r.team1) & (c.team2 == r.team2)) | ((c.team1 == r.team2) & (c.team2 == r.team1)))]
    if hit.empty:
        no_play = "abandoned" in r.result.lower()
        why = ("abandoned without a ball (Cricsheet has no ball-by-ball for these)" if no_play
               else "Afghanistan match: withheld by Cricsheet" if "Afghanistan" in (r.team1, r.team2)
               else "not in Cricsheet (reason unknown)")
        gaps.append({"format": r.format, "date": r.date, "team1": r.team1, "team2": r.team2, "venue": r.venue,
                     "result": r.result, "affects_stats": not no_play, "reason": why, "basis": r.basis, "source_url": r.source_url})
g = pd.DataFrame(gaps)
g.to_csv(D / "coverage_gaps.csv", index=False)

print("NUMBERING (since 2023, all teams)")
print(pd.DataFrame(summ).to_string(index=False))
print(f"\nTEAM LISTS: {len(off)} official matches checked, {len(g)} not in the data "
      f"({int(g.affects_stats.sum()) if len(g) else 0} that affect stats)")
cov = off.groupby(["team1", "format"]).agg(checked=("date", "size"), from_=("date", "min"), to=("date", "max"))
if len(g):
    cov["missing"] = g.groupby(["team1", "format"]).size()
print(cov.fillna(0).to_string())
if len(g):
    print("\n" + g[["format", "date", "team1", "team2", "result", "reason"]].to_string(index=False))
