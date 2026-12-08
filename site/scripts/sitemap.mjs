// Writes dist/sitemap.xml and dist/robots.txt for https://broadcast.aryananalyst.com (run after vite build).
// Pages come from the one page registry (src/lib/pages.js); pages marked `soon` are left out.
import { writeFileSync } from "node:fs";
import { PAGES } from "../src/lib/pages.js";
import { SITE_URL } from "../src/lib/contact.js";

const urls = PAGES.filter((p) => !p.soon).map((p) => `${SITE_URL}${p.path === "/" ? "/" : p.path}`);
writeFileSync("dist/sitemap.xml", `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.map((u) => `  <url><loc>${u}</loc></url>`).join("\n")}\n</urlset>\n`);
writeFileSync("dist/robots.txt", `User-agent: *\nAllow: /\n\nSitemap: ${SITE_URL}/sitemap.xml\n`);
console.log(`sitemap.xml: ${urls.length} pages`);
