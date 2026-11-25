"""
Unique stats engine: unusual, on-air-worthy facts for one fixture.

Rules (Aryan, 19 Nov 2026):
- Every fact is computed by a detector, then re-checked by an independent re-count; a mismatch drops the fact.
- Minimums: matchups 40+ balls, streaks 5+ (toss streaks too), venue facts 5+ matches at the ground.
- Bowling facts only for regular bowlers. Exact numbers: never rounded up or stretched.
- Ranked by rarity (score = -log10 of the chance of the fact under a simple base rate); records and milestones get a
  fixed score. Top 8, at most 2 per kind. Streaks and only/never claims carry "in Cricsheet data" and "to verify"
  until listed in data/verified_facts.csv.
"""
import hashlib
from math import log10

import pandas as pd

from .recent import gap, with_recent
from .data import DATA, bowler_types, coverage, gaps, player_names, poisson_tail, rnd, team_matches

MIN_MATCHUP_BALLS = 40
MIN_STREAK = 5
MIN_VENUE_MATCHES = 5
MIN_VENUE_INNINGS = 5
TOP_N, PER_KIND = 8, 2
DROP_ON_GAP = {"team streak", "toss streak", "chasing streak", "head to head", "venue record", "venue streak",
               "form streak", "six drought", "type drought", "never out", "milestone"}


# Streaks of results can use the scorecard supplement; everything else needs balls (or tosses) and is hidden on a data gap.
RESULT_KINDS = {"team streak", "head to head"}


class Facts:
    def __init__(self, fx, m, d, sq, venues, scope):
        self.fx, self.m, self.d, self.sq, self.venues = fx, m, d, sq, venues
        # Cricsheet coverage starts part-way through history, so every claim names the period it covers.
        self.scope = f"{scope} (data since {m.date.min().year})"
        self.mp = with_recent(m, fx.competition)      # results incl. data/recent_results.csv (never balls)
        self.nm = player_names()
        self.pro = "her" if fx.gender == "female" else "his"
        self.fmt_plural = {"in ODIs": "ODIs", "in T20Is": "T20Is", "in Tests": "Tests"}.get(scope, "matches")
        self.scope_note = scope
        self.out, self.dropped = [], []
        vf = DATA / "verified_facts.csv"
        self.verified = set(pd.read_csv(vf)["fact_id"]) if vf.exists() else set()

    # ------------------------------------------------------------------ #
    def add(self, kind, text, sample, score, recheck, verify=True, cov=None):
        """cov = (teams, pair, start): the teams whose missing matches could change this fact, whether only
        matches BETWEEN them matter (pair), and the first date of the fact's period."""
        fid = hashlib.sha1(f"{self.fx.slug}|{kind}|{text}".encode()).hexdigest()[:12]
        try:
            ok = bool(recheck())
        except Exception as e:  # a failing re-check is a dropped fact, never a shown one
            ok, text = False, f"{text} (re-check error: {e})"
        if not ok:
            self.dropped.append({"kind": kind, "text": text, "why": "re-check failed"})
            return
        teams, pair, start = cov if cov else ((self.fx.team1, self.fx.team2), False, self.m.date.min())
        # DATA GAP GUARD: matches played since the data ends could change this fact. Milestones are guarded in sections.py.
        if kind != "milestone":
            g = gap(self.fx.competition, teams, pair)
            if g["n"] and not (kind in RESULT_KINDS and not g["pending"]):
                self.dropped.append({"kind": kind, "text": text, "why": f"data gap: {g['n']} match{'es' if g['n'] != 1 else ''} since the data ends"})
                return
        # The period ends at these teams' last match in the data (not the data-through date).
        last = self.m[self.m.team1.isin(teams) | self.m.team2.isin(teams)].date.max()
        c = coverage(self.fx.competition, teams, pair, start, last)
        # A known gap inside an exact count (streak, drought, "not beaten since") makes it unreliable: drop it.
        # Records and matchup totals are kept but marked "may be incomplete".
        if c["status"] == "gap" and kind in DROP_ON_GAP:
            self.dropped.append({"kind": kind, "text": text, "why": f"coverage gap: {c['note']}"})
            return
        self.out.append({"id": fid, "kind": kind, "text": text, "sample": sample, "score": round(score, 2),
                         "scope": "in Cricsheet data", "to_verify": verify and fid not in self.verified,
                         "coverage": c["status"], "coverage_note": c["note"],
                         "period_from": f"{pd.Timestamp(start):%Y-%m-%d}"})

    def regular_bowlers(self, team):
        last = team_matches(self.m, team).tail(10 if self.fx.format != "Test" else 5).match_id
        b = self.d[self.d.match_id.isin(last) & (self.d.bowling_team == team)].groupby("bowler_id").is_legal.sum()
        return set(b[b >= (60 if self.fx.format != "Test" else 300)].index)

    # ------------------------------------------------------------------ #
    def matchup_facts(self):
        d, fx = self.d, self.fx
        rate = d.is_bowler_wicket.sum() / d.ball_faced.sum()       # bowler wickets per ball faced, this competition
        for bat_t, bowl_t in ((fx.team1, fx.team2), (fx.team2, fx.team1)):
            regs = self.regular_bowlers(bowl_t)
            mu = d[d.batter_id.isin(self.sq[bat_t]) & d.bowler_id.isin(set(self.sq[bowl_t]) & regs)]
            for (bi, wi), g in mu.groupby(["batter_id", "bowler_id"]):
                balls = int(g.ball_faced.sum())
                if balls < MIN_MATCHUP_BALLS:
                    continue
                outs = int(((g.is_bowler_wicket > 0) & (g.player_dismissed == g.batter)).sum())
                runs = int(g.batter_runs.sum())
                bat, bowl = self.nm[bi], self.nm[wi]

                def recount(bi=bi, wi=wi):
                    rows = d[(d.batter_id == bi) & (d.bowler_id == wi)]
                    return int(rows.ball_faced.sum()), int(sum(1 for r in rows.itertuples() if r.is_bowler_wicket and r.player_dismissed == r.batter))
                p_more = poisson_tail(outs, balls * rate)
                cov = ((bat_t, bowl_t), True, g.date.min())     # only matches between the two teams matter
                if outs >= 3 and p_more < 0.1:
                    self.add("bowler v batter", f"{bowl} has dismissed {bat} {outs} times {self.scope}, in {balls} balls.",
                             f"{balls} balls", -log10(p_more), lambda r=recount, o=outs, b=balls: r() == (b, o), cov=cov)
                if outs == 0:
                    p0 = (1 - rate) ** balls
                    if p0 < 0.1:
                        self.add("never out", f"{bowl} has never dismissed {bat} {self.scope}: {runs} runs off {balls} balls.",
                                 f"{balls} balls", -log10(p0), lambda r=recount, b=balls: r() == (b, 0), cov=cov)

    def streak_facts(self):
        fx, m = self.fx, self.m
        for t in (fx.team1, fx.team2):
            tm = team_matches(self.mp, t)
            res = ["W" if w == t else ("L" if isinstance(w, str) else "X") for w in tm.match_winner]
            for v, word in (("W", "won"), ("L", "lost")):
                n = _run(res, v)
                if n >= MIN_STREAK:
                    self.add("team streak", f"{t} have {word} their last {n} matches {self.scope}.", f"{len(tm)} matches",
                             n * log10(2), lambda t=t, v=v, n=n: _recheck_results(self.mp, t, v) == n,
                             cov=((t,), False, tm.date.iloc[-n]))
            tm = team_matches(m, t)                    # tosses: Cricsheet only
            toss = ["W" if x == t else "L" for x in tm.toss_winner]
            for v, word in (("W", "won"), ("L", "lost")):
                n = _run(toss, v)
                if n >= MIN_STREAK:
                    self.add("toss streak", f"{t} have {word} the toss in their last {n} matches {self.scope}.", f"{n} tosses",
                             n * log10(2), lambda t=t, v=v, n=n: _recheck_toss(self.m, t, v) == n,
                             cov=((t,), False, tm.date.iloc[-n]))
            ch, ch_dates = self.chases(t, dates=True)
            n = _run(ch, True)
            if n >= MIN_STREAK:
                self.add("chasing streak", f"{t} have won their last {n} completed chases {self.scope}.", f"{len(ch)} chases",
                         n * log10(2), lambda t=t, n=n: _run(self.chases(t), True) == n, cov=((t,), False, ch_dates[-n]))
        h = self.mp[self.mp[["team1", "team2"]].apply(frozenset, axis=1) == frozenset((fx.team1, fx.team2))]
        for t, o in ((fx.team1, fx.team2), (fx.team2, fx.team1)):
            res = ["W" if w == t else "N" for w in h.match_winner]
            n = _run(res, "N")
            if n >= MIN_STREAK:
                last_win = h[h.match_winner == t].date.max()
                since = f"since {last_win:%B %Y}" if pd.notna(last_win) else "in any of their meetings"
                self.add("head to head", f"{t} have not beaten {o} {self.scope} {since}: {n} matches without a win.",
                         f"{len(h)} meetings", n * log10(2), lambda t=t, n=n, h=h: sum(1 for _ in _tail_until(list(h.match_winner), t)) == n,
                         cov=((t, o), True, h.date.iloc[-n]))

    def chases(self, team, dates=False):
        m, d = self.m, self.d
        tm = team_matches(m, team)
        tm = tm[tm.outcome == "result"]
        second = d[d.innings == 2].drop_duplicates("match_id").set_index("match_id").batting_team
        out, when = [], []
        for r in tm.itertuples():
            if r.match_id in second.index and second[r.match_id] == team:
                out.append(r.match_winner == team)
                when.append(r.date)
        return (out, when) if dates else out

    def venue_facts(self):
        fx, m, d = self.fx, self.m, self.d
        if not self.venues:
            return
        vm = m[m.venue.isin(self.venues) & ~m.match_id.isin(gaps())]
        if len(vm) < MIN_VENUE_MATCHES:
            return
        ground = fx.venue
        for t in (fx.team1, fx.team2):
            tv = team_matches(vm, t)
            if len(tv) >= MIN_VENUE_MATCHES:
                won = int((tv.match_winner == t).sum())
                if won in (0, len(tv)):
                    word = "won all" if won else "not won any"
                    self.add("venue record", f"{t} have {word} of their {len(tv)} matches at {ground} {self.scope}.",
                             f"{len(tv)} matches", len(tv) * log10(2), lambda tv=tv, won=won, t=t: int(sum(1 for w in tv.match_winner if w == t)) == won,
                             cov=((t,), False, tv.date.min()))
        if fx.format != "Test":
            first = d[(d.innings == 1) & d.match_id.isin(vm.match_id)].drop_duplicates("match_id").set_index("match_id").batting_team
            seq = [r.match_winner == first.get(r.match_id) for r in vm[vm.outcome == "result"].itertuples()]
            n = _run(seq, False)
            if n >= MIN_STREAK:
                self.add("venue streak", f"The side batting second has won the last {n} completed matches at {ground} {self.scope}.",
                         f"{len(seq)} results here", n * log10(2), lambda n=n, seq=seq: all(not x for x in seq[-n:]) and (len(seq) == n or seq[-n - 1]),
                         cov=(tuple(set(vm.team1) | set(vm.team2)), False, vm[vm.outcome == "result"].date.iloc[-n]))
        # Player records at the ground: clearly better than overall, 5+ innings here
        vd = d[d.match_id.isin(vm.match_id)]
        for t in (fx.team1, fx.team2):
            for pid in self.sq[t]:
                here = vd[vd.batter_id == pid]
                inns = here.match_id.nunique()
                if inns < MIN_VENUE_INNINGS:
                    continue
                outs_here = int((vd.player_dismissed == self.nm[pid]).sum())
                allb = d[d.batter_id == pid]
                outs_all = int((d.player_dismissed == self.nm[pid]).sum())
                if not outs_here or not outs_all:
                    continue
                avg_h, avg_a = here.batter_runs.sum() / outs_here, allb.batter_runs.sum() / outs_all
                n_all, since = allb.match_id.nunique(), allb.date.min().year
                # Both averages come from the data, so the comparison is labelled with its period, never "overall".
                if avg_h >= 1.5 * avg_a and avg_h >= 40:
                    self.add("player at venue", f"{self.nm[pid]} averages {avg_h:.2f} at {ground} ({inns} innings), against {avg_a:.2f} in all {self.fmt_plural} in the data since {since} ({n_all} innings).",
                             f"{inns} innings here", 1.0 + min(1.5, avg_h / avg_a - 1.5), lambda pid=pid, a=avg_h: abs(vd[vd.batter_id == pid].batter_runs.sum() / int((vd.player_dismissed == self.nm[pid]).sum()) - a) < 1e-9,
                             verify=False, cov=((t,), False, allb.date.min()))

    def form_facts(self):
        fx, d = self.fx, self.d
        inns = d.groupby(["batter_id", "match_id"], sort=False).agg(runs=("batter_runs", "sum"), date=("date", "first")).reset_index().sort_values("date")
        rate50 = (inns.runs >= 50).mean()
        for t in (fx.team1, fx.team2):
            for pid in self.sq[t]:
                pi = inns[inns.batter_id == pid]
                s = list(pi.runs >= 50)
                n = _run(s, True)
                if n >= MIN_STREAK:
                    self.add("form streak", f"{self.nm[pid]} has scored 50 or more in each of {self.pro} last {n} innings {self.scope}.",
                             f"{len(s)} innings", -log10(rate50 ** n), lambda pid=pid, n=n: (d[d.batter_id == pid].groupby("match_id").batter_runs.sum().reindex(inns[inns.batter_id == pid].match_id).tail(n) >= 50).all(),
                             cov=((t,), False, pi.date.iloc[-n]))

    def drought_facts(self):
        fx, d = self.fx, self.d
        legal = d[d.ball_faced]
        six_rate = legal.is_six.mean()
        for t in (fx.team1, fx.team2):
            for pid in set(self.sq[t]) & self.regular_bowlers(t):
                b = legal[legal.bowler_id == pid]
                if len(b) < 300:
                    continue
                sixes = b.is_six.to_numpy().nonzero()[0]
                since = len(b) - 1 - sixes[-1] if len(sixes) else len(b)
                p = (1 - six_rate) ** since
                if p < 0.05:
                    self.add("six drought", f"{self.nm[pid]} has bowled {since} balls in a row without conceding a six {self.scope}.",
                             f"{len(b)} balls bowled", -log10(p), lambda b=b, since=since: (not b.is_six.tail(since).any()) and (since == len(b) or b.is_six.iloc[-since - 1]),
                             cov=((t,), False, b.date.iloc[-since]))
        bt = bowler_types()
        typ = legal.bowler_id.map(bt)
        for kind in ("pace", "spin"):
            x = legal[typ == kind]
            r = ((x.is_bowler_wicket > 0) & (x.player_dismissed == x.batter)).sum() / max(1, len(x))
            for t in (fx.team1, fx.team2):
                for pid in self.sq[t]:
                    b = x[x.batter_id == pid]
                    if len(b) < 100:
                        continue
                    out_idx = ((b.is_bowler_wicket > 0) & (b.player_dismissed == b.batter)).to_numpy().nonzero()[0]
                    since = len(b) - 1 - out_idx[-1] if len(out_idx) else len(b)
                    p = (1 - r) ** since
                    if p < 0.05:
                        runs = int(b.batter_runs.tail(since).sum())
                        self.add("type drought", f"{self.nm[pid]} has faced {since} balls of {kind} in a row without being out to it, scoring {runs} {self.scope}.",
                                 f"{len(b)} balls v {kind} (known types only)", -log10(p),
                                 lambda b=b, since=since: not ((b.is_bowler_wicket > 0) & (b.player_dismissed == b.batter)).tail(since).any(),
                                 cov=((t,), False, b.date.iloc[-since]))

    def record_facts(self):
        fx, m, d = self.fx, self.m, self.d
        h = m[(m[["team1", "team2"]].apply(frozenset, axis=1) == frozenset((fx.team1, fx.team2))) & ~m.match_id.isin(gaps())]
        if len(h) < 3:
            return
        hd = d[d.match_id.isin(h.match_id)]
        pair = ((fx.team1, fx.team2), True, h.date.min())
        inn = hd.groupby(["match_id", "innings"]).agg(runs=("total_runs", "sum"), w=("is_wicket", "sum"), team=("batting_team", "first")).reset_index()
        top = inn.loc[inn.runs.idxmax()]
        yr = h.set_index("match_id").loc[top.match_id, "date"].year
        self.add("fixture record", f"The highest total in {fx.team1} v {fx.team2} matches {self.scope} is {int(top.runs)}/{int(top.w)} by {top.team} ({yr}).",
                 f"{len(h)} meetings", 1.0, lambda v=int(top.runs): int(hd.groupby(["match_id", "innings"]).total_runs.sum().max()) == v, verify=True, cov=pair)
        sc = hd.groupby(["match_id", "batter_id"]).agg(runs=("batter_runs", "sum"), balls=("ball_faced", "sum")).reset_index()
        bs = sc.loc[sc.runs.idxmax()]
        yr = h.set_index("match_id").loc[bs.match_id, "date"].year
        self.add("fixture record", f"The highest individual score in {fx.team1} v {fx.team2} matches {self.scope} is {int(bs.runs)} off {int(bs.balls)} by {self.nm[bs.batter_id]} ({yr}).",
                 f"{len(h)} meetings", 1.0, lambda v=int(bs.runs): int(hd.groupby(["match_id", "batter_id"]).batter_runs.sum().max()) == v, verify=True, cov=pair)
        if fx.format != "Test":
            fig = hd.groupby(["match_id", "bowler_id"]).agg(w=("is_bowler_wicket", "sum"), r=("bowler_runs", "sum")).reset_index().sort_values(["w", "r"], ascending=[False, True]).iloc[0]
            yr = h.set_index("match_id").loc[fig.match_id, "date"].year
            self.add("fixture record", f"The best bowling in {fx.team1} v {fx.team2} matches {self.scope} is {int(fig.w)}-{int(fig.r)} by {self.nm[fig.bowler_id]} ({yr}).",
                     f"{len(h)} meetings", 0.9, lambda w=int(fig.w): int(hd.groupby(["match_id", "bowler_id"]).is_bowler_wicket.sum().max()) == w, verify=True, cov=pair)

    def milestone_facts(self, ms):
        # Milestones come only from official career totals (sections.milestones).
        for x in ms[:3]:
            unit = x["unit"] if x["needs"] != 1 else x["unit"].rstrip("s")
            self.add("milestone", f"{x['player']} needs {x['needs']} {unit} for {x['what']}.",
                     f"{x['now']:,} now: {x['basis']}", 1.3, lambda x=x: x["needs"] > 0,
                     cov=((x["team"],), False, x["as_of"]))   # only matches after the official as-of date come from the data

    # ------------------------------------------------------------------ #
    def run(self, ms):
        for f in (self.matchup_facts, self.streak_facts, self.venue_facts, self.form_facts, self.drought_facts, self.record_facts):
            f()
        self.milestone_facts(ms)
        ranked, per = [], {}
        for f in sorted(self.out, key=lambda x: -x["score"]):
            if per.get(f["kind"], 0) >= PER_KIND:
                continue
            per[f["kind"]] = per.get(f["kind"], 0) + 1
            ranked.append(f)
        return {"top": ranked[:TOP_N], "all_count": len(self.out), "dropped": self.dropped}


# --------------------------------------------------------------------------- #
# Independent re-checks (plain loops over the match table, not the detector's code path)
def _run(seq, value):
    n = 0
    for x in reversed(list(seq)):
        if x != value:
            break
        n += 1
    return n


def _recheck_results(m, team, v):
    n = 0
    for r in m.sort_values(["date", "match_id"]).iloc[::-1].itertuples():
        if team not in (r.team1, r.team2):
            continue
        won = r.match_winner == team
        lost = isinstance(r.match_winner, str) and not won
        if (v == "W" and won) or (v == "L" and lost):
            n += 1
        else:
            break
    return n


def _recheck_toss(m, team, v):
    n = 0
    for r in m.sort_values(["date", "match_id"]).iloc[::-1].itertuples():
        if team not in (r.team1, r.team2):
            continue
        if (r.toss_winner == team) == (v == "W"):
            n += 1
        else:
            break
    return n


def _tail_until(winners, team):
    for w in reversed(winners):
        if w == team:
            return
        yield w
