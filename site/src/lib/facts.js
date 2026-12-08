// Declutter (docs/declutter-brief.md): one dot per fact, fact text with the period as a short "since <year>",
// and short headlines. The pack JSON is unchanged; this only decides how a fact is shown on screen. Every number
// shown is taken from the generated fact text itself (pattern-matched), never typed.

// "warn" = may be incomplete, or clear but to verify: the only state shown on screen ("Check before air" flag).
// "ok" (clear) and "no" (coverage not audited) show nothing (Aryan, 8 Dec 2026).
export const DOT = {
  ok: { label: "Checked", color: "var(--dot-ok)" },
  warn: { label: "Check before air", color: "var(--dot-warn)" },
  no: { label: "Not checked", color: "var(--dot-no)" },
};
export function dotOf(coverage, toVerify) {
  if (coverage === "clear") return toVerify ? "warn" : "ok";
  if (coverage === "gap") return "warn";
  return "no";
}

const URL = /\s*\(https?:[^)]*\)/g;
export const noUrl = (s) => (s || "").replace(URL, "");

// Career-period rule (Aryan, 24 Nov 2026): keep a short grey "since <year>" right after the scope in the text; the rest
// of the detail (innings counts, "in the data", "not a career figure") goes behind (i).
//   "... against 58.54 in all ODIs in the data since 2008 (302 innings)." -> "... against 58.54 in all ODIs [since 2008]."
//   "... in Tests (data since 2001), in 197 balls."                        -> "... in Tests [since 2001], in 197 balls."
// Returns parts = [before, since|null, after] and scope (for the (i) details).
export function splitFact(text) {
  const t = noUrl(text);
  let m = t.match(/^(.*?)\s+in the data since (\d{4}) \(([^)]+)\)(.*)$/);
  if (m) return { parts: [m[1], `since ${m[2]}`, m[4]], scope: `in the data since ${m[2]}, ${m[3]}; not a career figure` };
  m = t.match(/^(.*?)\s*\(data since (\d{4})\)(.*)$/);
  // "... (data since 2023) since February 2023: ..." already names a period: the grey year would read twice.
  if (m) return { parts: [m[1], /^\s+since\s/.test(m[3]) ? null : `since ${m[2]}`, m[3]], scope: `in the data since ${m[2]}; Cricsheet can miss matches` };
  return { parts: [t, null, ""], scope: null };
}
export const plainFact = (text) => { const { parts: [a, s, b] } = splitFact(text); return `${a}${s ? ` ${s}` : ""}${b}`; };

// Short headline (max ~8 words) from a fact's own generated text, by fact kind. Falls back to the plain sentence.
const sur = (name) => name.trim().split(/\s+/).pop();
const RULES = [
  [/^(.+?) has faced (\d+) balls of (pace|spin) in a row without being out to it/, (m) => `${sur(m[1])}: ${m[2]} balls of ${m[3]}, no dismissal`],
  [/^(.+?) has bowled (\d+) balls in a row without conceding a six/, (m) => `${sur(m[1])}: ${m[2]} balls without a six`],
  [/^(.+?) has never dismissed (.+?) in /, (m) => `${sur(m[1])} has never dismissed ${sur(m[2])}`],
  [/^(.+?) has dismissed (.+?) (\d+) times/, (m) => `${sur(m[1])} has dismissed ${sur(m[2])} ${m[3]} times`],
  [/^(.+?) have won the toss in their last (\d+) matches/, (m) => `${m[1]}: ${m[2]} tosses won in a row`],
  [/^(.+?) have won their last (\d+) matches/, (m) => `${m[1]}: ${m[2]} wins in a row`],
  [/^(.+?) have lost their last (\d+) matches/, (m) => `${m[1]}: ${m[2]} defeats in a row`],
  [/^(.+?) have not won any of their (\d+) matches at (.+?)(?: in |\.|$)/, (m) => `${m[1]}: 0 from ${m[2]} at ${m[3].split(",")[0]}`],
  [/^(.+?) have won all of their (\d+) matches at (.+?)(?: in |\.|$)/, (m) => `${m[1]}: ${m[2]} from ${m[2]} at ${m[3].split(",")[0]}`],
  [/^(.+?) have not beaten (.+?) in .*?: (\d+) matches without a win/, (m) => `${m[1]}: ${m[3]} without a win v ${m[2]}`],
  [/^The highest total in (.+?) matches in .*? is (\S+) by (.+?) \(/, (m) => `${m[1]} record: ${m[2]} by ${m[3]}`],
  [/^The highest individual score in (.+?) matches in .*? is (\d+\*?)(?: off \d+)? by (.+?) \(/, (m) => `${m[1]} best: ${m[2]} by ${sur(m[3])}`],
  [/^(.+?) averages ([\d.]+) at (.+?) \(/, (m) => `${sur(m[1])} averages ${m[2]} at ${m[3].split(",")[0]}`],
  [/^(.+?) needs (\d+) (?:runs?|wickets?) for (.+?)\.?$/, (m) => `${sur(m[1])} needs ${m[2]} for ${m[3]}`],
];
export function headlineOf(text) {
  const t = noUrl(text);
  for (const [re, f] of RULES) { const m = t.match(re); if (m) return f(m); }
  return plainFact(t).replace(/\.$/, "");
}
