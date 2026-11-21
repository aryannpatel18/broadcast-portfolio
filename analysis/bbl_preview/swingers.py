"""
BBL Match Swingers: the Match Swingers method run on the BBL alone, outputs in outputs/swingers/.
The code of analysis/match_swingers/analysis.py and roles.py is executed unchanged except for three settings:
  - COMPS = BBL only, look-up history = past BBL matches, 8-year window (tested 3, 5 and 8 years: 8 scored best and
    was best calibrated at the extremes, so the 2020 format change matters less than having more history)
  - outputs go to outputs/swingers/ (the site's swingers outputs are not touched)
  - role-adjusted views use BBL phases (powerplay 1-4, middle 5-16 incl. the surge, death 17-20), never the T20 ones
"""
import re
from pathlib import Path

HERE = Path(__file__).parent
MS = HERE.parents[1] / "analysis" / "match_swingers"
OUT = HERE / "outputs" / "swingers"
OUT.mkdir(parents=True, exist_ok=True)

src = (MS / "analysis.py").read_text(encoding="utf-8")
src = src.replace('OUT = Path(__file__).parent / "outputs"', f'OUT = Path(r"{OUT}")')
start = src.index("COMPS = {")
end = src.index("FULL = {", start)
src = src[:start] + 'COMPS = {"bbl": {"label": "BBL", "hist": ["bbl"], "window": 8}}\n' + src[end:]
src = src.replace('ONLY = sys.argv[1:]', 'ONLY = []')
import sys
if "--roles-only" not in sys.argv:
    exec(compile(src, str(MS / "analysis.py"), "exec"), {"__file__": str(MS / "analysis.py"), "__name__": "__main__"})

r = (MS / "roles.py").read_text(encoding="utf-8")
r = r.replace('O = Path(__file__).parent / "outputs"', f'O = Path(r"{OUT}")')
r = r.replace('PHASE = lambda o: np.where(o <= 6, "powerplay", np.where(o <= 15, "middle", "death"))',
              'PHASE = lambda o: np.where(o <= 4, "powerplay", np.where(o <= 16, "middle", "death"))   # BBL phases')
assert "BBL phases" in r
# BBL seasons, not calendar years (a season runs Dec-Jan)
r = r.replace('''PERIODS = {"2023-26": ("2023-01-01", "2026-12-31"), "2026": ("2026-01-01", "2026-12-31")}''',
              '''PERIODS = {"2023/24-2025/26": ("2023-07-01", "2026-06-30"), "2025/26": ("2025-07-01", "2026-06-30")}''')
r = r.replace('''    return 15 if per == "2023-26" else 8''', '''    return 15 if per == "2023/24-2025/26" else 6''')
assert "2023/24-2025/26" in r
exec(compile(r, str(MS / "roles.py"), "exec"), {"__file__": str(MS / "roles.py"), "__name__": "__main__"})
