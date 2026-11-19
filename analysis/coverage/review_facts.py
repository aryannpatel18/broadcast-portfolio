"""Prints each published pack's facts with their coverage status, dropped facts and milestones."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for f in sorted((ROOT / "site" / "src" / "data" / "packs").glob("20*.json")):
    p = json.loads(f.read_text(encoding="utf-8"))
    print("=====", f.stem)
    for x in p["facts"]["top"]:
        print(f"  [{x['coverage']:9}] {x['text']}")
    for x in p["facts"]["dropped"]:
        print(f"  DROPPED: {x['text']} | {x['why'][:90]}")
    print("  milestones:", [(m["player"], m["needs"], m["what"]) for m in p["milestones"]])
    print("  milestones dropped:", [(m["player"], m["what"]) for m in p.get("milestonesDropped", [])])
