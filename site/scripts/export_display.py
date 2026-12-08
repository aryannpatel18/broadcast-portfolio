"""
Last export step: applies the display layer (packs/display.py) to every generated JSON the site shows:
full player names (data/player_names.csv) and short ground names (data/grounds.csv short_name).
Each file is marked "_display" and never processed twice. Run via `node scripts/data.mjs`.
"""
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SITE.parent))
from packs.display import apply_file  # noqa: E402

DATA = SITE / "src" / "data"
files = sorted((DATA / "packs").glob("2*.json")) + [DATA / f for f in ("graphics.json", "series.json", "live.json", "sampleMatch.json", "home.json", "swingers.json", "turning.json", "captains.json", "bbl.json", "wpl.json", "storylines.json", "prematch.json", "stories.json")] + [SITE / "public" / "data" / "matchups.json"] + sorted((DATA / "captains").glob("*.json")) + sorted((SITE / "public" / "data" / "hubs").glob("*.json")) + [f for f in (SITE / "public" / "data" / "matches").glob("*.json") if not f.name.startswith("_")] + sorted((SITE / "public" / "data" / "players").glob("*.json")) + [SITE / "public" / "data" / "turning" / "index.json"] + sorted((SITE / "public" / "data" / "live").glob("*.json"))
done = sum(apply_file(f) for f in files if f.exists())
print(f"display names applied to {done} files ({len(files) - done} already done or missing)")
