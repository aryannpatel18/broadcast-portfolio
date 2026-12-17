"""
Data gap guard + recent-results supplement (Aryan, 25 Nov 2026).

- data/recent_results.csv (data/update_recent.py): matches played since Cricsheet's data ends, result + innings totals.
  A row is used only if its checks passed AND Cricsheet doesn't have the match (same id, or same competition + teams within
  a day), so Cricsheet's own data replaces it automatically.
- pending: played fixtures (fixtures.csv, or rows failing a check) with no usable result.
- gap(): per team AND competition. Formats are never mixed: an ODI can't change a Test record.
- Results can come from the supplement (form, head to head, streaks of results). Anything from balls can't.
"""
from datetime import date
from functools import lru_cache

import pandas as pd

from .data import DATA, matches

INTL = ("test_m", "odi_m", "t20i_m", "test_w", "odi_w", "t20i_w")


def _same(a, r):
    return ((a.comp == r["competition"]) & ((a.date - pd.Timestamp(r["date"])).abs() <= pd.Timedelta(days=1))
            & (((a.team1 == r["team1"]) & (a.team2 == r["team2"])) | ((a.team1 == r["team2"]) & (a.team2 == r["team1"]))))


@lru_cache(None)
def rows():
    """(usable rows, pending rows) as DataFrames."""
    m = matches()
    f = DATA / "recent_results.csv"
    r = pd.read_csv(f, dtype=str).fillna("") if f.exists() else pd.DataFrame(columns=["date", "competition", "team1", "team2", "check", "cricinfo_id", "end_date"])
    have = set(m.match_id.astype(str))
    r = r[[not (x["cricinfo_id"] in have or _same(m, x).any()) for _, x in r.iterrows()]] if len(r) else r
    ok, bad = r[r.check == ""], r[r.check != ""]
    today = date.today().isoformat()
    fx = pd.read_csv(DATA / "fixtures.csv", dtype=str).fillna("")
    fx = fx[(fx.team1 != "TBD") & (fx.status != "cancelled")]
    pend = [dict(date=x["date"], end_date=x["end_date"], competition=x["competition"], team1=x["team1"], team2=x["team2"], why="result failed a cross-check") for _, x in bad.iterrows()]
    sup = r.assign(comp=r.competition, date=pd.to_datetime(r.date)) if len(r) else None
    for _, x in fx.iterrows():
        if (x["end_date"] or x["date"]) >= today or _same(m, x).any() or (sup is not None and _same(sup, x).any()):
            continue
        pend.append(dict(date=x["date"], end_date=x["end_date"], competition=x["competition"], team1=x["team1"], team2=x["team2"], why="no result collected yet"))
    return ok.reset_index(drop=True), pd.DataFrame(pend, columns=["date", "end_date", "competition", "team1", "team2", "why"])


@lru_cache(None)
def gap_rows():
    """rows() without the matches abandoned before a ball was bowled (data/abandoned_matches.csv): they have no ball-by-ball
    data to miss, so they are never a data gap. Results and head to heads keep using rows(), where they are a "no result"."""
    a = pd.read_csv(DATA / "abandoned_matches.csv", comment="#", dtype=str)
    skip = {(x.date, x.competition, frozenset((x.team1, x.team2))) for x in a.itertuples()}
    return tuple(df[[(x.date, x.competition, frozenset((x.team1, x.team2))) not in skip for x in df.itertuples()]].reset_index(drop=True) if len(df) else df
                 for df in rows())


@lru_cache(None)
def frame(comp):
    """Usable rows of one competition, shaped like matches()."""
    ok, _ = rows()
    out = []
    for x in ok[ok.competition == comp].itertuples():
        w = x.winner or None
        mg = x.margin
        n = int("".join(c for c in mg if c.isdigit())) if any(c.isdigit() for c in mg) else None
        out.append({"match_id": int(x.cricinfo_id), "comp": comp, "date": pd.Timestamp(x.date), "venue": x.venue, "city": x.city,
                    "team1": x.team1, "team2": x.team2, "winner": w, "match_winner": w,
                    "outcome": "result" if w else "draw" if "drawn" in x.result.lower() else "tie" if "tied" in x.result.lower() else "no result",
                    "winner_runs": n if "run" in mg else None, "winner_wickets": n if "wicket" in mg else None,
                    "winner_innings": 1 if "innings" in mg else None, "toss_winner": None, "supplement": True, "event": "", "result_note": x.result})
    return pd.DataFrame(out)


def with_recent(m, comp):
    s = frame(comp)
    if s.empty:
        return m.assign(supplement=False)
    for c in ("winner_runs", "winner_wickets", "winner_innings"):
        s[c] = s[c].astype(float)
    x = pd.concat([m.assign(supplement=False), s.reindex(columns=list(m.columns) + ["supplement"])], ignore_index=True)
    return x.sort_values(["date", "match_id"]).reset_index(drop=True)


def gap(comp, teams, pair=False):
    """Matches in this competition since Cricsheet's data ends: involving any of `teams`, or between them (pair)."""
    ok, pend = gap_rows()

    def pick(df):
        df = df[df.competition == comp]
        if not len(df):
            return df
        hit = [(({a, b} == set(teams)) if pair else (a in teams or b in teams)) for a, b in zip(df.team1, df.team2)]
        return df[hit]
    a, b = pick(ok), pick(pend)
    ends = [(e or s) for e, s in zip(list(a.end_date) + list(b.end_date), list(a.date) + list(b.date))]
    return {"n": len(a) + len(b), "covered": len(a), "pending": len(b), "last": max(ends) if ends else None}


def gap_list(comp, teams, pair=False):
    """The matches behind gap(), oldest first. later = dated after the data-through date; otherwise the match was played within
    our dates and Cricsheet simply doesn't have it (17 Dec 2026)."""
    through = f"{matches().date.max():%Y-%m-%d}"
    out = []
    for df in gap_rows():
        for x in df[df.competition == comp].itertuples():
            if ({x.team1, x.team2} == set(teams)) if pair else (x.team1 in teams or x.team2 in teams):
                out.append({"date": x.date, "team1": x.team1, "team2": x.team2, "later": x.date > through})
    return sorted(out, key=lambda m: m["date"])


def gap_words(comp, team, label):
    """"1 match not yet in our data: 10 Nov 2026 v New Zealand (ODI)" and / or "2 matches since our data ends (16 Dec 2026)"."""
    ms = gap_list(comp, (team,))
    day = lambda d: f"{pd.Timestamp(d).day} {pd.Timestamp(d):%b %Y}"  # noqa: E731
    n = lambda k: f"{k} match{'es' if k != 1 else ''}"  # noqa: E731
    miss, later = [m for m in ms if not m["later"]], [m for m in ms if m["later"]]
    parts = []
    if miss:
        parts.append(f"{n(len(miss))} not yet in our data: " + ", ".join(f"{day(m['date'])} v {m['team2'] if m['team1'] == team else m['team1']} ({label})" for m in miss))
    if later:
        parts.append(f"{n(len(later))} since our data ends ({day(matches().date.max())})")
    return "; ".join(parts)


def team_gaps(comp, team):
    """This competition plus, for internationals, the team's other formats (same gender) for the banner."""
    comps = [c for c in INTL if c[-2:] == comp[-2:]] if comp in INTL else [comp]
    by = {c: g for c in comps if (g := gap(c, (team,)))["n"]}
    here = by.get(comp, {"n": 0, "covered": 0, "pending": 0, "last": None})
    return {**here, "total": sum(g["n"] for g in by.values()), "by": {c: g["n"] for c, g in by.items()}}
