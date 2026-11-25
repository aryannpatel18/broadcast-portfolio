// Backup PNG export (command line): screenshots each graphic's 1920x1080 stage with headless Edge/Chrome.
// Needs the dev server (npm run dev) or a preview of the build running.
//   node scripts/export_png.mjs [id ...]          -> site/exports/graphic-<id>.png
// Uses /graphics?only=<id>&static&stage=full, which renders one stage at 1920px wide with nothing around it.
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const site = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const base = process.env.SITE_URL || "http://localhost:5173";
const browsers = [
  "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
  "C:/Program Files/Microsoft/Edge/Application/msedge.exe",
  "C:/Program Files/Google/Chrome/Application/chrome.exe",
];
const exe = browsers.find(existsSync);
if (!exe) throw new Error("No Edge or Chrome found for headless export.");
const series = JSON.parse(readFileSync(path.join(site, "src/data/series.json"), "utf8")).series;
const setOf = (l) => [...l.matchups, ...l.forms, l.opener, l.milestones].filter(Boolean).map((g) => g.id);
const all = [...series.flatMap((s) => s.legs.flatMap(setOf)), ...JSON.parse(readFileSync(path.join(site, "src/data/graphics.json"), "utf8")).graphics.map((g) => g.id)];
const ids = process.argv.slice(2).length ? process.argv.slice(2) : all;
const out = path.join(site, "exports");
mkdirSync(out, { recursive: true });
for (const id of ids) {
  const file = path.join(out, `graphic-${id}.png`);
  execFileSync(exe, ["--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1920,1080",
    // Browser profile in the OS temp folder: inside site/ it trips the dev server's file watcher.
    `--user-data-dir=${path.join(os.tmpdir(), "broadcast-png-profile")}`, "--virtual-time-budget=8000",
    `--screenshot=${file}`, `${base}/graphics?only=${id}&static&stage=full`]);
  console.log("  ", file);
}
