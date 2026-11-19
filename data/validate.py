"""
Checks that the processed data matches real scorecards.

    python validate.py              (refresh.py runs this after pipeline.py)

1. Automatic cross-checks over EVERY limited-overs match (fails the refresh on a new mismatch):
   - target: when there was no D/L, the chase target = first-innings total + 1
   - margins: "won by N runs" = innings 1 total - innings 2 total (no D/L)
   - chases: "won by N wickets" = the chasing side reached the target, with 10 - N... wickets down
2. Three full scorecards to check by hand on ESPNcricinfo (CHECK_MATCHES below).
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from competitions import COMPETITIONS  # noqa: E402

P = ROOT / "processed"

# Scorecards Aryan checks by hand on ESPNcricinfo (agreed 19 Nov 2026).
# The ESPNcricinfo match id is the Cricsheet id: espncricinfo.com/ci/engine/match/<id>.html
CHECK_MATCHES = [
    (1539436, "Sample match: New Zealand v India, 5th T20I, Hamilton, 1 Nov 2026"),
    (1535465, "IPL 2026 final: Gujarat Titans v Royal Challengers Bengaluru, 31 May 2026"),
    (1525661, "Men's Test: South Africa v Australia, 3rd Test, Cape Town, Oct 2026 (four innings)"),
]

# Reviewed source gaps: matches where Cricsheet's ball data disagrees with its own result
# (source_gaps_reviewed.csv). Our rules never change a team total, so these come from the source.
# Every mismatch (reviewed or new) is written to processed/source_gaps.csv; export scripts leave
# those matches out of team-total and result stats.
REVIEWED = pd.read_csv(ROOT / "source_gaps_reviewed.csv")
KNOWN = set(zip(REVIEWED["match_id"], REVIEWED["check"]))
MAX_NEW = 10   # more new mismatches than this in one refresh points to a pipeline bug: stop


def load_all():
    m = pd.read_parquet(P / "matches.parquet")
    cols = ["match_id", "innings", "over", "delivery_in_over", "batting_team", "bowling_team", "batter",
            "non_striker", "bowler", "batter_runs", "bowler_runs", "total_runs", "runs_off_bat", "extras",
            "wides", "noballs", "byes", "legbyes", "penalty", "is_legal", "ball_faced", "is_wicket",
            "is_bowler_wicket", "is_four", "is_six", "wicket_type", "player_dismissed", "other_wicket_type",
            "other_player_dismissed", "fielder_1", "balls_per_over"]
    d = pd.concat((pd.read_parquet(P / f"deliveries_{c['key']}.parquet", columns=cols) for c in COMPETITIONS),
                  ignore_index=True)
    return m, d


# --------------------------------------------------------------------------- #
# 1. Automatic cross-checks
# --------------------------------------------------------------------------- #
def cross_checks(m, d):
    lo = m[m["format"] != "Test"].set_index("match_id")
    inn = d[d["match_id"].isin(lo.index) & d["innings"].isin([1, 2])]
    tot = inn.groupby(["match_id", "innings"]).agg(runs=("total_runs", "sum"), wkts=("is_wicket", "sum")).unstack()
    tot.columns = [f"{a}{b}" for a, b in tot.columns]
    x = lo.join(tot, how="inner")
    plain = (x["dl_method"] == "") & x["runs1"].notna()
    # Rain-reduced chases often have a revised target with no method recorded by Cricsheet,
    # so the target check runs only on full-length chases.
    full = x["target_overs"] * x["balls_per_over"] >= x["overs"] * x["balls_per_over"]
    reduced_no_method = int((plain & x["target_runs"].notna() & ~full).sum())

    problems = []
    t = x[plain & full & x["target_runs"].notna() & (x["target_runs"] != x["runs1"] + 1)]
    problems += [(i, "target", f"target {r.target_runs:.0f} vs innings-1 total {r.runs1:.0f} + 1") for i, r in t.iterrows()]

    w = x[plain & x["winner_runs"].notna() & x["runs2"].notna()]
    w = w[w["winner_runs"] != w["runs1"] - w["runs2"]]
    problems += [(i, "margin_runs", f"won by {r.winner_runs:.0f} runs vs {r.runs1:.0f} - {r.runs2:.0f}") for i, r in w.iterrows()]

    c = x[x["winner_wickets"].notna() & x["runs2"].notna() & x["target_runs"].notna()]
    c = c[(c["runs2"] < c["target_runs"]) | (c["wkts2"] != 10 - c["winner_wickets"])]
    problems += [(i, "margin_wkts", f"won by {r.winner_wickets:.0f} wkts: {r.runs2:.0f}/{r.wkts2:.0f} chasing {r.target_runs:.0f}")
                 for i, r in c.iterrows()]

    new = [p for p in problems if (p[0], p[1]) not in KNOWN]
    print(f"Cross-checks on {len(x):,} limited-overs matches: targets {(plain & full).sum():,} "
          f"(full-length chases, no D/L), run margins {x['winner_runs'].notna().sum():,}, "
          f"wicket margins {x['winner_wickets'].notna().sum():,}")
    print(f"  note: {reduced_no_method} reduced-overs chases have no D/L method recorded; target not checked")
    for i, kind, msg in new[:40]:
        print(f"  NEW MISMATCH {i} [{lo.loc[i, 'comp']}] {lo.loc[i, 'team1']} v {lo.loc[i, 'team2']} "
              f"{lo.loc[i, 'date']:%Y-%m-%d}: {kind}: {msg}")
    print(f"  {len(problems) - len(new)} reviewed source gaps, {len(new)} new (not yet reviewed)")
    pd.DataFrame([{"match_id": i, "comp": lo.loc[i, "comp"], "check": k, "detail": msg,
                   "reviewed": (i, k) in KNOWN} for i, k, msg in problems]).to_csv(P / "source_gaps.csv", index=False)
    return problems, new


# --------------------------------------------------------------------------- #
# 2. Scorecards
# --------------------------------------------------------------------------- #
def overs(balls, bpo):
    return f"{balls // bpo}" + (f".{balls % bpo}" if balls % bpo else "")


def how_out(row):
    wt, f, b = row["wicket_type"], row["fielder_1"], row["bowler"]
    if wt == "caught":
        return f"c & b {b}" if f == b else f"c {f} b {b}"
    if wt == "caught and bowled":
        return f"c & b {b}"
    if wt == "bowled":
        return f"b {b}"
    if wt == "lbw":
        return f"lbw b {b}"
    if wt == "stumped":
        return f"st {f} b {b}"
    if wt == "hit wicket":
        return f"hit wicket b {b}"
    if wt == "run out":
        return f"run out ({f})" if isinstance(f, str) else "run out"
    return wt


def scorecard(match_id, label, m, d):
    info = m.set_index("match_id").loc[match_id]
    md = d[d["match_id"] == match_id]
    bpo = int(info["balls_per_over"])
    res = info["winner"] if isinstance(info["winner"], str) else info["outcome"]
    margin = (f" by {info['winner_runs']:.0f} runs" if pd.notna(info["winner_runs"])
              else f" by {info['winner_wickets']:.0f} wickets" if pd.notna(info["winner_wickets"]) else "")
    print("\n" + "=" * 78)
    print(label)
    print(f"{info['team1']} v {info['team2']}, {info['venue']}, {info['date']:%d %b %Y}   "
          f"https://www.espncricinfo.com/ci/engine/match/{match_id}.html")
    print(f"Result: {res}{margin}{' (' + info['dl_method'] + ')' if info['dl_method'] else ''}   "
          f"Toss: {info['toss_winner']} ({info['toss_decision']})   POM: {info['player_of_match']}")
    for i, g in md.groupby("innings"):
        print(f"\n  Innings {i}: {g['batting_team'].iloc[0]}")
        # Dismissals (striker or non-striker), with how out.
        outs = {}
        for _, r in g[g["wicket_type"].notna()].iterrows():
            outs[r["player_dismissed"]] = how_out(r)
        for _, r in g[g["other_wicket_type"].notna()].iterrows():
            outs[r["other_player_dismissed"]] = r["other_wicket_type"]
        order = list(dict.fromkeys(x for pair in zip(g["batter"], g["non_striker"]) for x in pair))
        print(f"    {'Batter':<24}{'':<34}{'R':>4}{'B':>5}{'4s':>4}{'6s':>4}{'SR':>8}")
        for name in order:
            b = g[g["batter"] == name]
            r, balls = int(b["batter_runs"].sum()), int(b["ball_faced"].sum())
            sr = f"{100 * r / balls:.2f}" if balls else "-"
            print(f"    {name:<24}{outs.get(name, 'not out')[:33]:<34}{r:>4}{balls:>5}"
                  f"{int(b['is_four'].sum()):>4}{int(b['is_six'].sum()):>4}{sr:>8}")
        ex = g[["byes", "legbyes", "wides", "noballs", "penalty"]].sum()
        print(f"    Extras {int(g['extras'].sum())} (b {ex.byes}, lb {ex.legbyes}, w {ex.wides}, nb {ex.noballs}, p {ex.penalty})")
        legal = int(g["is_legal"].sum())
        print(f"    TOTAL {int(g['total_runs'].sum())}/{int(g['is_wicket'].sum())} ({overs(legal, bpo)} overs)")
        # Fall of wickets
        g = g.assign(score=g["total_runs"].cumsum(), lb=g["is_legal"].cumsum())
        fow = [f"{int(r.score)}-{k} ({r.player_dismissed}, {overs(int(r.lb), bpo)} ov)"
               for k, r in enumerate(g[g["is_wicket"] > 0].itertuples(), 1)]
        print("    FoW: " + "; ".join(fow))
        print(f"    {'Bowler':<24}{'O':>6}{'M':>4}{'R':>5}{'W':>4}{'Econ':>7}{'wd':>4}{'nb':>4}")
        for name in dict.fromkeys(g["bowler"]):
            b = g[g["bowler"] == name]
            lb = int(b["is_legal"].sum())
            per_over = b.groupby("over").agg(r=("bowler_runs", "sum"), l=("is_legal", "sum"))
            maidens = int(((per_over["r"] == 0) & (per_over["l"] >= bpo)).sum())
            runs = int(b["bowler_runs"].sum())
            print(f"    {name:<24}{overs(lb, bpo):>6}{maidens:>4}{runs:>5}{int(b['is_bowler_wicket'].sum()):>4}"
                  f"{6 * runs / lb if lb else 0:>7.2f}{int((b['wides'] > 0).sum()):>4}{int((b['noballs'] > 0).sum()):>4}")


def main():
    m, d = load_all()
    problems, new = cross_checks(m, d)
    for mid, label in CHECK_MATCHES:
        if mid in set(m["match_id"]):
            scorecard(mid, label, m, d)
        else:
            print(f"\n(check match {mid} not in the data: {label})")
    bad_checks = {p[0] for p in problems} & {c[0] for c in CHECK_MATCHES}
    if bad_checks:
        raise SystemExit(f"\nSTOP: check match(es) {sorted(bad_checks)} disagree with their own result.")
    if len(new) > MAX_NEW:
        raise SystemExit(f"\nSTOP: {len(new)} new mismatches at once (limit {MAX_NEW}): likely a pipeline bug.")
    if new:
        print(f"\nNEEDS REVIEW: {len(new)} new source gap(s) above. They are flagged in processed/source_gaps.csv "
              f"and left out of team-total stats; add them to source_gaps_reviewed.csv once checked.")


if __name__ == "__main__":
    main()
