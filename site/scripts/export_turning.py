"""
TURNING POINTS v2 (Aryan, 27 Nov 2026): a cricket moment, with time left, that changed where the match was heading and
stayed changed (method: analysis/turning_points/moments.py; text: turning_common.py). Last-over finishes are "The finish",
never the turning point; matches with no qualifying moment say when they were decided.
Scope: 2023-26, IPL, WPL, T20Is between full members (men and women).
Writes src/data/turning.json (one row per match), src/data/turning_lines.json (win-chance line per match, loaded lazily,
with the moment's start/end marked), adds the last meeting's turning point to each published pack (h2h.last_turning) and
the sample match's to live.json (meta.turning).
"""
import json
import runpy
import sys
from pathlib import Path

import pandas as pd

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))
from packs.data import matches, result_text  # noqa: E402
from packs.display import apply as display  # noqa: E402
import turning_common as TC  # noqa: E402

A = ROOT / "analysis" / "match_swingers" / "outputs"
D = SITE / "src" / "data"
if not (A / "winlines.parquet").exists():
    print("  turning: analysis outputs missing, skipped")
    raise SystemExit(0)
mo_file = TC.O / "moments.csv"
if not mo_file.exists() or mo_file.stat().st_mtime < (A / "winlines.parquet").stat().st_mtime:
    runpy.run_path(str(ROOT / "analysis" / "turning_points" / "moments.py"), run_name="__main__")
COMPS = {"ipl": "IPL", "wpl": "WPL", "bbl": "BBL", "wbbl": "WBBL", "t20i_m_full": "Men's T20I", "t20i_w_full": "Women's T20I",
         "t20i_m": "Men's T20I (associates)", "t20i_w": "Women's T20I (associates)"}
MAJOR = {"ipl", "wpl", "bbl", "wbbl", "t20i_m_full", "t20i_w_full"}
# Lead story audiences (Aryan, 1 Dec 2026): India, Australia, England men's matches, IPL, WPL, BBL
AUD_TEAMS = {"India", "Australia", "England"}
EXTRA = [ROOT / "analysis" / "bbl_preview" / "outputs" / "swingers", ROOT / "analysis" / "turning_points" / "outputs" / "wbbl"]
LN = SITE / "public" / "data" / "turning"
LN.mkdir(parents=True, exist_ok=True)
M = matches().set_index("match_id")
TPS = TC.load()
wl = pd.concat([pd.read_parquet(A / "winlines.parquet")] + [pd.read_parquet(d / "winlines.parquet") for d in EXTRA if (d / "winlines.parquet").exists()])
wl = wl[wl.comp.isin(COMPS)]

rows, lines = [], {}
for (comp, mid), g in wl.groupby(["comp", "match_id"], sort=False):
    mid = int(mid)
    if mid not in TPS or TPS[mid]["comp"] != comp:      # full-member T20Is also sit in the all-teams look-up: scored once
        continue
    m, t = M.loc[mid], TPS[mid]
    res = result_text(m)
    tp, fin, dec = t["turning"], t["finish"], t["decided"]
    x = {"id": mid, "comp": COMPS[comp], "compKey": comp, "date": str(m.date)[:10], "teams": [m.team1, m.team2],
         "series": m.event, "matchNo": None if pd.isna(m.match_number) else int(m.match_number), "venue": m.venue,
         "result": res, "indicative": comp == "wpl", "finish": fin, "decided": dec, "major": comp in MAJOR,
         "audience": comp in ("ipl", "wpl", "bbl") or (comp == "t20i_m_full" and bool(AUD_TEAMS & {m.team1, m.team2}))}
    if tp:
        x.update(tp)            # flat: kind, title, what, innings, ball, battingTeam, before, after, swing ...
    else:
        x.update({"kind": None, "title": "No turning point", "swing": 0})
    rows.append(x)
    pts = [round(g.p_bat1_before.iloc[0] * 100)] + [int(round(v * 100)) for v in g.p_bat1]
    key = list(zip(g.innings.to_numpy(), g.ball.astype(str).to_numpy()))
    pos = {k: i for i, k in enumerate(key)}
    ln = {"p": pts, "inn2": int((g.innings == 1).sum()), "bat1": t["bat1"]}
    if tp:
        ln["start"], ln["end"] = pos[(tp["innings"], tp["ball"])], pos[(tp["innings"], tp["ballEnd"])] + 1
    if fin:
        ln["finish"] = pos[(2, fin["ball"])] + 1
    if dec:
        ln["decided"] = pos[(dec["innings"], dec["ball"])] + 1
    lines[str(mid)] = ln
rows.sort(key=lambda x: (x["date"], x["id"]), reverse=True)
y26 = sorted([x for x in rows if x["date"] >= "2026-01-01" and x["major"] and x["kind"]], key=lambda x: -abs(x["swing"]))
lead = next(x for x in y26 if x["audience"])                     # lead story: biggest of 2026 for the biggest audiences
top10 = y26[:10]                                                  # ranked top 10 of 2026, major cricket
phases = {ph: next((x["id"] for x in y26 if x["phase"] == ph), None) for ph in ("powerplay", "power surge", "middle", "death")}
for k, v in lines.items():                                        # every line as its own file, fetched on demand
    (LN / f"{k}.json").write_text(json.dumps(v, separators=(",", ":")), encoding="utf-8")
feat = {lead["id"]} | {x["id"] for x in top10} | {v for v in phases.values() if v}
(D / "turning.json").write_text(json.dumps({"since": "2023", "count": len(rows), "method": TC.METHOD,
                                            "majorCount": sum(1 for x in rows if x["major"]),
                                            "turningCount": sum(1 for x in rows if x["kind"]),
                                            "decidedCount": sum(1 for x in rows if not x["kind"]),
                                            "finishCount": sum(1 for x in rows if x["finish"]),
                                            "lead": [lead["id"]], "top10": [x["id"] for x in top10], "phases": phases,
                                            "comps": COMPS, "matches": [x for x in rows if x["id"] in feat]}, ensure_ascii=False), encoding="utf-8")
(LN / "index.json").write_text(json.dumps({"matches": rows}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")   # every match, fetched by the page
(D / "turning_lines.json").write_text(json.dumps({k: v for k, v in lines.items() if int(k) in feat}, separators=(",", ":")), encoding="utf-8")
by_id = {x["id"]: x for x in rows}

# Published packs: the last meeting's turning point (T20 formats only)
for f in sorted((D / "packs").glob("2*.json")):
    p = json.loads(f.read_text(encoding="utf-8"))
    last = (p.get("h2h") or {}).get("last5") or []
    if not last:
        continue
    mid = last[0].get("match_id")
    if p["fixture"]["format"] not in ("T20I", "T20"):
        p["h2h"]["last_turning"] = {"none": "Turning points are worked out for T20 matches only."}
    elif mid in by_id:
        p["h2h"]["last_turning"] = display(by_id[mid]) if p.get("_display") else by_id[mid]
    else:
        p["h2h"]["last_turning"] = {"none": "The last meeting is outside the scored matches (2023-26, full-length, full-member)."}
    f.write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")

# Live notes: the sample match's turning point
lv = json.loads((D / "live.json").read_text(encoding="utf-8"))
if lv["meta"]["match"] in by_id:
    lv["meta"]["turning"] = display(by_id[lv["meta"]["match"]]) if lv.get("_display") else by_id[lv["meta"]["match"]]
    lv["meta"]["turning_line"] = lines[str(lv["meta"]["match"])]
    (D / "live.json").write_text(json.dumps(lv, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"  turning.json: {len(rows)} matches ({sum(1 for x in rows if not x['kind'])} decided early); "
      f"lead: {lead['title']} ({lead['swing']}); top: {[(x['title'], x['swing']) for x in top10[:3]]}")
