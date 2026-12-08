"""
Live-match notes for the sample match: New Zealand v India, 5th T20I, Hamilton, 1 Nov 2026 (id 1539436).

For every over: score, run rate, required rate (chase), par, chase look-up, and ONE on-air note.
NO HINDSIGHT: each over uses only matches played BEFORE this match plus this match's balls up to that over.

Par (no fitted model; plain averages with sample sizes):
  headline  average score at the end of the same over, men's T20Is between full members since 2019
  second    the same at this ground (small sample, shown with n)
Chase look-up (2nd innings): past full-member T20I chases since 2019 (no D/L, full 20 overs) at the same over,
  needing within +-8 runs (+-16 if fewer than 25 match) with wickets lost within +-1. On air:
  "Teams in this spot have won W of N chases (P%)." Method in small print.

ON-AIR RULE (Aryan, 20 Nov 2026): no line may depend on an unchecked career count from the data. Notes use match
or series context, or official totals from data/career_totals.csv (official figure at its as-of date + matches in
the data after it, marked "to verify").

    ../../data/.venv/Scripts/python analysis.py   -> outputs/overs.json, outputs/overs.csv
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from packs.data import career_totals, coverage, deliveries, grounds, matches, player_names  # noqa: E402

OUT = Path(__file__).parent / "outputs"
# analysis.py [match_id comp]: any T20 match in the data (default: the sample match). Writes outputs/<id>.json
# (the sample also to overs.json). League matches: par and chase look-up from the same league; internationals: full members.
MATCH, COMP = (int(sys.argv[1]), sys.argv[2]) if len(sys.argv) > 2 else (1539436, "t20i_m")
INTL = COMP.startswith("t20i")
FMT = "T20I"
GENDER_W = COMP in ("t20i_w", "wpl", "wbbl")
T20_FAMILY = ["t20i_w", "wpl", "wbbl", "wcpl"] if GENDER_W else ["t20i_m", "ipl", "bbl", "sa20", "ilt20", "cpl", "mlc"]
MATCHUP_SINCE, MATCHUP_MIN = "2022-01-01", 12
FULL = {"India", "Australia", "England", "South Africa", "New Zealand", "Pakistan", "Sri Lanka", "West Indies",
        "Bangladesh", "Zimbabwe", "Ireland", "Afghanistan"}
SINCE = "2023-01-01" if COMP == "ipl" else "2019-01-01"
RUN_WINDOW, MIN_SIMILAR = 8, 25
SIX_SERIES_MIN = 30           # balls in the series without conceding a six before a six is worth a note
RUN_STEP, WKT_STEP = 500, 25  # T20I milestones
nm = player_names()
ORD = lambda n: f"{n}{'st' if n % 10 == 1 and n != 11 else 'nd' if n % 10 == 2 and n != 12 else 'rd' if n % 10 == 3 and n != 13 else 'th'}"


def ov(balls):
    return f"{balls // 6}" + (f".{balls % 6}" if balls % 6 else "")


# --------------------------------------------------------------------------- #
m_all = matches()
m = m_all[m_all.comp == COMP]
info = m.set_index("match_id").loc[MATCH]
DAY = info["date"]
before = m[m.date < DAY]                                       # NO HINDSIGHT
d_all = deliveries(COMP)
d_hist = d_all[d_all.match_id.isin(before.match_id)]
live = d_all[(d_all.match_id == MATCH) & ~d_all.is_super_over].copy()
gaps = set(pd.read_csv(ROOT / "data" / "processed" / "source_gaps.csv").match_id)

# Matchup history (MATCHUP ALERT cards): this gender's T20s (T20Is + leagues, never the Hundred) since 2022, before this match.
mh = pd.concat([deliveries(c) for c in T20_FAMILY])
mh = mh[(mh.date >= MATCHUP_SINCE) & (mh.date < DAY) & ~mh.is_super_over]
mu = mh.groupby(["bowler_id", "batter_id"]).agg(balls=("ball_faced", "sum"), runs=("batter_runs", "sum"),
                                                outs=("is_bowler_wicket", "sum"))


def chip(r):
    """One ball as a chip: W, 6, 4, runs, or the extra (wd, nb, lb, b) with its runs."""
    if r.is_wicket:
        return "W"
    if r.wides:
        return f"{int(r.total_runs)}wd" if r.total_runs > 1 else "wd"
    if r.noballs:
        return f"nb{'+' + str(int(r.batter_runs)) if r.batter_runs else ''}"
    if r.legbyes:
        return f"{int(r.legbyes)}lb"
    if r.byes:
        return f"{int(r.byes)}b"
    return str(int(r.batter_runs))

info_v = m_all.set_index("match_id").loc[MATCH, "venue"]
venues = next((v for v in grounds().values() if info_v in v), [info_v])
v_ids = set(before[before.venue.isin(venues) & ~before.match_id.isin(gaps)].match_id)
fm = before[((before.team1.isin(FULL) & before.team2.isin(FULL)) if INTL else True) & (before.date >= SINCE) & ~before.match_id.isin(gaps)]
LG = {"t20i_m": "full-member men's T20Is", "t20i_w": "full-member women's T20Is", "ipl": "IPL", "wpl": "WPL",
      "bbl": "BBL", "wbbl": "WBBL"}.get(COMP, "past matches")
SEASON = (lambda t: t) if INTL else (lambda t: __import__("re").sub(r"\bseries\b", "season", t))
fm_full = fm[(fm.dl_method == "") & (fm.target_overs.fillna(20) == 20)]


def over_scores(ids, innings):
    x = d_hist[d_hist.match_id.isin(ids) & (d_hist.innings == innings)]
    g = x.groupby(["match_id", "over"]).agg(r=("total_runs", "sum"), w=("is_wicket", "sum")).groupby(level=0).cumsum()
    return g.reset_index()


par_f, par_v = over_scores(set(fm.match_id), 1), over_scores(v_ids, 1)
par2_f, par2_v = over_scores(set(fm_full.match_id), 2), over_scores(v_ids, 2)
second_team = d_hist[d_hist.innings == 2].drop_duplicates("match_id").set_index("match_id").batting_team
ch = par2_f.merge(fm_full[["match_id", "target_runs", "match_winner"]], on="match_id")
ch["won"] = ch.match_id.map(second_team) == ch.match_winner
ch["req"] = ch.target_runs - ch.r

# Series so far
ser = before[(before.event == info.event) & (before.date >= DAY - pd.Timedelta(days=30 if INTL else 75))]
d_ser = d_hist[d_hist.match_id.isin(ser.match_id)]
SER_START = ser.date.min()


def fifty_balls(dd):
    out = []
    for (_, b), g in dd.groupby(["match_id", "batter"], sort=False):
        cum = balls = 0
        for r in g.itertuples():
            balls += int(r.ball_faced)
            cum += r.batter_runs
            if cum >= 50:
                out.append(balls)
                break
    return out


ser_50s = fifty_balls(d_ser)
ser_pp = d_ser[d_ser.over <= 6].groupby(["match_id", "innings"]).total_runs.sum()
ser_bound = d_ser.assign(b=d_ser.is_four | d_ser.is_six).groupby(["match_id", "innings", "over"]).b.sum() \
                 .groupby(level=[0, 1]).cumsum()
ser_parts = []
for _, g in d_ser.groupby(["match_id", "innings"]):
    runs, wk = 0, 1
    for r in g.itertuples():
        runs += r.total_runs
        if r.is_wicket:
            ser_parts.append((runs, wk))
            runs, wk = 0, wk + int(r.is_wicket)
    ser_parts.append((runs, wk))
ser_figs = d_ser.groupby(["match_id", "bowler_id"]).agg(w=("is_bowler_wicket", "sum"), r=("bowler_runs", "sum"))
ser_best = tuple(ser_figs.sort_values(["w", "r"], ascending=[False, True]).iloc[0]) if len(ser_figs) else (0, 999)
ser_dot = d_ser[d_ser.ball_faced].groupby("bowler_id").agg(dots=("total_runs", lambda s: int((s == 0).sum())), balls=("total_runs", "size"))
ser_six_gap = {}   # bowler -> legal balls since last six in the series (whole series if none)
for pid, g in d_ser[d_ser.ball_faced].groupby("bowler_id"):
    idx = g.is_six.to_numpy().nonzero()[0]
    ser_six_gap[pid] = (len(g) - 1 - idx[-1]) if len(idx) else len(g)
ser_six_any = {pid: bool(g.is_six.any()) for pid, g in d_ser[d_ser.ball_faced].groupby("bowler_id")}

# Official career totals (as of a date BEFORE this match) + data matches between that date and the match
official = {}
for (name, fmt), r in career_totals().items():
    if not INTL or fmt != FMT or pd.Timestamp(r.as_of) >= DAY:
        continue
    pid = next((p for p, n in nm.items() if n == name), None)
    if pid is None:
        continue
    gap = d_hist[d_hist.date > pd.Timestamp(r.as_of)]
    official[pid] = {"runs": (int(r.runs) + int(gap.loc[gap.batter_id == pid, "batter_runs"].sum())) if pd.notna(r.runs) else None,
                     "wkts": (int(r.wickets) + int(gap.loc[gap.bowler_id == pid, "is_bowler_wicket"].sum())) if pd.notna(r.wickets) else None,
                     "as_of": r.as_of, "team": None}

# --------------------------------------------------------------------------- #
rows = []
ndel = 0          # deliveries so far in the match (index into the Turning Points win line)
for inn, g in live.groupby("innings"):
    bat = g.batting_team.iloc[0]
    target = info.target_runs if inn == 2 else None
    score = wk = legal = bounds = 0
    bat_runs, bat_balls, reached = {}, {}, set()
    part_runs = part_balls = 0
    bowl = {}            # pid -> dict(runs, wkts, legal, dots, overs)
    best_today = ser_best
    for k, o in g.groupby("over"):
        notes = []       # (priority, text, sample, scope)
        chips = [chip(r) for r in o.itertuples()]
        ndel += len(o)
        for r in o.itertuples():
            score += r.total_runs
            legal += int(r.is_legal)
            bounds += int(r.is_four or r.is_six)
            part_runs += r.total_runs
            part_balls += int(r.ball_faced)
            bat_runs[r.batter_id] = bat_runs.get(r.batter_id, 0) + r.batter_runs
            bat_balls[r.batter_id] = bat_balls.get(r.batter_id, 0) + int(r.ball_faced)
            b = bowl.setdefault(r.bowler_id, {"runs": 0, "wkts": 0, "legal": 0, "dots": 0, "overs": []})
            b["runs"] += r.bowler_runs
            b["wkts"] += r.is_bowler_wicket
            b["legal"] += int(r.is_legal)
            b["dots"] += int(r.ball_faced and r.total_runs == 0)
            if not b["overs"] or b["overs"][-1] != k:
                b["overs"].append(k)
            # Fifty
            if bat_runs[r.batter_id] >= 50 and r.batter_id not in reached:
                reached.add(r.batter_id)
                balls = bat_balls[r.batter_id]
                if not ser_50s or balls < min(ser_50s):
                    notes.append((9, f"{r.batter} reaches 50 off {balls} balls: the fastest fifty of this series"
                                     + (f" (previous best {min(ser_50s)} balls)." if ser_50s else "."),
                                  f"{len(ser_50s)} fifties in the series", "series"))
                else:
                    notes.append((6, f"{r.batter} reaches 50 off {balls} balls (series best: {min(ser_50s)}).",
                                  f"{len(ser_50s)} fifties in the series", "series"))
                ser_50s.append(balls)
            # Official milestones crossed on this ball (career_totals.csv only)
            o_b, o_w = official.get(r.batter_id), official.get(r.bowler_id)
            if o_b and o_b["runs"] is not None:
                before_ball = o_b["runs"] + bat_runs[r.batter_id] - r.batter_runs
                now = before_ball + r.batter_runs
                if now // RUN_STEP > before_ball // RUN_STEP:
                    notes.append((9, f"{r.batter} goes past {now // RUN_STEP * RUN_STEP:,} T20I runs.",
                                  f"official total to {o_b['as_of']} + later matches; to verify", ("official", bat, o_b["as_of"])))
            if o_w and o_w["wkts"] is not None and r.is_bowler_wicket:
                now = o_w["wkts"] + bowl[r.bowler_id]["wkts"]
                if now // WKT_STEP > (now - r.is_bowler_wicket) // WKT_STEP:
                    notes.append((9, f"{r.bowler} reaches {now // WKT_STEP * WKT_STEP} T20I wickets.",
                                  f"official total to {o_w['as_of']} + later matches; to verify", ("official", r.bowling_team, o_w["as_of"])))
            # First six conceded by a bowler in this series after a long run (series context only)
            if r.is_six:
                n = ser_six_gap.get(r.bowler_id, 0)
                if n >= SIX_SERIES_MIN:
                    first = "first six" if not ser_six_any.get(r.bowler_id) else "first six for"
                    notes.append((8, f"{r.batter} hits {r.bowler} for six: "
                                     + (f"the first six {r.bowler} has conceded in this series, after {n} balls." if not ser_six_any.get(r.bowler_id)
                                        else f"the first six {r.bowler} has conceded in {n} balls this series."),
                                  f"{n} balls in the series", "series"))
                ser_six_gap[r.bowler_id] = 0
                ser_six_any[r.bowler_id] = True
            elif r.ball_faced:
                ser_six_gap[r.bowler_id] = ser_six_gap.get(r.bowler_id, 0) + 1
            # Partnerships
            for mark in (50, 100):
                if part_runs >= mark > part_runs - r.total_runs:
                    best = max([p[0] for p in ser_parts if p[1] == wk + 1] or [0])
                    notes.append((7, f"{mark} partnership for the {ORD(wk + 1)} wicket off {part_balls} balls."
                                     + (f" Best {ORD(wk + 1)}-wicket stand in the series before today: {best}." if best else ""),
                                  f"{len(ser)} series games", "series"))
            if r.is_wicket:
                wk += int(r.is_wicket)
                part_runs = part_balls = 0
        # Best figures of the series (series + this match so far)
        for pid in o.bowler_id.unique():
            b = bowl[pid]
            if b["wkts"] >= 3 and (b["wkts"], -b["runs"]) > (best_today[0], -best_today[1]):
                notes.append((8, f"{nm[pid]} {int(b['wkts'])}-{int(b['runs'])} ({ov(b['legal'])} ov): the best figures of the series"
                                 f" (previous best {int(best_today[0])}-{int(best_today[1])}).", f"{len(ser)} series games + today", "series"))
                best_today = (b["wkts"], b["runs"])
            # Dot % this spell v his series dot % (spell = his overs with gaps of at most 2 overs)
            ovs = b["overs"]
            spell = [ovs[-1]]
            for x in reversed(ovs[:-1]):
                if spell[-1] - x > 2:
                    break
                spell.append(x)
            if len(spell) >= 2 and k == ovs[-1] and pid in ser_dot.index and ser_dot.loc[pid, "balls"] >= 30:
                sb = live[(live.innings == inn) & live.over.isin(spell) & (live.bowler_id == pid) & live.ball_faced]
                dp = 100 * (sb.total_runs == 0).mean()
                sp = 100 * ser_dot.loc[pid, "dots"] / ser_dot.loc[pid, "balls"]
                if dp - sp >= 15:
                    notes.append((4, f"{nm[pid]}: {dp:.0f}% dot balls in this spell ({len(sb)} balls), against {sp:.0f}% in the series.",
                                  f"{int(ser_dot.loc[pid, 'balls'])} series balls", "series"))
        # Boundaries v series average at the same over
        sb_avg = ser_bound.xs(k, level=2).mean() if k in ser_bound.index.get_level_values(2) else None
        if sb_avg is not None and abs(bounds - sb_avg) >= 3:
            notes.append((3, f"{bat} have hit {bounds} boundaries after {k} overs, against a series average of {sb_avg:.1f} at this point.",
                          f"{ser_bound.xs(k, level=2).size} series innings that reached over {k}", "series"))
        if k == 6:
            notes.append((5, f"Powerplay: {score}/{wk}, against an average of {ser_pp.mean():.1f} in the {len(ser_pp)} powerplays of this series.",
                          f"{len(ser_pp)} innings", "series"))
        # Par and chase look-up
        pf = (par_f if inn == 1 else par2_f)
        pv = (par_v if inn == 1 else par2_v)
        p_f, p_v = pf[pf.over == k].r, pv[pv.over == k].r
        row = {"innings": int(inn), "over": int(k), "team": bat, "score": f"{score}/{wk}", "runs": score, "wkts": wk,
               "run_rate": round(6 * score / legal, 2) if legal else None,
               "par": {"full_members": {"avg": round(p_f.mean(), 1), "n": int(len(p_f)), "since": SINCE[:4]},
                       "venue": {"avg": round(p_v.mean(), 1) if len(p_v) else None, "n": int(len(p_v))}}}
        if inn == 2:
            need = int(target - score)
            balls_left = int(info.target_overs * 6 - legal)
            row.update({"target": int(target), "required": need, "balls_left": balls_left,
                        "req_rate": round(6 * need / balls_left, 2) if balls_left > 0 and need > 0 else None})
            if need <= 0:
                row["chase"] = None
                notes.append((10, f"{bat} win with {balls_left} balls to spare: {score}/{wk} chasing {int(target)}.", "this match", "series"))
            else:
                for w in (RUN_WINDOW, 2 * RUN_WINDOW):
                    s = ch[(ch.over == k) & ch.req.between(need - w, need + w) & ch.w.between(wk - 1, wk + 1)]
                    if len(s) >= MIN_SIMILAR or w == 2 * RUN_WINDOW:
                        break
                row["chase"] = {"n": int(len(s)), "won": int(s.won.sum()), "pct": round(100 * s.won.mean()) if len(s) else None,
                                "line": f"Teams in this spot have won {int(s.won.sum())} of {len(s)} chases ({round(100 * s.won.mean())}%)." if len(s) else None,
                                "method": f"Past {LG} chases since {SINCE[:4]} (no D/L) after {k} overs, needing "
                                          f"{max(0, need - w)}-{need + w}, {max(0, wk - 1)}-{wk + 1} down. A count of past results, not a prediction."}
                if row["req_rate"] and row["req_rate"] >= 12:
                    notes.append((4, f"{need} needed off {balls_left}: required rate {row['req_rate']}.", "this match", "series"))
        if not notes:
            if inn == 1:
                diff = score - row["par"]["full_members"]["avg"]
                notes.append((1, f"{bat} {score}/{wk} after {k}: {abs(diff):.0f} {'above' if diff >= 0 else 'below'} par "
                                 f"({row['par']['full_members']['avg']}).",
                              f"par: {row['par']['full_members']['n']} {LG} innings since {SINCE[:4]}", "par"))
            elif row.get("chase") and row["chase"]["line"]:
                notes.append((1, row["chase"]["line"], row["chase"]["method"], "par"))
        # ---- producer-feed cards (typed). Facts only from this match, the series, or the matchup history above.
        cards = []
        for pri, text, sample, scope in sorted(notes, key=lambda x: -x[0]):
            if pri > 1:
                cards.append({"type": "partnership" if "partnership" in text else "stats", "text": text, "sample": sample})
        nxt = g[g.over == k + 1]
        if len(nxt):
            f = nxt.iloc[0]
            pair = [(f.batter_id, f.batter), (f.non_striker_id, f.non_striker)]
            for pid, name in pair:
                if (f.bowler_id, pid) in mu.index:
                    h = mu.loc[(f.bowler_id, pid)]
                    if h.balls >= MATCHUP_MIN:
                        outs = int(h.outs)
                        cards.append({"type": "matchup", "text": f"Next over: {f.bowler} v {name}. {outs} out{'s' if outs != 1 else ''} in "
                                      f"{int(h.balls)} balls, {int(h.runs)} runs.",
                                      "sample": f"T20s since {MATCHUP_SINCE[:4]} (T20Is and leagues), before this match"
                                                + ("; small sample" if h.balls < 30 else "")})
            for pid, name in pair:
                rr, bb = bat_runs.get(pid, 0), bat_balls.get(pid, 0)
                for mark in (50, 100):
                    if mark - 10 <= rr < mark:
                        cards.append({"type": "milestone", "text": f"{name} is {mark - rr} short of {mark} ({rr} off {bb}).",
                                      "sample": "this match"})
            if part_balls >= 12 and part_runs >= 25 and not any(c["type"] == "partnership" for c in cards):
                cards.append({"type": "partnership", "text": f"{f.batter} and {f.non_striker}: {part_runs} off {part_balls} balls "
                              f"for the {ORD(wk + 1)} wicket.", "sample": "this match"})
        if inn == 1 and 5 <= k <= 18 and legal:
            rr = 6 * score / legal
            left = 120 - legal
            proj = [f"{score + round(x * left / 6)} at {x:.1f}" for x in (rr, rr + 1, rr + 2)]
            cards.append({"type": "projected", "text": f"Projected score: {proj[0]} an over (current rate), {proj[1]}, {proj[2]}.",
                          "sample": "this match; simple arithmetic, not a model"})
        notes.sort(key=lambda x: -x[0])
        pri, text, sample, scope = notes[0]
        if isinstance(scope, tuple):
            cov = coverage(COMP, (scope[1],), False, scope[2], DAY - pd.Timedelta(days=1))
        elif scope == "series":
            cov = coverage(COMP, (info.team1, info.team2), True, SER_START, DAY - pd.Timedelta(days=1))
        else:
            cov = {"status": "par", "note": "par and chase look-ups are averages/counts over many matches, shown with their sample"}
        row["note"] = {"text": text, "sample": sample, "priority": pri, "coverage": cov["status"], "coverage_note": cov["note"],
                       "to_verify": isinstance(scope, tuple), "other_candidates": [n[1] for n in notes[1:]]}
        if row.get("chase") and row["chase"].get("line"):
            cards.append({"type": "chase", "text": row["chase"]["line"], "sample": row["chase"]["method"]})
        if not cards:
            cards.append({"type": "stats", "text": text, "sample": sample})
        row["balls"] = chips
        row["n_del"] = ndel
        row["bowler"] = o.bowler.iloc[-1]
        row["cards"] = cards[:4]
        rows.append(row)

OUT.mkdir(exist_ok=True)
meta = {"match": MATCH, "teams": [info.team1, info.team2], "venue": info.venue, "date": f"{DAY:%Y-%m-%d}",
        "event": info.event, "match_no": None if pd.isna(info.match_number) else int(info.match_number), "comp": COMP,
        "result": f"{info.winner} won by " + (f"{int(info.winner_wickets)} wicket{'s' if info.winner_wickets != 1 else ''}" if pd.notna(info.winner_wickets) and info.winner_wickets else f"{int(info.winner_runs)} run{'s' if info.winner_runs != 1 else ''}"),
        "data_through": f"{m_all.date.max():%Y-%m-%d}", "history_matches_used": int(len(before)),
        "history_through": f"{before.date.max():%Y-%m-%d}",
        "par_method": f"Headline par: average score at the end of each over in {LG} since {SINCE[:4]} "
                      f"({len(fm)} matches). Second line: the same at this ground ({len(v_ids)} matches).",
        "chase_method": f"Past {LG} chases since {SINCE[:4]} ({fm_full.match_id.nunique()} with no D/L or reduced overs) "
                        f"at the same over, needing within +-{RUN_WINDOW} runs (+-{2 * RUN_WINDOW} if fewer than {MIN_SIMILAR} match) "
                        f"with wickets lost within +-1. A count of what happened before, not a prediction."}
for r in rows:
    r["note"]["text"], r["note"]["sample"] = SEASON(r["note"]["text"]), SEASON(r["note"]["sample"])
    for c in r["cards"]:
        c["text"], c["sample"] = SEASON(c["text"]), SEASON(c["sample"])
js = json.dumps({"meta": meta, "overs": rows}, indent=1, default=str)
(OUT / f"{MATCH}.json").write_text(js, encoding="utf-8")
if MATCH == 1539436:
    (OUT / "overs.json").write_text(js, encoding="utf-8")
pd.json_normalize(rows).to_csv(OUT / "overs.csv", index=False)
for r in rows:
    print(f"{r['innings']}.{r['over']:>2} {r['score']:>7}  [{r['note']['coverage']:9}] {r['note']['text']}")
