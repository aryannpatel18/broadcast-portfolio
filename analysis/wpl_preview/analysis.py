"""
WPL 2027 season preview: analysis for findings.md (Aryan's review). Women's T20 only; standard T20 phases
(powerplay 1-6, middle 7-15, death 16-20). Men's IPL appears only as a labelled comparison, never in one stat.
"Last season" = the latest WPL season in the data. Squads: data/wpl27_squads.csv (official 2027 playing squads PDF).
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
from packs.data import deliveries, matches, player_names, result_text  # noqa: E402

O = HERE / "outputs"
O.mkdir(exist_ok=True)
names = player_names()
pn = pd.read_csv(ROOT / "data" / "player_names.csv").dropna(subset=["full_name"])
_reg = pd.read_csv(ROOT / "data" / "external" / "cricsheet_register_names.csv")
_shared = set(_reg.name[_reg.name.duplicated(keep=False)])   # same rule as packs/display.py: shared scorecard names stay as they are
full_of = {k: v for k, v in zip(pn.player, pn.full_name) if k not in _shared}
M = matches()
gaps = set(pd.read_csv(ROOT / "data" / "processed" / "source_gaps.csv").match_id)
W = M[M.comp == "wpl"].copy()
W["final"] = W.match_number.isna()
seasons = sorted(W.season.unique())
LAST = seasons[-1]
D = deliveries("wpl")
D = D[~D.is_super_over]
S = {"last_season": LAST, "seasons": seasons, "data_through": f"{M.date.max():%Y-%m-%d}"}
NOT = "not in a 2027 squad"


def nm(p):
    s = names.get(p, p)
    return full_of.get(s, s)


# --------------------------------------------------------------------------- squads (official 2027 PDF) -> player ids
sq = pd.read_csv(ROOT / "data" / "wpl27_squads.csv")
reg = pd.read_csv(ROOT / "data" / "external" / "cricsheet_register_names.csv")
reg_names = reg.groupby("identifier").name.apply(list).to_dict()


def norm(s):
    return " ".join(str(s).lower().replace("-", " ").replace(".", " ").split())


squad_full = {norm(p): (t, p) for t, p in zip(sq.team, sq.player)}
# official spellings that differ from Cricsheet/Cricinfo spellings (checked by hand; each a known single player)
ALIAS = {"natalie sciver": "natalie sciver brunt", "kranti goud": "kranti gaud", "s sajana": "sajeevan sajana",
         # scorecard names in the data, checked on ESPNcricinfo profiles (21 Nov 2026): 960847, 550687, 1289949
         "tanuja kanwer": "tp kanwar", "asha sobhana": "s asha", "vrinda dinesh": "d vrinda"}
for a, b in ALIAS.items():
    if a in squad_full:
        squad_full[b] = squad_full[a]
HIT = {}


def squad_team(pid):
    cands = {names.get(pid, ""), full_of.get(names.get(pid, ""), "")} | set(reg_names.get(pid, []))
    for c in cands:
        if c and norm(c) in squad_full:
            HIT[pid] = squad_full[norm(c)][1]
            return squad_full[norm(c)][0], "name"
    sc = names.get(pid, "")
    parts = sc.split()
    if len(parts) >= 2:
        sur, first = norm(parts[-1]), parts[0]
        initials = first.isupper() and len(first) <= 4
        hits = [(t, p) for t, p in zip(sq.team, sq.player)
                if norm(p).split()[-1] == sur and ((initials and norm(p)[0] == first[0].lower()) or (not initials and norm(p).split()[0] == norm(first)))]
        if len(hits) == 1:
            HIT[pid] = hits[0][1]
            return hits[0][0], "initials + surname" if initials else "first name + surname"
    return None, ""


wpl_pids = set(D.batter_id) | set(D.bowler_id)
st = {p: squad_team(p) for p in wpl_pids}
squad_of = {p: (t or NOT) for p, (t, _) in st.items()}
SQ = pd.DataFrame([{"pid": p, "name": nm(p), "team": t, "how": h} for p, (t, h) in st.items()])
SQ.to_csv(O / "squad_status.csv", index=False)
dup = pd.Series(HIT).value_counts()
assert (dup == 1).all(), dup[dup > 1]          # one squad entry -> one player id
unmatched = [r for r in sq.itertuples() if r.player not in set(HIT.values())]
pd.DataFrame([{"pid": k, "squad_player": v, "team": squad_of[k]} for k, v in HIT.items()]).to_csv(O / "squad_hits.csv", index=False)
S["squads"] = {"players": int(len(sq)), "linked_wpl_players": int(SQ.team.notna().sum()),
               "no_wpl_match_in_data": sorted(f"{r.player} ({r.team})" for r in unmatched)}

# --------------------------------------------------------------------------- coverage, champions
cov = W.groupby("season").agg(matches=("match_id", "size"), playoffs=("final", "sum"), first=("date", "min"), last=("date", "max"))
cov["no_result"] = W[W.winner.isna()].groupby("season").size()
cov = cov.fillna(0)
cov.to_csv(O / "coverage_by_season.csv")
champ = W.sort_values("date").groupby("season").tail(1)[["season", "date", "team1", "team2", "winner", "venue", "match_id"]]
champ.to_csv(O / "finals.csv", index=False)
S["champions"] = {r.season: r.winner for r in champ.itertuples()}
S["final_last"] = {"match_id": champ.iloc[-1].match_id, "date": f"{champ.iloc[-1].date:%Y-%m-%d}", "teams": [champ.iloc[-1].team1, champ.iloc[-1].team2],
                   "winner": champ.iloc[-1].winner, "venue": champ.iloc[-1].venue}

# --------------------------------------------------------------------------- 2. teams, last season
L = W[(W.season == LAST) & ~W.match_id.isin(gaps)]
dl = D[D.season == LAST]
first_bat = D[D.innings == 1].drop_duplicates("match_id").set_index("match_id").batting_team
teams = sorted(set(L.team1) | set(L.team2))
lg = dl[dl.is_legal].groupby("phase").agg(runs=("total_runs", "sum"), balls=("is_legal", "size"))
dlx = dl.groupby("phase").agg(runs=("total_runs", "sum")).join(dl[dl.is_legal].groupby("phase").size().rename("balls"))
league = (6 * dlx.runs / dlx.balls).round(2).to_dict()
S["league_rpo_last"] = league


def ph_rates(col, t):
    x = dl[dl[col] == t]
    g = x.groupby("phase").agg(runs=("total_runs", "sum"), w=("is_wicket", "sum")).join(x[x.is_legal].groupby("phase").size().rename("balls"))
    return {p: {"rpo": round(float(6 * r.runs / r.balls), 2), "wpo": round(float(6 * r.w / r.balls), 2), "balls": int(r.balls)} for p, r in g.iterrows()}


trows = []
for t in teams:
    mt = L[(L.team1 == t) | (L.team2 == t)]
    bf = mt[mt.match_id.map(first_bat) == t]
    ch = mt[mt.match_id.map(first_bat) != t]
    allm = W[((W.team1 == t) | (W.team2 == t)) & ~W.match_id.isin(gaps)]
    abf = allm[allm.match_id.map(first_bat) == t]
    ach = allm[allm.match_id.map(first_bat) != t]
    vrec = {v: f"{int((g.winner == t).sum())}/{len(g)}" for v, g in mt.groupby("venue")}
    trows.append({"team": t, "played": len(mt), "won": int((mt.winner == t).sum()), "lost": int((mt.winner.notna() & (mt.winner != t)).sum()),
                  "nr": int(mt.winner.isna().sum()), "bat_first": f"{int((bf.winner == t).sum())}/{len(bf)}", "chase": f"{int((ch.winner == t).sum())}/{len(ch)}",
                  "bat_first_all": f"{int((abf.winner == t).sum())}/{len(abf)}", "chase_all": f"{int((ach.winner == t).sum())}/{len(ach)}",
                  "venues_last": vrec, "bat": ph_rates("batting_team", t), "bowl": ph_rates("bowling_team", t),
                  "titles": [s for s, w in S["champions"].items() if w == t],
                  "squad27": int((sq.team == t).sum()), "overseas27": int(((sq.team == t) & sq.overseas).sum()),
                  "kept_from_last": int(sum(1 for p in set(dl[dl.batting_team == t].batter_id) | set(dl[dl.bowling_team == t].bowler_id) if squad_of.get(p) == t)),
                  "used_last": int(len(set(dl[dl.batting_team == t].batter_id) | set(dl[dl.bowling_team == t].bowler_id)))})
T = pd.DataFrame(trows).sort_values("won", ascending=False)
T.to_json(O / "teams.json", orient="records", indent=1)

# --------------------------------------------------------------------------- 3. players: swingers, death, denial
RO = pd.read_csv(ROOT / "analysis" / "match_swingers" / "outputs" / "roles.csv")
RO = RO[RO.comp == "wpl"].copy()
RO["name"] = RO.pid.map(nm)
RO["squad27"] = RO.pid.map(lambda p: squad_of.get(p, NOT))
RO.sort_values("adj", ascending=False).to_csv(O / "swingers.csv", index=False)
legal = D[D.is_legal].assign(bnd=lambda z: z.is_four | z.is_six)
lgp = legal.groupby("phase").agg(rpb=("bowler_runs", "mean"), bnd=("bnd", "mean"))
de = D[D.phase == "death"]
g = de.groupby("bowler_id").agg(balls=("is_legal", "sum"), runs=("bowler_runs", "sum"), w=("is_bowler_wicket", "sum"), matches=("match_id", "nunique"))
g = g[g.balls >= 60]
g["econ"] = 6 * g.runs / g.balls
g["wpo"] = 6 * g.w / g.balls
g["saved_per_over"] = 6 * lgp.loc["death", "rpb"] - g.econ
g["name"] = g.index.map(nm)
g["squad27"] = g.index.map(lambda p: squad_of.get(p, NOT))
g.sort_values("econ").to_csv(O / "death_bowlers.csv")
S["death_league_rpo"] = round(float(6 * lgp.loc["death", "rpb"]), 2)
legal["exp"] = legal.phase.map(lgp.bnd)
bd = legal.groupby("bowler_id").agg(balls=("bnd", "size"), b=("bnd", "sum"), e=("exp", "sum"))
bd = bd[bd.balls >= 240]
bd["boundary_pct"] = 100 * bd.b / bd.balls
bd["expected_pct"] = 100 * bd.e / bd.balls
bd["denied_per_100"] = 100 * (bd.e - bd.b) / bd.balls
bd["margin"] = 196 * np.sqrt(bd.e / bd.balls * (1 - bd.e / bd.balls) / bd.balls)
bd["name"] = bd.index.map(nm)
bd["squad27"] = bd.index.map(lambda p: squad_of.get(p, NOT))
bd.sort_values("denied_per_100", ascending=False).to_csv(O / "boundary_denial.csv")

# overseas stars in the 2027 squads: WBBL, The Hundred (women), women's T20Is since 2024
tw = deliveries("t20i_w")
nat = pd.concat([tw[["batter_id", "batting_team"]].set_axis(["pid", "team"], axis=1),
                 tw[["bowler_id", "bowling_team"]].set_axis(["pid", "team"], axis=1)]).groupby("pid").team.agg(lambda s: s.mode().iloc[0])
ov_pids = [p for p in wpl_pids if squad_of.get(p) != NOT and nat.get(p) not in (None, "India")]
OTH = {"wbbl": "WBBL", "hundred_w": "The Hundred", "t20i_w": "Women's T20Is"}
orows = []
for c, lab in OTH.items():
    d = deliveries(c)
    d = d[(d.date >= "2024-01-01") & ~d.is_super_over]
    bt = d.groupby("batter_id").agg(runs=("batter_runs", "sum"), bf=("ball_faced", "sum"), m=("match_id", "nunique"),
                                    outs=("player_dismissed_id", lambda s: 0))
    outs = d.groupby("player_dismissed_id").size()
    bw = d.groupby("bowler_id").agg(br=("bowler_runs", "sum"), bb=("is_legal", "sum"), w=("is_bowler_wicket", "sum"))
    bpo = 5 if c == "hundred_w" else 6
    for p in ov_pids:
        r = {"pid": p, "name": nm(p), "squad27": squad_of[p], "country": nat.get(p), "comp": lab}
        if p in bt.index and bt.loc[p].bf > 0:
            r.update(runs=int(bt.loc[p].runs), balls_faced=int(bt.loc[p].bf), outs=int(outs.get(p, 0)), sr=round(100 * bt.loc[p].runs / bt.loc[p].bf, 1))
        if p in bw.index and bw.loc[p].bb > 0:
            r.update(wkts=int(bw.loc[p].w), balls_bowled=int(bw.loc[p].bb), runs_conceded=int(bw.loc[p].br),
                     rpb=round(bw.loc[p].br / bw.loc[p].bb, 3))
        if len(r) > 5:
            orows.append(r)
OV = pd.DataFrame(orows)
OV.to_csv(O / "overseas_other.csv", index=False)
# WPL record of the same players (all seasons)
wb = D.groupby("batter_id").agg(runs=("batter_runs", "sum"), bf=("ball_faced", "sum"))
ww = D.groupby("bowler_id").agg(br=("bowler_runs", "sum"), bb=("is_legal", "sum"), w=("is_bowler_wicket", "sum"))
wouts = D.groupby("player_dismissed_id").size()

# --------------------------------------------------------------------------- 4. Indian uncapped players
intl = set()
for c in ("t20i_w", "odi_w", "test_w"):
    d = deliveries(c)
    ind = d[(d.batting_team == "India")]
    intl |= set(ind.batter_id) | set(ind.non_striker_id)
    intl |= set(d[d.bowling_team == "India"].bowler_id)
# players in the playing XIs (info files) are not loaded here; batters/bowlers who appeared are enough for "capped in the data"
urows = []
for p in wpl_pids:
    if squad_of.get(p) == NOT or nat.get(p) not in (None, "India") or p in intl:
        continue
    if sq[(sq.team == squad_of[p])].overseas.any() and norm(nm(p)) in {norm(x) for x in sq[sq.overseas].player}:
        continue
    r = {"pid": p, "name": nm(p), "squad27": squad_of[p], "matches": int(D[(D.batter_id == p) | (D.bowler_id == p)].match_id.nunique())}
    if p in wb.index and wb.loc[p].bf:
        r.update(runs=int(wb.loc[p].runs), balls_faced=int(wb.loc[p].bf), outs=int(wouts.get(p, 0)), sr=round(100 * wb.loc[p].runs / wb.loc[p].bf, 1))
    if p in ww.index and ww.loc[p].bb:
        r.update(wkts=int(ww.loc[p].w), balls_bowled=int(ww.loc[p].bb), econ=round(6 * ww.loc[p].br / ww.loc[p].bb, 2))
    urows.append(r)
U = pd.DataFrame(urows)
# role-adjusted swing where available (2023-26)
sw = RO[RO.period == "2023-26"].set_index(["pid", "role"])
U["swing_bat"] = U.pid.map(lambda p: sw.adj.get((p, "bat")))
U["swing_bowl"] = U.pid.map(lambda p: sw.adj.get((p, "bowl")))
U.to_csv(O / "uncapped.csv", index=False)
S["uncapped_n"] = int(len(U))
# newly capped: Indian squad players whose first India international in the data is in 2025 or later.
# First caps come from Cricsheet, which can miss matches: "may be incomplete". Compare WPL with women's T20Is for India.
first_cap = {}
for c in ("t20i_w", "odi_w", "test_w"):
    d = deliveries(c)
    for side, col in (("batting_team", "batter_id"), ("batting_team", "non_striker_id"), ("bowling_team", "bowler_id")):
        x = d[d[side] == "India"].groupby(col).date.min()
        for k, v in x.items():
            first_cap[k] = min(first_cap.get(k, v), v)
tiw = tw[(tw.batting_team == "India") | (tw.bowling_team == "India")]
tb = tiw[tiw.batting_team == "India"].groupby("batter_id").agg(runs=("batter_runs", "sum"), bf=("ball_faced", "sum"))
tbo = tiw[tiw.batting_team == "India"].groupby("player_dismissed_id").size()
tbw = tiw[tiw.bowling_team == "India"].groupby("bowler_id").agg(br=("bowler_runs", "sum"), bb=("is_legal", "sum"), w=("is_bowler_wicket", "sum"))
ov_names = {norm(x) for x in sq[sq.overseas].player}
nrows = []
for p in wpl_pids:
    if squad_of.get(p) == NOT or norm(HIT.get(p, "")) in ov_names or p not in first_cap or first_cap[p] < pd.Timestamp("2025-01-01"):
        continue
    r = {"pid": p, "name": nm(p), "squad27": squad_of[p], "first_india_in_data": f"{first_cap[p]:%Y-%m-%d}",
         "wpl_matches": int(D[(D.batter_id == p) | (D.bowler_id == p)].match_id.nunique())}
    if p in wb.index and wb.loc[p].bf:
        r.update(wpl_runs=int(wb.loc[p].runs), wpl_bf=int(wb.loc[p].bf), wpl_outs=int(wouts.get(p, 0)))
    if p in ww.index and ww.loc[p].bb:
        r.update(wpl_wkts=int(ww.loc[p].w), wpl_bb=int(ww.loc[p].bb), wpl_runs_conceded=int(ww.loc[p].br))
    if p in tb.index and tb.loc[p].bf:
        r.update(t20i_runs=int(tb.loc[p].runs), t20i_bf=int(tb.loc[p].bf), t20i_outs=int(tbo.get(p, 0)))
    if p in tbw.index and tbw.loc[p].bb:
        r.update(t20i_wkts=int(tbw.loc[p].w), t20i_bb=int(tbw.loc[p].bb), t20i_runs_conceded=int(tbw.loc[p].br))
    nrows.append(r)
NC = pd.DataFrame(nrows).sort_values("first_india_in_data")
NC.to_csv(O / "new_caps.csv", index=False)
S["new_caps_n"] = int(len(NC))

# --------------------------------------------------------------------------- 5. storylines: phases v IPL, seasons, toss, chasing
ipl = deliveries("ipl")
ipl = ipl[~ipl.is_super_over & ipl.season.astype(str).isin([str(s) for s in seasons])]


def phase_table(d):
    x = d.groupby(["season", "phase"]).agg(runs=("total_runs", "sum"), w=("is_wicket", "sum"),
                                         b4=("is_four", "sum"), b6=("is_six", "sum"))
    x = x.join(d[d.is_legal].groupby(["season", "phase"]).size().rename("balls"))
    x["rpo"] = 6 * x.runs / x.balls
    x["wpo"] = 6 * x.w / x.balls
    x["balls_per_boundary"] = x.balls / (x.b4 + x.b6)
    return x.round(2)


PW, PI = phase_table(D), phase_table(ipl)
PW.assign(comp="WPL").reset_index().to_csv(O / "phases_wpl.csv", index=False)
PI.assign(comp="IPL (men)").reset_index().to_csv(O / "phases_ipl.csv", index=False)
tot = D.groupby(["match_id", "innings"]).agg(runs=("total_runs", "sum"), w=("is_wicket", "sum"), team=("batting_team", "first")).reset_index()
srows = []
for s in seasons:
    m = W[(W.season == s) & ~W.match_id.isin(gaps)]
    res = m[m.winner.notna()]
    t1 = tot[(tot.innings == 1) & tot.match_id.isin(m.match_id)]
    fb = res.match_id.map(first_bat)
    srows.append({"season": s, "matches": len(m), "avg_first_inns": round(float(t1.runs.mean()), 1),
                  "rpo": round(float(6 * D[D.season == s].total_runs.sum() / D[(D.season == s)].is_legal.sum()), 2),
                  "sixes_per_match": round(float(D[D.season == s].is_six.sum() / len(m)), 1),
                  "chasing_won": int((res.winner != fb).sum()), "results": len(res),
                  "toss_bowl": int((m.toss_decision == "field").sum()), "toss_winner_won": int((res.toss_winner == res.winner).sum()),
                  "scores_180": int((t1.runs >= 180).sum())})
SE = pd.DataFrame(srows)
SE.to_csv(O / "seasons.csv", index=False)
# toss decision -> result
m = W[W.winner.notna() & ~W.match_id.isin(gaps)]
S["toss"] = {"field_first": int((m.toss_decision == "field").sum()), "matches": len(m),
             "won_after_fielding": int(((m.toss_decision == "field") & (m.toss_winner == m.winner)).sum()),
             "won_after_batting": int(((m.toss_decision == "bat") & (m.toss_winner == m.winner)).sum()),
             "bat_n": int((m.toss_decision == "bat").sum())}

# --------------------------------------------------------------------------- 6. unique stats: rivalries, streaks, firsts, venues
def h2h(a, b):
    mm = W[((W.team1 == a) & (W.team2 == b)) | ((W.team1 == b) & (W.team2 == a))].sort_values("date")
    res = mm.winner.fillna("no result").tolist()
    st_team, n = None, 0
    for x in reversed(res):
        if x == "no result":
            break
        if st_team in (None, x):
            st_team, n = x, n + 1
        else:
            break
    return {"pair": f"{a} v {b}", "matches": len(mm), a: int((mm.winner == a).sum()), b: int((mm.winner == b).sum()),
            "nr": int(mm.winner.isna().sum()), "playoffs": int(mm.final.sum()), "streak": f"{st_team} {n}" if st_team else "",
            "last": f"{mm.iloc[-1].date:%d %b %Y}: {result_text(mm.iloc[-1])}"}


allteams = sorted(set(W.team1) | set(W.team2))
H = [h2h(a, b) for i, a in enumerate(allteams) for b in allteams[i + 1:]]
S["h2h"] = H
streaks = {}
for t in allteams:
    mm = W[(W.team1 == t) | (W.team2 == t)].sort_values("date")
    res = ["W" if x == t else ("NR" if pd.isna(x) else "L") for x in mm.winner]
    k, cur = 0, None
    for rr in reversed(res):
        if rr == "NR":
            continue
        if cur in (None, rr):
            cur, k = rr, k + 1
        else:
            break
    best = max((len(list(g)) for key, g in __import__("itertools").groupby(res) if key == "W"), default=0)
    titles = [s for s, w in S["champions"].items() if w == t]
    streaks[t] = {"current": f"{k} {'win' if cur == 'W' else 'defeat'}{'s' if k != 1 else ''}", "longest_win_run": best,
                  "titles": titles, "finals": int(((champ.team1 == t) | (champ.team2 == t)).sum()),
                  "seasons_without_title": (len(seasons) - 1 - seasons.index(titles[-1])) if titles else len(seasons)}
S["streaks"] = streaks
# firsts / records: hundreds, five-fors, highest totals, best chase
bi = D.groupby(["match_id", "batter_id"]).agg(runs=("batter_runs", "sum"), balls=("ball_faced", "sum"), team=("batting_team", "first")).reset_index()
bi = bi.merge(W[["match_id", "date", "season", "team1", "team2"]], on="match_id")
bi["name"] = bi.batter_id.map(nm)
hundreds = bi[bi.runs >= 100].sort_values("date")
fifties_fast = bi[bi.runs >= 50].sort_values("balls").head(5)
bo = D.groupby(["match_id", "bowler_id"]).agg(w=("is_bowler_wicket", "sum"), r=("bowler_runs", "sum"), team=("bowling_team", "first")).reset_index()
bo = bo.merge(W[["match_id", "date", "season"]], on="match_id")
bo["name"] = bo.bowler_id.map(nm)
fivefors = bo[bo.w >= 5].sort_values("date")
tt = tot.merge(W[["match_id", "date", "season", "venue", "winner"]], on="match_id")
S["records"] = {
    "hundreds": [f"{r.name} {r.runs} off {r.balls}, {r.team}, {r.date:%d %b %Y}" for r in hundreds.itertuples()],
    "fivefors": [f"{r.name} {r.w}/{r.r}, {r.team}, {r.date:%d %b %Y}" for r in fivefors.itertuples()],
    "highest_totals": [f"{r.runs}/{r.w} {r.team}, {r.date:%d %b %Y}" for r in tt.sort_values("runs", ascending=False).head(3).itertuples()],
    "highest_chases": [f"{r.runs}/{r.w} {r.team}, {r.date:%d %b %Y}" for r in tt[(tt.innings == 2) & (tt.winner == tt.team)].sort_values("runs", ascending=False).head(3).itertuples()],
    "lowest_defended": [f"{r.runs}/{r.w} {r.team}, {r.date:%d %b %Y}" for r in tt[(tt.innings == 1) & (tt.winner == tt.team)].sort_values("runs").head(3).itertuples()],
    "fastest_fifties": [f"{r.name} {r.runs} off {r.balls}, {r.date:%d %b %Y}" for r in fifties_fast.itertuples()],
}
# venue records (all WPL venues)
vrows = []
for v, gg in W[~W.match_id.isin(gaps)].groupby("venue"):
    t = tt[tt.match_id.isin(gg.match_id)]
    t1 = t[t.innings == 1].set_index("match_id")
    res = gg[gg.winner.notna()]
    vrows.append({"venue": v, "matches": len(gg), "seasons": ", ".join(sorted(gg.season.astype(str).unique())),
                  "avg_first_inns": round(float(t1.runs.mean()), 1), "bat_first_won": int((res.winner == res.match_id.map(t1.team)).sum()),
                  "results": len(res), "highest": f"{t.runs.max()}"})
V = pd.DataFrame(vrows).sort_values("matches", ascending=False)
V.to_csv(O / "venues.csv", index=False)
# Vadodara (Kotambi Stadium in the data) team records, for Match 1
kv = W[W.venue.str.contains("Vadodara") & ~W.match_id.isin(gaps)]
S["vadodara"] = {"venue_in_data": sorted(kv.venue.unique()), "matches": len(kv),
                 "teams": {t: f"{int((kv.winner == t).sum())}/{int(((kv.team1 == t) | (kv.team2 == t)).sum())}" for t in allteams}}
(O / "summary.json").write_text(json.dumps(S, indent=1, default=str), encoding="utf-8")
print(json.dumps({k: S[k] for k in ("last_season", "champions", "squads", "toss", "vadodara", "uncapped_n")}, indent=1, default=str))
print(T[["team", "played", "won", "bat_first", "chase", "kept_from_last", "used_last"]].to_string())
print(SE.to_string())
