// Social PNGs (1200x675, X / LinkedIn) for the India middle-order story, with headless Edge/Chrome.
// Needs the dev server (npm run dev) or `npx vite preview --port 4173` with SITE_URL=http://localhost:4173.
//   node scripts/export_story_png.mjs [g1 ... g7]   -> analysis/india-odi-batting/exports/<slug>-<g>.png
//                                                (and a copy in public/story-images/, the one the site serves)
// Uses /stories/india-middle-order-gear?only=<g>&static, which renders one graphic in its fixed 1200x675 frame.
import { execFileSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, rmSync, statSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const site = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const base = process.env.SITE_URL || "http://localhost:5173";
const slug = "india-middle-order-gear";
const exe = ["C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "C:/Program Files/Microsoft/Edge/Application/msedge.exe",
  "C:/Program Files/Google/Chrome/Application/chrome.exe"].find(existsSync);
if (!exe) throw new Error("No Edge or Chrome found for headless export.");
const ids = process.argv.slice(2).length ? process.argv.slice(2) : ["g1", "g2", "g3", "g4", "g5", "g6", "g7"];
const out = path.join(site, "..", "analysis", "india-odi-batting", "exports");
mkdirSync(out, { recursive: true });
const pub = path.join(site, "public", "story-images");   // served by the site: downloads, /stories card, link previews
mkdirSync(pub, { recursive: true });
for (const id of ids) {
  const file = path.join(out, `${slug}-${id}.png`);
  rmSync(file, { force: true });
  execFileSync(exe, ["--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1200,675",
    `--user-data-dir=${path.join(os.tmpdir(), "broadcast-png-profile")}`, "--virtual-time-budget=8000",
    `--screenshot=${file}`, `${base}/stories/${slug}?only=${id}&static`]);
  // Edge can exit at once and write the picture from a background process: wait until it is there and has stopped growing.
  for (let i = 0, last = -1; i < 60; i++) {
    const size = existsSync(file) ? statSync(file).size : 0;
    if (size > 0 && size === last) break;
    last = size;
    await new Promise((r) => setTimeout(r, 500));
  }
  copyFileSync(file, path.join(pub, path.basename(file)));
  console.log("  ", file);
}
