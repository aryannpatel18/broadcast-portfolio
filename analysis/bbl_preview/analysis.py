"""
BBL|16 (2026-27) season preview: analysis for findings.md (Aryan's review). BBL phases only (packs/bbl.py):
powerplay 1-4, Power Surge (the two overs taken), middle 5-16, death 17-20. Phase stats use 2020/21 onwards (the
four-over powerplay + surge format). "Last season" = the latest BBL season in the data.
Outputs: outputs/*.csv and outputs/summary.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from packs.bbl import add_phase, FIRST_SURGE_SEASON  # noqa: E402
from packs.data import deliveries, matches, player_names, result_text  # noqa: E402

O = HERE / "outputs"
O.mkdir(exist_ok=True)
names = player_names()
M = matches()
gaps = set(pd.read_csv(ROOT / "data" / "processed" / "source_gaps.csv").match_id)
B = M[M.comp == "bbl"].copy()
B["final"] = B.match_number.isna() & (B.season >= "2015/16")   # finals have no match number; seasons before 2015/16 have none at all
seasons = sorted(B.season.unique())
# "Last season" = the last FINISHED one: a season under way has no final yet, so it has no champion (BBL|16 from 12 Dec 2026).
# Head-to-heads, current runs and venues below still use every match.
if not B[B.season == seasons[-1]].final.any():
    seasons = seasons[:-1]
LAST = seasons[-1]
RECENT = seasons[-3:]
D = add_phase(deliveries("bbl"))
D = D[~D.is_super_over]
S = {"last_season": LAST, "recent_seasons": RECENT, "data_through": f"{M.date.max():%Y-%m-%d}"}

# --------------------------------------------------------------------------- coverage: matches per season in the data
cov = B.groupby("season").agg(matches=("match_id", "size"), finals=("final", "sum"), first=("date", "min"), last=("date", "max"))
cov["no_result"] = B[B.outcome == "no result"].groupby("season").size()
cov = cov.fillna(0)
cov.to_csv(O / "coverage_by_season.csv")
S["coverage"] = {s: {"matches": int(r.matches), "finals": int(r.finals)} for s, r in cov.iterrows() if s >= "2020/21"}

# --------------------------------------------------------------------------- champions (last match of each season)
champ = B[B.season.isin(seasons)].sort_values("date").groupby("season").tail(1)[["season", "date", "team1", "team2", "winner", "venue"]]
champ.to_csv(O / "finals.csv", index=False)

# --------------------------------------------------------------------------- 1. teams, last season
L = B[B.season == LAST]
teams = sorted(set(L.team1) | set(L.team2))
dl = D[D.season == LAST]
lg = dl[dl.bbl_phase != "pre-2020 format"]


def phase_rates(x, col):
    g = x.groupby([col, "bbl_phase"]).agg(runs=("total_runs", "sum"), balls=("is_legal", "sum"), w=("is_wicket", "sum"))
    g["rpo"] = 6 * g.runs / g.balls
    g["wpo"] = 6 * g.w / g.balls
    return g


bat = phase_rates(lg, "batting_team")
bowl = phase_rates(lg, "bowling_team")
league = lg.groupby("bbl_phase").agg(runs=("total_runs", "sum"), balls=("is_legal", "sum"))
league["rpo"] = 6 * league.runs / league.balls
trows = []
for t in teams:
    mt = L[(L.team1 == t) | (L.team2 == t)]
    first_bat = dl[dl.innings == 1].drop_duplicates("match_id").set_index("match_id").batting_team
    bf = mt[mt.match_id.map(first_bat) == t]
    ch = mt[mt.match_id.map(first_bat) != t]
    r = {"team": t, "played": len(mt), "won": int((mt.winner == t).sum()),
         "lost": int(((mt.winner.notna()) & (mt.winner != t)).sum()), "no_result": int(mt.winner.isna().sum()),
         "bat_first_won": int((bf.winner == t).sum()), "bat_first_played": len(bf),
         "chase_won": int((ch.winner == t).sum()), "chase_played": len(ch),
         "finals": int(mt.final.sum()), "champion": bool(champ[champ.season == LAST].winner.iloc[0] == t)}
    for ph in ["powerplay", "surge", "middle", "death"]:
        for side, tab in (("bat", bat), ("bowl", bowl)):
            if (t, ph) in tab.index:
                r[f"{side}_{ph}_rpo"] = round(tab.loc[(t, ph), "rpo"], 2)
                r[f"{side}_{ph}_balls"] = int(tab.loc[(t, ph), "balls"])
                r[f"{side}_{ph}_wpo"] = round(tab.loc[(t, ph), "wpo"], 2)
    # home ground: the team's most-played venue over the last 3 seasons (Cricsheet has no home flag)
    r3 = B[B.season.isin(RECENT) & ((B.team1 == t) | (B.team2 == t))]
    home = r3.venue.value_counts().index[0]
    hv = B[B.season.isin(RECENT) & (B.venue == home) & ~B.match_id.isin(gaps)]
    hm = hv[(hv.team1 == t) | (hv.team2 == t)]
    fb = D[(D.innings == 1) & D.match_id.isin(hv.match_id)].groupby("match_id").agg(team=("batting_team", "first"), runs=("total_runs", "sum"))
    hv = hv.assign(bat1=hv.match_id.map(fb.team), first_inns=hv.match_id.map(fb.runs))
    r.update({"home": home, "home_matches_all": len(hv), "home_played": len(hm), "home_won": int((hm.winner == t).sum()),
              "home_avg_first_inns": round(float(hv.first_inns.mean()), 1),
              "home_bat_first_won": int((hv.winner == hv.bat1).sum()), "home_results": int(hv.winner.notna().sum())})
    # recent 3 seasons record batting first / chasing
    fb3 = D[(D.innings == 1) & D.match_id.isin(r3.match_id)].drop_duplicates("match_id").set_index("match_id").batting_team
    r.update({"bf3_won": int(((r3.match_id.map(fb3) == t) & (r3.winner == t)).sum()), "bf3_played": int((r3.match_id.map(fb3) == t).sum()),
              "ch3_won": int(((r3.match_id.map(fb3) != t) & (r3.winner == t)).sum()), "ch3_played": int((r3.match_id.map(fb3) != t).sum())})
    # squad = players who appeared for the team last season
    sq = set(dl[dl.batting_team == t].batter_id) | set(dl[dl.bowling_team == t].bowler_id)
    r["squad_n"] = len(sq)
    trows.append(r)
T = pd.DataFrame(trows).sort_values("won", ascending=False)
T.to_csv(O / "teams.csv", index=False)
S["league_rpo"] = {ph: round(float(league.loc[ph, "rpo"]), 2) for ph in league.index}
S["champion"] = {"season": LAST, "team": champ[champ.season == LAST].winner.iloc[0], "date": str(champ[champ.season == LAST].date.iloc[0])[:10]}

# --------------------------------------------------------------------------- 2. Power Surge study (2020/21 onwards)
x = D[(D.season >= FIRST_SURGE_SEASON) & (D.season <= LAST) & D.surge_recorded & ~D.match_id.isin(gaps)]
ov = x.groupby(["match_id", "innings", "over"]).agg(runs=("total_runs", "sum"), w=("is_wicket", "sum"), ph=("bbl_phase", "first"),
                                                     team=("batting_team", "first"), season=("season", "first")).reset_index()
start = ov[ov.ph == "surge"].groupby(["match_id", "innings"]).over.min().rename("s0")
ov = ov.merge(start, left_on=["match_id", "innings"], right_index=True)
ov["rel"] = ov.over - ov.s0       # 0, 1 = surge; -2,-1 before; 2,3 after
win = ov[ov.rel.between(-2, 3)]
rel = win.groupby("rel").agg(runs=("runs", "mean"), wkts=("w", "mean"), overs=("runs", "size"))
rel.to_csv(O / "surge_window.csv")
inn = ov.groupby(["match_id", "innings"]).agg(s0=("s0", "first"), team=("team", "first"), season=("season", "first"))
sr = ov[ov.ph == "surge"].groupby(["match_id", "innings"]).agg(surge_runs=("runs", "sum"), surge_w=("w", "sum"), n=("runs", "size"))
inn = inn.join(sr)
inn = inn[inn.n == 2]
tot = x.groupby(["match_id", "innings"]).agg(total=("total_runs", "sum"))
after10 = x[x.over <= 10].groupby(["match_id", "innings"]).agg(at10=("total_runs", "sum"), w10=("is_wicket", "sum"))
inn = inn.join(tot).join(after10)
inn["from11"] = inn.total - inn.at10
inn["when"] = pd.cut(inn.s0, [10, 13, 15, 17, 19], labels=["overs 11-13", "14-15", "16-17", "18-19"])
timing = inn.groupby("when", observed=True).agg(innings=("total", "size"), surge_rpo=("surge_runs", lambda s: s.mean() / 2), surge_w=("surge_w", "mean"),
                                                at10=("at10", "mean"), w10=("w10", "mean"), from11=("from11", "mean"))
timing.to_csv(O / "surge_timing.csv")
starts = inn.s0.value_counts().sort_index()
team_s = inn.reset_index().groupby("team").agg(innings=("total", "size"), start=("s0", "median"), surge_runs=("surge_runs", "mean"), surge_w=("surge_w", "mean"))
team_last = inn[inn.season == LAST].reset_index().groupby("team").agg(innings=("total", "size"), start=("s0", "median"),
                                                                         surge_runs=("surge_runs", "mean"), surge_w=("surge_w", "mean"))
team_s.join(team_last, rsuffix="_last").to_csv(O / "surge_teams.csv")
S["surge"] = {"innings": int(len(inn)), "start_counts": {int(k): int(v) for k, v in starts.items()},
              "window": {int(k): {"runs": round(float(r.runs), 2), "wkts": round(float(r.wkts), 3), "overs": int(r.overs)} for k, r in rel.iterrows()},
              "timing": {str(k): {kk: round(float(vv), 2) for kk, vv in r.items()} for k, r in timing.iterrows()},
              "unrecorded_innings_pct": round(100 * (1 - D[D.season >= FIRST_SURGE_SEASON].surge_recorded.mean()), 1)}
# surge by innings (1st v 2nd)
S["surge"]["by_innings"] = {int(i): {"rpo": round(float(g.surge_runs.mean() / 2), 2), "wkts": round(float(g.surge_w.mean()), 2), "start": float(g.s0.median()), "n": int(len(g))}
                            for i, g in inn.reset_index().groupby("innings")}

# --------------------------------------------------------------------------- 3. players: death bowlers, boundary denial
r3 = D[D.season.isin(RECENT) & (D.bbl_phase != "pre-2020 format")]
lgp = r3[r3.is_legal].groupby("bbl_phase").agg(rpb=("bowler_runs", "mean"), wpb=("is_bowler_wicket", "mean"),
                                               bnd=("is_four", "mean"))
lgp["bnd"] = r3[r3.is_legal].assign(b=lambda z: z.is_four | z.is_six).groupby("bbl_phase").b.mean()
death = r3[(r3.bbl_phase == "death")]
g = death.groupby("bowler_id").agg(balls=("is_legal", "sum"), runs=("bowler_runs", "sum"), w=("is_bowler_wicket", "sum"),
                                   team=("bowling_team", lambda s: s.mode().iloc[0]))
g = g[g.balls >= 60]   # Aryan, 21 Nov: 60+ death balls, sample shown
g["econ"] = 6 * g.runs / g.balls
g["wpo"] = 6 * g.w / g.balls
g["runs_saved_per_over"] = 6 * lgp.loc["death", "rpb"] - g.econ
g["name"] = g.index.map(lambda p: names.get(p, p))
g.sort_values("econ").to_csv(O / "death_bowlers.csv")
lg_legal = r3[r3.is_legal].assign(bnd=lambda z: z.is_four | z.is_six)
lg_legal["exp_b"] = lg_legal.bbl_phase.map(lgp.bnd)
bd = lg_legal.groupby("bowler_id").agg(balls=("bnd", "size"), b=("bnd", "sum"), e=("exp_b", "sum"), team=("bowling_team", lambda s: s.mode().iloc[0]))
bd = bd[bd.balls >= 240]
bd["boundary_pct"] = 100 * bd.b / bd.balls
bd["expected_pct"] = 100 * bd.e / bd.balls
bd["denied_per_100"] = 100 * (bd.e - bd.b) / bd.balls
bd["se"] = 100 * np.sqrt(bd.e / bd.balls * (1 - bd.e / bd.balls) / bd.balls)
bd["name"] = bd.index.map(lambda p: names.get(p, p))
bd.sort_values("denied_per_100", ascending=False).to_csv(O / "boundary_denial.csv")
S["death_league_rpo"] = round(float(6 * lgp.loc["death", "rpb"]), 2)

# --------------------------------------------------------------------------- 4. overseas players, last season, other leagues
t20i = deliveries("t20i_m")
nat = pd.concat([t20i[["batter_id", "batting_team"]].set_axis(["pid", "team"], axis=1),
                 t20i[["bowler_id", "bowling_team"]].set_axis(["pid", "team"], axis=1)]).groupby("pid").team.agg(lambda s: s.mode().iloc[0])
lastp = pd.concat([dl[["batter_id", "batting_team"]].set_axis(["pid", "team"], axis=1),
                   dl[["bowler_id", "bowling_team"]].set_axis(["pid", "team"], axis=1)]).groupby("pid").team.agg(lambda s: s.mode().iloc[0])
over = lastp[lastp.index.map(lambda p: nat.get(p) not in (None, "Australia"))]
OTH = ["ipl", "sa20", "ilt20", "cpl", "mlc", "t20i_m"]
orows = []
for c in OTH:
    d = deliveries(c)
    d = d[(d.date >= "2024-01-01") & ~d.is_super_over & (d.batter_id.isin(over.index) | d.bowler_id.isin(over.index))]
    bt = d[d.batter_id.isin(over.index)].groupby("batter_id").agg(runs=("batter_runs", "sum"), bf=("ball_faced", "sum"), m1=("match_id", "nunique"))
    bw = d[d.bowler_id.isin(over.index)].groupby("bowler_id").agg(br=("bowler_runs", "sum"), bb=("is_legal", "sum"), w=("is_bowler_wicket", "sum"), m2=("match_id", "nunique"))
    for p in over.index:
        r = {"pid": p, "name": names.get(p, p), "bbl_team": over[p], "country": nat.get(p), "comp": c}
        if p in bt.index:
            r.update(runs=int(bt.loc[p].runs), balls_faced=int(bt.loc[p].bf), bat_matches=int(bt.loc[p].m1))
        if p in bw.index:
            r.update(wkts=int(bw.loc[p].w), balls_bowled=int(bw.loc[p].bb), runs_conceded=int(bw.loc[p].br), bowl_matches=int(bw.loc[p].m2))
        if len(r) > 5:
            orows.append(r)
OV = pd.DataFrame(orows)
OV.to_csv(O / "overseas_other_leagues.csv", index=False)
S["overseas_n"] = int(len(over))

# --------------------------------------------------------------------------- 5. unique stats: derbies, streaks, venues
first_bat_all = D[D.innings == 1].drop_duplicates("match_id").set_index("match_id").batting_team
totals = D.groupby(["match_id", "innings"]).agg(runs=("total_runs", "sum"), w=("is_wicket", "sum"), team=("batting_team", "first")).reset_index()


def h2h(a, b):
    m = B[((B.team1 == a) & (B.team2 == b)) | ((B.team1 == b) & (B.team2 == a))].sort_values("date")
    res = m.winner.fillna("no result").tolist()
    streak_team, n = None, 0
    for w in reversed(res):
        if w == "no result":
            break
        if streak_team in (None, w):
            streak_team, n = w, n + 1
        else:
            break
    tt = totals[totals.match_id.isin(m.match_id)]
    hi = tt.sort_values("runs", ascending=False).iloc[0]
    return {"pair": f"{a} v {b}", "matches": len(m), "since": f"{m.date.min():%Y-%m-%d}", a: int((m.winner == a).sum()), b: int((m.winner == b).sum()),
            "no_result": int(m.winner.isna().sum()), "streak": f"{streak_team} {n}" if streak_team else "",
            "last5": [f"{r.date:%d %b %Y}: {result_text(r)}" for r in m.tail(5).iloc[::-1].itertuples()],
            "highest": f"{int(hi.runs)}/{int(hi.w)} by {hi.team} ({M.set_index('match_id').loc[hi.match_id, 'date']:%Y})",
            "finals": int(m.final.sum())}


derbies = [h2h("Sydney Sixers", "Sydney Thunder"), h2h("Melbourne Stars", "Melbourne Renegades")]
S["derbies"] = derbies
# streaks at the end of the last season, and title droughts
streaks, droughts = {}, {}
for t in teams:
    m = B[(B.team1 == t) | (B.team2 == t)].sort_values("date")
    res = ["W" if w == t else ("NR" if pd.isna(w) else "L") for w in m.winner]
    k, cur = 0, None
    for rr in reversed(res):
        if rr == "NR":
            continue
        if cur in (None, rr):
            cur, k = rr, k + 1
        else:
            break
    streaks[t] = f"{k} {'win' if cur == 'W' else 'defeat'}{'s' if k != 1 else ''}"
    titles = champ[champ.winner == t].season.tolist()
    droughts[t] = {"titles": titles, "last_title": titles[-1] if titles else None,
                   "seasons_since": (len(seasons) - 1 - seasons.index(titles[-1])) if titles else None}
S["streaks"] = streaks
S["titles"] = droughts
S["first_season_in_data"] = seasons[0]
# venue records (2020/21 onwards, venues with 10+ matches)
vb = B[(B.season >= FIRST_SURGE_SEASON) & ~B.match_id.isin(gaps)]
vrows = []
for v, g in vb.groupby("venue"):
    if len(g) < 10:
        continue
    tt = totals[totals.match_id.isin(g.match_id)]
    t1, t2 = tt[tt.innings == 1].set_index("match_id"), tt[tt.innings == 2].set_index("match_id")
    won_chase = g[g.winner == g.match_id.map(t2.team)]
    hi = tt.sort_values("runs", ascending=False).iloc[0]
    hc = t2.loc[t2.index.isin(won_chase.match_id)].sort_values("runs", ascending=False)
    lowdef = t1.loc[t1.index.isin(g[g.winner == g.match_id.map(t1.team)].match_id)].sort_values("runs")
    vrows.append({"venue": v, "matches": len(g), "avg_first_inns": round(float(t1.runs.mean()), 1),
                  "bat_first_won": int((g.winner == g.match_id.map(t1.team)).sum()), "results": int(g.winner.notna().sum()),
                  "highest": f"{int(hi.runs)}/{int(hi.w)} {hi.team}", "highest_chase": (f"{int(hc.iloc[0].runs)} {hc.iloc[0].team}" if len(hc) else ""),
                  "lowest_defended": (f"{int(lowdef.iloc[0].runs)} {lowdef.iloc[0].team}" if len(lowdef) else "")})
V = pd.DataFrame(vrows).sort_values("matches", ascending=False)
V.to_csv(O / "venues.csv", index=False)
(O / "summary.json").write_text(json.dumps(S, indent=1, default=str), encoding="utf-8")
print(json.dumps({k: S[k] for k in ("last_season", "champion", "league_rpo", "death_league_rpo", "overseas_n")}, default=str))
print(T[["team", "played", "won", "lost", "home"]].to_string())
print(rel)
print(timing)
