"""
Refreshes data/career_totals.csv from each row's own source (Wikipedia infobox, raw page text).

A row moves forward only if ALL hold (otherwise the old row stays and the reason is printed):
- the infobox's own "as of" date is later than the row's as_of
- matches / runs / wickets never go down
- they are at least the old official figure plus what Cricsheet records after the old date (a missed edit fails this)
Old rows are kept in data/career_totals_history.csv.
"""
import csv
import re
import subprocess
import sys
import time
from datetime import date
from pathlib import Path
from urllib.parse import unquote

import pandas as pd

DATA = Path(__file__).resolve().parent
PAGES = DATA / "external" / "wiki_careers"
F = DATA / "career_totals.csv"
COL = {"Test": "test", "ODI": "odi", "T20I": "t20i"}
MON = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}


def page(url):
    t = url.split("/wiki/")[1]
    f = PAGES / (re.sub(r"[^A-Za-z0-9]+", "_", unquote(t)) + ".txt")
    if "--offline" not in sys.argv:
        tmp = f.with_suffix(".tmp")
        subprocess.run(["curl", "-sfL", "-A", "Mozilla/5.0 (compatible; research script)", "-o", str(tmp),
                        f"https://en.wikipedia.org/w/index.php?action=raw&title={t}"], check=True)
        tmp.replace(f)
        time.sleep(0.6)
    txt = f.read_text(encoding="utf-8")
    m = re.match(r"#REDIRECT\s*\[\[([^\]]+)\]\]", txt, flags=re.I)
    return page("https://en.wikipedia.org/wiki/" + m.group(1).replace(" ", "_")) if m else txt


def infobox(txt):
    f = {}
    for m in re.finditer(r"^\s*\|\s*([A-Za-z0-9 _/]+?)\s*=[ \t]*(.*)$", txt, flags=re.M):
        f.setdefault(m.group(1).lower(), re.sub(r"<!--.*?-->|<ref.*", "", m.group(2)).strip())
    return f


def num(s):
    m = re.match(r"^([\d,]+)", s or "")
    return int(m.group(1).replace(",", "")) if m else None


def as_of(f):
    s = f.get("date", "") + " " + f.get("year", "")
    m = re.search(r"(\d{1,2}) (\w+) (\d{4})", s)
    if m and m.group(2) in MON:
        return date(int(m.group(3)), MON[m.group(2)], int(m.group(1))).isoformat()
    m = re.search(r"(\d{4})[|-](\d{1,2})[|-](\d{1,2})", s)
    return date(*map(int, m.groups())).isoformat() if m else None


def main():
    PAGES.mkdir(parents=True, exist_ok=True)
    c = pd.read_csv(F)
    names = pd.read_parquet(DATA / "processed" / "players.parquet")
    ids = names.groupby("name").player_id.apply(list).to_dict()
    gap = pd.read_csv(DATA / "recent_results.csv", dtype={"end_date": str}).fillna("")
    have = set(pd.read_parquet(DATA / "processed" / "matches.parquet", columns=["match_id"]).match_id)
    if "gap_checked_to" not in c:
        c["gap_checked_to"] = ""
    c["gap_checked_to"] = c["gap_checked_to"].astype(object).fillna("")
    deliv, team_of = {}, {}
    for k in ("test", "odi", "t20i"):
        for g in ("m", "w"):
            team_of[f"{k}_{g}"] = pd.read_parquet(DATA / "processed" / f"deliveries_{k}_{g}.parquet", columns=["date", "batter_id", "bowler_id", "batting_team", "bowling_team"]).sort_values("date", kind="stable")
    hist, n = [], 0
    for i, r in c.iterrows():
        try:
            f = infobox(page(r.source_url))
        except Exception as e:
            print(f"  kept {r.player} {r.format}: page not read ({e})")
            continue
        col = next((k for k in range(1, 6) if re.search(rf"\b{COL[r.format]}s?\b", re.sub(r"[\[\]|]", " ", f.get(f"column{k}", "")).lower())), None)
        d = as_of(f)
        if col is None or not d:
            print(f"  kept {r.player} {r.format}: no column/date in infobox")
            continue
        if d <= r.as_of:
            continue
        new = {k: num(f.get(f"{k}{col}")) for k in ("matches", "runs", "wickets")}
        key = {"Test": "test", "ODI": "odi", "T20I": "t20i"}[r.format]
        add = {"matches": 0, "runs": 0, "wickets": 0}
        for pid in ids.get(r.player, []):
            for g in ("m", "w"):
                comp = f"{key}_{g}"
                if comp not in deliv:
                    deliv[comp] = pd.read_parquet(DATA / "processed" / f"deliveries_{comp}.parquet", columns=["match_id", "date", "batter_id", "bowler_id", "non_striker_id", "batter_runs", "is_bowler_wicket"])
                x = deliv[comp]
                x = x[(x.date > pd.Timestamp(r.as_of)) & (x.date <= pd.Timestamp(d))]
                add["matches"] += x[(x.batter_id == pid) | (x.bowler_id == pid) | (x.non_striker_id == pid)].match_id.nunique()
                add["runs"] += int(x[x.batter_id == pid].batter_runs.sum())
                add["wickets"] += int(x[x.bowler_id == pid].is_bowler_wicket.sum())
        bad = []
        for k in ("matches", "runs", "wickets"):
            if pd.notna(r[k]) and (new[k] is None or new[k] < int(r[k]) + add[k]):
                bad.append(f"{k} {new[k]} < {int(r[k])} + {add[k]} in the data")
        if bad:
            print(f"  kept {r.player} {r.format} ({r.as_of}): {'; '.join(bad)} (infobox {d})")
            continue
        # Fully accounted for across Cricsheet's gap: the infobox counts every match the team played since the data ends.
        # (An infobox date alone proves nothing: editors date the box without updating every format.)
        team = None
        for comp in (f"{key}_m", f"{key}_w"):
            for pid in ids.get(r.player, []):
                x = team_of[comp]
                y = x[(x.batter_id == pid) | (x.bowler_id == pid)]
                if len(y):
                    z = y.iloc[-1]
                    team, tcomp = (z.batting_team if z.batter_id == pid else z.bowling_team), comp
        g = gap[(gap.competition == tcomp) & ((gap.team1 == team) | (gap.team2 == team)) & ~gap.cricinfo_id.isin(have)] if team else gap.iloc[0:0]
        ends = [e or s for e, s in zip(g.end_date, g.date)]
        full = len(g) > 0 and max(ends) <= d and new["matches"] == int(r.matches) + add["matches"] + len(g)
        if len(g) and not full and d > min(g.date):
            print(f"  kept {r.player} {r.format} ({r.as_of}): infobox {d} but can't show it includes {team}'s {len(g)} matches since the data ends")
            continue
        hist.append({**r.to_dict(), "replaced_on": date.today().isoformat()})
        for k in ("matches", "runs", "wickets"):
            if pd.notna(r[k]):
                c.loc[i, k] = new[k]
        c.loc[i, "as_of"] = d
        c.loc[i, "gap_checked_to"] = max(ends) if full else ""
        n += 1
    for k in ("matches", "runs", "wickets"):
        c[k] = c[k].astype("Int64")
    c.to_csv(F, index=False)
    if hist:
        h = DATA / "career_totals_history.csv"
        new = not h.exists()
        with open(h, "a", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, list(hist[0]))
            if new:
                w.writeheader()
            w.writerows(hist)
    print(f"career_totals.csv: {n} of {len(c)} rows moved forward")


if __name__ == "__main__":
    main()
