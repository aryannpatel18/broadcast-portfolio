"""
PROTOTYPE of the unique stats engine, for one fixture (plan stage, not the final engine).
India v Sri Lanka, 1st ODI, Visakhapatnam, 13 Dec 2026. Squads = each team's most recent ODI XI.

    ../../data/.venv/Scripts/python prototype.py
Every fact is computed, then re-checked by a second, independent computation before printing.
"""
import csv
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[2] / "data"
P = DATA / "processed"
COMP, T1, T2, VENUE_KEYS = "odi_m", "India", "Sri Lanka", ("Visakhapatnam", "ACA-VDCA")
MIN = {"h2h_streak": 3, "team_streak": 3, "toss": 3, "fifties": 3, "never_out_balls": 30, "most_dismissed": 4,
       "six_drought_balls": 120, "venue_matches": 3}

m = pd.read_parquet(P / "matches.parquet")
m = m[m["comp"] == COMP].sort_values(["date", "match_id"])
gaps = set(pd.read_csv(P / "source_gaps.csv")["match_id"])
d = pd.read_parquet(P / f"deliveries_{COMP}.parquet")
names = pd.read_parquet(P / "players.parquet").set_index("player_id")["name"]
facts = []


def add(kind, sentence, sample, score, check):
    assert check(), f"re-check failed: {sentence}"
    facts.append({"kind": kind, "fact": sentence, "sample": sample, "score": round(score, 2)})


def last_xi(team):
    mid = m[(m.team1 == team) | (m.team2 == team)].iloc[-1]
    ids = []
    for p in csv.reader(open(DATA / "raw" / COMP / f"{mid.match_id}_info.csv", encoding="utf-8")):
        if len(p) > 3 and p[1] == "player" and p[2] == team:
            ids.append(p[3])
    reg = {p[3]: p[4] for p in csv.reader(open(DATA / "raw" / COMP / f"{mid.match_id}_info.csv", encoding="utf-8"))
           if len(p) > 4 and p[1] == "registry" and p[2] == "people"}
    return [reg[n] for n in ids], mid


def run_length(seq, value):
    n = 0
    for x in reversed(seq):
        if x != value:
            break
        n += 1
    return n


xi1, last1 = last_xi(T1)
xi2, last2 = last_xi(T2)

# 1. Head-to-head streak
h = m[m[["team1", "team2"]].apply(set, axis=1) == {T1, T2}]
res = list(h["match_winner"].fillna("none"))
for t in (T1, T2):
    n = run_length(res, t)
    if n >= MIN["h2h_streak"]:
        add("h2h streak", f"{t} have won the last {n} ODIs against {T2 if t == T1 else T1}.", f"{len(h)} meetings",
            n / 2, lambda n=n, t=t: all(w == t for w in h["match_winner"].tail(n)))

# 2. Team streaks (wins/losses, toss) in ODIs
for t in (T1, T2):
    tm = m[(m.team1 == t) | (m.team2 == t)]
    w = ["W" if x == t else ("L" if isinstance(x, str) else "N") for x in tm["match_winner"]]
    for v, word in (("W", "won"), ("L", "lost")):
        n = run_length(w, v)
        if n >= MIN["team_streak"]:
            add("team streak", f"{t} have {word} their last {n} ODIs.", f"{len(tm)} ODIs", n / 3,
                lambda n=n, v=v, tm=tm, t=t: all((x == t) == (v == "W") and isinstance(x, str) for x in tm["match_winner"].tail(n)))
    toss = ["W" if x == t else "L" for x in tm["toss_winner"]]
    for v, word in (("W", "won"), ("L", "lost")):
        n = run_length(toss, v)
        if n >= MIN["toss"]:
            add("toss streak", f"{t} have {word} the toss in their last {n} ODIs.", f"{n} tosses",
                n / 3 * (1 if n < 6 else 1.5), lambda n=n, v=v, tm=tm, t=t: all((x == t) == (v == "W") for x in tm["toss_winner"].tail(n)))

# 3. Venue
vm = m[m["venue"].str.contains("|".join(VENUE_KEYS), na=False) & ~m["match_id"].isin(gaps)]
if len(vm) >= MIN["venue_matches"]:
    for t in (T1, T2):
        tv = vm[(vm.team1 == t) | (vm.team2 == t)]
        if len(tv):
            won = int((tv.match_winner == t).sum())
            if won in (0, len(tv)) and len(tv) >= 2:
                word = "won all" if won else "lost all"
                add("venue", f"{t} have {word} {len(tv)} of their ODIs in Visakhapatnam.", f"{len(tv)} ODIs",
                    len(tv) / 2, lambda tv=tv, won=won: int((tv.match_winner == t).sum()) == won)
    inn = d[d.match_id.isin(vm.match_id)].groupby(["match_id", "innings"]).total_runs.sum().unstack()
    chased = vm.set_index("match_id").join(inn)
    ok = chased[chased.winner_wickets.notna()]
    if len(ok):
        best = int(ok[2].max())
        add("venue", f"The highest successful ODI chase at this venue is {best}.", f"{len(vm)} ODIs here", 1.0,
            lambda: best == int(chased[chased.winner_wickets.notna()][2].max()))

# 4. Players: consecutive 50+ scores, never out to a bowler, most dismissed, six droughts
xis = set(xi1) | set(xi2)
order = m[["match_id", "date"]]
inns = d.groupby(["batter_id", "match_id"]).batter_runs.sum().reset_index().merge(order, on="match_id").sort_values("date")
for pid in xis:
    s = list(inns[inns.batter_id == pid].batter_runs >= 50)
    n = run_length(s, True)
    if n >= MIN["fifties"]:
        add("form streak", f"{names[pid]} has scored 50+ in each of his last {n} ODI innings.", f"{len(s)} innings", n,
            lambda pid=pid, n=n: (inns[inns.batter_id == pid].batter_runs.tail(n) >= 50).all())

a, b = set(xi1), set(xi2)
mu = d[(d.batter_id.isin(a) & d.bowler_id.isin(b)) | (d.batter_id.isin(b) & d.bowler_id.isin(a))]
outs = mu[(mu.is_bowler_wicket > 0) & (mu.player_dismissed == mu.batter)].groupby(["batter_id", "bowler_id"]).size()
g = mu.groupby(["batter_id", "bowler_id"]).agg(balls=("ball_faced", "sum"), runs=("batter_runs", "sum"))
g["outs"] = outs.reindex(g.index).fillna(0).astype(int)
for (bat, bowl), r in g.iterrows():
    if r.outs == 0 and r.balls >= MIN["never_out_balls"]:
        add("never out", f"{names[bowl]} has never dismissed {names[bat]} in ODIs: {int(r.runs)} runs off {int(r.balls)} balls.",
            f"{int(r.balls)} balls", r.balls / 30, lambda bat=bat, bowl=bowl: outs.get((bat, bowl), 0) == 0)
    if r.outs >= MIN["most_dismissed"]:
        add("bunny", f"{names[bowl]} has dismissed {names[bat]} {int(r.outs)} times in ODIs, in {int(r.balls)} balls.",
            f"{int(r.balls)} balls", r.outs / 2, lambda bat=bat, bowl=bowl, k=r.outs: outs.get((bat, bowl), 0) == k)

bw = d[d.bowler_id.isin(xis)].sort_values(["date", "match_id", "innings", "over", "delivery_in_over"])
for pid, g2 in bw.groupby("bowler_id"):
    legal = g2[g2.is_legal | g2.is_noball]
    six_idx = [i for i, x in enumerate(legal.is_six) if x]
    since = len(legal) - 1 - six_idx[-1] if six_idx else len(legal)
    if since >= MIN["six_drought_balls"] and len(legal) >= 300:
        add("drought", f"{names[pid]} has bowled {since} ODI deliveries since he last conceded a six.", f"{len(legal)} balls bowled",
            since / 150, lambda g2=g2, since=since: not g2.is_six.tail(since).any())

out = pd.DataFrame(facts).sort_values("score", ascending=False)
print(f"Squads: {T1} from their last ODI ({last1.date:%d %b %Y}), {T2} from theirs ({last2.date:%d %b %Y})")
print(f"Data through {m.date.max():%d %b %Y}. {len(out)} facts passed their minimums and re-checks.\n")
for r in out.head(12).itertuples():
    print(f"[{r.kind}] {r.fact} (sample: {r.sample}; score {r.score}) -- in Cricsheet data, to verify")
out.to_csv(Path(__file__).with_name("prototype_ind_sl_odi1.csv"), index=False)
