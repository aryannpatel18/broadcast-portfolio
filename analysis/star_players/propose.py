"""
Proposes data/star_players.csv (Aryan approves each row: column approved = yes/no; existing answers are kept).

Pool = the latest ANNOUNCED squad (the upcoming national squads aren't out yet); players struck through on the squad page are
left out and listed. Rank = average of two percentiles inside the squad: appearances and output in the last 24 months
(runs + 25 x wickets, the same weight the packs use). National teams: that format only. League teams: all T20 in the data
(T20Is + leagues, The Hundred left out), men and women apart. At least 3 batters and 3 bowlers per team.
Appearances are "in the data since <year>", never career caps. Data ends at the date printed; later matches aren't counted.
"""
import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from packs.data import deliveries, matches  # noqa: E402

WIKI = Path(sys.argv[1])          # folder with the raw squad pages (Australia in SA, Pakistan ODI Tri-Series)
RECENT = ROOT / "data" / "external" / "wiki_recent"
OUT = ROOT / "data" / "star_players.csv"
W = "https://en.wikipedia.org/wiki/"
Y = "2026%E2%80%9327"
BBL_SRC = "https://www.cricket.com.au/news/4440305/every-squad-updated-lists-big-bash-2026-27-bbl16-ins-and-outs-player-movement-strikers-heat-hurricanes-renegades-stars-scorchers-sixers-thunder"
MEN_T20 = ["t20i_m", "ipl", "bbl", "sa20", "cpl", "mlc", "ilt20"]
WOM_T20 = ["t20i_w", "wpl", "wbbl", "wcpl"]
# reviewed: squad-page name -> scorecard name in the data, where surname/initial matching can't decide
ALIAS = {"Steve Smith": "SPD Smith", "Natalie Sciver": "NR Sciver-Brunt", "Nadine De Klerk": "N de Klerk", "G. Kamalini": "G Kamalini",
         "Varun Chakaravarthy": "CV Varun", "Nitish Kumar Reddy": "Nithish Kumar Reddy", "Dushmantha Chameera": "PVD Chameera",
         "Vaibhav Sooryavanshi": "V Suryavanshi", "Lahiru Udara": "LU Igalagamage", "Yashasvi Jaiswal": "YBK Jaiswal"}


def norm(s):
    return re.sub(r"[^a-z ]", "", unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower().replace("-", " ")).strip()


PL = pd.read_parquet(ROOT / "data" / "processed" / "players.parquet").set_index("player_id")["name"]
FULL = pd.read_csv(ROOT / "data" / "player_names.csv").fillna("")
F2S = {norm(r.full_name): r.player for r in FULL.itertuples()}


def table(path, ncols):
    """Squad lists, one per column cell, in page order: [(name, struck)]."""
    txt = path.read_text(encoding="utf-8")
    sec = re.split(r"\n==[^=]", re.split(r"==\s*Squads?\s*==", txt)[1])[0]
    sec = sec.split("\n|}")[0]
    cells = re.split(r"\n\|(?:valign=\"top\")?\|?\s*\n", sec)[1:]
    out = []
    for c in cells:
        ps = []
        for line in c.split("\n"):
            if line.startswith("*"):
                line2 = re.sub(r"<ref.*?(</ref>|/>)|\{\{[^}]*\}\}", "", line)
                m = re.search(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]", line2)
                name = m.group(1) if m else re.sub(r"[*<>/s]+", "", line2).strip()
                ps.append((name, "<s>" in line))
        if ps:
            out.append(ps)
    assert len(out) == ncols, (path.name, len(out))
    return out


def stats(comps):
    ds = pd.concat([deliveries(c)[["match_id", "date", "batter_id", "bowler_id", "non_striker_id", "batter_runs", "ball_faced", "is_bowler_wicket", "bowler_runs", "is_legal", "is_super_over"]] for c in comps])
    ds = ds[~ds.is_super_over]
    apps = pd.concat([ds[["match_id", "date", c]].rename(columns={c: "pid"}) for c in ("batter_id", "bowler_id", "non_striker_id")]).drop_duplicates(["match_id", "pid"])
    g = apps.groupby("pid").agg(apps=("match_id", "nunique"), first=("date", "min"), last=("date", "max"))
    cut = matches().date.max() - pd.DateOffset(months=24)
    r = ds[ds.date > cut]
    b = r.groupby("batter_id").agg(runs=("batter_runs", "sum"), bf=("ball_faced", "sum"), inns=("match_id", "nunique"))
    w = r.groupby("bowler_id").agg(wkts=("is_bowler_wicket", "sum"), conc=("bowler_runs", "sum"), lb=("is_legal", "sum"))
    g["m24"] = apps[apps.date > cut].groupby("pid").match_id.nunique()
    return g.join(b).join(w).fillna({"m24": 0, "runs": 0, "bf": 0, "inns": 0, "wkts": 0, "conc": 0, "lb": 0})


def resolve(name, st, prefer=None):
    """(pid, how). Full name, scorecard name, then a unique initial + surname among players with appearances."""
    if prefer and prefer in st.index:
        return prefer, "squad file"
    cand = PL[PL.index.isin(st.index)]
    for s in (ALIAS.get(name), F2S.get(norm(name)), name):
        if s:
            hit = cand[cand.map(norm) == norm(s)]
            if len(hit) == 1:
                return hit.index[0], "name"
            if len(hit) > 1:
                return None, f"{len(hit)} players share this scorecard name"
    p = norm(name).split()
    hit = cand[[norm(x).split()[-1:] == p[-1:] and norm(x)[:1] == p[0][:1] and len(norm(x).split()[0]) <= 4 for x in cand]]
    rec = [i for i in hit.index if st.loc[i, "m24"] > 0]
    if len(rec) == 1:
        return rec[0], "initial + surname: please check"
    return None, "not found" if not rec else f"{len(rec)} candidates"


def rank(team, series, fmt, names, st, src, note=None, n=8, ids=None, struck=()):
    rows, miss = [], []
    for x in list(names) + list(struck):
        pid, how = resolve(x, st, (ids or {}).get(x))
        if pid is None:
            miss.append(f"{x} ({how})")
            continue
        s = st.loc[pid]
        rows.append({"series": series, "team": team, "format": fmt, "player": x, "scorecard": PL[pid], "player_id": pid, "match_how": how,
                     "apps": int(s.apps), "since": int(s["first"].year), "m24": int(s.m24), "runs24": int(s.runs), "sr24": round(100 * s.runs / s.bf, 1) if s.bf else "",
                     "wkts24": int(s.wkts), "econ24": round(6 * s.conc / s.lb, 2) if s.lb >= 60 else "", "last": f"{s['last']:%Y-%m-%d}",
                     "role": "bowler" if 25 * s.wkts > s.runs else "batter", "_out": s.runs + 25 * s.wkts, "squad_source": src, "note": (note or {}).get(x, "")})
    d = pd.DataFrame(rows).drop_duplicates("player_id")
    d["_score"] = (d.apps.rank(pct=True) + d._out.rank(pct=True)) / 2
    d = d.sort_values(["_score", "apps"], ascending=False)
    full, gone = d, d[d.player.isin(struck)]
    d = d[~d.player.isin(struck)]
    pick = d.head(n)
    for role in ("bowler", "batter"):          # balance: 3 of each
        while (pick.role == role).sum() < 3 and len(d[(d.role == role) & ~d.index.isin(pick.index)]):
            add = d[(d.role == role) & ~d.index.isin(pick.index)].head(1)
            pick = pd.concat([pick.drop(pick[pick.role != role].index[-1]), add])
    pick = pick.sort_values("_score", ascending=False).head(n).copy()
    nxt = d[~d.index.isin(pick.index) & ~d.match_how.str.startswith("initial")].head(2)   # initials-only matches never go in as reserves
    pick["status"] = "proposed"
    gone = gone[gone._score >= pick._score.min()].assign(status="reserve", note="left out of the latest squad (struck through on the page): may be back")
    pick = pd.concat([pick, nxt.assign(status="reserve"), gone])
    pick.insert(2, "rank", range(1, len(pick) + 1))
    return pick.drop(columns=["_out"]).rename(columns={"_score": "score"}), miss, d


nz = table(RECENT / "Indian_cricket_team_in_New_Zealand_in_2026_27.txt", 6)
sa = table(WIKI / f"Australian_cricket_team_in_South_Africa_in_{Y}.txt", 4)
tri = table(WIKI / "tri.txt", 3)
slp = table(RECENT / "Sri_Lankan_cricket_team_in_Pakistan_in_2026_27.txt", 4)
JOBS = [
    ("India", "Border-Gavaskar Trophy", "Test", nz[3], ["test_m"], f"{W}Indian_cricket_team_in_New_Zealand_in_{Y}"),
    ("Australia", "Border-Gavaskar Trophy", "Test", sa[2], ["test_m"], f"{W}Australian_cricket_team_in_South_Africa_in_{Y}"),
    ("India", "Sri Lanka tour of India", "ODI", nz[4], ["odi_m"], f"{W}Indian_cricket_team_in_New_Zealand_in_{Y}"),
    ("Sri Lanka", "Sri Lanka tour of India", "ODI", tri[2], ["odi_m"], f"{W}2026%E2%80%9327_Pakistan_ODI_Tri-Series"),
    ("India", "Sri Lanka tour of India", "T20I", nz[5], ["t20i_m"], f"{W}Indian_cricket_team_in_New_Zealand_in_{Y}"),
    ("Sri Lanka", "Sri Lanka tour of India", "T20I", slp[3], ["t20i_m"], f"{W}Sri_Lankan_cricket_team_in_Pakistan_in_{Y}"),
]
parts, log, cache = [], [], {}
for team, ser, fmt, sq, comps, src in JOBS:
    st = cache.setdefault(tuple(comps), stats(comps))
    p, miss, _ = rank(team, ser, fmt, [n for n, s in sq if not s], st, src, struck=[n for n, s in sq if s])
    parts.append(p)
    log.append((team, fmt, len(sq), [n for n, s in sq if s], miss))
# Compare by player id, not by name: the BBL page says Matthew Renshaw / Matt Kuhnemann, the Test page Matt / Matthew.
_st = cache[("test_m",)]
aus_test = {resolve(n, _st)[0] for n, s in sa[2] if not s} - {None}
st = stats(MEN_T20)
b = pd.read_csv(ROOT / "data" / "bbl16_squads.csv").fillna("")
for t, g in b.groupby("team"):
    ids = {r.player: r.player_id for r in g.itertuples() if r.player_id and r.match == "unique"}
    note = {x: "limited availability: in Australia's latest Test squad" for x in g.player if resolve(x, st, ids.get(x))[0] in aus_test}
    p, miss, _ = rank(t, "BBL|16", "T20", list(g.player), st, BBL_SRC, note, 6, ids)
    parts.append(p)
    log.append((t, "T20", len(g), [], miss))
st = stats(WOM_T20)
wq = pd.read_csv(ROOT / "data" / "wpl27_squads.csv").fillna("")
ws = pd.read_csv(ROOT / "analysis" / "wpl_preview" / "outputs" / "squad_status.csv").dropna(subset=["team"])
for t, g in wq.groupby("team"):
    ids = dict(zip(ws[ws.team == t].name, ws[ws.team == t].pid))
    p, miss, _ = rank(t, "WPL 2027", "T20", list(g.player), st, g.source.iloc[0], None, 6, ids)
    parts.append(p)
    log.append((t, "T20", len(g), [], miss))
out = pd.concat(parts, ignore_index=True)
out["score"] = out.score.round(3)
out["data_through"] = f"{matches().date.max():%Y-%m-%d}"
out["approved"] = ""
if OUT.exists():
    old = pd.read_csv(OUT, dtype=str).fillna("")
    k = {(r.series, r.team, r.format, r.player_id): (r.approved, getattr(r, "captain", "")) for r in old.itertuples()}
    key = [(r.series, r.team, r.format, r.player_id) for r in out.itertuples()]
    out["approved"] = [k.get(x, ("", ""))[0] for x in key]
    out["captain"] = [k.get(x, ("", ""))[1] for x in key]
    kept = old[[x not in set(key) and a == "yes" for x, a in zip(zip(old.series, old.team, old.format, old.player_id), old.approved)]]
    out = pd.concat([out, kept], ignore_index=True)      # an approved player who drops off the proposal stays
out.to_csv(OUT, index=False)
for (s, t, f), g in out.groupby(["series", "team", "format"], sort=False):
    print(f"\n## {s} | {t} | {f}")
    for r in g.itertuples():
        print(f"  {'RES' if r.status == 'reserve' else r.rank} {r.player} [{r.scorecard}] {r.role} apps {r.apps} since {r.since}; 24m: {r.m24} m, {r.runs24} runs sr {r.sr24}, {r.wkts24} w; last {r.last} {'| ' + r.note if r.note else ''}{'' if r.match_how in ('name', 'squad file') else '| ' + r.match_how}")
print("\nLOG (team, format, squad size, struck through, not matched to the data)")
for x in log:
    print(" ", x)
print(len(out), "rows")
