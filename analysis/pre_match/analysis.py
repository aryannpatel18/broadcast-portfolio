"""
Pre-match notes pack for the sample match: New Zealand v India, 5th T20I, Hamilton, 1 Nov 2026.

Uses ONLY matches that finished before the sample match's date (no hindsight), except the
playing XIs, which are taken from the match itself (noted on the page).

    ../../data/.venv/Scripts/python analysis.py      -> outputs/*.csv, outputs/notes.json
"""
import csv
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "data"
P = DATA / "processed"
OUT = HERE / "outputs"
MATCH = 1539436
MEN_T20 = ["t20i_m", "ipl", "bbl", "sa20", "cpl", "mlc", "ilt20"]   # men's 20-over comps we hold
MATCHUP_MIN_BALLS = 12
RUN_STEPS, WKT_STEPS = 500, 25          # milestones: multiples of these
RUNS_WITHIN, WKTS_WITHIN = 75, 3        # "within reach" in one match


def overs(b, bpo=6):
    return f"{b // bpo}" + (f".{b % bpo}" if b % bpo else "")


def load():
    m = pd.read_parquet(P / "matches.parquet")
    info = m.set_index("match_id").loc[MATCH]
    cutoff = info["date"]
    src = pd.read_csv(P / "source_gaps.csv")
    gaps = set(src["match_id"])
    d = pd.concat([pd.read_parquet(P / f"deliveries_{k}.parquet") .assign(comp=k) for k in MEN_T20], ignore_index=True)
    d = d[d["date"] < cutoff]
    return m, info, cutoff, d, gaps


def playing_xis(info):
    """XIs and registry ids from the match's own info file."""
    reg, xi = {}, {}
    with open(DATA / "raw" / info["comp"] / f"{MATCH}_info.csv", encoding="utf-8", newline="") as f:
        for p in csv.reader(f):
            if len(p) > 4 and p[1] == "registry" and p[2] == "people":
                reg[p[3]] = p[4]
            elif len(p) > 3 and p[1] == "player":
                xi.setdefault(p[2], []).append(p[3])
    names = pd.read_parquet(P / "players.parquet").set_index("player_id")["name"]
    return {t: [(reg[n], names.get(reg[n], n)) for n in ns] for t, ns in xi.items()}


def result(r):
    if isinstance(r.winner, str):
        if pd.notna(r.winner_runs):
            return f"{r.winner} won by {int(r.winner_runs)} runs"
        if pd.notna(r.winner_wickets):
            return f"{r.winner} won by {int(r.winner_wickets)} wickets"
        return f"{r.winner} won"
    return r.outcome


def main():
    OUT.mkdir(exist_ok=True)
    m, info, cutoff, d, gaps = load()
    nz, ind = info["team1"], info["team2"]
    teams = [info["team1"], info["team2"]]
    t20i = m[(m["comp"] == "t20i_m") & (m["date"] < cutoff)].sort_values("date")
    dt = d[d["comp"] == "t20i_m"]
    notes = {"match": {"id": MATCH, "teams": teams, "venue": info["venue"], "date": info["date"].strftime("%Y-%m-%d"),
                       "event": info["event"], "number": int(info["match_number"]), "cutoff": cutoff.strftime("%Y-%m-%d")}}

    # --- Series so far -------------------------------------------------------
    # Same event name AND within 30 days: earlier tours share the name "India tour of New Zealand".
    ser = t20i[(t20i["event"] == info["event"]) & (t20i["date"] >= cutoff - pd.Timedelta(days=30))]
    rows = []
    for r in ser.itertuples():
        md = dt[dt["match_id"] == r.match_id]
        tot = md.groupby(["innings", "batting_team"]).agg(runs=("total_runs", "sum"), w=("is_wicket", "sum"),
                                                          lb=("is_legal", "sum")).reset_index()
        bat = md.groupby("batter").agg(runs=("batter_runs", "sum"), balls=("ball_faced", "sum")).sort_values("runs").iloc[-1]
        bw = md.groupby("bowler").agg(w=("is_bowler_wicket", "sum"), r=("bowler_runs", "sum")).sort_values(["w", "r"], ascending=[False, True])
        rows.append({"game": int(r.match_number), "date": r.date.strftime("%Y-%m-%d"), "venue": r.venue, "result": result(r),
                     "scores": " / ".join(f"{t.batting_team} {t.runs}/{t.w} ({overs(t.lb)})" for t in tot.itertuples()),
                     "top_bat": f"{bat.name} {int(bat.runs)} ({int(bat.balls)})",
                     "top_bowl": f"{bw.index[0]} {int(bw.iloc[0].w)}-{int(bw.iloc[0].r)}"})
    series = pd.DataFrame(rows)
    series.to_csv(OUT / "series.csv", index=False)
    wins = series["result"].str.extract(r"^(.*) won")[0].value_counts().to_dict()
    sd = dt[dt["match_id"].isin(ser["match_id"])]
    sb = sd.groupby("batter").agg(team=("batting_team", "first"), inns=("match_id", "nunique"),
                                  runs=("batter_runs", "sum"), balls=("ball_faced", "sum"),
                                  sixes=("is_six", "sum")).sort_values("runs", ascending=False).head(5)
    sb["sr"] = (100 * sb["runs"] / sb["balls"]).round(2)
    sw = sd.groupby("bowler").agg(team=("bowling_team", "first"), wkts=("is_bowler_wicket", "sum"),
                                  lb=("is_legal", "sum"), r=("bowler_runs", "sum")).sort_values(["wkts", "r"], ascending=[False, True]).head(5)
    sw["econ"] = (6 * sw["r"] / sw["lb"]).round(2)
    notes["series"] = {"games": rows, "wins": {t: int(wins.get(t, 0)) for t in teams},
                       "top_bat": sb.reset_index().astype({"runs": int, "balls": int, "sixes": int}).to_dict("records"),
                       "top_bowl": sw.reset_index().astype({"wkts": int, "lb": int, "r": int}).to_dict("records")}

    # --- Head to head (T20Is) --------------------------------------------------
    h = t20i[t20i[["team1", "team2"]].apply(set, axis=1) == set(teams)]
    hw = h["match_winner"].value_counts().to_dict()
    notes["h2h"] = {"matches": len(h), "wins": {t: int(hw.get(t, 0)) for t in teams},
                    "other": int(len(h) - sum(hw.get(t, 0) for t in teams)),
                    "first": h["date"].min().strftime("%Y-%m-%d"),
                    "last5": [{"date": r.date.strftime("%Y-%m-%d"), "result": result(r)} for r in h.tail(5).itertuples()]}

    # --- Form: last 10 T20Is each --------------------------------------------
    form = {}
    for t in teams:
        tm = t20i[(t20i["team1"] == t) | (t20i["team2"] == t)].tail(10)
        form[t] = [{"date": r.date.strftime("%Y-%m-%d"), "opp": r.team2 if r.team1 == t else r.team1,
                    "res": "W" if r.match_winner == t else ("L" if isinstance(r.match_winner, str) else "NR")}
                   for r in tm.itertuples()]
    notes["form"] = form

    # --- Venue: T20Is at Seddon Park -------------------------------------------
    vm = t20i[t20i["venue"].str.contains("Seddon Park", na=False) & ~t20i["match_id"].isin(gaps)]
    vd = dt[dt["match_id"].isin(vm["match_id"])]
    inn = vd.groupby(["match_id", "innings"]).agg(runs=("total_runs", "sum"), team=("batting_team", "first")).reset_index()
    first = inn[inn["innings"] == 1]
    res = vm[vm["outcome"] == "result"]
    bat_first_won = sum(r.match_winner == first.set_index("match_id").loc[r.match_id, "team"]
                        for r in res.itertuples() if r.match_id in set(first["match_id"]))
    hi = inn.sort_values("runs").iloc[-1]
    notes["venue"] = {"name": "Seddon Park, Hamilton", "matches": len(vm), "results": len(res),
                      "bat_first_won": int(bat_first_won), "chase_won": int(len(res) - bat_first_won),
                      "avg_first_innings": round(first["runs"].mean(), 1), "n_first_innings": len(first),
                      "highest": {"runs": int(hi.runs), "team": hi.team,
                                  "date": vm.set_index("match_id").loc[hi.match_id, "date"].strftime("%Y-%m-%d")},
                      "team_records": {t: {"played": int(((vm.team1 == t) | (vm.team2 == t)).sum()),
                                           "won": int((vm.match_winner == t).sum())} for t in teams},
                      "names_matched": sorted(vm["venue"].unique())}

    # --- Players: XIs ------------------------------------------------------------
    xis = playing_xis(info)
    ids = {pid: (name, t) for t, ps in xis.items() for pid, name in ps}

    # T20I career (in Cricsheet data) + milestones within reach
    bat = dt.groupby("batter_id").agg(runs=("batter_runs", "sum"), balls=("ball_faced", "sum"),
                                      inns=("match_id", "nunique"))
    bowl = dt.groupby("bowler_id").agg(wkts=("is_bowler_wicket", "sum"), lb=("is_legal", "sum"),
                                       r=("bowler_runs", "sum"))
    mats = pd.concat([dt[["match_id", c]].rename(columns={c: "pid"}) for c in ("batter_id", "non_striker_id", "bowler_id")]).drop_duplicates()
    played = mats.groupby("pid")["match_id"].nunique()
    car, miles = [], []
    for pid, (name, t) in ids.items():
        b = bat.loc[pid] if pid in bat.index else None
        w = bowl.loc[pid] if pid in bowl.index else None
        runs = int(b.runs) if b is not None else 0
        wk = int(w.wkts) if w is not None else 0
        car.append({"team": t, "player": name, "matches_batted_or_bowled": int(played.get(pid, 0)), "runs": runs,
                    "balls": int(b.balls) if b is not None else 0,
                    "sr": round(100 * b.runs / b.balls, 2) if b is not None and b.balls else None,
                    "wkts": wk, "balls_bowled": int(w.lb) if w is not None else 0,
                    "econ": round(6 * w.r / w.lb, 2) if w is not None and w.lb else None})
        nr = (runs // RUN_STEPS + 1) * RUN_STEPS
        if runs >= RUN_STEPS // 2 and nr - runs <= RUNS_WITHIN:
            miles.append({"team": t, "player": name, "what": f"{nr} T20I runs", "now": runs, "needs": nr - runs})
        nw = (wk // WKT_STEPS + 1) * WKT_STEPS
        if wk >= WKT_STEPS and nw - wk <= WKTS_WITHIN:
            miles.append({"team": t, "player": name, "what": f"{nw} T20I wickets", "now": wk, "needs": nw - wk})
    pd.DataFrame(car).to_csv(OUT / "xi_t20i_careers.csv", index=False)
    # Removed 20 Nov 2026 (Aryan): Cricsheet career totals miss older matches, so milestones from them are wrong.
    # Milestones now come only from data/career_totals.csv (see packs/sections.py). The career CSV above is
    # labelled "in data" and is not used for any career claim.
    notes["milestones"] = []
    notes["milestones_note"] = "Removed: milestones need official career totals (data/career_totals.csv)."

    # Recent form: last 10 T20I innings for each XI player
    order = dt.drop_duplicates("match_id")[["match_id", "date"]].sort_values("date")
    rec = []
    for pid, (name, t) in ids.items():
        bm = dt[dt["batter_id"] == pid]["match_id"].unique()
        last = order[order["match_id"].isin(bm)].tail(10)["match_id"]
        bb = dt[(dt["batter_id"] == pid) & dt["match_id"].isin(last)]
        wm = dt[dt["bowler_id"] == pid]["match_id"].unique()
        lastw = order[order["match_id"].isin(wm)].tail(10)["match_id"]
        ww = dt[(dt["bowler_id"] == pid) & dt["match_id"].isin(lastw)]
        rec.append({"team": t, "player": name, "bat_inns": len(last), "bat_runs": int(bb.batter_runs.sum()),
                    "bat_balls": int(bb.ball_faced.sum()),
                    "bat_sr": round(100 * bb.batter_runs.sum() / bb.ball_faced.sum(), 2) if bb.ball_faced.sum() else None,
                    "bowl_inns": len(lastw), "bowl_wkts": int(ww.is_bowler_wicket.sum()),
                    "bowl_balls": int(ww.is_legal.sum()),
                    "bowl_econ": round(6 * ww.bowler_runs.sum() / ww.is_legal.sum(), 2) if ww.is_legal.sum() else None})
    pd.DataFrame(rec).to_csv(OUT / "xi_recent_form.csv", index=False)
    notes["recent_form"] = rec

    # Matchups: batter v bowler, all men's T20 comps we hold, opposing XIs only
    a, b = [set(p for p, _ in xis[t]) for t in teams]
    mu = d[(d["batter_id"].isin(a) & d["bowler_id"].isin(b)) | (d["batter_id"].isin(b) & d["bowler_id"].isin(a))]
    mu = mu.assign(t20i_faced=(mu["comp"] == "t20i_m") & mu["ball_faced"])
    out_ = mu[mu["is_bowler_wicket"] > 0]
    out_ = out_[out_["player_dismissed"] == out_["batter"]]
    g = mu.groupby(["batter_id", "bowler_id"]).agg(balls=("ball_faced", "sum"), runs=("batter_runs", "sum"),
                                                   dots=("batter_runs", lambda s: int((s == 0).sum())),
                                                   comps=("comp", lambda s: ", ".join(sorted(set(s)))),
                                                   t20i_balls=("t20i_faced", "sum"))
    g["outs"] = out_.groupby(["batter_id", "bowler_id"]).size().reindex(g.index).fillna(0).astype(int)
    g = g[g["balls"] >= MATCHUP_MIN_BALLS].reset_index()
    g["batter"] = g["batter_id"].map(lambda x: ids[x][0])
    g["bowler"] = g["bowler_id"].map(lambda x: ids[x][0])
    g["batting_team"] = g["batter_id"].map(lambda x: ids[x][1])
    g["sr"] = (100 * g["runs"] / g["balls"]).round(2)
    g = g.sort_values("balls", ascending=False)
    g.drop(columns=["batter_id", "bowler_id"]).to_csv(OUT / "matchups.csv", index=False)
    notes["matchups"] = g.drop(columns=["batter_id", "bowler_id"]).to_dict("records")
    notes["matchup_rules"] = {"min_balls": MATCHUP_MIN_BALLS, "comps": MEN_T20,
                              "note": "Balls faced exclude wides. Outs = dismissals credited to the bowler."}

    (OUT / "notes.json").write_text(json.dumps(notes, indent=1, default=str), encoding="utf-8")
    print(f"series {notes['series']['wins']}, h2h {notes['h2h']}, venue {notes['venue']['matches']} T20Is, "
          f"{len(miles)} milestones, {len(g)} matchups (12+ balls)")


if __name__ == "__main__":
    main()
