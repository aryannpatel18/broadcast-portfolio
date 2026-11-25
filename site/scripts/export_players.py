"""
Player profiles (docs/site-ia-plan.md, stage 4) -> site/public/data/players/<id>.json, plus public/data/search.json (players,
teams, matches, competitions) and src/data/players_index.json (browse). Fetched per page, never bundled.
Scope (Aryan, 24 Nov 2026): anyone who batted or bowled since 2023-01-01 for a FULL-MEMBER team in an international, or in a
league we carry. Numbers by competition, never added across competitions or formats; every row says "in the data since
<season>" (never "career"); official totals from data/career_totals.csv shown beside them with their as-of date.
Matchups: per format family (all T20 in the data = T20Is + leagues, labelled; ODIs; Tests), 30+ balls.
"""
import json
import sys
from pathlib import Path

import pandas as pd

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.path.insert(0, str(ROOT))
from packs.data import deliveries, matches, player_names  # noqa: E402

OUT = SITE / "public" / "data" / "players"
OUT.mkdir(parents=True, exist_ok=True)
FULL = {"India", "Australia", "England", "South Africa", "New Zealand", "Pakistan", "Sri Lanka", "West Indies", "Bangladesh",
        "Afghanistan", "Zimbabwe", "Ireland"}
INTL = ["t20i_m", "t20i_w", "odi_m", "odi_w", "test_m", "test_w"]
LEAGUES = ["ipl", "wpl", "bbl", "wbbl", "sa20", "hundred_m", "hundred_w", "cpl", "wcpl", "mlc", "ilt20"]
LABEL = {"t20i_m": "T20Is", "t20i_w": "T20Is", "odi_m": "ODIs", "odi_w": "ODIs", "test_m": "Tests", "test_w": "Tests", "ipl": "IPL", "wpl": "WPL",
         "bbl": "BBL", "wbbl": "WBBL", "sa20": "SA20", "hundred_m": "The Hundred", "hundred_w": "The Hundred", "cpl": "CPL", "wcpl": "WCPL",
         "mlc": "MLC", "ilt20": "ILT20"}
FAMILY = {c: ("Test" if c.startswith("test") else "ODI" if c.startswith("odi") else "T20") for c in INTL + LEAGUES}
FAMILY["hundred_m"] = FAMILY["hundred_w"] = None  # 100-ball: kept out of the T20 matchup family (same rule as the graphics)
COVER = {c: ("may be incomplete: Cricsheet withholds Afghanistan matches and misses some older ones" if c in INTL else "not checked: league matches in the data") for c in INTL + LEAGUES}
NAMES = player_names()
KIND = dict(pd.read_csv(ROOT / "data" / "bowler_kind.csv").dropna(subset=["kind"])[["player_id", "kind"]].values)
CT = pd.read_csv(ROOT / "data" / "career_totals.csv")
_PN = pd.read_csv(ROOT / "data" / "player_names.csv").dropna(subset=["full_name"]).set_index("player")
FULLNAME = _PN.full_name.to_dict()
KNOWN = _PN.known_as.dropna().to_dict()
ROLES = pd.read_csv(ROOT / "analysis" / "match_swingers" / "outputs" / "roles.csv")
MIDX = SITE / "public" / "data" / "matches" / "index.json"
PAGED = {m["id"] for m in json.loads(MIDX.read_text(encoding="utf-8"))} if MIDX.exists() else set()
M = matches().set_index("match_id")
SINCE = "2023-01-01"

# ---------------------------------------------------------------- 1. who is in scope
scope = set()
D = {}
for c in INTL + LEAGUES:
    d = deliveries(c)
    d = d[~d.is_super_over]
    D[c] = d
    r = d[d.date >= SINCE]
    if c in INTL:
        scope |= set(r[r.batting_team.isin(FULL)].batter_id) | set(r[r.bowling_team.isin(FULL)].bowler_id)
    else:
        scope |= set(r.batter_id) | set(r.bowler_id)
scope = {p for p in scope if isinstance(p, str) and not p.startswith("unreg:")}
print(f"  players in scope: {len(scope)}")

# ---------------------------------------------------------------- 2. per competition aggregates (vectorised)
prof = {p: {"comps": [], "bat_recent": [], "bowl_recent": [], "teams": {}, "first": None, "last": None} for p in scope}
mu_rows = []
for c, d in D.items():
    d = d[d.batter_id.isin(scope) | d.bowler_id.isin(scope)]
    if not len(d):
        continue
    inn = d.groupby(["batter_id", "match_id", "innings"]).agg(runs=("batter_runs", "sum"), balls=("ball_faced", "sum"), date=("date", "first"),
                                                              team=("batting_team", "first"), opp=("bowling_team", "first"), season=("season", "first"),
                                                              fours=("is_four", "sum"), sixes=("is_six", "sum")).reset_index()
    outs = d[d.player_dismissed_id.notna()].groupby(["player_dismissed_id", "match_id", "innings"]).size().rename("out").reset_index()
    inn = inn.merge(outs, left_on=["batter_id", "match_id", "innings"], right_on=["player_dismissed_id", "match_id", "innings"], how="left").drop(columns="player_dismissed_id")
    inn["out"] = inn.out.fillna(0).astype(int).clip(upper=1)
    sp = d.groupby(["bowler_id", "match_id", "innings"]).agg(runs=("bowler_runs", "sum"), balls=("is_legal", "sum"), wkts=("is_bowler_wicket", "sum"),
                                                             date=("date", "first"), team=("bowling_team", "first"), opp=("batting_team", "first"),
                                                             season=("season", "first")).reset_index()
    bpo = 5 if c.startswith("hundred") else 6
    for p, g in inn[inn.batter_id.isin(scope)].groupby("batter_id"):
        P = prof[p]
        row = {"comp": c, "label": LABEL[c], "family": FAMILY[c], "cover": COVER[c]}
        hs = g.loc[g.runs.idxmax()]
        row["bat"] = {"inns": int(len(g)), "runs": int(g.runs.sum()), "balls": int(g.balls.sum()), "outs": int(g.out.sum()),
                      "sr": round(100 * g.runs.sum() / g.balls.sum(), 1) if g.balls.sum() else None,
                      "avg": round(g.runs.sum() / g.out.sum(), 1) if g.out.sum() else None, "50s": int(((g.runs >= 50) & (g.runs < 100)).sum()),
                      "100s": int((g.runs >= 100).sum()), "hs": f"{int(hs.runs)}{'' if hs.out else '*'}", "4s": int(g.fours.sum()), "6s": int(g.sixes.sum())}
        row["since"] = str(g.season.min())
        row["matchesB"] = int(g.match_id.nunique())
        P["comps"].append(row)
        P["bat_recent"] += [{"date": f"{r.date:%Y-%m-%d}", "comp": LABEL[c], "team": r.team, "opp": r.opp, "runs": int(r.runs), "balls": int(r.balls),
                             "out": bool(r.out), "id": int(r.match_id), "page": int(r.match_id) in PAGED} for r in g.itertuples()]
        P["teams"][LABEL[c]] = g.sort_values("date").team.iloc[-1]
        P.setdefault("teamComps", {})[c] = P["teams"][LABEL[c]]
    for p, g in sp[sp.bowler_id.isin(scope)].groupby("bowler_id"):
        P = prof[p]
        row = next((r for r in P["comps"] if r["comp"] == c), None)
        if row is None:
            row = {"comp": c, "label": LABEL[c], "family": FAMILY[c], "cover": COVER[c], "since": str(g.season.min())}
            P["comps"].append(row)
        best = g.sort_values(["wkts", "runs"], ascending=[False, True]).iloc[0]
        row["bowl"] = {"inns": int(len(g)), "wkts": int(g.wkts.sum()), "balls": int(g.balls.sum()), "runs": int(g.runs.sum()),
                       "econ": round(bpo * g.runs.sum() / g.balls.sum(), 2) if g.balls.sum() else None,
                       "avg": round(g.runs.sum() / g.wkts.sum(), 1) if g.wkts.sum() else None,
                       "best": f"{int(best.wkts)}/{int(best.runs)}", "5w": int((g.wkts >= 5).sum())}
        row["since"] = min(row["since"], str(g.season.min()))
        P["bowl_recent"] += [{"date": f"{r.date:%Y-%m-%d}", "comp": LABEL[c], "team": r.team, "opp": r.opp, "wkts": int(r.wkts), "runs": int(r.runs),
                              "overs": f"{int(r.balls) // bpo}.{int(r.balls) % bpo}", "id": int(r.match_id), "page": int(r.match_id) in PAGED} for r in g.itertuples()]
        P["teams"].setdefault(LABEL[c], g.sort_values("date").team.iloc[-1])
        P.setdefault("teamComps", {}).setdefault(c, P["teams"][LABEL[c]])
    if FAMILY[c]:
        mu_rows.append(d[["batter_id", "bowler_id", "batter_runs", "ball_faced", "is_bowler_wicket", "player_dismissed_id"]].assign(family=FAMILY[c], comp=c))

# ---------------------------------------------------------------- 3. matchups and bowler-type split per format family
MU = pd.concat(mu_rows)
MU["out"] = MU.is_bowler_wicket & (MU.player_dismissed_id == MU.batter_id)
MU["kind"] = MU.bowler_id.map(KIND)
bb = MU.groupby(["family", "batter_id", "bowler_id"]).agg(balls=("ball_faced", "sum"), runs=("batter_runs", "sum"), outs=("out", "sum")).reset_index()
bb = bb[bb.balls >= 30]
comps_in = MU.groupby("family").comp.unique().to_dict()
ty = MU[MU.batter_id.isin(scope)].groupby(["family", "batter_id", "kind"], dropna=False).agg(balls=("ball_faced", "sum"), runs=("batter_runs", "sum"), outs=("out", "sum")).reset_index()


def mu_list(df, who, other):
    df = df.assign(sr=(100 * df.runs / df.balls).round(1))
    return [{"name": NAMES.get(r[other], r[other]), "balls": int(r.balls), "runs": int(r.runs), "outs": int(r.outs), "sr": float(r.sr)} for _, r in df.iterrows()]


# ---------------------------------------------------------------- 4. write profiles
search_players = []
for p, P in prof.items():
    if not P["comps"]:
        continue
    sc = NAMES.get(p, p)
    full = FULLNAME.get(sc)
    mus = {}
    for fam in ("T20", "ODI", "Test"):
        a = bb[(bb.family == fam) & (bb.batter_id == p)]
        b = bb[(bb.family == fam) & (bb.bowler_id == p)]
        t = ty[(ty.family == fam) & (ty.batter_id == p)]
        if not (len(a) or len(b) or len(t)):
            continue
        known = t[t.kind.notna()]
        mus[fam] = {"comps": sorted({r["label"] for r in P["comps"] if r["family"] == fam}),
                    "v_bowlers": {"most_outs": mu_list(a[a.outs > 0].sort_values(["outs", "balls"], ascending=[False, True]).head(3), "batter_id", "bowler_id"),
                                  "best": mu_list(a.assign(s=a.runs / a.balls).sort_values("s", ascending=False).head(3), "batter_id", "bowler_id")},
                    "v_batters": {"most_outs": mu_list(b[b.outs > 0].sort_values(["outs", "balls"], ascending=[False, True]).head(3), "bowler_id", "batter_id"),
                                  "toughest": mu_list(b.assign(s=b.runs / b.balls).sort_values("s", ascending=False).head(3), "bowler_id", "batter_id")},
                    "types": [{"kind": r.kind, "balls": int(r.balls), "runs": int(r.runs), "outs": int(r.outs), "sr": round(100 * r.runs / r.balls, 1) if r.balls else None}
                              for r in known.itertuples()],
                    "typeKnownPct": round(100 * known.balls.sum() / t.balls.sum(), 1) if t.balls.sum() else None}
    ct = CT[CT.player.isin([sc, full])]
    sw = ROLES[ROLES.pid == p]
    allrec = sorted(P["bat_recent"], key=lambda r: r["date"])
    last = max([r["date"] for r in P["bat_recent"] + P["bowl_recent"]])
    first = min([r["date"] for r in P["bat_recent"] + P["bowl_recent"]])
    kn = KNOWN.get(sc) if full else None
    out = {"id": p, "name": kn or full or sc, "formal": full if kn and kn != full else None, "scorecard": sc, "fullNameSourced": bool(full), "teams": P["teams"], "teamComps": P.get("teamComps", {}), "first": first, "last": last,
           "comps": sorted(P["comps"], key=lambda r: (["test_m", "test_w", "odi_m", "odi_w", "t20i_m", "t20i_w"] + LEAGUES).index(r["comp"])),
           "recentBat": allrec[-10:][::-1], "recentBowl": sorted(P["bowl_recent"], key=lambda r: r["date"])[-10:][::-1],
           "matchups": mus,
           "official": [{"format": r.format, "matches": None if pd.isna(r.matches) else int(r.matches), "runs": None if pd.isna(r.runs) else int(r.runs),
                         "wickets": None if pd.isna(r.wickets) else int(r.wickets), "asOf": r.as_of, "source": r.source_url} for r in ct.itertuples()],
           "swing": [{"comp": r.comp, "period": r.period, "role": r.role, "mainRole": r.main_role, "matches": int(r.matches), "adj": round(float(r.adj), 2),
                      "margin": round(float(r.adj_margin), 2), "verdict": r.adj_verdict} for r in sw.itertuples()]}
    (OUT / f"{p}.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    main = max(out["comps"], key=lambda r: (r.get("bat", {}).get("inns", 0) + r.get("bowl", {}).get("inns", 0)))
    search_players.append({"t": "p", "id": p, "n": kn or full or sc, "s": sc, **({"f": full} if kn and kn != full else {}), "tm": sorted(set(P["teams"].values()))[:4], "c": main["label"], "last": last[:4]})

# ---------------------------------------------------------------- 5. search index (players, teams, matches, competitions)
hubs = json.loads((SITE / "src" / "data" / "hubs.json").read_text(encoding="utf-8"))
mi = json.loads(MIDX.read_text(encoding="utf-8")) if MIDX.exists() else []
teams = sorted({t for x in mi for t in x["teams"]})
search = {"players": sorted(search_players, key=lambda x: x["n"]),
          "teams": [{"t": "t", "n": t} for t in teams],
          "matches": [{"t": "m", "id": x["id"], "n": " v ".join(x["teams"]), "d": x["date"], "c": x["compLabel"]} for x in mi],
          "comps": [{"t": "c", "k": h["key"], "n": h["title"], "k2": h["kicker"]} for h in hubs]}
(SITE / "public" / "data" / "search.json").write_text(json.dumps(search, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(f"  players: {len(search_players)} profiles; search index: {len(search_players)} players, {len(teams)} teams, {len(mi)} matches, {len(hubs)} competitions")
