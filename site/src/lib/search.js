// Site-wide search over /data/search.json (players, teams, matches, competitions), loaded once on first use.
// Match = every query token is a prefix of some word in the item's text (full name, scorecard name, teams, competition).
let cache = null;
export function loadIndex() {
  if (!cache) cache = fetch("/data/search.json").then((r) => r.json()).then((d) => {
    const norm = (s) => (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
    const add = (x, text) => ({ ...x, _w: norm(text).split(/[^a-z0-9|]+/).filter(Boolean) });
    return {
      players: d.players.map((x) => add(x, `${x.n} ${x.s} ${x.f || ""} ${x.tm.join(" ")}`)),
      teams: d.teams.map((x) => add(x, x.n)),
      matches: d.matches.map((x) => add(x, `${x.n} ${x.c} ${x.d.slice(0, 4)}`)),
      comps: d.comps.map((x) => add(x, `${x.n} ${x.k2} ${x.k}`)),
      norm,
    };
  });
  return cache;
}

export function search(idx, q, limit = 8) {
  const toks = idx.norm(q).split(/[^a-z0-9]+/).filter(Boolean);
  if (!toks.length) return { players: [], teams: [], matches: [], comps: [] };
  const hit = (x) => toks.every((t) => x._w.some((w) => w.startsWith(t)));
  const score = (x) => (x._w[0]?.startsWith(toks[0]) ? 0 : 1);
  const run = (list, n) => list.filter(hit).sort((a, b) => score(a) - score(b)).slice(0, n);
  return { comps: run(idx.comps, 4), players: run(idx.players, limit), teams: run(idx.teams, 4),
    matches: run(idx.matches, limit).sort((a, b) => b.d.localeCompare(a.d)) };
}

export const hrefOf = (x) => (x.t === "p" ? `/players/${x.id}` : x.t === "m" ? `/matches/${x.id}` : x.t === "c" ? `/competitions/${x.k}`
  : `/matches/results?team=${encodeURIComponent(x.n)}`);
export const labelOf = (x) => (x.t === "p" ? `${x.n}${x.n !== x.s ? ` (${x.s})` : ""}` : x.n);
export const subOf = (x) => (x.t === "p" ? `${x.tm.join(", ")} · ${x.c} · last played ${x.last}` : x.t === "m" ? `${x.c} · ${x.d}` : x.t === "c" ? x.k2 : "Team: all results");
