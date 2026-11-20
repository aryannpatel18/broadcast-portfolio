"""Lists every player named in the published packs, graphics, live notes and sample match, and whether
data/player_names.csv gives a full display name. Output: analysis/names/outputs/names_needed.csv"""
import json
import re
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[2]
pl = pd.read_parquet(R / "data/processed/players.parquet")
pub = pd.read_csv(R / "data/published_packs.csv")
files = [R / f"site/src/data/packs/{s}.json" for s in pub.slug] + [
    R / "site/src/data/graphics.json", R / "site/src/data/live.json", R / "site/src/data/sampleMatch.json"]
text = "\n".join(f.read_text(encoding="utf-8") for f in files)
found = {}
for pid, n in zip(pl.player_id, pl.name):
    if len(n) > 3 and n in text and re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", text):
        found[pid] = n
have = pd.read_csv(R / "data/player_names.csv").dropna(subset=["full_name"])
out = pd.DataFrame({"player_id": list(found), "name": list(found.values())})
out["has_full_name"] = out.name.isin(set(have.player))
(R / "analysis/names/outputs").mkdir(parents=True, exist_ok=True)
out.sort_values("name").to_csv(R / "analysis/names/outputs/names_needed.csv", index=False)
print(len(out), "players named;", int(out.has_full_name.sum()), "have a full name")
