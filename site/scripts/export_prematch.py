"""
Builds src/data/prematch.json for /matches/pre-match. Reads only generated site JSON (packs, already display-named)
and analysis/pre_match/outputs/notes.json (the archived NZ v India sample). Every number comes from those files.
- next: the next published pack still upcoming for India men, BBL, WPL and Australia men, with its best clear fact
  (or, if none is clear, its top fact with its coverage tag)
- anatomy: one example per section from the sample pack (Border-Gavaskar Trophy 1st Test), linking to the section anchor
- archive: NZ v India 5th T20I (1 Nov 2026) pre-match notes; milestones left out (removed 20 Nov: Cricsheet career counts)
"""
import json
import sys
from datetime import date
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.path.insert(0, str(ROOT))
from packs.display import apply  # noqa: E402

DATA = SITE / "src" / "data"
PACKS = DATA / "packs"
SAMPLE = "2027-01-21-india-v-australia-1st-test"
TODAY = date.today().isoformat()
MEN_INTL = {"test_m", "odi_m", "t20i_m"}
GROUPS = [
    ("india-men", "India men", lambda p: p["competition"] in MEN_INTL and "India" in p["teams"].split(" v ")),
    ("bbl", "BBL|16", lambda p: p["competition"] == "bbl"),
    ("wpl", "WPL 2027", lambda p: p["competition"] == "wpl"),
    ("australia-men", "Australia men", lambda p: p["competition"] in MEN_INTL and "Australia" in p["teams"].split(" v ")),
]

idx = json.loads((PACKS / "index.json").read_text(encoding="utf-8"))
live = sorted([p for p in idx if p["published"] and p.get("state", "upcoming") == "upcoming" and (p.get("endDate") or p["date"]) >= TODAY],
              key=lambda p: p["date"])


def load(slug):
    return json.loads((PACKS / f"{slug}.json").read_text(encoding="utf-8"))


def fact_out(f):
    return {"text": f["text"], "coverage": f["coverage"], "note": f.get("coverage_note"), "sample": f.get("sample"), "toVerify": f.get("to_verify", False)}


def best_fact(p):
    top = p["facts"]["top"]
    clear = [f for f in top if f["coverage"] == "clear"]
    return fact_out(clear[0] if clear else top[0]) if top else None


nxt = []
for key, label, test in GROUPS:
    hit = next((x for x in live if test(x)), None)
    if not hit:
        nxt.append({"key": key, "label": label, "pack": None})
        continue
    p = load(hit["slug"])
    fx = p["fixture"]
    nxt.append({"key": key, "label": label, "pack": {"slug": hit["slug"], "date": fx["date"], "teams": f"{fx['team1']} v {fx['team2']}",
                "match": fx["match_no"], "series": fx["series"], "venue": fx["venue"], "venueFull": fx.get("venue_full") or fx["venue"], "badge": p["badge"], "competition": fx["competition"], "fact": best_fact(p)}})

# Anatomy of the sample pack
p = load(SAMPLE)
fx = p["fixture"]
t1, t2 = fx["team1"], fx["team2"]
h = p["h2h"]
v = p["venue"]
f1, f2 = p["form"][t1], p["form"][t2]
wl = lambda f: "".join(x["res"] for x in f)  # noqa: E731
mu = p["matchups"][0]
ms = p["milestones"][0] if p["milestones"] else None
top = p["facts"]["top"]
clear = [f for f in top if f["coverage"] == "clear"]
air = clear[0] if clear else (top[1] if len(top) > 1 else top[0])
RES = {"W": "W", "L": "L", "D": "D"}
fmt_pl = f"{fx['format']}s"
# Plain wording, period as a short "since <year>"; method detail goes in "note" (shown behind (i)). Declutter brief, 24 Nov.
anatomy = [
    {"id": "h2h", "title": "Head to head", "what": "Record in this format, last five meetings with results.",
     "example": f"{t1} {h['wins'][t1]}, {t2} {h['wins'][t2]} in {h['matches']} {fmt_pl} since {h['since'][:4]}. Last meeting: {h['last5'][0]['result']}.",
     "note": f"{h['other']} drawn or no result. Last meeting at {h['last5'][0]['venue']}. Matches in Cricsheet data; Cricsheet can miss matches."},
    {"id": "venue", "title": "Venue", "what": "Ground record, first-innings average, highest total, batting first v second, pace v spin wickets.",
     "example": f"{t1} have won {v['teams'][t1]['won']} of {v['teams'][t1]['played']} {fmt_pl} here since {v['first'][:4]}; {t2} {v['teams'][t2]['won']} of {v['teams'][t2]['played']}. Average first innings: {v['avg_first_innings']}.",
     "note": f"{fx['venue']}: {v['matches']} {fmt_pl} in the data; average from {v['n_first_innings']} first innings."},
    {"id": "form", "title": "Form", "what": "Each side's last five in this format, newest first.",
     "example": f"Last {len(f1)} {fmt_pl}, newest first: {t1} {' '.join(x['res'] for x in f1)}; {t2} {' '.join(x['res'] for x in f2)}.",
     "note": "W won, L lost, D drawn."},
    {"id": "matchups", "title": "Key matchups", "what": "Batter v bowler across the two squads: balls, runs, dismissals, strike rate.",
     "example": f"{mu['bowler']} has dismissed {mu['batter']} {mu['outs']} times in {mu['balls']} balls; {mu['batter']} has scored {mu['runs']} off him.",
     "note": f"Strike rate {mu['sr']}. All {fmt_pl} in the data; balls faced exclude wides; dismissals credited to the bowler."},
    {"id": "milestones", "title": "Milestones", "what": "Only from official career totals plus later matches in the data, with the as-of date.",
     "example": (f"{ms['player']} needs {ms['needs']} {ms['unit']} for {ms['what']}." if ms else "None within reach for this fixture."),
     "note": (f"Official total as of {ms['as_of']} plus later matches in the data. To verify before air." if ms else None)},
    {"id": "facts", "title": "Unique facts", "what": "Rare stats ranked by rarity, each with its sample and a coverage dot.",
     "example": top[0]["text"], "fact": fact_out(top[0])},
    {"id": "facts", "title": "On-air lines", "what": "Every fact is written as a line a commentator can read as it stands; anything not yet checked says so.",
     "example": air["text"], "fact": fact_out(air)},
]
sample = {"slug": SAMPLE, "teams": f"{t1} v {t2}", "series": fx["series"], "match": fx["match_no"], "date": fx["date"], "venue": fx["venue"],
          "badge": p["badge"], "pdf": f"/downloads/{SAMPLE}.pdf", "dataThrough": p["dataThrough"]}

# Archived sample: NZ v India 5th T20I
n = json.loads((ROOT / "analysis" / "pre_match" / "outputs" / "notes.json").read_text(encoding="utf-8"))
games = n["series"]["games"]
wins = {}
for g in games:
    w = g["result"].split(" won")[0]
    wins[w] = wins.get(w, 0) + 1
lead = max(wins, key=wins.get)
other = next(t for t in n["match"]["teams"] if t != lead)
vn = n["venue"]
archive = {
    "id": n["match"]["id"], "date": n["match"]["date"], "title": "New Zealand v India, 5th T20I", "venue": vn["name"],
    "lines": [
        f"Series so far: {lead} lead {wins[lead]}-{wins.get(other, 0)} after {len(games)} games.",
        f"Head to head (T20Is in the data since {n['h2h']['first'][:4]}): {n['h2h']['matches']} matches, India {n['h2h']['wins']['India']}, New Zealand {n['h2h']['wins']['New Zealand']}.",
        f"{vn['name']}: {vn['matches']} T20Is, batting first won {vn['bat_first_won']} of {vn['results']} results; average first innings {vn['avg_first_innings']}.",
    ],
    "note": "Built before the match with no hindsight (only the two XIs taken from the match). The original milestone lines were withdrawn on 20 Nov 2026: they used Cricsheet career counts.",
}

out = apply({"next": nxt, "anatomy": anatomy, "sample": sample, "archive": archive})
out["_display"] = True
(DATA / "prematch.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"  prematch: {sum(1 for x in nxt if x['pack'])}/4 next-up packs; sample {SAMPLE}")
