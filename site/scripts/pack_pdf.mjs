// Build step (after `vite build`): prints the sample pack (Border-Gavaskar Trophy 1st Test) to dist/downloads/<slug>.pdf
// with headless Edge against a temporary `vite preview` of dist/. The slug and link come from src/data/prematch.json.
// Fails the build if Edge is missing or the PDF isn't written, so the page's download link is never dead.
import { execFile } from "node:child_process";
import { promisify } from "node:util";
import { existsSync, mkdirSync, readFileSync, rmSync, statSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { preview } from "vite";

const site = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const { sample } = JSON.parse(readFileSync(path.join(site, "src", "data", "prematch.json"), "utf8"));
const EDGE = ["C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe", "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe"].find(existsSync);
if (!EDGE) throw new Error("pack_pdf: Microsoft Edge not found (needed to print the sample pack PDF)");

const out = path.join(site, "dist", sample.pdf.replace(/^\//, ""));
mkdirSync(path.dirname(out), { recursive: true });
rmSync(out, { force: true });
const server = await preview({ root: site, preview: { port: 4179, strictPort: false, open: false }, logLevel: "warn" });
const base = server.resolvedUrls.local[0].replace(/\/$/, "");
try {
  const url = `${base}/matches/upcoming/${sample.slug}?static&theme=light&pdf`;   // ?pdf: links in the PDF point at the live site
  // Async: a sync call would block this process, and with it the preview server Edge is loading from.
  await promisify(execFile)(EDGE, ["--headless=new", "--disable-gpu", `--user-data-dir=${path.join(os.tmpdir(), `pack-pdf-edge-${Date.now()}`)}`, "--no-pdf-header-footer",
    "--virtual-time-budget=8000", `--print-to-pdf=${out}`, url], { timeout: 120000 });
  // Edge can exit at once and print from a background process: keep the server up until the file is there and has stopped growing.
  for (let i = 0, last = -1; i < 90; i++) {
    const size = existsSync(out) ? statSync(out).size : 0;
    if (size >= 20000 && size === last) break;
    last = size;
    await new Promise((r) => setTimeout(r, 1000));
  }
} finally {
  await new Promise((r) => server.httpServer.close(r));
}
if (!existsSync(out) || statSync(out).size < 20000) throw new Error(`pack_pdf: ${out} missing or too small`);
console.log(`pack_pdf: ${path.relative(site, out)} (${Math.round(statSync(out).size / 1024)} KB)`);
