"""
src/data/series.json: a graphics set for every featured upcoming series (data/featured_series.csv) from the approved star
players (data/star_players.csv). Re-run on every refresh: a series drops out after its last fixture, so /graphics and the
Home hero move on by themselves (hero = the lowest `priority` still to be played).
Cards: star matchups, player form (last 5), head to head + first-match venue, milestone watch.
- matchups: both players approved, same minimum balls as the packs (T20 30, ODI 40, Test 60), ranked by balls bowled
- leagues: all T20 in the data (T20Is + leagues, The Hundred left out), one gender; nationals: the series' own format
- DATA GAP GUARD: a form card is hidden if the player's team(s) have played since the data ends; a matchup is hidden if
  the two players' teams have met since. What is hidden is listed in `held`.
- players flagged "limited availability" never appear in a team's lead graphic or the series' star matchup.
"""
import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.path.insert(0, str(ROOT))
from packs.data import coverage, deliveries, matches, player_names, slugify  # noqa: E402
from packs.display import full_name, short_ground  # noqa: E402
from packs.recent import gap  # noqa: E402
from packs.sections import MATCHUP_MIN  # noqa: E402
from packs.current_squads import current_squads  # noqa: E402

DATA = SITE / "src" / "data"
M = matches()
END = M.date.max()
THROUGH = f"{END:%Y-%m-%d}"
TODAY = date.today().isoformat()
NM = player_names()
STARS = pd.read_csv(ROOT / "data" / "star_players.csv", dtype=str).fillna("")
STARS = STARS[STARS.approved == "yes"]
FX = pd.read_csv(ROOT / "data" / "fixtures.csv", dtype=str).fillna("")
ALLFX = FX[FX.status != "cancelled"]       # series length and dates: every fixture, provisional and TBD included
FX = FX[(FX.team1 != "TBD") & (FX.status == "official")].copy()
FX["slug"] = [slugify(r.date, r.team1, "v", r.team2, r.match_no) for r in FX.itertuples()]
FEAT = pd.read_csv(ROOT / "data" / "featured_series.csv", dtype=str).fillna("").astype({"priority": int}).sort_values("priority")
TC = pd.read_csv(ROOT / "data" / "team_colours.csv")
COL = {(r.competition, r.team): r.primary for r in TC.itertuples()}
ALL_T20 = {"male": ["t20i_m", "ipl", "bbl", "sa20", "cpl", "mlc", "ilt20"], "female": ["t20i_w", "wpl", "wbbl", "wcpl"]}
CL = {"t20i_m": "T20I", "t20i_w": "T20I", "ipl": "IPL", "bbl": "BBL", "sa20": "SA20", "cpl": "CPL", "mlc": "MLC", "ilt20": "ILT20",
      "wpl": "WPL", "wbbl": "WBBL", "wcpl": "WCPL", "odi_m": "ODI", "test_m": "Test"}
WORD = {"clear": "clear", "gap": "may be incomplete", "unchecked": "not checked"}
CUT = END - pd.DateOffset(months=24)


def name(r):
    f = full_name(r.scorecard)
    return f if f != r.scorecard else r.player


def pack(slug):
    p = DATA / "packs" / f"{slug}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


_cache = {}


def balls(comps):
    k = tuple(comps)
    if k not in _cache:
        x = pd.concat([deliveries(c).assign(comp=c) for c in comps])
        _cache[k] = x[~x.is_super_over]
    return _cache[k]


def teams_of(pid, comps):
    """{competition: the player's latest team} for competitions he has played in during the last 24 months."""
    d = balls(comps)
    b = d[(d.date > CUT) & (d.batter_id == pid)][["comp", "date", "batting_team"]].set_axis(["comp", "date", "team"], axis=1)
    w = d[(d.date > CUT) & (d.bowler_id == pid)][["comp", "date", "bowling_team"]].set_axis(["comp", "date", "team"], axis=1)
    x = pd.concat([b, w]).sort_values("date", kind="stable")
    return x.groupby("comp").team.last().to_dict()


NEW_SEASON = {"ilt20"}   # its new season isn't in the data at all: last season's team may not be this season's


def gap_player(pid, comps, team=None):
    for c, t in teams_of(pid, comps).items():
        if c in NEW_SEASON:
            g = gap(c, tuple(set(M[M.comp == c].team1)))
        else:
            g = gap(c, (t,))
        if g["n"]:
            return f"{g['n']} {CL[c]} match{'es' if g['n'] != 1 else ''} for {t} since the data ends" if c not in NEW_SEASON else f"{CL[c]} matches since the data ends"
    if team and len(comps) == 1 and gap(comps[0], (team,))["n"]:
        return f"{gap(comps[0], (team,))['n']} match(es) for {team} since the data ends"
    return None


def gap_pair(a, b, comps):
    ta, tb = teams_of(a, comps), teams_of(b, comps)
    for c in set(ta) & set(tb):
        if c in NEW_SEASON and gap(c, tuple(set(M[M.comp == c].team1)))["n"]:
            return f"both play {CL[c]}, which has matches since the data ends"
        if ta[c] != tb[c] and gap(c, (ta[c], tb[c]), True)["n"]:
            return f"{ta[c]} and {tb[c]} have met since the data ends"
    return None


def matchups(stars, comps, fmt, key, national):
    """Every approved bowler v batter pair from two different teams, over the minimum balls, most balls first."""
    d = balls(comps)
    ids = {r.player_id: r for r in stars.itertuples()}
    x = d[d.batter_id.isin(ids) & d.bowler_id.isin(ids)]
    out, held = [], []
    start = int(d.date.min().year)        # the period a claim covers = where the data starts, not the first meeting
    for (b, w), g in x.groupby(["batter_id", "bowler_id"]):
        rb, rw = ids[b], ids[w]
        n = int(g.ball_faced.sum())
        if rb.team == rw.team or n < MATCHUP_MIN[fmt]:
            continue
        outs = int(((g.is_bowler_wicket > 0) & (g.player_dismissed_id == b)).sum())
        runs = int(g.batter_runs.sum())
        # independent recount, ball by ball
        rec = [0, 0, 0]
        for q in d[(d.batter_id == b) & (d.bowler_id == w)].itertuples():
            rec[0] += int(q.ball_faced)
            rec[1] += int(q.batter_runs)
            rec[2] += int(q.is_bowler_wicket > 0 and q.player_dismissed_id == b)
        assert rec == [n, runs, outs], (rb.player, rw.player, rec, n, runs, outs)
        bn, wn = name(rb), name(rw)
        why = gap_pair(b, w, comps)
        if why:
            held.append(f"{wn} v {bn}: {why}")
            continue
        cv = coverage(comps[0], (rb.team, rw.team), True, g.date.min(), END) if national else {"status": "unchecked", "note": "league matches not audited"}
        cs = [CL[c] for c in comps if (g.comp == c).any()]
        since = int(g.date.min().year)
        plural = {"Test": "Tests", "ODI": "ODIs", "T20I": "T20Is"}.get(fmt, "T20s")
        lab = plural if national else "All T20 in the data"
        # H2H extras: how the bowler gets him out, and the batter against every other bowler in the same competitions and period
        how = g[(g.is_bowler_wicket > 0) & (g.player_dismissed_id == b)].wicket_type.value_counts().to_dict()
        rest = d[(d.batter_id == b) & (d.bowler_id != w)]
        rn = int(rest.ball_faced.sum())
        ro = int(((rest.is_bowler_wicket > 0) & (rest.player_dismissed_id == b)).sum())
        rr = int(rest.batter_runs.sum())
        dots = round(100 * int(((g.batter_runs == 0) & g.ball_faced).sum()) / n, 1)
        sr = round(100 * runs / n, 1)
        compare = []
        if rn >= 60:
            compare = [{"label": "Strike rate", "a": sr, "b": round(100 * rr / rn, 1)},
                       {"label": "Dot balls", "a": dots, "b": round(100 * int(((rest.batter_runs == 0) & rest.ball_faced).sum()) / rn, 1), "unit": "%"}]
            if outs and ro:
                compare.append({"label": "Balls per dismissal", "a": round(n / outs, 1), "b": round(rn / ro, 1)})
        bsr = round(100 * rr / rn, 1) if rn else None
        if outs and ro and n / outs < 0.75 * (rn / ro):
            verdict, edge = f"{wn} has the edge: a wicket every {n / outs:.0f} balls, against every {rn / ro:.0f} for {bn} against everyone else.", "bowler"
        elif bsr and sr > 1.15 * bsr and outs <= 1:
            verdict, edge = f"{bn} has the edge: strike rate {sr:.0f} against {wn}, {bsr:.0f} against everyone else.", "batter"
        else:
            verdict, edge = f"Even contest: {runs} runs off {n} balls, {outs} dismissal{'s' if outs != 1 else ''}.", "even"
        comp0 = comps[0] if len(comps) == 1 else None
        out.append({"id": f"{key}-mu-{slugify(wn, bn)}",
                    "h2h": {"how": how, "compare": compare, "verdict": verdict, "edge": edge, "restBalls": rn,
                            "colors": [COL.get((comp0, rw.team)), COL.get((comp0, rb.team))],
                            "sample": f"{n} balls in {g.match_id.nunique()} matches, {'/'.join(cs)}, since {since}. "
                                      f"'Everyone else' = his other {rn} balls in the same competitions."}, "template": "star", "title": f"{wn} v {bn}", "bowler": wn, "batter": bn,
                    "teams": [rw.team, rb.team], "flag": bool(rb.note.startswith("limited") or rw.note.startswith("limited")),
                    "lines": {lab: {"balls": n, "runs": runs, "outs": outs, "sr": round(100 * runs / n, 2),
                                    "dots": round(100 * int(((g.batter_runs == 0) & g.ball_faced).sum()) / n, 1), "since": since, "comps": cs,
                                    "matches": int(g.match_id.nunique())}},
                    "fact": {"text": f"{wn} has dismissed {bn} {outs} time{'s' if outs != 1 else ''} in {plural if national else 'all T20'} (data since {start}), in {n} balls." if outs else
                             f"{wn} has never dismissed {bn} in {plural if national else 'all T20'} (data since {start}): {runs} runs off {n} balls.",
                             "sample": f"{n} balls, {g.match_id.nunique()} matches", "coverage": cv["status"], "coverage_note": cv["note"], "to_verify": False},
                    "cov": cv["status"], "covNote": cv["note"],
                    "footer": {"sample": f"{n} balls, {g.match_id.nunique()} matches", "coverage": WORD[cv["status"]],
                               **({} if national else {"note": "All T20 = " + ", ".join(cs) + ". The Hundred left out (100-ball format)."})},
                    "_n": n, "_p": (b, w)})
    out.sort(key=lambda g: (g["flag"], -g["_n"]))
    # at most 2 cards per player so one pair of rivals doesn't fill the set
    pick, use = [], {}
    for g in out:
        if all(use.get(p, 0) < 2 for p in g["_p"]):
            pick.append(g)
            for p in g["_p"]:
                use[p] = use.get(p, 0) + 1
    return pick, sorted(held)


def best_of(mus, fmt):
    """Biggest rivalries either way among the approved stars: bowler-dominates = fewest balls per dismissal against his
    record v everyone else; batter-dominates = biggest strike-rate gain with at most one dismissal. Same minimum balls."""
    def ratio(g, lab):
        c = {r["label"]: r for r in g["h2h"]["compare"]}
        r = c.get(lab)
        return r["a"] / r["b"] if r and r["b"] else None
    ok = [g for g in mus if not g["flag"]]
    bw = sorted([g for g in ok if g["h2h"]["edge"] == "bowler"], key=lambda g: ratio(g, "Balls per dismissal"))
    bt = sorted([g for g in ok if g["h2h"]["edge"] == "batter"], key=lambda g: -ratio(g, "Strike rate"))
    pick = lambda g: g["id"]
    return {"min": MATCHUP_MIN[fmt], "bowler": [pick(g) for g in bw[:3]], "batter": [pick(g) for g in bt[:3]],
            "cards": {g["id"]: g for g in bw[:3] + bt[:3]}}


def form(r, comps, fmt, key, national):
    why = gap_player(r.player_id, comps, r.team if national else None)
    n = name(r)
    if why:
        return None, f"{n} form: {why}"
    d = balls(comps)
    plural = {"Test": "Test", "ODI": "ODI", "T20I": "T20I"}.get(fmt, "T20")
    common = {"team": r.team, "flag": r.note.startswith("limited"), "captain": r.captain == "yes", "player": n, "color": COL.get((key.split("-")[0], r.team))}
    if r.role == "bowler":
        g = d[d.bowler_id == r.player_id].groupby(["match_id", "innings"], sort=False).agg(
            date=("date", "first"), comp=("comp", "first"), opp=("batting_team", "first"), w=("is_bowler_wicket", "sum"), c=("bowler_runs", "sum"), lb=("is_legal", "sum")).reset_index().sort_values(["date", "match_id", "innings"]).tail(5)
        items = [{"date": f"{q.date:%Y-%m-%d}", "comp": CL[q.comp], "opp": q.opp, "wkts": int(q.w), "runs": int(q.c), "overs": f"{int(q.lb) // 6}" + (f".{int(q.lb) % 6}" if q.lb % 6 else "")} for q in g.itertuples()]
        tot = {"wkts": sum(i["wkts"] for i in items), "runs": sum(i["runs"] for i in items), "econ": round(6 * int(g.c.sum()) / int(g.lb.sum()), 2) if g.lb.sum() else None}
        word, tpl = "spells", "spells"
    else:
        b = d[d.batter_id == r.player_id]
        g = b.groupby(["match_id", "innings"], sort=False).agg(date=("date", "first"), comp=("comp", "first"), opp=("bowling_team", "first"), runs=("batter_runs", "sum"),
                                                              bf=("ball_faced", "sum")).reset_index().sort_values(["date", "match_id", "innings"]).tail(5)
        o = d[(d.player_dismissed_id == r.player_id) & ~d.wicket_type.isin(["retired hurt", "retired not out"])]
        outs = set(zip(o.match_id, o.innings))
        items = [{"date": f"{q.date:%Y-%m-%d}", "comp": CL[q.comp], "opp": q.opp, "runs": int(q.runs), "balls": int(q.bf), "out": (q.match_id, q.innings) in outs} for q in g.itertuples()]
        tb = sum(i["balls"] for i in items)
        tot = {"runs": sum(i["runs"] for i in items), "balls": tb, "sr": round(100 * sum(i["runs"] for i in items) / tb, 2) if tb else None}
        word, tpl = "innings", "form"
    if len(items) < 5:
        return None, f"{n} form: fewer than 5 {word} in the data"
    cv = coverage(comps[0], (r.team,), False, items[0]["date"], END) if national else {"status": "unchecked", "note": "league matches not audited"}
    return {"id": f"{key}-form-{slugify(n)}", "template": tpl, "title": f"{n}: last 5 {plural} {word}", "items": items, "totals": tot, **common,
            "cov": cv["status"], "covNote": cv["note"],
            "footer": {"sample": f"5 {word}, {items[0]['date']} to {items[-1]['date']}", "coverage": WORD[cv["status"]],
                       **({} if national else {"note": "All T20 in the data (T20Is + leagues); The Hundred left out."})}}, None


def opener(fx, key):
    p = pack(fx.slug)
    if not p or not p.get("published"):
        return None
    g = p.get("dataGap", {})
    n = [f"{t} have played {x['n']} since the data ends" for t, x in g.items() if x["n"]]
    h, v = p["h2h"], p["venue"]
    c = coverage(fx.competition, (fx.team1, fx.team2), True, h["since"], END) if h["since"] else {"status": "unchecked", "note": "no meetings in the data"}
    return {"id": f"{key}-opener", "template": "opener", "title": f"{fx.team1} v {fx.team2}, {fx.match_no}", "teams": [fx.team1, fx.team2], "date": fx.date,
            "venue": short_ground(fx.venue), "format": p["fixture"]["format"], "h2h": {k: h[k] for k in ("matches", "wins", "other", "since")},
            "last": h["last5"][0] if h["last5"] else None, "v": v if v.get("matched") and v.get("matches") else None, "slug": fx.slug,
            "cov": c["status"], "covNote": c["note"],
            "footer": {"sample": f"{h['matches']} meetings" + (f", {v['matches']} matches at the ground" if v.get("matches") else ""), "coverage": WORD[c["status"]],
                       **({"note": "; ".join(n) + ": results included, ground numbers may be out of date." if n else ""} if n else {})}}


def build(f):
    fx = FX[(FX.series == f.fixture_series) & (FX.date >= "2026-01-01")].sort_values(["date", "match_no"])
    ahead = fx[[(e or d) >= TODAY for d, e in zip(fx.date, fx.end_date)]]
    if not len(ahead):
        return None
    stars = STARS[STARS.series == f.star_series]
    if not len(stars):
        print("  no approved stars for", f.title)
        return None
    key, legs, held = f.key, [], []
    league = f.kind == "league"
    # Only players in the current official squad (leagues with a squad file). Approved stars outside it are dropped.
    sq, _ = current_squads(ahead.iloc[0].competition, f.fixture_series)
    if sq:
        inside = {pid for ids in sq.values() for pid in ids}
        out_of = stars[~stars.player_id.isin(inside)]
        held += [f"{name(r)} ({r.team}): not in the current squad" for r in out_of.itertuples()]
        stars = stars[stars.player_id.isin(inside)]
    for comp in dict.fromkeys(ahead.competition):
        nf = ahead[ahead.competition == comp].iloc[0]
        gender = nf.gender
        fmt = nf.format
        st = stars if league else stars[stars.format == fmt]
        comps = ALL_T20[gender] if league else [comp]
        k = f"{key}" if league else f"{key}-{fmt.lower()}"
        mus, h1 = matchups(st, comps, "T20" if fmt in ("T20", "T20I") else fmt, k, not league) if league or fmt != "T20I" else matchups(st, comps, "T20", k, True)
        held += h1
        forms = []
        for t in dict.fromkeys(st.team):
            got = []
            for r in st[st.team == t].itertuples():
                if league and (r.note.startswith("limited") or got):   # leagues: one lead card a team, never a flagged player
                    continue
                c, why = form(r, comps, fmt, f.key + "-" + k, not league)
                if c:
                    got.append(c)
                elif why:
                    held.append(why)
                if len(got) >= (1 if league else 3):
                    break
            if league and got:
                got[0]["lead"] = True
            forms += got
        op = opener(nf, k)
        p = pack(nf.slug)
        ms = []
        if p and not league:
            names = {name(r): r for r in st.itertuples()} | {r.scorecard: r for r in st.itertuples()}
            ms = [x for x in p["milestones"] if x["player"] in names]
            held += [f"{x['player']} {x['what']}: {x['why']}" for x in p.get("milestonesDropped", []) if x["player"] in names and x["why"].startswith("data gap")]
        msg = {"id": f"{k}-milestones", "template": "milestones", "title": f"{nf.team1} v {nf.team2}", "fixture": f"{f.title}, {fmt}s", "items": ms, "cov": "unchecked",
               "covNote": "official totals plus later matches in the data", "toVerify": True,
               "footer": {"sample": "official career totals + later matches in the data", "coverage": "official totals · to verify"}} if ms else None
        facts = []
        if p:
            keys = {name(r) for r in st.itertuples()} | {r.scorecard for r in st.itertuples()}      # packs may still hold scorecard names here
            facts = [x for x in p["facts"]["top"] if any(q in x["text"] for q in keys)]
        mf = [g["fact"] for g in mus if not g["flag"]]
        legs.append({"comp": comp, "label": f.title if league else f"{fmt}s", "format": fmt, "nextDate": nf.date, "team1": nf.team1, "team2": nf.team2,
                     "matchups": mus[:6], "best": best_of(mus, "T20" if fmt in ("T20", "T20I") else fmt), "forms": forms, "opener": op, "milestones": msg, "facts": (facts, mf)})
    nf = ahead.iloc[0]
    whole = ALLFX[ALLFX.series == f.fixture_series]
    left = whole[[(e or d) >= TODAY for d, e in zip(whole.date, whole.end_date)]]
    # The star matchup and star facts sit beside the NEXT fixture, so both players must be in those two squads
    # (fix, 8 Dec 2026: the BBL showed a Sixers v Stars pair for Renegades v Scorchers).
    pair = {nf.team1, nf.team2}
    star = next((g for leg in legs for g in leg["matchups"] if not g["flag"] and set(g["teams"]) <= pair), None)
    fx_names = {name(r) for r in stars.itertuples() if r.team in pair} | {r.scorecard for r in stars.itertuples() if r.team in pair}
    cards, seen = [], set()
    # 3 star facts: the next fixture's leg only; the star matchup's own line is the graphic, so it isn't repeated
    for leg in legs[:1]:
        pf = [x for x in leg["facts"][0] if any(q in x["text"] for q in fx_names)]
        mf = [g["fact"] for g in leg["matchups"] if not g["flag"] and set(g["teams"]) <= pair]
        for x in [*pf, *mf]:
            t = x["text"]
            if t in seen or (star and t == star["fact"]["text"]) or (star and star["bowler"] in t and star["batter"] in t):
                continue
            seen.add(t)
            cards.append({k: x.get(k) for k in ("text", "sample", "coverage", "coverage_note", "to_verify")})
    for leg in legs:
        leg.pop("facts")
        for g in [*leg["matchups"], *leg["best"]["cards"].values()]:
            g.pop("_n", None), g.pop("_p", None)
    return {"key": key, "fixtureSeries": f.fixture_series, "title": f.title, "kind": f.kind, "priority": int(f.priority), "gender": nf.gender, "comp": nf.competition, "start": whole.date.min(),
            "end": max((e or d) for d, e in zip(whole.date, whole.end_date)), "matches": int(len(left)), "confirmed": int(len(ahead)), "played": int(len(whole) - len(left)),
            "next": {"date": nf.date, "team1": nf.team1, "team2": nf.team2, "match": nf.match_no, "venue": short_ground(nf.venue), "slug": nf.slug,
                     "hasPack": bool((pack(nf.slug) or {}).get("published")), "competition": nf.competition},
            "teams": list(dict.fromkeys(stars.team)), "captains": [{"team": r.team, "player": name(r), "format": r.format} for r in stars.itertuples() if r.captain == "yes"],
            "star": star["id"] if star else None, "starGraphic": star, "facts": cards[:3], "legs": legs, "held": [h for h in dict.fromkeys(held) if " v " not in h.split(":")[0]], "heldMatchups": sum(" v " in h.split(":")[0] for h in dict.fromkeys(held)),
            "flagged": [f"{name(r)} ({r.team})" for r in stars.itertuples() if r.note.startswith("limited")]}


out = [s for f in FEAT.itertuples() if (s := build(f))]
(DATA / "series.json").write_text(json.dumps({"dataThrough": THROUGH, "series": out}, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
for s in out:
    print(f"  series {s['key']}: star {s['star']}, {sum(len(x['matchups']) for x in s['legs'])} matchups, {sum(len(x['forms']) for x in s['legs'])} form cards, "
          f"{sum(bool(x['opener']) for x in s['legs'])} openers, {sum(bool(x['milestones']) for x in s['legs'])} milestone cards, {len(s['facts'])} facts, {len(s['held'])} held back")
