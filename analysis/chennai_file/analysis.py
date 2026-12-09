"""
THE CHENNAI FILE (Aryan, 9 Dec 2026): BBL|16 Match 1, Melbourne Renegades v Perth Scorchers, 12 Dec 2026,
MA Chidambaram Stadium (Chepauk), Chennai: the first BBL match outside Australia.

Facts from the data only, each with its sample. Men's T20s only (BBL is a men's competition):
 1. Chepauk T20 profile: every men's T20 at the ground in the data (IPL + T20Is), by season, recent first: average
    first-innings score, chasing record, pace v spin share of wickets and economy (bowler types from bowler_types.csv;
    the share of balls with a known type is shown), powerplay (1-6) and death (16-20) run rates.
 2. Every player in both CURRENT squads (data/bbl16_squads.csv, registry id matched) who has played men's T20s in India
    (IPL or T20Is): matches, runs / strike rate, wickets / economy in India, and at Chepauk if any.
    "In India" = a city that hosted an IPL match in India; the IPL's overseas seasons (UAE, South Africa) are left out
    by city (NOT_INDIA). Super overs excluded.
 3. Each side's spinners (squad players typed spin): economy and dot % in all men's T20s since 2023 (T20Is + leagues,
    no Hundred), against the spinners who did well at Chepauk since 2023 (120+ balls there, economy below the ground's
    spin economy for the period).
 4. Three on-air lines built from the numbers above (template strings).
Thin samples are flagged: ground seasons under 5 matches, players under 3 matches / 60 balls, spinners under 120 balls.

    data/.venv/Scripts/python analysis/chennai_file/analysis.py   -> outputs/chennai.json, findings.md
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from packs.current_squads import current_squads  # noqa: E402
from packs.data import deliveries, matches  # noqa: E402

OUT = Path(__file__).parent / "outputs"
OUT.mkdir(exist_ok=True)
GROUND = "MA Chidambaram Stadium"
TEAMS = ("Melbourne Renegades", "Perth Scorchers")
NOT_INDIA = {"Abu Dhabi", "Dubai", "Sharjah", "Cape Town", "Durban", "Port Elizabeth", "Centurion", "Johannesburg",
             "Kimberley", "Bloemfontein", "East London", ""}
SINCE = "2023-01-01"
T20_MEN = ["t20i_m", "ipl", "bbl", "sa20", "ilt20", "cpl", "mlc"]
THIN_SEASON, THIN_MATCHES, THIN_BALLS, SPIN_MIN = 5, 3, 60, 120

M = matches()
names = pd.read_parquet(ROOT / "data" / "processed" / "players.parquet").set_index("player_id").name
bt = pd.read_csv(ROOT / "data" / "bowler_types.csv").drop_duplicates("player_id").set_index("player_id").type
india_cities = set(M[(M.comp == "ipl")].city.dropna()) - NOT_INDIA
mi = M[M.comp.isin(["ipl", "t20i_m"]) & M.city.isin(india_cities)]
D = pd.concat([deliveries(c) for c in ("ipl", "t20i_m")])
D = D[D.match_id.isin(mi.match_id) & ~D.is_super_over]
gm = mi[mi.venue.str.contains(GROUND, na=False)]
gd = D[D.match_id.isin(gm.match_id)].copy()
gd["btype"] = gd.bowler_id.map(bt)
gaps = set(pd.read_csv(ROOT / "data" / "processed" / "source_gaps.csv").match_id)


def r1(x):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), 1)


# ---------------------------------------------------------------- 1. ground profile by season
def profile(ids, label):
    mm = gm[gm.match_id.isin(ids) & ~gm.match_id.isin(gaps)]
    dd = gd[gd.match_id.isin(mm.match_id)]
    full = mm[(mm.dl_method.fillna("") == "") & mm.outcome.eq("result")]
    first = dd[dd.innings == 1].groupby("match_id").total_runs.sum()
    first = first[first.index.isin(full.match_id)]
    second_team = dd[dd.innings == 2].drop_duplicates("match_id").set_index("match_id").batting_team
    res = full[full.match_id.isin(second_team.index)]
    chased = int((res.winner == res.match_id.map(second_team)).sum())
    out = {"label": label, "matches": int(len(mm)), "avg_first": r1(first.mean()), "n_first": int(len(first)),
           "chases_won": chased, "chases": int(len(res)), "thin": bool(len(mm) < THIN_SEASON)}
    legal = dd[dd.is_legal]
    for ph, lo, hi in (("pp", 1, 6), ("death", 16, 20)):
        x = dd[dd.over.between(lo, hi)]
        out[f"rr_{ph}"] = r1(6 * x.total_runs.sum() / max(1, x.is_legal.sum()))
    known = dd[dd.btype.isin(["pace", "spin"])]
    out["type_known_pct"] = r1(100 * len(known) / max(1, len(dd)))
    w = known.groupby("btype").is_bowler_wicket.sum()
    out["spin_wkt_share"] = r1(100 * w.get("spin", 0) / max(1, w.sum()))
    for t in ("pace", "spin"):
        k = known[known.btype == t]
        out[f"econ_{t}"] = r1(6 * k.bowler_runs.sum() / max(1, k.is_legal.sum()))
        out[f"wkts_{t}"] = int(k.is_bowler_wicket.sum())
    return out


gm = gm.assign(year=gm.date.dt.year)
seasons = [profile(set(g.match_id), str(y)) for y, g in sorted(gm[gm.date >= SINCE].groupby("year"), reverse=True)]
recent = profile(set(gm[gm.date >= SINCE].match_id), f"since {SINCE[:4]}")
before = profile(set(gm[gm.date < SINCE].match_id), f"{gm.date.min():%Y}-{int(SINCE[:4]) - 1}")
alltime = profile(set(gm.match_id), "all")
ground = {"venue": GROUND, "city": "Chennai", "comps": "IPL and men's T20Is", "first": f"{gm.date.min():%Y}",
          "last": f"{gm.date.max():%Y-%m-%d}", "seasons": seasons, "recent": recent, "earlier": before, "all": alltime}

# ---------------------------------------------------------------- 2. squad players in India
sq, sq_label = current_squads("bbl", "BBL|16")
rows = []
for team in TEAMS:
    for pid in sq.get(team, []):
        x = D[(D.batter_id == pid) | (D.bowler_id == pid) | (D.non_striker_id == pid)]
        if x.empty:
            continue
        def stats(z, where):
            bat, bowl = z[z.batter_id == pid], z[z.bowler_id == pid]
            outs = int((z.player_dismissed_id == pid).sum())
            r = {"where": where, "matches": int(z.match_id.nunique()), "runs": int(bat.batter_runs.sum()),
                 "balls": int(bat.ball_faced.sum()), "outs": outs, "wkts": int(bowl.is_bowler_wicket.sum()),
                 "balls_bowled": int(bowl.is_legal.sum()), "runs_conceded": int(bowl.bowler_runs.sum())}
            r["sr"] = r1(100 * r["runs"] / r["balls"]) if r["balls"] else None
            r["econ"] = r1(6 * r["runs_conceded"] / r["balls_bowled"]) if r["balls_bowled"] else None
            return r
        india = stats(x, "India")
        at = x[x.match_id.isin(gm.match_id)]
        comps = sorted(M.set_index("match_id").loc[x.match_id.unique(), "comp"].map({"ipl": "IPL", "t20i_m": "T20Is"}).unique())
        rows.append({"pid": pid, "name": names.get(pid, pid), "team": team, "type": bt.get(pid), "comps": comps,
                     "india": india, "chepauk": stats(at, "Chepauk") if len(at) else None,
                     "last": f"{x.date.max():%Y-%m-%d}",
                     "thin": bool(india["matches"] < THIN_MATCHES or max(india["balls"], india["balls_bowled"]) < THIN_BALLS)})
rows.sort(key=lambda r: (r["team"], -r["india"]["matches"]))
squad_n = {t: len(sq.get(t, [])) for t in TEAMS}
raw = pd.read_csv(ROOT / "data" / "bbl16_squads.csv", dtype=str).fillna("")
unmatched = {t: int(((raw.team == t) & (raw.match != "unique")).sum()) for t in TEAMS}

# ---------------------------------------------------------------- 3. spinners
T = pd.concat([deliveries(c) for c in T20_MEN])
T = T[(T.date >= SINCE) & ~T.is_super_over]


def spin_line(z):
    legal = z[z.is_legal]
    return {"balls": int(len(legal)), "econ": r1(6 * z.bowler_runs.sum() / max(1, len(legal))),
            "dot": r1(100 * ((legal.total_runs == 0)).mean()) if len(legal) else None, "wkts": int(z.is_bowler_wicket.sum())}


side_spin = []
for team in TEAMS:
    for pid in sq.get(team, []):
        if bt.get(pid) != "spin":
            continue
        z = T[T.bowler_id == pid]
        if z.empty:
            continue
        side_spin.append({"pid": pid, "name": names.get(pid, pid), "team": team, **spin_line(z),
                          "thin": bool(len(z[z.is_legal]) < SPIN_MIN)})
# squad bowlers with T20 overs since 2023 but no type in bowler_types.csv: listed so the gap is visible, not hidden
untyped = [{"name": names.get(pid, pid), "team": team, "balls": int(T[(T.bowler_id == pid)].is_legal.sum())}
           for team in TEAMS for pid in sq.get(team, []) if pid not in bt.index and T[T.bowler_id == pid].is_legal.sum() >= 60]
gs = gd[(gd.date >= SINCE) & (gd.btype == "spin")]
ground_spin = spin_line(gs)
good = []
for pid, z in gs.groupby("bowler_id"):
    s = spin_line(z)
    if s["balls"] >= SPIN_MIN and s["econ"] < ground_spin["econ"]:
        good.append({"pid": pid, "name": names.get(pid, pid), **s})
good.sort(key=lambda r: r["econ"])
good_all = spin_line(gs[gs.bowler_id.isin([g["pid"] for g in good])]) if good else None
spin = {"since": SINCE[:4], "ground": ground_spin, "good": good[:6], "good_n": len(good), "good_all": good_all,
        "sides": sorted(side_spin, key=lambda r: (r["team"], r["econ"])), "untyped": untyped}

# ---------------------------------------------------------------- 4. on-air lines (from the numbers above)
lines = []
r = recent
lines.append({"text": f"At Chepauk since {SINCE[:4]}, sides batting first have averaged {r['avg_first']:.0f}, and chasing sides "
                      f"have won {r['chases_won']} of {r['chases']}.",
              "sample": f"{r['matches']} men's T20s at the ground (IPL and T20Is) since {SINCE[:4]}"})
if r["spin_wkt_share"] is not None:
    lines.append({"text": f"Spin has taken {r['spin_wkt_share']:.0f}% of the wickets here since {SINCE[:4]}, going at "
                          f"{r['econ_spin']} an over against {r['econ_pace']} for pace.",
                  "sample": f"{r['wkts_spin'] + r['wkts_pace']} wickets; bowler type known for {r['type_known_pct']}% of balls"})
seen = [p for p in rows if not p["thin"]]
if seen:
    top = max(seen, key=lambda p: (p["india"]["matches"]))
    i = top["india"]
    what = (f"{i['runs']} runs at a strike rate of {i['sr']}" if i["balls"] >= i["balls_bowled"]
            else f"{i['wkts']} wickets at {i['econ']} an over")
    lines.append({"text": f"{top['name']} knows these conditions: {i['matches']} T20s in India, {what}"
                          + (f", {top['chepauk']['matches']} of them at Chepauk." if top["chepauk"] else "."),
                  "sample": f"IPL and T20Is in India in the data, to {top['last']}"})
lines = lines[:3]

out = {"match": "Melbourne Renegades v Perth Scorchers, BBL|16 Match 1, 12 Dec 2026", "ground": ground,
       "players": rows, "squads": {"source": sq_label, "n": squad_n, "no_id": unmatched}, "spin": spin, "lines": lines,
       "method": ("Men's T20s at the ground in the data: IPL and T20Is (no other men's T20 is played there in the data). "
                  "Run rates count every ball; economy counts the bowler's runs (wides and no-balls, not byes). Pace v spin "
                  "uses bowler types from bowler_types.csv; balls without a type are left out and their share is shown. "
                  "'In India' = IPL and T20I matches in Indian cities (the IPL's UAE and South Africa seasons left out). "
                  f"Thin samples flagged: a season under {THIN_SEASON} matches, a player under {THIN_MATCHES} matches or "
                  f"{THIN_BALLS} balls, a spinner under {SPIN_MIN} balls.")}
(OUT / "chennai.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
md = ["# The Chennai file", "", f"Data through {M.date.max():%Y-%m-%d}.", "", "## On-air lines", ""] + [f"- {l['text']} ({l['sample']})" for l in lines]
md += ["", "## Ground by season", "", "| Season | Matches | Avg 1st inns | Chases won | Spin wkt % | Econ spin | Econ pace | PP RR | Death RR | Type known |",
       "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
for s in seasons + [recent, before]:
    md.append(f"| {s['label']}{' (thin)' if s['thin'] else ''} | {s['matches']} | {s['avg_first']} | {s['chases_won']}/{s['chases']} | {s['spin_wkt_share']} | {s['econ_spin']} | {s['econ_pace']} | {s['rr_pp']} | {s['rr_death']} | {s['type_known_pct']}% |")
md += ["", "## Squad players with T20s in India", ""] + [
    f"- {p['team']}: {p['name']} ({', '.join(p['comps'])}): {p['india']['matches']} matches, {p['india']['runs']} runs SR {p['india']['sr']}, "
    f"{p['india']['wkts']} wkts econ {p['india']['econ']}" + (f"; Chepauk {p['chepauk']['matches']} matches" if p["chepauk"] else "") + (" [thin]" if p["thin"] else "")
    for p in rows]
md += ["", f"Squad players with no registry id (no data): {unmatched}", "", "## Spinners", "",
       f"Chepauk spin since {SINCE[:4]}: econ {ground_spin['econ']}, dot {ground_spin['dot']}% ({ground_spin['balls']} balls). "
       f"Spinners who did well there ({len(good)}): econ {good_all['econ'] if good_all else '-'}, dot {good_all['dot'] if good_all else '-'}%.", ""]
md += [f"- {s['team']}: {s['name']} econ {s['econ']} dot {s['dot']}% ({s['balls']} balls){' [thin]' if s['thin'] else ''}" for s in spin["sides"]]
md += ["", f"Squad bowlers with no type (not counted above): {untyped}"]
(Path(__file__).parent / "findings.md").write_text("\n".join(md), encoding="utf-8")
print("\n".join(md))
