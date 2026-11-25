"""Notes-pack sections. Every function returns plain JSON-able data with sample sizes."""
import numpy as np
import pandas as pd

DROPPED_MILESTONES = []   # reset per pack by make_packs.py

from .recent import gap, with_recent
from .data import (bowler_types, captains, coverage, gaps, info_players, official_now, overs, player_names, result_text, rnd,
                   run_length, team_matches)

PHASES = {"T20": ["powerplay", "middle", "death"], "ODI": ["powerplay", "middle", "death"]}
PHASE_LABEL = {"T20": {"powerplay": "Overs 1-6", "middle": "7-15", "death": "16-20"},
               "ODI": {"powerplay": "Overs 1-10", "middle": "11-40", "death": "41-50"},
               "100": {"powerplay": "Balls 1-25", "middle": "26-75", "death": "76-100"}}
MATCHUP_MIN = {"T20": 30, "ODI": 40, "Test": 60, "100": 30}
MILESTONE = {"T20": (500, 75, 25, 3), "ODI": (1000, 100, 50, 4), "Test": (1000, 100, 50, 5), "100": (500, 75, 25, 3)}


# --------------------------------------------------------------------------- #
def squads(fx, m, override):
    """Each team's players from its last 2 matches in this competition (or the override file)."""
    out, src = {}, {}
    for t in (fx.team1, fx.team2):
        if override is not None and t in override:
            out[t], src[t] = override[t], "squad file"
            continue
        last = team_matches(m, t).tail(2)
        ids = []
        for r in last.itertuples():
            ids += [pid for _, pid in info_players(r.comp, r.match_id).get(t, [])]
        out[t] = list(dict.fromkeys(ids))
        src[t] = ("players from the last 2 matches: " + ", ".join(f"{r.date:%d %b %Y}" for r in last.itertuples())) if len(last) else "no matches in data"
    return out, src


def head_to_head(fx, m):
    m = with_recent(m, fx.competition)
    h = m[m[["team1", "team2"]].apply(frozenset, axis=1) == frozenset((fx.team1, fx.team2))]
    w = h["match_winner"].value_counts()
    return {"matches": len(h), "wins": {t: int(w.get(t, 0)) for t in (fx.team1, fx.team2)},
            "supplement": int(h["supplement"].sum()),
            "other": int(len(h) - w.get(fx.team1, 0) - w.get(fx.team2, 0)),
            "since": h["date"].min().strftime("%Y-%m-%d") if len(h) else None,
            "last5": [{"date": f"{r.date:%Y-%m-%d}", "match_id": int(r.match_id), "venue": r.venue, "result": result_text(r), "supplement": bool(r.supplement)} for r in h.tail(5).iloc[::-1].itertuples()]}


def form(fx, m, n=5):
    m = with_recent(m, fx.competition)
    out = {}
    for t in (fx.team1, fx.team2):
        tm = team_matches(m, t).tail(n).iloc[::-1]
        out[t] = [{"date": f"{r.date:%Y-%m-%d}", "opp": r.team2 if r.team1 == t else r.team1,
                   "res": "W" if r.match_winner == t else ("L" if isinstance(r.match_winner, str) else ("D" if r.outcome == "draw" else "NR")),
                   "result": result_text(r), "supplement": bool(r.supplement)} for r in tm.itertuples()]
    return out


def series(fx, m, d):
    """Matches between the two teams in the 45 days before the fixture (the current series, if under way)."""
    m = with_recent(m, fx.competition)
    s = m[(m[["team1", "team2"]].apply(frozenset, axis=1) == frozenset((fx.team1, fx.team2)))
          & (m["date"] >= pd.Timestamp(fx.date) - pd.Timedelta(days=45))]
    if s.empty:
        return {"played": 0}
    sd = d[d["match_id"].isin(s["match_id"])]
    bat = sd.groupby("batter_id").agg(runs=("batter_runs", "sum"), balls=("ball_faced", "sum"), team=("batting_team", "first")).nlargest(3, "runs")
    bowl = sd.groupby("bowler_id").agg(w=("is_bowler_wicket", "sum"), r=("bowler_runs", "sum"), team=("bowling_team", "first")).sort_values(["w", "r"], ascending=[False, True]).head(3)
    nm = player_names()
    w = s["match_winner"].value_counts()
    # Leading run-scorers/wicket-takers need every ball: left out while any match of the series is scorecard-only.
    if s["supplement"].any():
        bat, bowl = bat.iloc[0:0], bowl.iloc[0:0]
    return {"played": len(s), "supplement": int(s["supplement"].sum()), "wins": {t: int(w.get(t, 0)) for t in (fx.team1, fx.team2)},
            "games": [{"date": f"{r.date:%Y-%m-%d}", "result": result_text(r)} for r in s.itertuples()],
            "top_bat": [{"player": nm[i], "team": r.team, "runs": int(r.runs), "balls": int(r.balls)} for i, r in bat.iterrows()],
            "top_bowl": [{"player": nm[i], "team": r.team, "wkts": int(r.w), "runs": int(r.r)} for i, r in bowl.iterrows()]}


def captain_records(fx, m, d):
    c = captains()
    fmt = {"T20": "T20I", "ODI": "ODI", "Test": "Test"}.get(fx.format, fx.format)
    out = []
    for t in (fx.team1, fx.team2):
        row = c[(c.team == t) & (c.gender == fx.gender) & (c.format == fmt)]
        if row.empty or row.iloc[0].status != "ok" or not row.iloc[0].captain:
            out.append({"team": t, "captain": None, "note": "captain not confirmed in captains.csv" if not row.empty else "not in captains.csv"})
            continue
        r = row.iloc[0]
        rec = {"team": t, "captain": r.captain, "source": r.source_url}
        if r.appointed:
            tm = team_matches(m, t)
            tm = tm[tm["date"] >= pd.Timestamp(r.appointed)]
            pids = [p for p, n in player_names().items() if n == r.captain]
            if len(pids) == 1:
                played = set(d[(d.batter_id == pids[0]) | (d.bowler_id == pids[0]) | (d.non_striker_id == pids[0])].match_id)
                tm = tm[tm.match_id.isin(played)]
            rec["record"] = {"since": r.appointed, "played": len(tm), "won": int((tm.match_winner == t).sum()),
                             "lost": int((tm.match_winner.notna() & (tm.match_winner != t)).sum()),
                             "note": "team's record in matches he played since appointed; stand-in captaincies not removed"}
        else:
            rec["record"] = None
            rec["note"] = "appointment date not in captains.csv, so no record as captain"
        out.append(rec)
    return out


def venue(fx, m, d, venues):
    if not venues:
        return {"matched": False, "note": "ground not in grounds.csv or no matches there in the data"}
    vm = m[m["venue"].isin(venues) & ~m["match_id"].isin(gaps())]
    if vm.empty:
        return {"matched": True, "matches": 0}
    vd = d[d["match_id"].isin(vm["match_id"])]
    inn = vd.groupby(["match_id", "innings"]).agg(runs=("total_runs", "sum"), w=("is_wicket", "sum"), team=("batting_team", "first")).reset_index()
    first = inn[inn.innings == 1].set_index("match_id")
    res = vm[vm["outcome"] == "result"]
    bf = sum(r.match_winner == first.loc[r.match_id, "team"] for r in res.itertuples() if r.match_id in first.index)
    out = {"matched": True, "names": venues, "matches": len(vm), "first": f"{vm.date.min():%Y-%m-%d}",
           "teams": {t: {"played": int(((vm.team1 == t) | (vm.team2 == t)).sum()), "won": int((vm.match_winner == t).sum())} for t in (fx.team1, fx.team2)}}
    hi = inn.loc[inn.runs.idxmax()]
    out["highest"] = {"runs": int(hi.runs), "wkts": int(hi.w), "team": hi.team, "date": f"{vm.set_index('match_id').loc[hi.match_id, 'date']:%Y-%m-%d}"}
    if fx.format == "Test":
        t4 = inn[inn.innings == 4].set_index("match_id").join(vm.set_index("match_id")[["match_winner", "outcome"]])
        won4 = t4[t4.match_winner == t4.team]
        out.update({"avg_first_innings": rnd(first.runs.mean(), 1), "n_first_innings": len(first),
                    "bat_first": {"won": int(bf), "lost": int(len(res) - bf), "drawn": int((vm.outcome == "draw").sum())},
                    "fourth_innings": {"n": len(t4), "won_by_side_batting_4th": len(won4),
                                       "highest_chase": ({"runs": int(won4.runs.max()), "team": won4.loc[won4.runs.idxmax(), "team"]} if len(won4) else None)}})
        out["wickets_by_type"] = wickets_by_type(vd)
    else:
        toss = vm[vm.outcome == "result"]
        chased = inn[inn.innings == 2].set_index("match_id").join(vm.set_index("match_id")[["match_winner", "winner_wickets"]])
        cw = chased[chased.match_winner == chased.team]
        recent = first[first.index.isin(vm[vm.date >= vm.date.max() - pd.Timedelta(days=5 * 365)].match_id)]
        out.update({"avg_first_innings": rnd(first.runs.mean(), 1), "n_first_innings": len(first),
                    "par_recent": {"avg": rnd(recent.runs.mean(), 1), "n": len(recent), "years": 5},
                    "results": {"bat_first_won": int(bf), "chase_won": int(len(res) - bf), "n": len(res)},
                    "toss": {"chose_bat": int((vm.toss_decision == "bat").sum()), "chose_field": int((vm.toss_decision == "field").sum()),
                             "toss_winner_won": int((toss.toss_winner == toss.match_winner).sum()), "n": len(toss)},
                    "highest_chase": ({"runs": int(cw.runs.max()), "team": cw.loc[cw.runs.idxmax(), "team"]} if len(cw) else None)})
    return out


def wickets_by_type(vd):
    bt = bowler_types()
    w = vd[vd.is_bowler_wicket > 0].assign(t=lambda x: x.bowler_id.map(bt).fillna("unknown"))
    g = w.groupby(["innings", "t"]).is_bowler_wicket.sum().unstack(fill_value=0)
    return [{"innings": int(i), **{k: int(v) for k, v in r.items()}} for i, r in g.iterrows()]


def phases(fx, m, d, n=10):
    fmt = "T20" if fx.format in ("T20", "T20I") else fx.format     # T20I fixtures use the T20 phases
    if fmt not in PHASES and fx.competition not in ("hundred_m", "hundred_w"):
        return None
    out = {"labels": PHASE_LABEL.get(fmt, PHASE_LABEL["T20"]), "teams": {}}
    col_ph = "phase"
    if fx.competition == "bbl":
        # BBL phases, never the standard T20 ones: powerplay 1-4, Power Surge (the 2 overs taken), middle, death 17-20
        from packs.bbl import LABELS, add_phase
        d = add_phase(d)
        d = d[d.bbl_phase != "pre-2020 format"]
        col_ph = "bbl_phase"
        out["labels"] = {k: LABELS[k] for k in ("powerplay", "middle", "surge", "death")}
        out["note"] = "BBL phases: powerplay overs 1-4; Power Surge = the two overs the batting side took (from Cricsheet's powerplay records); middle 5-16 and death 17-20 outside the surge."
    for t in (fx.team1, fx.team2):
        ids = team_matches(m, t).tail(n).match_id
        td = d[d.match_id.isin(ids)]
        row = {}
        for side, col in (("batting", "batting_team"), ("bowling", "bowling_team")):
            x = td[td[col] == t].groupby(col_ph).agg(runs=("total_runs", "sum"), lb=("is_legal", "sum"), w=("is_wicket", "sum"))
            row[side] = {p: {"rr": rnd(6 * r.runs / r.lb), "wkts": int(r.w), "balls": int(r.lb)} for p, r in x.iterrows() if r.lb}
        row["matches"] = len(ids)
        out["teams"][t] = row
    return out


def pace_spin(fx, m, d, n=10):
    bt = bowler_types()
    out = {}
    for t in (fx.team1, fx.team2):
        ids = team_matches(m, t).tail(n).match_id
        x = d[d.match_id.isin(ids) & (d.batting_team == t)].assign(ty=lambda z: z.bowler_id.map(bt).fillna("unknown"))
        g = x.groupby("ty").agg(runs=("batter_runs", "sum"), balls=("ball_faced", "sum"), outs=("is_bowler_wicket", "sum"))
        out[t] = {"matches": len(ids), **{k: {"runs": int(r.runs), "balls": int(r.balls), "outs": int(r.outs),
                                               "sr": rnd(100 * r.runs / r.balls) if r.balls else None,
                                               "avg": rnd(r.runs / r.outs) if r.outs else None} for k, r in g.iterrows()}}
    return out


def matchups(fx, d, sq):
    a, b = set(sq[fx.team1]), set(sq[fx.team2])
    mu = d[(d.batter_id.isin(a) & d.bowler_id.isin(b)) | (d.batter_id.isin(b) & d.bowler_id.isin(a))]
    if mu.empty:
        return []
    outs = mu[(mu.is_bowler_wicket > 0) & (mu.player_dismissed == mu.batter)].groupby(["batter_id", "bowler_id"]).size()
    g = mu.groupby(["batter_id", "bowler_id"]).agg(balls=("ball_faced", "sum"), runs=("batter_runs", "sum"),
                                                  dots=("batter_runs", lambda s: int((s == 0).sum())), team=("batting_team", "first"))
    g["outs"] = outs.reindex(g.index).fillna(0).astype(int)
    g = g[g.balls >= MATCHUP_MIN.get(fx.format, 30)].sort_values("balls", ascending=False).head(15)
    nm = player_names()
    return [{"batter": nm[bi], "bowler": nm[wi], "team": r.team, "balls": int(r.balls), "runs": int(r.runs),
             "outs": int(r.outs), "sr": rnd(100 * r.runs / r.balls)} for (bi, wi), r in g.iterrows()]


def players(fx, d, sq):
    nm = player_names()
    out = {}
    for t, ids in sq.items():
        rows = []
        for pid in ids:
            b = d[d.batter_id == pid]
            w = d[d.bowler_id == pid]
            mids = set(b.match_id) | set(w.match_id) | set(d[d.non_striker_id == pid].match_id)
            dis = d[(d.player_dismissed == nm.get(pid)) & d.match_id.isin(mids)]
            last = b.drop_duplicates("match_id").match_id.tail(10)
            lb = b[b.match_id.isin(last)]
            first = d[d.match_id.isin(mids)].date.min() if mids else None
            rows.append({"player": nm.get(pid, pid), "official": official_now(fx.competition, pid, d),
                         "data_since": f"{first:%Y}" if first is not None and pd.notna(first) else None,
                         "matches": len(mids), "runs": int(b.batter_runs.sum()), "balls": int(b.ball_faced.sum()),
                         "outs": int(len(dis)), "sr": rnd(100 * b.batter_runs.sum() / b.ball_faced.sum()) if b.ball_faced.sum() else None,
                         "wkts": int(w.is_bowler_wicket.sum()), "balls_bowled": int(w.is_legal.sum()),
                         "econ": rnd(6 * w.bowler_runs.sum() / w.is_legal.sum()) if w.is_legal.sum() else None,
                         "last10": {"inns": len(last), "runs": int(lb.batter_runs.sum()), "balls": int(lb.ball_faced.sum())}})
        out[t] = sorted(rows, key=lambda r: -(r["runs"] + 25 * r["wkts"]))
    return out


def milestones(fx, d, sq):
    """ONLY from official career totals (data/career_totals.csv), never from Cricsheet totals, which miss
    older matches. Official total at its as-of date + matches in the data after that date."""
    step_r, within_r, step_w, within_w = MILESTONE.get(fx.format, MILESTONE["T20"])
    nm = player_names()
    out = []
    for t, ids in sq.items():
        for pid in ids:
            o = official_now(fx.competition, pid, d)
            if o is None:
                continue
            basis = (f"official total to {o['as_of']} ({o['source']})"
                     + (f" + {o['added_matches']} later matches in the data" if o["added_matches"] else ""))
            for val, step, within, unit in ((o["runs"], step_r, within_r, "runs"), (o["wickets"], step_w, within_w, "wickets")):
                if val is None:
                    continue
                nxt = (val // step + 1) * step
                # DATA GAP GUARD: hidden unless the official total is shown to count every match since the data ends.
                g = gap(fx.competition, (t,))
                if g["n"] and not (o["gap_checked_to"] and o["gap_checked_to"] >= g["last"]):
                    if val >= step // 2 and nxt - val <= within:
                        DROPPED_MILESTONES.append({"player": nm[pid], "what": f"{nxt:,} {o['format']} {unit}", "why": f"data gap: {t} have played {g['n']} since the data ends"})
                    continue
                if val >= step // 2 and nxt - val <= within:
                    # Matches after the official date come from the data: a known missing match makes the count wrong.
                    c = coverage(fx.competition, (t,), False, o["as_of"], d.date.max())
                    if c["status"] == "gap":
                        DROPPED_MILESTONES.append({"player": nm[pid], "what": f"{nxt:,} {o['format']} {unit}", "why": c["note"]})
                        continue
                    out.append({"team": t, "player": nm[pid], "what": f"{nxt:,} {o['format']} {unit}", "unit": unit,
                                "now": val, "needs": nxt - val, "basis": basis, "as_of": o["as_of"], "to_verify": True})
    return sorted(out, key=lambda x: x["needs"])


def official_coverage(fx, sq):
    """How many squad players have an official career row (milestones need one)."""
    from .data import OFFICIAL_FORMAT, career_totals
    fmt = OFFICIAL_FORMAT.get(fx.competition)
    if not fmt:
        return {"format": None, "note": "no official career totals for league matches; no milestones"}
    names = player_names()
    have = [names[p] for ids in sq.values() for p in ids if (names[p], fmt) in career_totals()]
    missing = [names[p] for ids in sq.values() for p in ids if (names[p], fmt) not in career_totals()]
    return {"format": fmt, "with_official": len(have), "missing": missing}
