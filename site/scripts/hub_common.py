"""Shared season-hub data (BBL and WPL hubs): plain player numbers, key players, venue cards, fixtures, team colours.
Imported by export_bbl.py and export_wpl.py. Everything from data/processed (packs.data) and data/*.csv."""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from packs.data import deliveries, matches, player_names, slugify  # noqa: E402
from packs.fixture_state import state  # noqa: E402
from packs.display import short_ground  # noqa: E402

GAPS = set(pd.read_csv(ROOT / "data" / "processed" / "source_gaps.csv").match_id) if (ROOT / "data" / "processed" / "source_gaps.csv").exists() else set()
_G = pd.read_csv(ROOT / "data" / "grounds.csv").fillna("")
ALIAS = {v: r.ground for r in _G.itertuples() for v in r.cricsheet_venues.split("|") if v}  # renamed grounds -> one ground
KIND = dict(pd.read_csv(ROOT / "data" / "bowler_kind.csv").dropna(subset=["kind"])[["player_id", "kind"]].values)


def player_stats(comp, seasons):
    """pid -> runs, balls faced, outs, wickets, legal balls bowled, runs conceded (super overs excluded)."""
    d = deliveries(comp)
    d = d[d.season.astype(str).isin(seasons) & ~d.is_super_over]
    b = d.groupby("batter_id").agg(runs=("batter_runs", "sum"), bf=("ball_faced", "sum"))
    o = d[d.player_dismissed_id.notna()].groupby("player_dismissed_id").size().rename("outs")
    w = d.groupby("bowler_id").agg(wkts=("is_bowler_wicket", "sum"), bb=("is_legal", "sum"), rc=("bowler_runs", "sum"))
    m = pd.concat([d[["match_id", "batter_id"]].rename(columns={"batter_id": "p"}), d[["match_id", "bowler_id"]].rename(columns={"bowler_id": "p"})]).drop_duplicates().groupby("p").size().rename("m")
    s = b.join(o, how="outer").join(w, how="outer").join(m, how="outer").fillna(0).astype(int)
    return s


def nums(st, pid, role):
    """Plain numbers for a card: batters runs + SR, bowlers wickets + economy."""
    if pid not in st.index:
        return None
    r = st.loc[pid]
    if role == "bat":
        return {"runs": int(r.runs), "bf": int(r.bf), "sr": round(100 * r.runs / r.bf, 1) if r.bf else None, "m": int(r.m)}
    return {"wkts": int(r.wkts), "bb": int(r.bb), "econ": round(6 * r.rc / r.bb, 2) if r.bb else None, "m": int(r.m)}


def key_players(squads, squad_of, roles, st, names, span):
    """4 per team: 2 batters, 2 bowlers (main skill = more balls faced or more balls bowled in the span). Ranked by role-adjusted swing (span) where the player is in the rankings,
    otherwise filled by runs / wickets in the span. squads: team -> list of pids in the data."""
    out = {}
    for team, pids in squads.items():
        picks, used = [], set()
        sub = st[st.index.isin(pids)]
        main = {p: ("bat" if r.bf >= r.bb else "bowl") for p, r in sub.iterrows()}  # main skill: balls faced v balls bowled
        for role, stat in (("bat", "runs"), ("bowl", "wkts")):
            pids_r = [p for p in pids if main.get(p) == role]
            r = roles[(roles.role == role) & roles.pid.isin(pids_r) & ~roles.pid.isin(used)].sort_values("adj", ascending=False)
            chosen = [{"pid": x.pid, "basis": "swing", "adj": round(float(x.adj), 2), "margin": round(float(x.adj_margin), 2),
                       "verdict": x.adj_verdict, "role": x.main_role} for x in r.head(2).itertuples()]
            if len(chosen) < 2:
                have = {c["pid"] for c in chosen} | used
                rest = st[st.index.isin(pids_r) & ~st.index.isin(have)].sort_values(stat, ascending=False)
                rest = rest[rest[stat] > 0]
                chosen += [{"pid": p, "basis": stat, "adj": None, "margin": None, "verdict": None, "role": "batting" if role == "bat" else "bowling"}
                           for p in rest.index[: 2 - len(chosen)]]
            used |= {c["pid"] for c in chosen}
            for c in chosen:
                picks.append({"pid": c["pid"], "name": names.get(c["pid"], c["pid"]), "kind": role, **{k: v for k, v in c.items() if k != "pid"},
                              "nums": nums(st, c["pid"], role), "span": span})
        out[team] = picks
    return out


def venue_cards(comp, seasons, venues=None, label=None):
    """One card per ground: matches, par (avg first innings), batting first v chasing, spin share of balls where the bowler
    type is known (type_known_pct shown with it). Source-gap matches left out."""
    M = matches()
    m = M[(M.comp == comp) & M.season.astype(str).isin(seasons) & ~M.match_id.isin(GAPS)]
    if venues:
        m = m[m.venue.isin(venues)]
    m = m.assign(venue=m.venue.map(lambda v: ALIAS.get(v, v)))
    d = deliveries(comp)
    d = d[d.match_id.isin(m.match_id) & ~d.is_super_over]
    d = d.assign(kind=d.bowler_id.map(KIND))
    out = []
    for v, mm in m.groupby("venue"):
        x = d[d.match_id.isin(mm.match_id)]
        tot = x.groupby(["match_id", "innings"]).agg(runs=("total_runs", "sum"), team=("batting_team", "first")).reset_index()
        t1 = tot[tot.innings == 1].set_index("match_id")
        res = mm[mm.winner.notna()]
        bf = int((res.winner == res.match_id.map(t1.team)).sum())
        lg = x[x.is_legal]
        known = lg[lg.kind.notna()]
        out.append({"venue": v, "label": label, "matches": int(len(mm)), "par": round(float(t1.runs.mean()), 1) if len(t1) else None,
                    "batFirstWon": bf, "chaseWon": int(len(res)) - bf, "results": int(len(res)),
                    "spinPct": round(100 * float((known.kind == "spin").mean()), 1) if len(known) else None,
                    "typeKnownPct": round(100 * len(known) / max(len(lg), 1), 1),
                    "first": str(mm.date.min())[:10], "last": str(mm.date.max())[:10]})
    return sorted(out, key=lambda r: -r["matches"])


def fixtures(comp, series):
    fx = pd.read_csv(ROOT / "data" / "fixtures.csv")
    fx = fx[(fx.competition == comp) & (fx.series == series)]
    pub = set(pd.read_csv(ROOT / "data" / "published_packs.csv").slug)
    draft = {p.stem for p in (ROOT / "data" / "packs_draft").glob("*.json")}
    rows = []
    for r in fx.sort_values("date").itertuples():
        s = slugify(r.date, r.team1, "v", r.team2, r.match_no)
        st, rid = state(comp, r.date, r.end_date if isinstance(r.end_date, str) else None, r.team1, r.team2)
        if st == "awaiting":
            continue  # played, not in the data yet: hidden (counted by the caller via fixtures_awaiting)
        rows.append({"state": st, "resultId": rid, "series": series, "venueFull": r.venue, **{"date": r.date, "team1": r.team1, "team2": r.team2, "venue": short_ground(r.venue), "city": r.city, "matchNo": r.match_no,
                     "status": r.status, "slug": s, "pack": "published" if s in pub else "draft" if s in draft else "none", "source": r.source_url}})
    return rows


def colours(comp):
    tc = pd.read_csv(ROOT / "data" / "team_colours.csv")
    return {r.team: {"primary": r.primary, "secondary": r.secondary} for r in tc[tc.competition == comp].itertuples()}
