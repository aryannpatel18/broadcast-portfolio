"""
Builds src/data/swingers.json for /swingers (Match Swingers) from analysis/match_swingers/outputs
(run analysis.py and roles.py first). Every number comes from those outputs; nothing typed.
Site rule (Aryan, 21 Nov 2026): "clearly positive / negative" only when the ROLE-ADJUSTED total is beyond its margin.
"""
import json
import sys
from pathlib import Path

import pandas as pd

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.path.insert(0, str(ROOT))
from packs.data import matches, player_names  # noqa: E402

A = ROOT / "analysis" / "match_swingers" / "outputs"
if not (A / "roles.csv").exists():
    print("  swingers: analysis outputs missing, skipped")
    raise SystemExit(0)
roles = pd.read_csv(A / "roles.csv")
rw = pd.read_csv(A / "runs_wickets.csv")
cal = pd.read_csv(A / "calibration.csv")
summ = json.loads((A / "summary.json").read_text(encoding="utf-8"))
names = player_names()
M = matches()

# default T20I view = full members; all-teams as a toggle (Aryan, 21 Nov 2026)
COMPS = [
    {"key": "t20i_m_full", "label": "Men's T20Is", "view": "Full members", "alt": "t20i_m", "group": "Men's T20Is"},
    {"key": "t20i_m", "label": "Men's T20Is", "view": "All teams", "alt": "t20i_m_full", "group": "Men's T20Is", "hidden": True},
    {"key": "ipl", "label": "IPL", "group": "IPL"},
    {"key": "wpl", "label": "WPL", "group": "WPL", "note": "indicative: 4 seasons, smaller sample than the IPL"},
    {"key": "t20i_w_full", "label": "Women's T20Is", "view": "Full members", "alt": "t20i_w", "group": "Women's T20Is"},
    {"key": "t20i_w", "label": "Women's T20Is", "view": "All teams", "alt": "t20i_w_full", "group": "Women's T20Is", "hidden": True},
]
r = roles.merge(rw, on=["pid", "comp", "period"], how="left")
r["name"] = r.pid.map(names).fillna(r.pid)
r["stat"] = r.apply(lambda x: x.runs if x.role == "bat" else x.wickets, axis=1)
out = []
allrows = []   # every qualifying row, for the lead story
for c in COMPS:
    s = summ["comps"][c["key"]]
    entry = {**c, "matches": s["matches_in_tables"], "scored": s["scored_matches"], "leftOut": s["left_out_thin"],
             "history": s["history"], "brier": s["brier"], "coinFlip": s["brier_coin_flip"],
             "bucket": s["team_bucket"], "calibration": [], "tables": {}}
    lab = s["label"]
    entry["calibration"] = [{"bin": int(b.bin), "said": round(b.predicted * 100, 1), "won": round(b.actual * 100, 1), "matches": int(b.matches)}
                            for b in cal[cal.comp == lab].itertuples()]
    for per in ("2023-26", "2026"):
        entry["tables"][per] = {}
        for role in ("bat", "bowl"):
            t = r[(r.comp == c["key"]) & (r.period == per) & (r.role == role)].copy()
            if t.empty:
                continue
            t = t.sort_values("adj", ascending=False)
            t["adj_rank"] = range(1, len(t) + 1)
            t["stat_rank"] = t.stat.rank(ascending=False, method="min")
            rows = [{"name": x.name, "team": x.team, "role": x.main_role, "matches": int(x.matches),
                     "adj": round(x.adj, 2), "adjMargin": round(x.adj_margin, 2), "raw": round(x.total, 2), "rawMargin": round(x.margin, 2),
                     "perMatch": round(x.adj / x.matches, 3), "verdict": x.adj_verdict, "rawVerdict": x.verdict,
                     "stat": None if pd.isna(x.stat) else int(x.stat), "statRank": None if pd.isna(x.stat_rank) else int(x.stat_rank),
                     "rank": int(x.adj_rank)} for x in t.itertuples()]
            allrows += [{**x, "comp": c["key"], "compLabel": c["label"], "view": c.get("view"), "roleKind": role, "n": len(rows), "period": per}
                        for x in rows]
            entry["tables"][per][role] = {"n": len(rows), "min": int(t.min_matches.iloc[0]), "best": rows[:10], "worst": rows[-10:][::-1],
                                          "changes": sum(1 for x in rows if x["verdict"] != x["rawVerdict"]),
                                          "clear": sum(1 for x in rows if x["verdict"] != "within margin")}
    out.append(entry)

# Lead story (Aryan, 21 Nov 2026): the biggest POSITIVE gap: role-adjusted swing rank ABOVE the runs/wickets rank,
# "clearly positive" only, 2023-26, from the IPL, the WPL, or full-member T20Is with India playing (India players).
# Negative verdicts stay in the tables, never as the headline.
cands = [x for x in allrows
         if x["period"] == "2023-26" and x["verdict"] == "clearly positive" and x["statRank"] and x["rank"] < x["statRank"]
         and (x["comp"] in ("ipl", "wpl") or (x["comp"] in ("t20i_m_full", "t20i_w_full") and x["team"] == "India"))]
for x in cands:
    x["gap"] = x["statRank"] - x["rank"]
lead = max(cands, key=lambda x: (x["gap"], x["adj"]))
lead["statName"] = "runs" if lead["roleKind"] == "bat" else "wickets"
data_through = f"{M.date.max():%Y-%m-%d}"
(SITE / "src" / "data" / "swingers.json").write_text(json.dumps(
    {"dataThrough": data_through, "since": "2023", "comps": out, "lead": lead}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"  swingers.json: {len(out)} views; lead {lead['name']} ({lead['compLabel']}), gap {lead['gap']}")
