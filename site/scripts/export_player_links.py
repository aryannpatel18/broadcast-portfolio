"""
Player name -> profile id for the names that are links in the Home carousels (hero stories and the head-to-head graphic).
Reads stories.json and public/data/search.json (every player with a profile page); writes src/data/playerLinks.json {name: id}.
A name is linked only when exactly one profile has that name and team, so a shared name never points at the wrong player;
anyone without a profile is left out and shows as plain text. Runs last (after export_players.py and export_display.py).
"""
import json
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
S = json.loads((SITE / "src" / "data" / "stories.json").read_text(encoding="utf-8"))
P = json.loads((SITE / "public" / "data" / "search.json").read_text(encoding="utf-8"))["players"]

def teams_of(pid):
    """Every team on the profile (the search index keeps four at most)."""
    f = SITE / "public" / "data" / "players" / f"{pid}.json"
    if not f.exists():
        return set()
    d = json.loads(f.read_text(encoding="utf-8"))
    return set(d["teams"].values()) | set(d["teamComps"].values())


want = {(h["player"], h["team"]) for h in S["heroStories"]}
for s in S["showcase"]:
    if s["kind"] == "h2h":
        g = s["g"]
        want |= {(g["bowler"], g["teams"][0]), (g["batter"], g["teams"][1])}
out, missing = {}, []
for name, team in sorted(want):
    hits = {p["id"] for p in P if name in (p["n"], p["s"]) and team in teams_of(p["id"])}
    if len(hits) == 1:
        out[name] = hits.pop()
    else:
        missing.append(f"{name} ({len(hits)} profiles)")
(SITE / "src" / "data" / "playerLinks.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"playerLinks.json: {len(out)} names linked; no link: {missing or 'none'}")
