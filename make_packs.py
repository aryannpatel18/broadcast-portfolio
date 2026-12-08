"""
Builds a notes pack for every fixture in data/fixtures.csv from the latest processed data.

    data\\.venv\\Scripts\\python make_packs.py            all fixtures from today
    data\\.venv\\Scripts\\python make_packs.py <slug>     one pack

Writes site/src/data/packs/<slug>.json and site/src/data/packs/index.json.
Provisional fixtures are built but marked published=false (only official fixtures are published).
"""
import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd

from packs import sections as S
from packs.data import DATA, deliveries, grounds, matches, slugify
from packs.facts import Facts
from packs.recent import team_gaps
from packs.current_squads import current_squads

OUT = Path(__file__).resolve().parent / "site" / "src" / "data" / "packs"
DRAFTS = DATA / "packs_draft"
SCOPE = {"t20i_m": "in T20Is", "t20i_w": "in T20Is", "odi_m": "in ODIs", "odi_w": "in ODIs", "test_m": "in Tests",
         "test_w": "in Tests", "bbl": "in the BBL", "sa20": "in the SA20", "ilt20": "in the ILT20", "ipl": "in the IPL",
         "wpl": "in the WPL"}


def held():
    """Packs Aryan holds back (published_packs.csv, column hold = yes)."""
    f = DATA / "published_packs.csv"
    if not f.exists():
        return set()
    p = pd.read_csv(f).fillna("")
    return set(p.loc[p.get("hold", "").astype(str).str.lower().eq("yes"), "slug"]) if "hold" in p else set()


# Exact-count fact kinds that must never survive on a coverage gap (COVERAGE RULE).
EXACT = ("streak", "drought", "not beaten", "in a row", "milestone")


def auto_checks(fx, p):
    """Automated checks for auto-publishing (24 Nov 2026). Returns the list of failures (empty = auto-checked).
    pipeline.py and validate.py have already passed (refresh.py stops otherwise)."""
    fail = []
    if fx.status != "official":
        fail.append("fixture not official")
    if not isinstance(fx.source_url, str) or not fx.source_url.startswith("http"):
        fail.append("no source URL for the fixture")
    if "TBD" in (fx.team1, fx.team2):
        fail.append("teams not known")
    if fx.venue not in grounds():
        fail.append(f"ground not in grounds.csv: {fx.venue}")
    if isinstance(fx.notes, str) and "CHECK" in fx.notes:
        fail.append("fixture row marked CHECK")
    for x in p["facts"]["top"]:
        if x.get("coverage") not in ("clear", "gap", "unchecked"):
            fail.append(f"fact without a coverage tag: {x['text'][:40]}")
        if x.get("coverage") == "gap" and any(k in x.get("kind", "") for k in EXACT):
            fail.append(f"exact count on a coverage gap: {x['text'][:40]}")
    for x in p["milestones"]:
        if "official total" not in x.get("basis", ""):
            fail.append(f"milestone not from career_totals.csv: {x['player']}")
    return fail


def verified():
    """Packs Aryan has ticked off (published_packs.csv, column verified = yes)."""
    f = DATA / "published_packs.csv"
    if not f.exists():
        return set()
    p = pd.read_csv(f).fillna("")
    return set(p.loc[p.get("verified", "").astype(str).str.lower().eq("yes"), "slug"]) if "verified" in p else set()


def cricinfo_search(q):
    from urllib.parse import quote_plus
    return f"https://www.espncricinfo.com/search?q={quote_plus(q)}"


def write_verify(p):
    """analysis/verify/<slug>.md: every milestone and unique fact, with a Cricinfo link, to tick off by hand."""
    fx = p["fixture"]
    lines = [f"# Verify: {fx['team1']} v {fx['team2']}, {fx['match_no']} ({fx['date']})", "",
             f"Data through {p['dataThrough']}. Tick each line on ESPNcricinfo. When all are done, set `verified` to `yes` "
             f"for `{p['slug']}` in data/published_packs.csv; the pack then shows \"verified\".", "",
             "## Milestones (official total + later matches in the data)", ""]
    for x in p["milestones"]:
        lines.append(f"- [ ] {x['player']} needs {x['needs']} for {x['what']} ({x['now']:,} now). Basis: {x['basis']}. "
                     f"[Cricinfo]({cricinfo_search(x['player'])})")
    if not p["milestones"]:
        lines.append("- none")
    for x in p.get("milestonesDropped", []):
        lines.append(f"- dropped (coverage gap): {x['player']} {x['what']}: {x['why']}")
    lines += ["", "## Did you know facts", ""]
    for x in p["facts"]["top"]:
        cov = {"gap": "MAY BE INCOMPLETE", "unchecked": "coverage not checked", "clear": "coverage clear"}[x["coverage"]]
        lines.append(f"- [ ] {x['text']} (sample: {x['sample']}; {cov}: {x['coverage_note']}; period from {x['period_from']}) "
                     f"[Cricinfo]({cricinfo_search(fx['team1'] + ' v ' + fx['team2'])})")
    for x in p["facts"]["dropped"]:
        lines.append(f"- dropped: {x['text']} ({x['why']})")
    out = Path(__file__).resolve().parent / "analysis" / "verify"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{p['slug']}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def load_override(slug):
    f = DATA / "squads" / f"{slug}.csv"
    if not f.exists():
        return None
    s = pd.read_csv(f)
    return {t: list(g["player_id"]) for t, g in s.groupby("team")}


def build(fx):
    m_all = matches()
    m = m_all[m_all.comp == fx.competition].sort_values(["date", "match_id"])
    d = deliveries(fx.competition)
    # Squads: data/squads/<slug>.csv if present, else the season's official squad file (BBL|16, WPL 2027: packs/current_squads.py),
    # else each team's last 2 matches. Star matchups and facts may only use players in the two actual squads (Aryan, 8 Dec 2026).
    ov, ov_label = load_override(fx.slug), "squad file"
    if ov is None:
        ov, ov_label = current_squads(fx.competition, fx.series)
    sq, sq_src = S.squads(fx, m, ov)
    sq_src = {t: (ov_label if v == "squad file" else v) for t, v in sq_src.items()}
    venues = grounds().get(fx.venue, [])
    S.DROPPED_MILESTONES.clear()
    ms = S.milestones(fx, d, sq)
    pack = {
        # Published = official fixture that passes auto_checks() and is not held (published_packs.csv hold = yes).
        "slug": fx.slug, "published": None, "status": fx.status,
        "verified": fx.slug in verified(),
        "fixture": {k: (None if pd.isna(v) else v) for k, v in fx._asdict().items() if k not in ("Index",)},
        "dataThrough": f"{m_all.date.max():%Y-%m-%d}", "scope": SCOPE.get(fx.competition, ""),
        "squads": {t: {"source": sq_src[t], "n": len(ids)} for t, ids in sq.items()},
        "dataGap": {t: team_gaps(fx.competition, t) for t in (fx.team1, fx.team2)},
        "h2h": S.head_to_head(fx, m), "form": S.form(fx, m), "series": S.series(fx, m, d),
        "captains": S.captain_records(fx, m, d), "venue": S.venue(fx, m, d, venues),
        "phases": S.phases(fx, m, d), "paceSpin": S.pace_spin(fx, m, d),
        "matchups": S.matchups(fx, d, sq), "players": S.players(fx, d, sq), "milestones": ms,
        "officialCoverage": S.official_coverage(fx, sq), "milestonesDropped": list(S.DROPPED_MILESTONES),
    }
    pack["facts"] = Facts(fx, m, d, sq, venues, SCOPE.get(fx.competition, "")).run(ms)
    pack["checks"] = auto_checks(fx, pack)
    pack["held"] = fx.slug in held()
    pack["published"] = not pack["checks"] and not pack["held"]
    return pack


def main():
    f = pd.read_csv(DATA / "fixtures.csv")
    f = f[(f.team1 != "TBD") & (f.status != "cancelled")].copy()
    f["slug"] = [slugify(r.date, r.team1, "v", r.team2, r.match_no) for r in f.itertuples()]
    only = sys.argv[1] if len(sys.argv) > 1 else None
    todo = f[f.slug == only] if only else f[f.date >= date.today().isoformat()]
    OUT.mkdir(parents=True, exist_ok=True)
    DRAFTS.mkdir(parents=True, exist_ok=True)
    built = []
    for fx in todo.itertuples():
        p = build(fx)
        # Only published packs go into the site bundle; drafts stay in data/packs_draft/ for review.
        dest = OUT if p["published"] else DRAFTS
        other = DRAFTS if p["published"] else OUT
        (other / f"{fx.slug}.json").unlink(missing_ok=True)
        (dest / f"{fx.slug}.json").write_text(json.dumps(p, indent=1, default=str), encoding="utf-8")
        if p["published"]:
            write_verify(p)
        built.append({"slug": fx.slug, "date": fx.date, "series": fx.series, "teams": f"{fx.team1} v {fx.team2}",
                      "match": fx.match_no, "status": fx.status, "published": p["published"],
                      "competition": fx.competition, "why": p["checks"] or (["held"] if p["held"] else [])})
        print(f"  {fx.slug}: {len(p['facts']['top'])} facts ({p['facts']['all_count']} passed, {len(p['facts']['dropped'])} dropped)")
    idx = OUT / "index.json"
    old = json.loads(idx.read_text(encoding="utf-8")) if idx.exists() else []
    keep = {x["slug"]: x for x in old}
    keep.update({x["slug"]: x for x in built})
    # Past fixtures leave Upcoming: linked to the result once the match is in the data, else "awaiting" (packs/fixture_state.py).
    from packs.fixture_state import state
    byslug = {r.slug: r for r in f.itertuples()}
    for x in keep.values():
        r = byslug.get(x["slug"])
        end = r.end_date if r is not None and isinstance(r.end_date, str) else None
        x["endDate"] = end
        if r is not None:  # ground: short display name + full name (shown behind (i))
            from packs.display import short_ground
            x["venue"], x["venueFull"], x["city"] = short_ground(r.venue), r.venue, r.city
        x.setdefault("competition", r.competition if r is not None else "")
        # Past packs published before the data gap guard existed (25 Nov 2026): their facts weren't guarded, so they come down.
        old_pack = OUT / f"{x['slug']}.json"
        if x["published"] and x["date"] < date.today().isoformat() and x["date"] >= "2026-11-03" and old_pack.exists():
            if "dataGap" not in json.loads(old_pack.read_text(encoding="utf-8")):
                old_pack.replace(DRAFTS / old_pack.name)
                x["published"], x["why"] = False, ["built before the data gap guard"]
        x["state"], x["resultId"] = state(x["competition"], x["date"], end, *x["teams"].split(" v ", 1))
    idx.write_text(json.dumps(sorted(keep.values(), key=lambda x: x["date"], reverse=True), indent=1), encoding="utf-8")
    print(f"packs built: {len(built)}")


if __name__ == "__main__":
    main()
