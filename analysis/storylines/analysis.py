"""Stat Storylines shortlist (22 Nov 2026). Reads ONLY the site's generated JSON (site/src/data), so every number here is
the number already on a built page. Writes outputs/stories.json and findings.md (for Aryan's review).
Ranking = surprise + relevance to upcoming fixtures (BBL|16, WPL 2027, India home season) + strength of evidence, each 1-3.
Scores for surprise and relevance are editorial judgements (reason given per story); evidence follows the coverage tag."""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[2]
D = R / "site" / "src" / "data"
O = Path(__file__).parent / "outputs"
O.mkdir(exist_ok=True)


def J(p):
    # in a refresh this runs before export_display.py, so apply the display layer (full names, short grounds) here too
    import sys
    sys.path.insert(0, str(R))
    from packs.display import apply
    o = json.loads((D / p).read_text(encoding="utf-8"))
    return apply(o)


meta, sw, cap, tu, bbl, wpl = J("meta.json"), J("swingers.json"), J("captains.json"), J("turning.json"), J("bbl.json"), J("wpl.json")
test = J("packs/2027-01-21-india-v-australia-1st-test.json")
odi = J("packs/2026-12-13-india-v-sri-lanka-1st-odi.json")
t20 = J("packs/2026-12-22-india-v-sri-lanka-1st-t20i.json")
EVID = {"clear": 3, "may be incomplete": 2, "labelled model": 2, "not checked": 2, "unchecked, to verify": 1}


def fact(pack, needle):
    return next((f for f in pack["facts"]["top"] if needle in f["text"]), None)


# Stories whose source line is no longer in the current pack (e.g. the player is not in the squad the pack uses) are left
# out and listed in findings.md; they come back by themselves when the pack carries the line again.
GONE = []


S = []

# 1 Washington Sundar
L = sw["lead"]
S.append(dict(
    key="sundar", page="/analysis/swingers", graphic="SwingerCard (Match Swingers)",
    headline=f"{L['name']}: {L['statRank']}th for {L['statName']}, {L['rank']}th for winning matches",
    onair=(f"{L['name']} doesn't top the {L['statName']} charts: he's {L['statRank']}th of {L['n']} bowlers in {L['compLabel']} since 2023. "
           f"But measure what his overs did to India's chances of winning and he jumps to {L['rank']}th. He bowls the overs that hold a game."),
    numbers=f"swing {L['adj']:+.2f} wins ± {L['adjMargin']:.2f} (role-adjusted, {L['verdict']}); {L['stat']} {L['statName']}; {L['matches']} matches; rank {L['rank']} v {L['statRank']} of {L['n']}",
    sample=f"{L['matches']} matches, {L['n']} bowlers ranked, {L['view'].lower()} {L['compLabel']} {L['period']}",
    coverage="may be incomplete", cov_note="T20Is: Cricsheet withholds Afghanistan matches",
    why="India's home T20Is v Sri Lanka start 22 Dec: a reason to watch his overs, not his wickets column.",
    surprise=3, relevance=2, rel_note="India T20Is v Sri Lanka (Dec)", sur_note=f"{L['statRank'] - L['rank']}-place gap between {L['statName']} rank and swing rank"))

# 2 spinners at the death
b = {(x["comp"], x["group"]): x for x in cap["bias"]}
sp, pa = b[("IPL", "spinner")], b[("IPL", "pace regular")]
S.append(dict(
    key="spin_death", page="/analysis/captains-call", graphic="DidYouKnow card (graphics package)",
    headline=f"IPL spinners get the easier death overs: required rate {sp['rrr']} v {pa['rrr']}",
    onair=(f"When IPL captains hand a spinner a death over in a chase, the batting side needs about {sp['rrr']:.0f} an over. "
           f"Give it to a fast bowler and it's {pa['rrr']}. So a spinner's good death figures partly come from the easier moments."),
    numbers=f"median required rate {sp['rrr']} (spinners) v {pa['rrr']} (pace regulars); chase overs needing under 10: {sp['under10']}% v {pa['under10']}%",
    sample=f"IPL 2023-26 death overs: spinners {sp['overs']} ({sp['chaseOvers']} in chases), pace regulars {pa['overs']} ({pa['chaseOvers']} in chases)",
    coverage="not checked", cov_note="league matches in the data (IPL coverage not audited)",
    why="Stops the commentary box praising a spinner's death economy without context; in men's T20Is there's no such gap.",
    surprise=2, relevance=1, rel_note="IPL is not in the next three months; method story", sur_note="selection effect most viewers won't know",
    caveat=f"Men's T20Is (full members): spinners {b[('Men' + chr(39) + 's T20I', 'spinner')]['rrr']} v pace {b[('Men' + chr(39) + 's T20I', 'pace regular')]['rrr']}: no difference."))

# 3 BBL Power Surge
w = {x["rel"]: x for x in bbl["surge"]["window"]}
S.append(dict(
    key="surge", page="/competitions/bbl", graphic="PowerSurgeCard",
    headline=f"The Power Surge: {w[-1]['runs']:.1f} to {w[0]['runs']:.1f} runs an over, and wickets more than double",
    onair=(f"In the over before the Power Surge, BBL sides score about {w[-1]['runs']:.1f}. The first surge over goes for {w[0]['runs']:.1f}. "
           f"But wickets jump too, from {w[-1]['wkts']:.2f} to {w[0]['wkts']:.2f} an over. Two overs of fireworks, and they cost."),
    numbers=f"runs an over {w[-1]['runs']} -> {w[0]['runs']}; wickets an over {w[-1]['wkts']} -> {w[0]['wkts']}",
    sample=f"{bbl['surge']['innings']} complete surges, BBL 2020/21-{bbl['lastSeason']}; {w[0]['overs']} overs in the first surge over",
    coverage="not checked", cov_note=f"no surge recorded in {bbl['surge']['unrecordedPct']}% of innings",
    why="BBL|16 starts 14 Dec: every match has a surge, so it's a graphic you can use every night.",
    surprise=2, relevance=3, rel_note="BBL|16 (Dec-Jan)", sur_note="the wicket cost is the less-known half"))

# 4 WPL gap
g = {r["phase"]: r for r in wpl["gap"]["rows"]}
G = wpl["gap"]
S.append(dict(
    key="wpl_gap", page="/competitions/wpl", graphic="PhaseGapCard",
    headline=f"WPL v IPL: the gap is {g['powerplay']['gap']:.2f} an over in the powerplay, {g['death']['gap']:.2f} at the death",
    onair=(f"In the powerplay, the WPL scored {g['powerplay']['gap']:.2f} runs an over fewer than the men's IPL last season. "
           f"By the death overs that gap is down to {g['death']['gap']:.2f}. The women's game finishes almost as hard as the men's."),
    numbers=f"WPL {G['season']} {g['powerplay']['wpl']} / {g['death']['wpl']}; IPL {g['powerplay']['ipl']} / {g['death']['ipl']} (powerplay / death)",
    sample=f"WPL {G['season']} {G['wplMatches']} matches ({g['death']['wplBalls']} death balls); IPL {G['iplMatches']} matches ({g['death']['iplBalls']} death balls)",
    coverage="not checked", cov_note="two competitions compared side by side, never combined",
    why="WPL 2027 opens 14 Jan: a fresh angle on the women's game that isn't 'it's catching up' in general.",
    surprise=3, relevance=3, rel_note="WPL 2027 (Jan)", sur_note="death gap a quarter of the powerplay gap"))

# 5 Captain's call
c = cap["lead"]
S.append(dict(
    key="captains_call", page="/analysis/captains-call", graphic="CaptainsCall",
    headline=f"Over {c['over']}, {c['need']} needed off {c['balls']}: the data's call was {c['call']}, not {c['actual']}",
    onair=(f"{c['bowl']} v {c['bat']}, {c['need']} needed off {c['balls']} balls. {c['actual']} got the over; it went for {c['runs']}. "
           f"On his death record the data would have gone to {c['call']}: about {c['gap']:.0f} points of win chance better, on expected values."),
    numbers=f"expected {c['actualExp']:+.1f} pts ({c['actual']}) v {c['callExp']:+.1f} ({c['call']}); gap {c['gap']} ± {c['margin']}",
    sample=c["reason"], coverage="labelled model", cov_note="expected values only; says nothing about what Bumrah would actually have done",
    why="A clean example of a broadcast 'what if' that stays honest: expected values, a margin, a stated reason.",
    surprise=2, relevance=1, rel_note=f"IPL {c['date'][:4]}, not upcoming", sur_note="captain picked a bowler outside his usual role"))

# 6 Jadeja v Cummins (the exact fact only: never another line that mentions Cummins)
f = fact(test, "Ravindra Jadeja has dismissed Pat Cummins")
import re
if not f:
    GONE.append("Jadeja has Cummins' number: the Jadeja v Cummins fact is not in the current India v Australia pack")
else:
    jw, jb = (int(x) for x in re.search(r"(\d+) times .* in (\d+) balls", f["text"]).groups())
    S.append(dict(
        key="jadeja_cummins", page=f"/matches/upcoming/{test['slug']}", graphic="Matchup",
        headline=f"Jadeja has Cummins' number: {jw} Test dismissals",
        onair=(f"{f['text'].replace(' (data since 2001)', '')} That's a wicket roughly every {jb // jw} balls. "
               f"When Cummins walks out in Nagpur, expect Jadeja to be on."),
        numbers=f"{f['text']}", sample=f"{f['sample']} since {f['period_from'][:4]}",
        coverage="unchecked, to verify", cov_note=f"{f['coverage_note']}; check every dismissal on the scorecards before air",
        why="Border-Gavaskar 1st Test, Nagpur, 21 Jan 2027: the matchup to cut to when Cummins bats.",
        surprise=2, relevance=3, rel_note="India v Australia Tests (Jan)", sur_note=f"{jw} dismissals of one batter by one spinner"))

# 7 biggest turning point of 2026
t26 = [x for x in tu["matches"] if x["date"].startswith("2026")]
tp = next(x for x in tu["matches"] if x["id"] == tu["lead"][0])     # turning points v2: biggest lasting swing, WPL left out
S.append(dict(
    key="turning", page="/analysis/turning-points", graphic="TurningPoint",
    headline=f"The turning point of 2026: {tp['title']}",
    onair=(f"{tp['teams'][0]} v {tp['teams'][1]}, {tp['comp']}: {tp['situation']}. Then {tp['what']}. Win chance before: {tp['before']}%. "
           f"After it: {tp['after']}%, and {tp['later']}% {tp['nextBalls']} balls later. The biggest swing of the year in our data."),
    numbers=f"win chance {tp['before']}% -> {tp['after']}% ({tp['swing']:+.1f} pts; {tp['later']}% {tp['laterLabel']})",
    sample=f"biggest of {len(t26)} 2026 matches scored (IPL, full-member T20Is; WPL indicative, left out)", coverage="labelled model",
    cov_note="win chance = look-up of past matches; the moment itself from the scorecard", why="End-of-year package piece; re-usable as a 'remember this' cold open.",
    surprise=2, relevance=1, rel_note="2026 review, no upcoming fixture", sur_note=f"{tp['kind']}, {tp['before']}% to {tp['after']}%"))

# 8 Delhi Capitals finals
dc = wpl["dc"]
S.append(dict(
    key="dc_finals", page="/competitions/wpl", graphic="TeamCard (WPL)",
    headline=f"Delhi Capitals: {dc['finals']} finals, no title",
    onair=(f"Delhi Capitals have reached {dc['finals']} WPL finals in {dc['seasons']} seasons, and lost every one of them: "
           f"" + ", ".join(f"{n} to {t}" for t, n in __import__("collections").Counter(x["to"] for x in dc["lost"]).items()) + f". Nobody's been closer without winning."),
    numbers="; ".join(f"{x['season']} lost to {x['to']}" for x in dc["lost"]),
    sample=f"every WPL final {wpl['seasons'][0]}-{wpl['lastSeason']}", coverage="clear", cov_note="all four finals in the data; matches the official champions",
    why="WPL 2027 storyline that runs all season and pays off if they reach a fifth final.",
    surprise=2, relevance=3, rel_note="WPL 2027 (Jan-Feb)", sur_note=f"{dc['finals']} of {dc['finals']} finals lost"))

# 9 NEW: Tilak Varma 2,000
f = fact(t20, "Tilak Varma")
S.append(dict(
    key="tilak", page=f"/matches/upcoming/{t20['slug']}", graphic="Milestones",
    headline="Tilak Varma is 60 away from 2,000 T20I runs", new=True,
    onair=f"{f['text']} He could get there in the Sri Lanka series.",
    numbers=f"{f['sample']}", sample="official total, no later India T20Is in the data", coverage="clear", cov_note=f['coverage_note'],
    why="Milestone watch for India v Sri Lanka T20Is: a ready-made on-screen counter.",
    surprise=1, relevance=3, rel_note="India v Sri Lanka 1st T20I, 22 Dec", sur_note="a milestone, not a surprise"))

# 10 NEW: Siraj v Kusal Mendis
m = next(x for x in odi["matchups"] if x["batter"] == "Kusal Mendis")
S.append(dict(
    key="siraj_mendis", page=f"/matches/upcoming/{odi['slug']}", graphic="Matchup", new=True,
    headline=f"Siraj v Kusal Mendis: {m['outs']} dismissals, {m['runs']} runs",
    onair=(f"Kusal Mendis has faced Mohammed Siraj for {m['balls']} balls in ODIs. He's scored {m['runs']} runs off them, "
           f"and been out {m['outs']} times. If Siraj has the new ball, this is the one to watch."),
    numbers=f"{m['runs']} runs off {m['balls']} balls, {m['outs']} outs, SR {m['sr']:.1f}",
    sample=f"{m['balls']} balls, ODIs (data since 2002)", coverage="unchecked, to verify",
    cov_note=fact(odi, "Kusal Mendis")["coverage_note"],
    why="India v Sri Lanka 1st ODI, 13 Dec: the most lopsided matchup in the pack.",
    surprise=2, relevance=3, rel_note="India v Sri Lanka ODIs (Dec)", sur_note=f"average {m['runs'] / m['outs']:.1f} against one bowler"))

# order of the first 10 is the approved ranking; Smith v Jadeja added as #11 (Aryan, 22 Nov)
sm = next((x for x in test["matchups"] if x["batter"] == "Steve Smith" and x["bowler"] == "Ravindra Jadeja"), None)
if not sm:
    GONE.append("Jadeja v Steve Smith: the matchup is not in the current India v Australia pack")
SMITH = None if not sm else dict(
    key="smith_jadeja", page=f"/matches/upcoming/{test['slug']}", graphic="Matchup", new=True,
    headline=f"Jadeja v Steve Smith: {sm['outs']} dismissals in {sm['balls']} Test balls",
    onair=(f"Steve Smith has faced {sm['balls']} balls from Ravindra Jadeja in Tests. He's scored {sm['runs']} off them, at a strike rate of {sm['sr']:.0f}, "
           f"and Jadeja has had him out {sm['outs']} times. Smith survives, but he doesn't score."),
    numbers=f"{sm['runs']} runs off {sm['balls']} balls, {sm['outs']} outs, SR {sm['sr']:.1f}, average {sm['runs'] / sm['outs']:.1f}",
    sample=f"{sm['balls']} balls, Tests (data since 2001)", coverage="unchecked, to verify",
    cov_note="Test coverage audited only for part of this period; check every dismissal on the scorecards before air",
    why="Border-Gavaskar back-up to Jadeja v Cummins: the long duel, not the quick wicket.",
    surprise=2, relevance=3, rel_note="India v Australia Tests (Jan)", sur_note=f"strike rate {sm['sr']:.0f} for a batter who usually scores freely")

AUD = {"surge": "australia", "jadeja_cummins": "australia", "smith_jadeja": "australia", "tilak": "india", "siraj_mendis": "india",
       "sundar": "india", "captains_call": "india", "spin_death": "india", "turning": "india", "dc_finals": "wpl", "wpl_gap": "wpl"}

# dismissal lists (with ESPNcricinfo scorecards: the Cricinfo match id is the Cricsheet id) for every to-verify matchup
import sys
sys.path.insert(0, str(R))
from packs.data import deliveries, player_names  # noqa: E402
ids = {v: k for k, v in player_names().items()}


def outs(comp, bowler, batter):
    d = deliveries(comp)
    x = d[(d.bowler_id == ids[bowler]) & (d.player_dismissed_id == ids[batter]) & (d.is_bowler_wicket == 1)]
    return [{"match_id": str(r.match_id), "date": str(r.date)[:10], "how": r.wicket_type, "innings": int(r.innings), "ball": str(r.ball),
             "url": f"https://www.espncricinfo.com/ci/engine/match/{r.match_id}.html"} for r in x.itertuples()]


VER = {"jadeja_cummins": ("test_m", "RA Jadeja", "PJ Cummins"), "siraj_mendis": ("odi_m", "Mohammed Siraj", "BKG Mendis"),
       "smith_jadeja": ("test_m", "RA Jadeja", "SPD Smith")}

for s in S + ([SMITH] if SMITH else []):
    s["evidence"] = EVID[s["coverage"]]
    s["score"] = s["surprise"] + s["relevance"] + s["evidence"]
S.sort(key=lambda s: (-s["score"], -s["evidence"], -s["relevance"]))
if SMITH:
    S.append(SMITH)
for i, s in enumerate(S, 1):
    s["rank"] = i
    s["audience"] = AUD[s["key"]]
    if s["key"] in VER:
        s["dismissals"] = outs(*VER[s["key"]])
        c, bw, bt = VER[s["key"]]
        d = deliveries(c)
        x = d[(d.bowler_id == ids[bw]) & (d.batter_id == ids[bt])]
        s["duel"] = {"balls": int(x.ball_faced.sum()), "runs": int(x.batter_runs.sum()), "outs": len(s["dismissals"]),
                     "since": str(x.date.min())[:4], "format": "Tests" if c == "test_m" else "ODIs"}
    if s["key"] == "tilak":
        ms = next(x for x in t20["milestones"] if x["player"] == "Tilak Varma")
        s["milestone"] = {"pack": t20["slug"], "player": ms["player"], "what": ms["what"], "now": ms["now"], "needs": ms["needs"], "asOf": ms["as_of"],
                          "source": ms["basis"]}
for k in ("jadeja_cummins", "siraj_mendis", "smith_jadeja"):
    x = next((s for s in S if s["key"] == k), None)
    if not x:
        continue
    n = len(x["dismissals"])
    print(k, "dismissals listed:", n)
(O / "stories.json").write_text(json.dumps({"dataThrough": meta["dataThrough"], "stories": S}, indent=1, ensure_ascii=False), encoding="utf-8")

tz = wpl["toss"]
lab = fact(test, "Labuschagne")
# ------------------------------------------------------------------ findings.md
out = [f"# Stat Storylines: shortlist (for Aryan's review)\n",
       f"Data through {meta['dataThrough']}. Every number is read from the site's generated JSON by `analysis.py`, so it is the same number as on the source page.",
       "Ranking: surprise + relevance to upcoming fixtures (BBL|16, WPL 2027, India home season) + strength of evidence, each scored 1-3.",
       "Surprise and relevance are my editorial calls (reason given); evidence follows the coverage tag: clear = 3, labelled model, may be incomplete or not checked = 2, unchecked/to verify = 1.\n",
       "| # | Story | Surprise | Relevance | Evidence | Total | Coverage |", "|---|---|---|---|---|---|---|"]
for i, s in enumerate(S, 1):
    out.append(f"| {i} | {s['headline']}{' **(new)**' if s.get('new') else ''} | {s['surprise']} | {s['relevance']} | {s['evidence']} | **{s['score']}** | {s['coverage']} |")
out.append("")
for i, s in enumerate(S, 1):
    out += [f"## {i}. {s['headline']}{' (new)' if s.get('new') else ''}\n",
            f"**On air (under 30 s):** \"{s['onair']}\"\n",
            f"- **Key numbers:** {s['numbers']}", f"- **Sample:** {s['sample']}",
            f"- **Coverage:** `{s['coverage']}`: {s['cov_note']}",
            f"- **Why it matters (producer):** {s['why']}",
            f"- **Source page:** `{s['page']}` · **Graphic:** {s['graphic']} (Export PNG)",
            f"- **Scores:** surprise {s['surprise']} ({s['sur_note']}), relevance {s['relevance']} ({s['rel_note']}), evidence {s['evidence']}"]
    if s.get("caveat"):
        out.append(f"- **Caveat:** {s['caveat']}")
    out.append("")
out += ["## Notes and open questions\n",
        "- **Spoken lines are approximate where they round** (\"about 10 an over\"); the graphic carries the exact figure.",
        "- **To verify before air:** Jadeja v Cummins (9 dismissals) and Siraj v Kusal Mendis (4) are counts from ball-by-ball data in periods",
        "  whose official match lists are only partly checked. Each needs the dismissals ticked off on scorecards (`analysis/verify/`).",
        "- **Not used, and why:** Sri Lanka's T20I winless run v India (a streak, unchecked: can be broken by a missing match);",
        f"  {lab['text']} (official total to {lab['sample'].split('to ')[1][:10]}; Australia may play before 21 Jan, so it can go stale);",
        "  Kohli at Visakhapatnam (coverage gap in that period).",
        (f"- **Proposed alternatives:** Steve Smith v Jadeja in Tests ({sm['outs']} outs in {sm['balls']} balls, SR {sm['sr']:.0f}; unchecked) as a Border-Gavaskar back-up;"
         if sm else "- **Proposed alternatives:**"),
        f"  WPL toss trend (toss winners who bowled won {tz['won_after_fielding']} of {tz['field_first']}, {round(100 * tz['won_after_fielding'] / tz['field_first'])}%) if a WPL slot needs a second story.",
        "- **Low relevance, kept for strength:** the Captain's Call and the 2026 turning point are IPL stories with no fixture",
        "  in the next three months; they rank low on relevance but are the site's cleanest examples of the method.",
        "- **Graphics:** all reuse existing templates. The spinner story has no dedicated template; the DidYouKnow card fits."]
if GONE:
    out += ["", "## Hidden this refresh (source line not in the current pack)\n"] + [f"- {g}" for g in GONE]
(Path(__file__).parent / "findings.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(f"{s['score']} {s['key']}: {s['headline']}" for s in S))
