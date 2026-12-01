"""
WBBL win-chance look-up for Turning Points, built exactly as the BBL one (analysis/bbl_preview/swingers.py): the Match
Swingers code (analysis/match_swingers/analysis.py) executed unchanged except COMPS = WBBL only, look-up history = past
WBBL matches, 8-year window. Outputs (winlines.parquet, calibration.csv, summary.json ...) go to outputs/wbbl/; the site's
swingers outputs are not touched. Calibration is reported in findings.md by moments.py.
"""
from pathlib import Path

HERE = Path(__file__).parent
MS = HERE.parents[1] / "analysis" / "match_swingers"
OUT = HERE / "outputs" / "wbbl"
OUT.mkdir(parents=True, exist_ok=True)

src = (MS / "analysis.py").read_text(encoding="utf-8")
src = src.replace('OUT = Path(__file__).parent / "outputs"', f'OUT = Path(r"{OUT}")')
start = src.index("COMPS = {")
end = src.index("FULL = {", start)
src = src[:start] + 'COMPS = {"wbbl": {"label": "WBBL", "hist": ["wbbl"], "window": 8}}\n' + src[end:]
src = src.replace('ONLY = sys.argv[1:]', 'ONLY = []')
exec(compile(src, str(MS / "analysis.py"), "exec"), {"__file__": str(MS / "analysis.py"), "__name__": "__main__"})
