"""
Competition hubs (docs/site-ia-plan.md, stage 2): ONE schema for every hub, written to site/public/data/hubs/<key>.json
(fetched by the page, not bundled). Leagues: IPL, SA20, ILT20 computed here; BBL and WPL are mapped from bbl.json / wpl.json
(their league-specific blocks stay in those files and plug in as extras). National hubs: India men, India women,
Australia men, by format. Every number from data/processed or the generated JSON.
RULES: formats and competitions never added together; national "squads" = players used since 2025 (labelled), unless
data/squads/hub_<key>.csv gives an official list (team, player, source); swing only where Match Swingers covers it.
"""
import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(SITE / "scripts"))
import hub_common as H  # noqa: E402
from packs.data import deliveries, matches, player_names  # noqa: E402

OUT = SITE / "public" / "data" / "hubs"
OUT.mkdir(parents=True, exist_ok=True)
SRC = SITE / "src" / "data"
TODAY = date.today().isoformat()
M = matches()
M["season"] = M.season.astype(str)
NAMES = player_names()
ROLES = pd.read_csv(ROOT / "analysis" / "match_swingers" / "outputs" / "roles.csv")
GAPS = H.GAPS
FX = pd.read_csv(ROOT / "data" / "fixtures.csv")
GR = pd.read_csv(ROOT / "data" / "grounds.csv").fillna("")
GROUND_ALIASES = {r.ground: [v for v in r.cricsheet_venues.split("|") if v] for r in GR.itertuples()}
LABEL = {"t20i_m": "T20Is", "t20i_w": "T20Is", "odi_m": "ODIs", "odi_w": "ODIs", "test_m": "Tests", "test_w": "Tests",
         "ipl": "IPL", "sa20": "SA20", "ilt20": "ILT20", "bbl": "BBL", "wpl": "WPL"}
PHASES = [["powerplay", "Powerplay 1-6"], ["middle", "Middle 7-15"], ["death", "Death 16-20"]]


def r2(x, n=2):
    return None if x is None or pd.isna(x) else round(float(x), n)


def fixtures_for(comps, team=None):
    f = FX[FX.competition.isin(comps) & (FX.date >= TODAY) & (FX.status == "official")]
    if team:
        f = f[(f.team1 == team) | (f.team2 == team)]
    rows = []
    for series in f.series.unique():
        comp = f[f.series == series].competition.iloc[0]
        rows += [dict(x, competition=comp, format=LABEL[comp]) for x in H.fixtures(comp, series)]
    return sorted([r for r in rows if r["date"] >= TODAY and (not team or team in (r["team1"], r["team2"]))], key=lambda r: (r["date"], r["matchNo"]))


def results_for(comps, team=None, n=12):
    from packs.recent import with_recent
    m = pd.concat([with_recent(M[M.comp == c], c) for c in comps])   # incl. scorecard-only results
    if team:
        m = m[(m.team1 == team) | (m.team2 == team)]
    m["comp_name"] = m.comp_name.fillna("")
    m = m.sort_values(["date", "match_id"]).tail(n).iloc[::-1]
    from packs.data import result_text
    return [{"id": int(r.match_id), "date": f"{r.date:%Y-%m-%d}", "comp": LABEL.get(r.comp, r.comp_name), "teams": [r.team1, r.team2],
             "venue": r.venue, "result": result_text(r) if callable(result_text) else r.outcome, "event": r.event if isinstance(r.event, str) else "", "basic": bool(r.supplement)} for r in m.itertuples()]


def phase_rpo(d, by):
    lg = d[d.is_legal]
    runs = d.groupby([by, "phase"]).total_runs.sum()
    balls = lg.groupby([by, "phase"]).size()
    return runs, balls


def finals(comp):
    """Last match of each season = final (playoffs have no match number in Cricsheet)."""
    m = M[(M.comp == comp)].sort_values(["date", "match_id"])
    return m.groupby("season").tail(1)


def headline_from_pack(fx_rows):
    """Best fact (clear first) from the next published pack among these fixtures."""
    for f in fx_rows:
        if f["pack"] != "published":
            continue
        p = SRC / "packs" / f"{f['slug']}.json"
        if not p.exists():
            continue
        pk = json.loads(p.read_text(encoding="utf-8"))
        top = sorted(pk["facts"]["top"], key=lambda x: x["coverage"] != "clear")
        if top:
            x = top[0]
            return {"kicker": f"From the notes pack · {f['team1']} v {f['team2']}, {f['matchNo']}", "text": x["text"],
                    "sample": x["sample"], "coverage": x["coverage"], "slug": f["slug"]}
    return None


def player_cards(st, pids_team, kind, n=8, roles=None):
    """Top players by runs (bat) or wickets (bowl) with plain numbers; swing where Match Swingers covers them."""
    sub = st[st.index.isin(pids_team.keys())]
    sub = sub[(sub.bf >= sub.bb) if kind == "bat" else (sub.bb > sub.bf)]
    sub = sub.sort_values("runs" if kind == "bat" else "wkts", ascending=False).head(n)
    out = []
    for pid, r in sub.iterrows():
        nm = H.nums(st, pid, kind)
        sw = None
        if roles is not None:
            x = roles[(roles.pid == pid) & (roles.role == kind)]
            if len(x):
                x = x.iloc[0]
                sw = {"adj": r2(x.adj), "margin": r2(x.adj_margin), "verdict": x.adj_verdict, "role": x.main_role}
        out.append({"pid": pid, "name": NAMES.get(pid, pid), "team": pids_team[pid], "kind": kind, "nums": nm, "swing": sw})
    return out


def league_hub(key, comp, title, kicker):
    seasons = sorted(M[M.comp == comp].season.unique())
    last, span = seasons[-1], seasons[-3:]
    m_last = M[(M.comp == comp) & (M.season == last) & ~M.match_id.isin(GAPS)]
    d = deliveries(comp)
    d = d[~d.is_super_over]
    dl = d[d.season.astype(str) == last]
    st = H.player_stats(comp, span)
    fin = finals(comp)
    titles = fin.groupby("match_winner").season.apply(list).to_dict()
    teams = []
    bat_r, bat_b = phase_rpo(dl, "batting_team")
    bowl_r, bowl_b = phase_rpo(dl, "bowling_team")
    lg = dl[dl.is_legal].groupby("phase").size()
    league = {p: r2(6 * dl.groupby("phase").total_runs.sum()[p] / lg[p]) for p, _ in PHASES}
    used = {}
    for t in sorted(set(m_last.team1) | set(m_last.team2)):
        mt = m_last[(m_last.team1 == t) | (m_last.team2 == t)]
        res = mt[mt.match_winner.notna()]
        ph = {p: {"bat": r2(6 * bat_r.get((t, p), 0) / bat_b.get((t, p), 1)), "bowl": r2(6 * bowl_r.get((t, p), 0) / bowl_b.get((t, p), 1)),
                  "batBalls": int(bat_b.get((t, p), 0)), "bowlBalls": int(bowl_b.get((t, p), 0))} for p, _ in PHASES}
        x = dl[(dl.batting_team == t)]
        pids = set(x.batter_id) | set(dl[dl.bowling_team == t].bowler_id)
        used[t] = pids
        teams.append({"team": t, "played": int(len(mt)), "won": int((res.match_winner == t).sum()), "lost": int(len(res) - (res.match_winner == t).sum()),
                      "nr": int(len(mt) - len(res)), "champion": bool(len(fin) and fin.iloc[-1].match_winner == t and fin.iloc[-1].season == last),
                      "titles": titles.get(t, []), "phases": ph,
                      "squad": sorted({NAMES.get(p, p) for p in pids}), "squadLabel": f"Players used in {last} (from the data, not the current squad)"})
    teams.sort(key=lambda t: (-t["won"], t["team"]))
    roles = ROLES[(ROLES.comp == comp) & (ROLES.period == "2023-26")] if comp in set(ROLES.comp) else None
    key_players = H.key_players({t["team"]: list(used[t["team"]]) for t in teams}, None,
                                roles if roles is not None else ROLES.iloc[0:0], st, NAMES, "-".join([span[0], span[-1]]))
    pid_team = {}
    for t, pids in used.items():
        for p in pids:
            pid_team[p] = t
    fx = fixtures_for([comp])
    hosts = {f["venue"] for f in fx}
    vc = H.venue_cards(comp, span, label=f"{LABEL[comp]} {span[0]}-{span[-1]}")
    for v in vc:
        v["host"] = v["venue"] in hosts
    champ = fin.iloc[-1] if len(fin) else None
    best_total = d.groupby(["match_id", "innings", "batting_team"]).total_runs.sum().sort_values().tail(1)
    bt = best_total.index[0]
    top_bat = st.sort_values("runs").tail(1)
    top_bowl = st.sort_values("wkts").tail(1)
    rival = M[M.comp == comp].assign(pair=lambda x: [" v ".join(sorted([a, b])) for a, b in zip(x.team1, x.team2)]).groupby("pair").size().sort_values().tail(3)
    rivals = []
    for pair in rival.index[::-1]:
        a, b = pair.split(" v ")
        mm = M[(M.comp == comp) & (((M.team1 == a) & (M.team2 == b)) | ((M.team1 == b) & (M.team2 == a)))]
        rivals.append({"pair": pair, "matches": int(len(mm)), a: int((mm.match_winner == a).sum()), b: int((mm.match_winner == b).sum()),
                       "since": f"{mm.date.min():%Y-%m-%d}"})
    return {
        "key": key, "kind": "league", "title": title, "kicker": kicker, "comps": [comp], "lastSeason": last, "span": f"{span[0]}-{span[-1]}",
        "colours": H.colours(comp), "phases": PHASES, "leagueRpo": league, "teams": teams, "keyPlayers": key_players,
        "players": {"bat": player_cards(st, pid_team, "bat", roles=roles), "bowl": player_cards(st, pid_team, "bowl", roles=roles),
                    "swing": roles is not None},
        "venues": vc, "fixtures": fx, "results": results_for([comp]), "headline": headline_from_pack(fx),
        "strip": [[f"Champions {last}", champ.match_winner if champ is not None else "–"],
                  ["Most titles in the data", max(titles.items(), key=lambda kv: len(kv[1]))[0] + f": {max(len(v) for v in titles.values())}" if titles else "–"],
                  [f"Highest total in the data (since {seasons[0]})", f"{int(best_total.iloc[0])} by {bt[2]}"],
                  [f"Most runs {span[0]}-{span[-1]}", f"{NAMES.get(top_bat.index[0])}: {int(top_bat.runs.iloc[0])}"],
                  [f"Most wickets {span[0]}-{span[-1]}", f"{NAMES.get(top_bowl.index[0])}: {int(top_bowl.wkts.iloc[0])}"]],
        "rivalries": rivals,
        "coverage": [{"season": s, "matches": int((M[(M.comp == comp)].season == s).sum())} for s in seasons[-5:]],
        "notes": [f"{LABEL[comp]} matches in the data from {seasons[0]}; standard T20 phases.",
                  "Squads are the players each team used last season in the data (current squads not loaded)."],
    }


def national_hub(key, team, gender, comps, title, kicker):
    since = "2025-01-01"
    fmts = []
    roles_map = {"t20i_m": "t20i_m_full", "t20i_w": "t20i_w_full"}
    for comp in comps:
        m = M[(M.comp == comp) & ((M.team1 == team) | (M.team2 == team)) & (M.date >= since)]
        if not len(m):
            continue
        seasons = sorted(m.season.unique())
        d = deliveries(comp)
        d = d[d.match_id.isin(m.match_id) & ~d.is_super_over]
        st = H.player_stats(comp, seasons)
        pids = set(d[d.batting_team == team].batter_id) | set(d[d.bowling_team == team].bowler_id)
        stt = st[st.index.isin(pids)]
        res = m[m.match_winner.notna() & (m.outcome != "no result")]
        opp = []
        for o in sorted((set(m.team1) | set(m.team2)) - {team}):
            mo = m[(m.team1 == o) | (m.team2 == o)]
            opp.append({"opp": o, "p": int(len(mo)), "w": int((mo.match_winner == team).sum()), "l": int(((mo.match_winner.notna()) & (mo.match_winner != team)).sum())})
        rk = roles_map.get(comp)
        roles = ROLES[(ROLES.comp == rk) & (ROLES.period == "2023-26")] if rk else None
        override = ROOT / "data" / "squads" / f"hub_{key}.csv"
        squad_label, squad = "Players used since 2025 (from the data; not an official squad)", sorted({NAMES.get(p, p) for p in pids})
        if override.exists():
            o = pd.read_csv(override)
            o = o[o.format == LABEL[comp]] if "format" in o else o
            if len(o):
                squad, squad_label = o.player.tolist(), f"Official squad: {o.source.iloc[0]}"
        kp = H.key_players({team: list(pids)}, None, roles if roles is not None else ROLES.iloc[0:0], st, NAMES, "since 2025")[team]
        fmts.append({"comp": comp, "label": LABEL[comp], "since": since[:4], "played": int(len(m)), "won": int((m.match_winner == team).sum()),
                     "lost": int(((m.match_winner.notna()) & (m.match_winner != team)).sum()), "nr": int(len(m) - len(res) - 0),
                     "opponents": sorted(opp, key=lambda x: -x["p"]), "squad": squad, "squadLabel": squad_label, "keyPlayers": kp,
                     "bat": player_cards(st, {p: team for p in pids}, "bat", roles=roles),
                     "bowl": player_cards(st, {p: team for p in pids}, "bowl", roles=roles), "swing": roles is not None,
                     "small": int(len(m)) < 5})
    fx = fixtures_for(comps, team)
    venues = []
    for comp in comps:
        hosts = {f["venue"] for f in fx if f["team1"] == team and f["competition"] == comp}  # this format's home fixtures only
        al = [a for g in hosts for a in GROUND_ALIASES.get(g, [g])]
        if al:
            seasons = sorted(M[M.comp == comp].season.unique())
            for v in H.venue_cards(comp, seasons, al, label=f"{LABEL[comp]} at this ground, all in the data"):
                v["host"] = True
                venues.append(v)
    return {"key": key, "kind": "national", "title": title, "kicker": kicker, "team": team, "gender": gender, "comps": comps,
            "colours": {}, "formats": fmts, "fixtures": fx, "results": results_for(comps, team, 15), "venues": venues,
            "headline": headline_from_pack(fx),
            "notes": ["Each format on its own; nothing is added across formats.", "Cricsheet withholds Afghanistan matches, so records v Afghanistan are missing.",
                      "Squads are the players used since 2025 in the data unless an official squad (with source) is loaded."]}


def from_existing(key, src, comp, title, kicker):
    """BBL / WPL: map their existing JSON into the shared schema (their extras stay in bbl.json / wpl.json)."""
    x = json.loads((SRC / src).read_text(encoding="utf-8"))
    hub = {"key": key, "kind": "league", "title": title, "kicker": kicker, "comps": [comp], "lastSeason": x["lastSeason"],
           "span": x.get("span"), "colours": x["colours"], "leagueRpo": x["leagueRpo"], "keyPlayers": x["keyPlayers"],
           "fixtures": [dict(f, competition=comp, format=LABEL[comp]) for f in x["fixtures"]], "results": results_for([comp]),
           "venues": x["venueCards"], "extrasFrom": src}
    return hub


HUBS = [
    lambda: national_hub("india-men", "India", "male", ["test_m", "odi_m", "t20i_m"], "India men", "Tests, ODIs and T20Is"),
    lambda: national_hub("india-women", "India", "female", ["odi_w", "t20i_w", "test_w"], "India women", "ODIs, T20Is and Tests"),
    lambda: national_hub("australia-men", "Australia", "male", ["test_m", "odi_m", "t20i_m"], "Australia men", "Tests, ODIs and T20Is"),
    lambda: league_hub("ipl", "ipl", "IPL", "Indian Premier League"),
    lambda: league_hub("sa20", "sa20", "SA20", "South Africa's T20 league"),
    lambda: league_hub("ilt20", "ilt20", "ILT20", "International League T20 (UAE)"),
    lambda: from_existing("bbl", "bbl.json", "bbl", "BBL|16", "Big Bash League 2026-27"),
    lambda: from_existing("wpl", "wpl.json", "wpl", "WPL 2027", "Women's Premier League"),
]

index = []
for make in HUBS:
    h = make()
    h["dataThrough"] = f"{M.date.max():%Y-%m-%d}"
    (OUT / f"{h['key']}.json").write_text(json.dumps(h, ensure_ascii=False, default=str), encoding="utf-8")
    nxt = h["fixtures"][0] if h["fixtures"] else None
    index.append({"key": h["key"], "title": h["title"], "kicker": h["kicker"], "kind": h["kind"],
                  "next": {k: nxt[k] for k in ("date", "team1", "team2", "matchNo", "venue")} if nxt else None,
                  "fixtures": len(h["fixtures"]), "last": h["results"][0] if h["results"] else None})
    print(f"  hub {h['key']}: {len(h['fixtures'])} fixtures, {len(h['results'])} results, {len(h.get('teams') or h.get('formats') or [])} teams/formats")
(SRC / "hubs.json").write_text(json.dumps(index, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
