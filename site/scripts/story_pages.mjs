// Build step (after `vite build`): link-preview HTML for /stories/<slug>. X and LinkedIn read the raw HTML and don't run
// the app, so each story gets its own copy of index.html with its title, description and Open Graph / Twitter tags.
// Written to dist/_pages/stories/<slug>.html; public/.htaccess (live) and vite.config.js (npm run preview) serve it at
// /stories/<slug>. Kept out of dist/stories/ on purpose: a real folder there would break the /stories route on Apache.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { SITE_URL } from "../src/lib/contact.js";

const dist = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "dist");
const { stories } = JSON.parse(readFileSync(path.join(dist, "..", "src", "data", "storyList.json"), "utf8"));
const html = readFileSync(path.join(dist, "index.html"), "utf8");
const esc = (s) => s.replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;");
const DROP = /\s*(<title>[\s\S]*?<\/title>|<link rel="canonical"[^>]*>|<meta property="og:[^>]*>|<meta name="(description|twitter:[^"]*)"[^>]*>)/g;

mkdirSync(path.join(dist, "_pages", "stories"), { recursive: true });
for (const s of stories) {
  const img = `/story-images/${s.slug}-${s.image}.png`;
  if (!existsSync(path.join(dist, img))) throw new Error(`story_pages: ${img} is missing; run node scripts/export_story_png.mjs`);
  const png = readFileSync(path.join(dist, img));
  const w = png.readUInt32BE(16), h = png.readUInt32BE(20);
  if (w !== 1200 || h !== 675) throw new Error(`story_pages: ${img} is ${w}x${h}, expected 1200x675`);
  const url = `${SITE_URL}/stories/${s.slug}`;
  const og = { "og:type": "article", "og:site_name": "Aryan Patel", "og:url": url, "og:title": s.title, "og:description": s.summary,
    "og:image": SITE_URL + img, "og:image:type": "image/png", "og:image:width": w, "og:image:height": h, "og:image:alt": s.title };
  const tw = { "twitter:card": "summary_large_image", "twitter:title": s.title, "twitter:description": s.summary, "twitter:image": SITE_URL + img, "twitter:image:alt": s.title };
  const tags = [`<title>${esc(s.title)} · Aryan Patel</title>`, `<link rel="canonical" href="${url}" />`, `<meta name="description" content="${esc(s.summary)}" />`,
    ...Object.entries(og).map(([k, v]) => `<meta property="${k}" content="${esc(String(v))}" />`),
    ...Object.entries(tw).map(([k, v]) => `<meta name="${k}" content="${esc(v)}" />`)];
  writeFileSync(path.join(dist, "_pages", "stories", `${s.slug}.html`), html.replace(DROP, "").replace("</head>", () => `  ${tags.join("\n    ")}\n  </head>`));
  console.log(`story_pages: /stories/${s.slug} -> ${SITE_URL}${img}`);
}
