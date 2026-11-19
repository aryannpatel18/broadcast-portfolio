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

OUT = Path(__file__).resolve().parent / "site" / "src" / "data" / "packs"
DRAFTS = DATA / "packs_draft"
SCOPE = {"t20i_m": "in T20Is", "t20i_w": "in T20Is", "odi_m": "in ODIs", "odi_w": "in ODIs", "test_m": "in Tests",
         "test_w": "in Tests", "bbl": "in the BBL", "sa20": "in the SA20", "ilt20": "in the ILT20", "ipl": "in the IPL",
         "wpl": "in the WPL"}


def approved():
    f = DATA / "published_packs.csv"
    return set(pd.read_csv(f)["slug"]) if f.exists() else set()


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
    sq, sq_src = S.squads(fx, m, load_override(fx.slug))
    venues = grounds().get(fx.venue, [])
    ms = S.milestones(fx, d, sq)
    pack = {
        # Published = confirmed fixture AND listed in data/published_packs.csv (Aryan reviews before more go live).
        "slug": fx.slug, "published": fx.status == "official" and fx.slug in approved(), "status": fx.status,
        "fixture": {k: (None if pd.isna(v) else v) for k, v in fx._asdict().items() if k not in ("Index",)},
        "dataThrough": f"{m_all.date.max():%Y-%m-%d}", "scope": SCOPE.get(fx.competition, ""),
        "squads": {t: {"source": sq_src[t], "n": len(ids)} for t, ids in sq.items()},
        "h2h": S.head_to_head(fx, m), "form": S.form(fx, m), "series": S.series(fx, m, d),
        "captains": S.captain_records(fx, m, d), "venue": S.venue(fx, m, d, venues),
        "phases": S.phases(fx, m, d), "paceSpin": S.pace_spin(fx, m, d),
        "matchups": S.matchups(fx, d, sq), "players": S.players(fx, d, sq), "milestones": ms,
        "officialCoverage": S.official_coverage(fx, sq),
    }
    pack["facts"] = Facts(fx, m, d, sq, venues, SCOPE.get(fx.competition, "")).run(ms)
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
        built.append({"slug": fx.slug, "date": fx.date, "series": fx.series, "teams": f"{fx.team1} v {fx.team2}",
                      "match": fx.match_no, "status": fx.status, "published": p["published"]})
        print(f"  {fx.slug}: {len(p['facts']['top'])} facts ({p['facts']['all_count']} passed, {len(p['facts']['dropped'])} dropped)")
    idx = OUT / "index.json"
    old = json.loads(idx.read_text(encoding="utf-8")) if idx.exists() else []
    keep = {x["slug"]: x for x in old}
    keep.update({x["slug"]: x for x in built})
    idx.write_text(json.dumps(sorted(keep.values(), key=lambda x: x["date"], reverse=True), indent=1), encoding="utf-8")
    print(f"packs built: {len(built)}")


if __name__ == "__main__":
    main()
