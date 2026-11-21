"""
BBL preview, part 2 (after analysis.py and swingers.py):
1) squad status for every player in the players-to-watch lists, from the official BBL|16 squads (data/bbl16_squads.csv,
   cricket.com.au "Full squads" page, 19 Nov 2026): his full name (data/player_names.csv) or a Cricsheet register name
   matches a squad entry -> that team; else "not in a current squad" (no surname-only matching: it mixed up players).
2) Match 1 venue: MA Chidambaram Stadium (Chepauk), Chennai - the first BBL match in India. Men's T20 there from the IPL
   and men's T20Is (labelled), and each Renegades and Scorchers squad player's record there in any T20 in the data.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).parent
ROOT = H.parents[1]
sys.path.insert(0, str(ROOT))
from packs.data import deliveries, matches, player_names  # noqa: E402

O = H / "outputs"
names = player_names()
sq = pd.read_csv(ROOT / "data" / "bbl16_squads.csv")
pn = pd.read_csv(ROOT / "data" / "player_names.csv").dropna(subset=["full_name"])
full_of = dict(zip(pn.player, pn.full_name))
reg = pd.read_csv(ROOT / "data" / "external" / "cricsheet_register_names.csv")
reg_names = reg.groupby("identifier").name.apply(list).to_dict()
NICK = {"mitch": "mitchell", "matt": "matthew", "ollie": "oliver", "oli": "oliver", "josh": "joshua", "tom": "thomas",
        "sam": "samuel", "will": "william", "nick": "nicholas", "jake": "jacob", "steve": "steven", "tim": "timothy"}


def norm(s):
    t = str(s).lower().replace("-", " ").replace(".", " ").split()
    return " ".join(NICK.get(w, w) for w in t)


squad_full = {norm(p): (t, p) for t, p in zip(sq.team, sq.player)}


# Two players called Tom Rogers; the squads page lists one for each Melbourne club. ESPNcricinfo profiles:
# TS Rogers = Thomas Stewart Rogers, Renegades (tom-rogers-627627); TF Rogers = Thomas Fraser Rogers, Stars (thomas-rogers-1137283)
OVERRIDE = {"TS Rogers": ("Melbourne Renegades", "Cricinfo profile"), "TF Rogers": ("Melbourne Stars", "Cricinfo profile")}


def squad_team(pid):
    """(team or None, how)."""
    if names.get(pid) in OVERRIDE:
        return OVERRIDE[names.get(pid)]
    cands = {names.get(pid, ""), full_of.get(names.get(pid, ""), "")} | set(reg_names.get(pid, []))
    for c in cands:
        if c and norm(c) in squad_full:
            return squad_full[norm(c)][0], "name"
    # Fallback, strict (a loose surname + initial rule matched Mujeeb Ur Rahman to Mustafizur Rahman, found 21 Nov):
    # scorecard initials ("NR Hobson"): surname + first initial, unique among all squads;
    # scorecard first name written out ("Mujeeb Ur Rahman"): that first name must match the squad entry's.
    sc = names.get(pid, "")
    parts = sc.split()
    if len(parts) >= 2:
        sur, first = norm(parts[-1]), parts[0]
        initials = first.isupper() and len(first) <= 4
        hits = []
        for t, p in zip(sq.team, sq.player):
            q = norm(p).split()
            if q[-1] != sur:
                continue
            if initials and q[0][0] == first[0].lower():
                hits.append(t)
            elif not initials and q[0] == norm(first):
                hits.append(t)
        if len(hits) == 1:
            return hits[0], "initials + surname" if initials else "first name + surname"
    return None, ""


# ---------------------------------------------------------------- 1) squad status for players-to-watch lists
status = {}
for f, col in (("swingers/roles.csv", "pid"), ("death_bowlers.csv", "bowler_id"), ("boundary_denial.csv", "bowler_id"),
               ("overseas_other_leagues.csv", "pid")):
    df = pd.read_csv(O / f)
    for p in df[col].unique():
        if p not in status:
            t, how = squad_team(p)
            status[p] = {"bbl16_team": t, "how": how}
pd.DataFrame([{"pid": k, **v, "name": names.get(k, k)} for k, v in status.items()]).to_csv(O / "squad_status.csv", index=False)

# ---------------------------------------------------------------- 2) Chepauk
M = matches()
gaps = set(pd.read_csv(ROOT / "data" / "processed" / "source_gaps.csv").match_id)
kind = dict(pd.read_csv(ROOT / "data" / "bowler_kind.csv").dropna(subset=["kind"])[["player_id", "kind"]].values)
VEN = "MA Chidambaram Stadium"
cm = M[(M.venue == VEN) & M.comp.isin(["ipl", "t20i_m"]) & ~M.match_id.isin(gaps)]
d = pd.concat([deliveries(c) for c in ("ipl", "t20i_m")])
d = d[d.match_id.isin(cm.match_id) & ~d.is_super_over]
d["kind"] = d.bowler_id.map(kind)
out = {"venue": VEN, "matches": int(len(cm)), "ipl": int((cm.comp == "ipl").sum()), "t20i": int((cm.comp == "t20i_m").sum()),
       "first": f"{cm.date.min():%Y}", "last": f"{cm.date.max():%Y-%m-%d}"}


def block(ids, label):
    x = d[d.match_id.isin(ids)]
    mm = cm[cm.match_id.isin(ids)]
    tot = x.groupby(["match_id", "innings"]).agg(runs=("total_runs", "sum"), team=("batting_team", "first")).reset_index()
    t1 = tot[tot.innings == 1].set_index("match_id")
    res = mm[mm.winner.notna()]
    chase_won = int((res.winner != res.match_id.map(t1.team)).sum())
    lg = x[x.is_legal]
    known = lg[lg.kind.notna()]
    spin_overs = float((known.kind == "spin").mean())
    w = x[x.is_bowler_wicket & x.kind.notna()]
    rr = lg.groupby("phase").agg(runs=("total_runs", "size"))
    ph = x.groupby("phase").agg(runs=("total_runs", "sum")).join(lg.groupby("phase").size().rename("balls"))
    return {"label": label, "matches": int(len(mm)), "avg_first_inns": round(float(t1.runs.mean()), 1), "n_first": int(len(t1)),
            "chasing_won": chase_won, "results": int(len(res)),
            "spin_share_balls": round(100 * spin_overs, 1), "spin_share_wkts": round(100 * float((w.kind == "spin").mean()), 1),
            "type_known_pct": round(100 * len(known) / max(len(lg), 1), 1),
            "rpo": {p: round(float(6 * r.runs / r.balls), 2) for p, r in ph.iterrows()}}


out["all"] = block(cm.match_id, f"IPL + men's T20Is, {out['first']}-{cm.date.max():%Y}")
rec = cm[cm.date >= "2023-01-01"]
out["recent"] = block(rec.match_id, "since 2023")
out["recent_par"] = out["recent"]["avg_first_inns"]

# squad players' records at Chepauk in any T20 in the data (IPL, T20Is; no other T20 is played there in the data)
two = sq[sq.team.isin(["Melbourne Renegades", "Perth Scorchers"])]
alld = d
pids = set(alld.batter_id) | set(alld.bowler_id)
rows = []
for p in pids:
    t, how = squad_team(p)
    if t not in ("Melbourne Renegades", "Perth Scorchers"):
        continue
    b = alld[alld.batter_id == p]
    w = alld[alld.bowler_id == p]
    rows.append({"pid": p, "name": full_of.get(names.get(p, p), names.get(p, p)), "team": t, "how": how,
                 "matches": int(pd.concat([b.match_id, w.match_id]).nunique()),
                 "runs": int(b.batter_runs.sum()), "balls": int(b.ball_faced.sum()),
                 "outs": int((alld.player_dismissed_id == p).sum()),
                 "wkts": int(w.is_bowler_wicket.sum()), "balls_bowled": int(w.is_legal.sum()), "runs_conceded": int(w.bowler_runs.sum())})
P = pd.DataFrame(rows).sort_values(["team", "matches"], ascending=[True, False])
P.to_csv(O / "chepauk_players.csv", index=False)
out["players_n"] = len(P)
(O / "chepauk.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1)[:1500]); print(P.to_string())
print(pd.Series({k: v["bbl16_team"] is not None for k, v in status.items()}).value_counts())
