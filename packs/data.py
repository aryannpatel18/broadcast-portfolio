"""Shared loading and helpers for the notes-pack generator (make_packs.py)."""
import csv
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
P = DATA / "processed"

# Competitions whose matches count as "the same format" for a fixture's records.
FORMAT_OF = {"T20": "T20", "T20I": "T20", "ODI": "ODI", "Test": "Test"}
ORD = {1: "st", 2: "nd", 3: "rd"}


def slugify(*parts):
    s = "-".join(str(p) for p in parts)
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def overs(balls, bpo=6):
    balls = int(balls)
    return f"{balls // bpo}" + (f".{balls % bpo}" if balls % bpo else "")


@lru_cache(None)
def matches():
    return pd.read_parquet(P / "matches.parquet")


@lru_cache(None)
def gaps():
    return set(pd.read_csv(P / "source_gaps.csv")["match_id"])


@lru_cache(None)
def deliveries(comp):
    d = pd.read_parquet(P / f"deliveries_{comp}.parquet")
    return d.sort_values(["date", "match_id", "innings", "over", "delivery_in_over"], kind="stable").reset_index(drop=True)


@lru_cache(None)
def player_names():
    return pd.read_parquet(P / "players.parquet").set_index("player_id")["name"]


@lru_cache(None)
def bowler_types():
    bt = pd.read_csv(DATA / "bowler_types.csv")
    bt = bt[bt["player_id"].notna() & bt["confidence"].eq("high")]
    return bt.set_index("player_id")["type"].to_dict()


@lru_cache(None)
def grounds():
    g = pd.read_csv(DATA / "grounds.csv").fillna("")
    return {r.ground: [v for v in r.cricsheet_venues.split("|") if v] for r in g.itertuples()}


@lru_cache(None)
def career_totals():
    """Official career totals (data/career_totals.csv): {(scorecard name, format): row}. Cricsheet totals are
    incomplete for older matches, so milestones and 'career' numbers come only from this file."""
    c = pd.read_csv(DATA / "career_totals.csv")
    return {(r.player, r.format): r for r in c.itertuples()}


OFFICIAL_FORMAT = {"t20i_m": "T20I", "t20i_w": "T20I", "odi_m": "ODI", "odi_w": "ODI", "test_m": "Test", "test_w": "Test"}


def official_now(comp, pid, d):
    """Official total at its as-of date plus anything in the data played after that date.
    Returns None when there's no official row (leagues, or players not yet in career_totals.csv)."""
    fmt = OFFICIAL_FORMAT.get(comp)
    name = player_names().get(pid)
    row = career_totals().get((name, fmt)) if fmt else None
    if row is None:
        return None
    after = d[d["date"] > pd.Timestamp(row.as_of)]
    played = set(after.loc[(after.batter_id == pid) | (after.bowler_id == pid) | (after.non_striker_id == pid), "match_id"])
    add_r = int(after.loc[after.batter_id == pid, "batter_runs"].sum())
    add_w = int(after.loc[after.bowler_id == pid, "is_bowler_wicket"].sum())
    return {"format": fmt, "as_of": row.as_of, "gap_checked_to": row.gap_checked_to if isinstance(getattr(row, "gap_checked_to", None), str) else "", "source": row.source_url,
            "matches": int(row.matches) + len(played),
            "runs": int(row.runs) + add_r if pd.notna(row.runs) else None,
            "wickets": int(row.wickets) + add_w if pd.notna(row.wickets) else None,
            "added_matches": len(played), "added_runs": add_r, "added_wickets": add_w}


@lru_cache(None)
def _coverage_tables():
    g = pd.read_csv(DATA / "coverage_gaps.csv") if (DATA / "coverage_gaps.csv").exists() else pd.DataFrame()
    if len(g):
        g = g[g.affects_stats.astype(bool)].assign(date=lambda x: pd.to_datetime(x.date))
    o = pd.read_csv(DATA / "official_matches.csv").assign(date=lambda x: pd.to_datetime(x.date))
    # team -> (first, last) date its official list covers
    checked = {k: (v.min(), v.max()) for k, v in o.groupby(["team1", "format"]).date}
    return g, checked


def coverage(comp, teams, pair, start, end):
    """Is any official match missing from the data in this fact's period?
    'gap'       a known missing match (data/coverage_gaps.csv) involves these teams in the period
    'unchecked' part of the period is outside the checked official lists (or a league: not audited)
    'clear'     the whole period is inside the checked lists and has no known gap"""
    fmt = OFFICIAL_FORMAT.get(comp)
    if fmt is None or "_w" in comp:
        return {"status": "unchecked", "note": "coverage not audited for this competition"}
    g, checked = _coverage_tables()
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    if len(g):
        x = g[(g.format == fmt) & g.date.between(start, end)]
        x = x[x.apply(lambda r: {r.team1, r.team2} == set(teams), axis=1)] if pair else x[x.team1.isin(teams) | x.team2.isin(teams)]
        if len(x):
            return {"status": "gap", "note": "; ".join(f"{r.team1} v {r.team2} {r.date:%d %b %Y} ({r.reason})" for r in x.itertuples())}
    wins = [checked.get((t, fmt)) for t in teams]
    known = [w for w in wins if w is not None]
    if pair:   # a match between the two teams is on either team's list, so one covering list is enough
        ok = any(w[0] <= start and w[1] >= end - pd.Timedelta(days=3) for w in known)
    else:
        ok = len(known) == len(wins) and all(w[0] <= start and w[1] >= end - pd.Timedelta(days=3) for w in known)
    if not ok:
        if not known:
            return {"status": "unchecked", "note": "no official match list checked for this team"}
        span = "; ".join(f"{w[0]:%b %Y} to {w[1]:%b %Y}" for w in known)
        return {"status": "unchecked", "note": f"official match list checked only {span}"}
    return {"status": "clear", "note": "no missing matches in this period"}


@lru_cache(None)
def captains():
    return pd.read_csv(DATA / "captains.csv").fillna("")


@lru_cache(None)
def info_players(comp, match_id):
    """{team: [(name, id)]} from the match's info file (the playing XI)."""
    reg, xi = {}, {}
    with open(DATA / "raw" / comp / f"{match_id}_info.csv", encoding="utf-8", newline="") as f:
        for p in csv.reader(f):
            if len(p) > 4 and p[1] == "registry" and p[2] == "people":
                reg[p[3]] = p[4]
            elif len(p) > 3 and p[1] == "player":
                xi.setdefault(p[2], []).append(p[3])
    return {t: [(n, reg[n]) for n in ns if n in reg] for t, ns in xi.items()}


def result_text(r):
    if isinstance(r.winner, str):
        if pd.notna(r.winner_innings):
            return f"{r.winner} won by an innings and {int(r.winner_runs)} runs" if pd.notna(r.winner_runs) else f"{r.winner} won by an innings"
        if pd.notna(r.winner_runs):
            n = int(r.winner_runs)
            return f"{r.winner} won by {n} run{'s' if n != 1 else ''}"
        if pd.notna(r.winner_wickets):
            n = int(r.winner_wickets)
            return f"{r.winner} won by {n} wicket{'s' if n != 1 else ''}"
        return f"{r.winner} won"
    return {"draw": "Match drawn", "tie": "Match tied", "no result": "No result"}.get(r.outcome, r.outcome)


def team_matches(m, team):
    return m[(m["team1"] == team) | (m["team2"] == team)]


def run_length(seq, pred):
    n = 0
    for x in reversed(list(seq)):
        if not pred(x):
            break
        n += 1
    return n


def poisson_tail(k, lam):
    """P(X >= k) for X ~ Poisson(lam)."""
    from math import exp, factorial
    return max(1e-12, 1 - sum(exp(-lam) * lam ** i / factorial(i) for i in range(int(k))))


def rnd(x, n=2):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), n)
