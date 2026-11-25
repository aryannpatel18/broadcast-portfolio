// Real download test: opens /graphics in headless Edge, clicks "Export PNG" and waits for the file to land on disk.
//   node scripts/test_png_download.mjs [url]   (needs `npx vite preview --port 4173`)   -> site/exports/download-test/
import { spawn } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const site = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const url = process.argv[2] || "http://localhost:4173/graphics?series=bgt";
const dir = path.join(site, "exports", "download-test");
rmSync(dir, { recursive: true, force: true });
mkdirSync(dir, { recursive: true });
const exe = ["C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "C:/Program Files/Microsoft/Edge/Application/msedge.exe"].find(existsSync);
const port = 9333;
const p = spawn(exe, ["--headless=new", "--disable-gpu", "--no-first-run", `--remote-debugging-port=${port}`,
  `--user-data-dir=${path.join(os.tmpdir(), `png-dl-${Date.now()}`)}`, "--window-size=1440,1400", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let code = 1;
try {
  let t;
  for (let i = 0; i < 40 && !t; i++) {
    await sleep(250);
    try { t = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((x) => x.type === "page"); } catch { /* not up yet */ }
  }
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise((r) => { ws.onopen = r; });
  let id = 0;
  const wait = new Map();
  ws.onmessage = (e) => { const m = JSON.parse(e.data); if (wait.has(m.id)) { wait.get(m.id)(m); wait.delete(m.id); } };
  const send = (method, params = {}) => new Promise((r) => { wait.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
  await send("Browser.setDownloadBehavior", { behavior: "allow", downloadPath: dir, eventsEnabled: false });
  await send("Page.navigate", { url });
  await sleep(5000);
  const c = await send("Runtime.evaluate", { returnByValue: true, expression: `(() => { const b = [...document.querySelectorAll("button")].find((x) => /Export PNG/.test(x.textContent)); const s = b?.closest("article")?.id; b?.click(); return s || "no button"; })()` });
  console.log("clicked:", c.result.result.value);
  let f;
  for (let i = 0; i < 60 && !f; i++) { await sleep(500); f = readdirSync(dir).find((x) => x.endsWith(".png")); }
  if (f) {
    await sleep(500);
    const b = readFileSync(path.join(dir, f));
    const w = b.readUInt32BE(16), h = b.readUInt32BE(20);
    console.log(`saved: ${f}, ${w}x${h}, ${Math.round(b.length / 1024)} KB`);
    code = b.subarray(1, 4).toString() === "PNG" && w === 1920 && h === 1080 ? 0 : 1;
  } else console.log("no file after 30s");
  await send("Browser.close");
} finally {
  p.kill();
}
process.exit(code);
