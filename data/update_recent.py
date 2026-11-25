"""
Builds data/recent_results.csv: official matches played since Cricsheet's data ends, from Wikipedia's raw page text
(public; ESPNcricinfo is never fetched, only its scorecard id/link is read from the Wikipedia page).

    data\\.venv\\Scripts\\python -I data/update_recent.py            fetch pages, parse, write
    data\\.venv\\Scripts\\python -I data/update_recent.py --offline  parse the saved pages only

- key = the Cricinfo match id in the page's scorecard link (Cricsheet uses the same ids, so dedupe is exact)
- Wikipedia prints the leading batter and bowler of each innings only. Other players' scores are left blank, never guessed.
- checks: (1) the margin agrees with the innings totals; (2) internationals agree with the season page's results table.
  A row failing a check is written with check = the reason and is NOT used by packs.recent.
- a match whose last day has not passed, or with no result printed, is skipped.
"""
import csv
import re
import subprocess
import sys
import time
from datetime import date, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent
PAGES = DATA / "external" / "wiki_recent"
OUT = DATA / "recent_results.csv"
SINCE = "2026-11-02"
Y = "2026–27"
SEASON = f"International cricket in {Y}"
# page title -> (competition for single-innings / two-innings matches is read from section headings; league = fixed)
INTL = [f"Indian cricket team in New Zealand in {Y}", f"English cricket team in Australia in {Y}",
        f"Bangladeshi cricket team in South Africa in {Y}", f"Sri Lankan cricket team in Pakistan in {Y}",
        f"West Indian cricket team in Bangladesh in {Y}", f"Zimbabwean cricket team against Afghanistan in the UAE in {Y}",
        "2026 United Arab Emirates Tri-Nation Series", "2026 Women's Emerging Nations Trophy"]
LEAGUE = {"2026 International League T20": "ilt20", f"{Y} Women's Big Bash League season": "wbbl"}
CODE = {"NZ": "New Zealand", "IND": "India", "ENG": "England", "AUS": "Australia", "SA": "South Africa", "BAN": "Bangladesh",
        "PAK": "Pakistan", "SL": "Sri Lanka", "SRI": "Sri Lanka", "WIN": "West Indies", "WI": "West Indies", "ZIM": "Zimbabwe",
        "AFG": "Afghanistan", "IRE": "Ireland", "SCO": "Scotland", "NED": "Netherlands", "UAE": "United Arab Emirates",
        "OMA": "Oman", "OMN": "Oman", "PNG": "Papua New Guinea", "THA": "Thailand", "NEP": "Nepal", "NAM": "Namibia"}
MON = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}
FIELDS = ["date", "end_date", "format", "gender", "competition", "team1", "team2", "venue", "city", "match_no", "result", "winner",
          "margin", "innings", "batters", "bowlers", "toss", "cricinfo_id", "source_url", "retrieved", "check"]


def title_url(t):
    from urllib.parse import quote
    return "https://en.wikipedia.org/wiki/" + quote(t.replace(" ", "_"), safe="_'()")


def fetch(t):
    from urllib.parse import quote
    f = PAGES / (re.sub(r"[^A-Za-z0-9]+", "_", t) + ".txt")
    if "--offline" not in sys.argv:
        tmp = f.with_suffix(".tmp")
        subprocess.run(["curl", "-sfL", "-A", "Mozilla/5.0 (compatible; research script)", "-o", str(tmp),
                        f"https://en.wikipedia.org/w/index.php?action=raw&title={quote(t.replace(' ', '_'))}"], check=True)
        tmp.replace(f)
        time.sleep(1)
    return f.read_text(encoding="utf-8")


def plain(s):
    s = re.sub(r"<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->", "", s or "", flags=re.S)
    s = re.sub(r"\[\[[^|\]]*\|\*\]\]", "*", s)
    s = re.sub(r"\[\[Declaration[^\]]*\]\]", "d", s)
    s = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", s)
    s = re.sub(r"\[https?://\S+ ([^\]]*)\]", r"\1", s)
    s = s.replace("&nbsp;", " ")
    return re.sub(r"\s+", " ", re.sub(r"'''?|<[^>]+>", "", s)).strip()


def team(s):
    m = re.search(r"\{\{\s*crw?(?:-rt)?\s*\|\s*([A-Z]+)", s)
    if m:
        return CODE[m.group(1)]
    if re.search(r"\{\{flag", s):
        return None                                   # A teams and the like: out of scope
    return re.sub(r"\s*\(H\)$", "", plain(s))


def dates(s):
    s = plain(s).replace("–", "-")
    m = re.match(r"(\d+)(?: (\w+))?(?: (\d{4}))?\s*-\s*(\d+) (\w+) (\d{4})", s)
    if m:
        d1, m1, y1, d2, m2, y2 = m.groups()
        return date(int(y1 or y2), MON[m1 or m2], int(d1)), date(int(y2), MON[m2], int(d2))
    m = re.match(r"(\d+) (\w+) (\d{4})", s)
    if not m:
        return None
    d = date(int(m.group(3)), MON[m.group(2)], int(m.group(1)))
    return d, d


def score(s):
    s = plain(s)
    m = re.match(r"(\d+)(?:/(\d+))?\s*(d?)", s)
    if not m:
        return None
    a, b = int(m.group(1)), m.group(2)
    if b is None:
        runs, w = a, 10
    else:
        b = int(b)
        runs, w = (b, a) if a <= 10 and b > 10 else (a, b)   # Australian pages print wickets/runs
    ov = re.search(r"\(([\d.]+) overs?\)", s)
    return {"runs": runs, "w": w, "d": bool(m.group(3)), "ov": ov.group(1) if ov else ""}


def templates(txt):
    """(section heading path, fields) for every cricket match template."""
    heads = [(m.start(), len(m.group(1)), plain(m.group(2))) for m in re.finditer(r"^(=+)\s*(.*?)\s*\1\s*$", txt, flags=re.M)]
    for m in re.finditer(r"\{\{\s*(Single|Two)-innings cricket match", txt, flags=re.I):
        i, depth = m.start(), 0
        for k in range(i, len(txt) - 1):
            if txt[k:k + 2] == "{{":
                depth += 1
            elif txt[k:k + 2] == "}}":
                depth -= 1
                if depth == 0:
                    break
        body = txt[i:k]
        f = {}
        for p in re.finditer(r"^\|\s*([\w-]+)\s*=\s*(.*?)(?=^\|\s*[\w-]+\s*=|\Z)", body, flags=re.M | re.S):
            f[p.group(1)] = p.group(2).strip()
        path = []
        for pos, lv, h in heads:
            if pos > i:
                break
            path = [x for x in path if x[0] < lv] + [(lv, h)]
        yield m.group(1).lower(), [h for _, h in path], f


def season_results(txt):
    """{cricinfo id: 'result text'} from the season page's tables (second, separately edited page)."""
    out = {}
    for line in txt.split("\n"):
        m = re.search(r"/match/(\d+)\.html", line)
        if m and line.startswith("|"):
            res = line.split("||")[-1]
            res = re.sub(r"\{\{crw?(?:-rt)?\|([A-Z]+)\}\}", lambda x: CODE.get(x.group(1), x.group(1)), res)
            out[m.group(1)] = plain(res)
    return out


def main():
    PAGES.mkdir(parents=True, exist_ok=True)
    season = season_results(fetch(SEASON))
    rows, today = [], date.today()
    for t in INTL + list(LEAGUE):
        txt = fetch(t)
        for kind, path, f in templates(txt):
            dd = dates(f.get("date", ""))
            if not dd or dd[1].isoformat() < SINCE or dd[1] > today:
                continue
            res = plain(f.get("result", ""))
            ida = re.search(r"/match/(\d+)\.html", f.get("report", ""))
            t1, t2 = team(f.get("team1", "")), team(f.get("team2", ""))
            heads = " ".join(path).lower()
            if not res or not ida or not t1 or not t2 or "unofficial" in heads or "tour match" in heads or "warm-up" in heads or "warm up" in heads:
                continue
            cid = ida.group(1)
            if t in LEAGUE:
                comp, fmt, gender = LEAGUE[t], "T20", "female" if LEAGUE[t] == "wbbl" else "male"
            else:
                gender = "female" if "Women" in t else "male"
                if kind == "two":
                    fmt = "Test"
                elif gender == "female":
                    fmt = "T20I"
                elif "t20i" in heads or "twenty20" in heads:
                    fmt = "T20I"
                elif "odi" in heads or "Tri-Nation" in t:
                    fmt = "ODI"
                else:
                    print("  SKIP, format not clear:", t, path, res)
                    continue
                comp = f"{fmt.lower()}_{'w' if gender == 'female' else 'm'}"
            inns = []
            if kind == "single":
                for n, side in ((1, t1), (2, t2)):
                    inns.append((side, f.get(f"score{n}", ""), f.get(f"runs{n}", ""), f.get(f"wickets{n}", "")))
            else:
                for k in (1, 2):
                    for n, side in ((1, t1), (2, t2)):
                        inns.append((side, f.get(f"score-team{n}-inns{k}", ""), f.get(f"runs-team{n}-inns{k}", ""), f.get(f"wickets-team{n}-inns{k}", "")))
            sc = [(side, score(a), plain(b), plain(c)) for side, a, b, c in inns]
            sc = [x for x in sc if x[1]]
            win = re.match(r"(.+?) won (?:by|the|in)\b", res)
            winner = win.group(1).strip() if win else ""
            margin = re.search(r"by (an innings and \d+ runs|\d+ (?:runs?|wickets?))", res)
            chk = []
            fix = {"United Arab Emitates": "United Arab Emirates"}   # reviewed typo on the source page (25 Nov 2026)
            if winner in fix:
                res, winner = res.replace(winner, fix[winner]), fix[winner]
            if winner and winner not in (t1, t2):
                chk.append(f"winner {winner!r} is not one of the teams")
            dls = "dls" in res.lower() or "duckworth" in res.lower()
            mg = re.match(r"(\d+) (run|wicket)", margin.group(1)) if margin else None
            if winner and mg and sc and not dls:
                n, unit = int(mg.group(1)), mg.group(2)
                tot = {}
                for side, s, _, _ in sc:
                    tot[side] = tot.get(side, 0) + s["runs"]
                if unit == "run" and len(tot) == 2 and abs(tot[t1] - tot[t2]) != n:
                    chk.append(f"margin {n} runs but totals differ by {abs(tot[t1] - tot[t2])}")
                if unit == "wicket":
                    last = [s for side, s, _, _ in sc if side == winner][-1]
                    if 10 - last["w"] != n:
                        chk.append(f"margin {n} wickets but {last['w']} down")
            if t not in LEAGUE:
                other = season.get(cid)
                if not other:
                    chk.append("not in the season page's table")
                else:
                    a = re.search(r"\d+ (?:runs?|wickets?)|drawn|No result|tied", other, flags=re.I)
                    b = re.search(r"\d+ (?:runs?|wickets?)|drawn|No result|tied|abandoned", res, flags=re.I)
                    if not a or not b or a.group(0).lower() != b.group(0).lower() or (winner and winner not in other):
                        chk.append(f"season page says {other!r}")
            venue = plain(f.get("venue", ""))
            vp = venue.split(", ")
            rnd = plain(f.get("round", "")) or (path[-1] if path else "")
            rnd = re.sub(r"\{\{anchor\|[^}]*\}\}\s*", "", rnd)
            rows.append({
                "date": dd[0].isoformat(), "end_date": dd[1].isoformat() if dd[1] != dd[0] else "", "format": fmt, "gender": gender, "competition": comp,
                "team1": t1, "team2": t2, "venue": ", ".join(vp[:-1]) or venue, "city": vp[-1] if len(vp) > 1 else "", "match_no": rnd,
                "result": re.sub(r"\s*\(.*?method.*?\)", " (DLS)", res), "winner": winner, "margin": margin.group(1) if margin else "",
                "innings": "; ".join(f"{side} {s['runs']}" + (f"/{s['w']}" if s["w"] < 10 else "") + ("d" if s["d"] else "") + (f" ({s['ov']})" if s["ov"] else "") for side, s, _, _ in sc),
                "batters": "; ".join(b for _, _, b, _ in sc if b), "bowlers": "; ".join(c for _, _, _, c in sc if c),
                "toss": plain(f.get("toss", "")), "cricinfo_id": cid, "source_url": title_url(t), "retrieved": today.isoformat(), "check": "; ".join(chk)})
    ids = [r["cricinfo_id"] for r in rows]
    assert len(ids) == len(set(ids)), "duplicate match ids"
    rows.sort(key=lambda r: (r["date"], r["cricinfo_id"]))
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"recent_results.csv: {len(rows)} matches, {sum(bool(r['check']) for r in rows)} failing a check")
    # every result on the season page in the window that we did NOT get a scorecard for
    missing = [i for i in season if i not in ids and season[i]]
    print("season-page results without a row (older matches included):", len(missing))


if __name__ == "__main__":
    main()
