// Runs every export script (data/processed -> src/data/*.json). Called by refresh.py and `npm run data`.
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import path from "node:path";

const site = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const py = path.join(site, "..", "data", ".venv", "Scripts", "python.exe");
const scripts = ["export_meta.py", "export_team_colours.py", "export_gap.py", "export_graphics.py", "export_series.py", "export_chennai.py", "export_matchups.py", "export_home.py", "export_swingers.py", "export_turning.py", "export_live.py", "export_captains.py", "export_bbl.py", "export_wpl.py", "export_storylines.py", "export_stories.py", "export_story_gear.py", "export_prematch.py", "export_hubs.py", "export_matches.py", "export_players.py", "export_display.py", "export_player_links.py"];

for (const s of scripts) {
  console.log(`> ${s}`);
  execFileSync(py, ["-I", path.join(site, "scripts", s)], { stdio: "inherit" });
}
