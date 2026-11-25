"""
src/data/datagap.json: matches each team has played since Cricsheet's data ends, per competition (packs/recent.py).
Read by components/DataGap.jsx on packs, Home, hubs and player pages. Empty once Cricsheet catches up.
"""
import json
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SITE.parent))
from packs.data import matches  # noqa: E402
from packs.recent import gap, rows  # noqa: E402

ok, pend = rows()
by = {}
for df in (ok, pend):
    for x in df.itertuples():
        for t in (x.team1, x.team2):
            by.setdefault(x.competition, {}).setdefault(t, gap(x.competition, (t,)))
leagues = {c: gap(c, tuple(v)) for c, v in by.items()}
out = {"through": f"{matches().date.max():%Y-%m-%d}", "by": by, "comps": leagues}
(SITE / "src" / "data" / "datagap.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"  data gap: {len(ok)} matches from scorecards, {len(pend)} pending, {len(by)} competitions")
for x in pend.itertuples():
    print("   pending:", x.date, x.competition, x.team1, "v", x.team2, "-", x.why)
