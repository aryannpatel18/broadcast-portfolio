// Publish the built site to the `deploy` branch on origin (Hostinger auto-deploys from it). Run via `npm run deploy`,
// which builds first. The branch holds ONLY the contents of dist/ at its root (index.html, .htaccess, assets/, data/,
// downloads/ ...), as one fresh commit each time (force-pushed: no build history piles up in the repo). main is untouched.
// (gh-pages was tried first: on Windows it fails with ENAMETOOLONG on ~8,000 files, so this does the same with plain git.)
import { execFileSync } from "node:child_process";
import { cpSync, existsSync, mkdirSync, readdirSync, rmSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const site = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const dist = path.join(site, "dist");
if (!existsSync(path.join(dist, "index.html")) || !existsSync(path.join(dist, ".htaccess"))) throw new Error("deploy: dist/ is missing index.html or .htaccess; run the build first");
const git = (args, cwd = site) => execFileSync("git", args, { cwd, encoding: "utf8", stdio: ["ignore", "pipe", "inherit"] }).trim();

const remote = git(["remote", "get-url", "origin"]);
const sha = git(["rev-parse", "--short", "HEAD"]);
const dirty = git(["status", "--porcelain", "--", "."]) ? " (uncommitted changes)" : "";
const tmp = path.join(os.tmpdir(), "broadcast-deploy");
rmSync(tmp, { recursive: true, force: true });
mkdirSync(tmp, { recursive: true });
cpSync(dist, tmp, { recursive: true });            // dotfiles included (.htaccess)
const files = (d) => readdirSync(d, { withFileTypes: true }).filter((e) => e.name !== ".git").reduce((n, e) => n + (e.isDirectory() ? files(path.join(d, e.name)) : 1), 0);

git(["init", "-q", "-b", "deploy"], tmp);
git(["config", "core.autocrlf", "false"], tmp);   // ship the bytes exactly as built
git(["config", "core.longpaths", "true"], tmp);
git(["add", "-A"], tmp);
git(["-c", "user.name=deploy", "-c", "user.email=deploy@localhost", "commit", "-q", "-m", `Deploy built site from main ${sha}${dirty}`], tmp);
git(["push", "-q", "-f", remote, "deploy"], tmp);
console.log(`deploy: ${files(tmp)} files pushed to origin/deploy (built from ${sha}${dirty})`);
rmSync(tmp, { recursive: true, force: true });
