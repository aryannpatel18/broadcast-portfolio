"""
Live-match notes for the sample match: New Zealand v India, 5th T20I, Hamilton, 1 Nov 2026 (id 1539436).

For every over: score, run rate, required rate (chase), par from past matches, and ONE note a stats producer would
feed to commentary. Strictly no hindsight: each over's numbers use only matches played BEFORE this match plus the
balls of this match bowled up to the end of that over.

Par methods (no fitted model; plain look-ups of what happened before, with sample sizes):
  1st innings  par = average score at the end of the same over in past T20Is
               (a) at this ground, (b) men's T20Is between full members since 2019.
  2nd innings  chase look-up = past full-member T20I chases since 2019 that stood at the same over with runs
               required within +-RUN_WINDOW and wickets lost within +-1; share of those that were won.
               Chases with D/L or reduced overs are left out. Plus: average score at this over in successful chases
               at this ground.

    ../../data/.venv/Scripts/python analysis.py   -> outputs/overs.json, outputs/overs.csv
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from packs.data import coverage, deliveries, grounds, matches, player_names  # noqa: E402

OUT = Path(__file__).parent / "outputs"
MATCH = 1539436
COMP = "t20i_m"
FULL = {"India", "Australia", "England", "South Africa", "New Zealand", "Pakistan", "Sri Lanka", "West Indies",
        "Bangladesh", "Zimbabwe", "Ireland", "Afghanistan"}
SINCE = "2019-01-01"
RUN_WINDOW, MIN_SIMILAR = 8, 25
SIX_DROUGHT_MIN = 60          # balls without conceding a six before it's worth a note
nm = player_names()


def ov(balls):
    return f"{balls // 6}" + (f".{balls % 6}" if balls % 6 else "")


# --------------------------------------------------------------------------- #
m_all = matches()
m = m_all[m_all.comp == COMP]
info = m.set_index("match_id").loc[MATCH]
DAY = info["date"]
before = m[m.date < DAY]                                     # NO HINDSIGHT: only matches before this one
d_all = deliveries(COMP)
d_hist = d_all[d_all.match_id.isin(before.match_id)]
live = d_all[d_all.match_id == MATCH].copy()
data_through = f"{m_all.date.max():%Y-%m-%d}"
gaps = set(pd.read_csv(ROOT / "data" / "processed" / "source_gaps.csv").match_id)

# Par samples
venues = grounds().get("Seddon Park", []) or ["Seddon Park, Hamilton"]
v_ids = set(before[before.venue.isin(venues) & ~before.match_id.isin(gaps)].match_id)
fm = before[before.team1.isin(FULL) & before.team2.isin(FULL) & (before.date >= SINCE) & ~before.match_id.isin(gaps)]
fm_full = fm[(fm.dl_method == "") & (fm.target_overs.fillna(20) == 20)]


def end_of_over_scores(ids, innings):
    x = d_hist[d_hist.match_id.isin(ids) & (d_hist.innings == innings)]
    g = x.groupby(["match_id", "over"]).agg(r=("total_runs", "sum"), w=("is_wicket", "sum")).groupby(level=0).cumsum()
    return g.reset_index()


par1_v = end_of_over_scores(v_ids, 1)
par1_f = end_of_over_scores(set(fm.match_id), 1)
ch = end_of_over_scores(set(fm_full.match_id), 2).merge(fm_full[["match_id", "target_runs", "match_winner"]], on="match_id")
second_team = d_hist[d_hist.innings == 2].drop_duplicates("match_id").set_index("match_id").batting_team
ch["won"] = ch.match_id.map(second_team) == ch.match_winner
ch["req"] = ch.target_runs - ch.r
v_ch = end_of_over_scores(v_ids, 2)
v_ch = v_ch.merge(m.set_index("match_id").match_winner, left_on="match_id", right_index=True)
v_ch = v_ch[v_ch.match_id.map(second_team) == v_ch.match_winner]

# Series so far (games before this one, same event, last 30 days)
ser = before[(before.event == info.event) & (before.date >= DAY - pd.Timedelta(days=30))]
d_ser = d_hist[d_hist.match_id.isin(ser.match_id)]


def fifties_balls(dd):
    """balls taken to reach 50 for every 50 in dd: list of (balls, batter, team, match_id)."""
    out = []
    for (mid, b), g in dd[dd.ball_faced | (dd.batter_runs > 0)].groupby(["match_id", "batter"], sort=False):
        cum, balls = 0, 0
        for r in g.itertuples():
            balls += int(r.ball_faced)
            cum += r.batter_runs
            if cum >= 50:
                out.append((balls, b, r.batting_team, mid))
                break
    return out


ser_50s = fifties_balls(d_ser)
ser_pp = d_ser[d_ser.over <= 6].groupby(["match_id", "innings"]).total_runs.sum()
ser_parts = []   # (runs, wicket number, batting team) for series partnerships
for (mid, inn), g in d_ser.groupby(["match_id", "innings"]):
    runs, wk = 0, 1
    for r in g.itertuples():
        runs += r.total_runs
        if r.is_wicket:
            ser_parts.append((runs, wk, r.batting_team))
            runs, wk = 0, wk + int(r.is_wicket)
    ser_parts.append((runs, wk, g.batting_team.iloc[0]))

# Bowlers' six droughts and best figures BEFORE this match (T20Is in the data)
hist_legal = d_hist[d_hist.ball_faced]
since_six, best_fig, first_year = {}, {}, {}
for pid in live.bowler_id.unique():
    b = hist_legal[hist_legal.bowler_id == pid]
    idx = b.is_six.to_numpy().nonzero()[0]
    since_six[pid] = (len(b) - 1 - idx[-1]) if len(idx) else len(b)
    first_year[pid] = b.date.min().year if len(b) else None
    f = d_hist[d_hist.bowler_id == pid].groupby("match_id").agg(w=("is_bowler_wicket", "sum"), r=("bowler_runs", "sum"))
    best_fig[pid] = tuple(f.sort_values(["w", "r"], ascending=[False, True]).iloc[0]) if len(f) else (0, 999)

# --------------------------------------------------------------------------- #
rows = []
for inn, g in live.groupby("innings"):
    bat = g.batting_team.iloc[0]
    target = info.target_runs if inn == 2 else None
    score = wk = legal = 0
    bat_runs, bat_balls, reached50 = {}, {}, set()
    part_runs, part_balls = 0, 0
    bowl = {}   # pid -> [runs, wkts, legal]
    for over_no, o in g.groupby("over"):
        notes = []
        for r in o.itertuples():
            score += r.total_runs
            legal += int(r.is_legal)
            part_runs += r.total_runs
            part_balls += int(r.ball_faced)
            bat_runs[r.batter] = bat_runs.get(r.batter, 0) + r.batter_runs
            bat_balls[r.batter] = bat_balls.get(r.batter, 0) + int(r.ball_faced)
            b = bowl.setdefault(r.bowler_id, [0, 0, 0])
            b[0] += r.bowler_runs
            b[1] += r.is_bowler_wicket
            b[2] += int(r.is_legal)
            # Fifty reached on this ball
            if bat_runs[r.batter] >= 50 and r.batter not in reached50:
                reached50.add(r.batter)
                balls = bat_balls[r.batter]
                faster = [x for x in ser_50s if x[0] < balls]
                if not faster:
                    prev = min(ser_50s)[0] if ser_50s else None
                    notes.append((9, f"{r.batter} reaches 50 off {balls} balls: the fastest fifty of this series"
                                     + (f" (previous best {prev} balls in games 1-4)." if prev else "."),
                                  f"{len(ser_50s)} fifties in the series before this match", "series"))
                else:
                    notes.append((6, f"{r.batter} reaches 50 off {balls} balls.", "this match", "series"))
                ser_50s.append((balls, r.batter, bat, MATCH))
            # A six after a long drought for this bowler
            if r.is_six:
                n = since_six.get(r.bowler_id, 0)
                if n >= SIX_DROUGHT_MIN:
                    notes.append((8, f"First six conceded by {r.bowler} in T20Is for {n} balls (in the data since "
                                     f"{first_year[r.bowler_id]}), hit by {r.batter}.",
                                  f"{n} balls without a six", ("career", r.bowling_team, first_year[r.bowler_id])))
                since_six[r.bowler_id] = 0
            elif r.ball_faced:
                since_six[r.bowler_id] = since_six.get(r.bowler_id, 0) + 1
            # Partnership milestones
            for mark in (50, 100):
                if part_runs >= mark and part_runs - r.total_runs < mark:
                    best = max([p for p in ser_parts if p[1] == wk + 1] or [(0, 0, "")])
                    extra = (f" The best {wk + 1}{'st' if wk == 0 else 'nd' if wk == 1 else 'rd' if wk == 2 else 'th'}-wicket stand in the series "
                             f"before today was {best[0]}." if best[0] else "")
                    notes.append((7, f"{mark} partnership for the {wk + 1}{'st' if wk == 0 else 'nd' if wk == 1 else 'rd' if wk == 2 else 'th'} wicket off {part_balls} balls.{extra}",
                                  f"{len(ser)} series games", "series"))
            if r.is_wicket:
                wk += int(r.is_wicket)
                part_runs = part_balls = 0
        # Bowler figures this over vs his best in the data
        for pid in o.bowler_id.unique():
            runs_c, wk_c, lb = bowl[pid]
            took_now = int(o[o.bowler_id == pid].is_bowler_wicket.sum())
            if wk_c >= 4 and took_now and wk_c - took_now < 4:
                hauls = int((d_hist[d_hist.bowler_id == pid].groupby("match_id").is_bowler_wicket.sum() >= 4).sum())
                notes.append((8, f"{nm[pid]} takes his {'first' if hauls == 0 else f'{hauls + 1}th' if hauls >= 3 else ['', 'second', 'third'][hauls]} "
                                 f"4-wicket haul in T20Is (in the data since {first_year[pid]}): {int(wk_c)}-{int(runs_c)} off {ov(lb)} overs.",
                              f"T20Is in the data since {first_year[pid]}", ("career", o.bowling_team.iloc[0], first_year[pid])))
            bw, br = best_fig.get(pid, (0, 999))
            if wk_c >= 3 and (wk_c, -runs_c) >= (bw, -br):
                notes.append((8, f"{nm[pid]} now {int(wk_c)}-{int(runs_c)} ({ov(lb)} ov): "
                                 + ("better than" if (wk_c, -runs_c) > (bw, -br) else "level with")
                                 + f" his best T20I figures in the data ({int(bw)}-{int(br)}, since {first_year[pid]}).",
                              f"T20Is in the data since {first_year[pid]}", ("career", o.bowling_team.iloc[0], first_year[pid])))
        # Phase comparison at the end of the powerplay
        if over_no == 6:
            avg_pp = ser_pp.mean()
            notes.append((5, f"Powerplay: {score}/{wk}, against an average of {avg_pp:.1f} in the {len(ser_pp)} "
                             f"powerplays of this series so far.", f"{len(ser_pp)} innings", "series"))
        # Par / chase look-up
        k = over_no
        p_v = par1_v[par1_v.over == k].r
        p_f = par1_f[par1_f.over == k].r
        row = {"innings": int(inn), "over": int(k), "team": bat, "score": f"{score}/{wk}", "runs": score, "wkts": wk,
               "run_rate": round(6 * score / legal, 2) if legal else None}
        if inn == 1:
            row["par_venue"] = {"avg": round(p_v.mean(), 1) if len(p_v) else None, "n": int(len(p_v))}
            row["par_full_members"] = {"avg": round(p_f.mean(), 1), "n": int(len(p_f)), "since": SINCE[:4]}
        else:
            need = int(target - score)
            balls_left = int(info.target_overs * 6 - legal)
            row["required"] = need
            row["balls_left"] = balls_left
            row["req_rate"] = round(6 * need / balls_left, 2) if balls_left > 0 and need > 0 else None
            win = rr = None
            if need <= 0:
                row["chase_lookup"] = {"similar": 0, "won": 0, "pct": None, "window": "chase complete"}
                row["venue_successful_chases_at_this_over"] = {"avg": None, "n": 0}
                notes.append((10, f"{bat} win with {balls_left} balls to spare: {score}/{wk} chasing {int(target)}.",
                              "this match", "series"))
                notes.sort(key=lambda x: -x[0])
                pri, text, sample, scope = notes[0]
                cov = coverage(COMP, (info.team1, info.team2), True, ser.date.min(), DAY - pd.Timedelta(days=1))
                row["note"] = {"text": text, "sample": sample, "priority": pri, "coverage": cov["status"],
                               "coverage_note": cov["note"], "other_candidates": [n[1] for n in notes[1:]]}
                rows.append(row)
                continue
            for w in (RUN_WINDOW, 2 * RUN_WINDOW):
                s = ch[(ch.over == k) & ch.req.between(need - w, need + w) & ch.w.between(wk - 1, wk + 1)]
                if len(s) >= MIN_SIMILAR or w == 2 * RUN_WINDOW:
                    win, rr = s, w
                    break
            row["chase_lookup"] = {"similar": int(len(win)), "won": int(win.won.sum()),
                                   "pct": round(100 * win.won.mean(), 1) if len(win) else None,
                                   "window": f"over {k}, needing {need - rr}-{need + rr}, {max(0, wk - 1)}-{wk + 1} down"}
            pv = v_ch[v_ch.over == k].r
            row["venue_successful_chases_at_this_over"] = {"avg": round(pv.mean(), 1) if len(pv) else None, "n": int(len(pv))}
            if need > 0 and balls_left > 0 and row["req_rate"] and row["req_rate"] >= 12:
                notes.append((4, f"{need} needed off {balls_left}: required rate {row['req_rate']}.", "this match", "series"))
        # Pick the note: highest priority; fall back to the par comparison
        if not notes:
            if inn == 1 and row["par_venue"]["avg"] is not None:
                diff = score - row["par_venue"]["avg"]
                notes.append((1, f"{bat} {score}/{wk} after {k}: {abs(diff):.0f} {'ahead of' if diff >= 0 else 'behind'} the average "
                                 f"at this ground ({row['par_venue']['avg']}, {row['par_venue']['n']} first innings).",
                              f"{row['par_venue']['n']} first innings here", "venue"))
            elif inn == 2 and row["chase_lookup"]["similar"]:
                c = row["chase_lookup"]
                notes.append((1, f"Of {c['similar']} full-member T20I chases since {SINCE[:4]} in a similar spot "
                                 f"({c['window']}), {c['won']} were won ({c['pct']}%).",
                              f"{c['similar']} chases", "chase"))
        notes.sort(key=lambda x: -x[0])
        pri, text, sample, scope = notes[0]
        if isinstance(scope, tuple):         # player-career facts: check coverage for the period they cover
            _, team, yr = scope
            cov = coverage(COMP, (team,), False, f"{yr}-01-01", DAY - pd.Timedelta(days=1))
        elif scope in ("series", "venue"):
            cov = coverage(COMP, (info.team1, info.team2), True, (ser.date.min() if scope == "series" else before[before.match_id.isin(v_ids)].date.min()), DAY - pd.Timedelta(days=1))
        else:
            cov = coverage(COMP, ("India", "New Zealand"), False, SINCE, DAY - pd.Timedelta(days=1))
        row["note"] = {"text": text, "sample": sample, "priority": pri, "coverage": cov["status"], "coverage_note": cov["note"],
                       "other_candidates": [n[1] for n in notes[1:]]}
        rows.append(row)

OUT.mkdir(exist_ok=True)
meta = {"match": MATCH, "teams": [info.team1, info.team2], "venue": info.venue, "date": f"{DAY:%Y-%m-%d}",
        "data_through": data_through, "history_matches_used": int(len(before)), "history_through": f"{before.date.max():%Y-%m-%d}",
        "par_samples": {"venue_matches": len(v_ids), "full_member_matches": int(len(fm)), "full_member_chases": int(fm_full.match_id.nunique())}}
(OUT / "overs.json").write_text(json.dumps({"meta": meta, "overs": rows}, indent=1, default=str), encoding="utf-8")
pd.json_normalize(rows).to_csv(OUT / "overs.csv", index=False)
print(json.dumps(meta))
for r in rows:
    print(f"{r['innings']}.{r['over']:>2} {r['score']:>7}  [{r['note']['coverage']:9}] {r['note']['text']}")
