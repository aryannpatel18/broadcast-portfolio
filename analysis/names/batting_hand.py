"""
Batting hand for every batter in men's T20 data since 2020: data/batting_hand.csv (Cricsheet id -> L / R).

Source: the hackathon players.csv (batting_hand), copied to data/external/. Matching reuses the name-matching rules of
F:\\Portfolio\\cricket-portfolio\\analysis\\mock_auction\\namelib.py (read only: its definitions are executed here from
the source text, nothing is imported from or written to that folder). For each Cricsheet player we try every name he
has in the Cricsheet register plus his full name from data/player_names.csv; a match counts only by exact / manual /
alias / tokens / initials and only if every matching players.csv row gives the same hand. Anything else is left
unknown (never guessed).
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
NAMELIB = Path(r"F:\Portfolio\cricket-portfolio\analysis\mock_auction\namelib.py")
src = NAMELIB.read_text(encoding="utf-8")
ns = {"__file__": str(NAMELIB)}   # only used for path constants; nothing is read through them here
exec(src[:src.index("# --- sources")], ns)          # norm, Index, initials_ok, first_ok, MANUAL_PLAYERS only
Index, MANUAL_PLAYERS = ns["Index"], ns["MANUAL_PLAYERS"]

sys.path.insert(0, str(ROOT))
from packs.data import deliveries  # noqa: E402

pl = pd.read_csv(ROOT / "data" / "external" / "hackathon_players.csv")
reg = pd.read_csv(ROOT / "data" / "external" / "cricsheet_register_names.csv")
pn = pd.read_csv(ROOT / "data" / "player_names.csv").dropna(subset=["full_name"])
PLX = Index([(r.player_id, r.player_name, "name") for r in pl.itertuples()], MANUAL_PLAYERS)
hand_of = pl.set_index("player_id").batting_hand

ids = set()
for c in ["t20i_m", "ipl", "bbl", "sa20", "cpl", "mlc", "ilt20"]:
    d = deliveries(c)
    d = d[d.date >= "2020-01-01"]
    ids |= set(d.batter_id.dropna())
players = pd.read_parquet(ROOT / "data" / "processed" / "players.parquet").set_index("player_id").name
full = dict(zip(pn.player, pn.full_name))
names_of = reg.groupby("identifier").name.apply(list).to_dict()

rows = []
GOOD = ("exact", "manual", "alias", "tokens", "initials")
for cid in sorted(ids):
    cands = list(dict.fromkeys(names_of.get(cid, []) + [players.get(cid, "")] + [full.get(players.get(cid, ""), "")]))
    best = None
    for nm in [c for c in cands if c]:
        k, m, s = PLX.find(nm)
        if k and m in GOOD and (best is None or s > best[2]):
            best = (k, m, s, nm)
    if best is None:
        rows.append({"player_id": cid, "name": players.get(cid, ""), "hand": None, "method": "no match"})
        continue
    hands = {hand_of.get(k) for k in best[0]} - {None}
    hands = {h for h in hands if h in ("L", "R")}
    if len(hands) == 1:
        rows.append({"player_id": cid, "name": players.get(cid, ""), "hand": hands.pop(), "method": best[1],
                     "matched_on": best[3], "hackathon_ids": "|".join(map(str, best[0]))})
    else:
        rows.append({"player_id": cid, "name": players.get(cid, ""), "hand": None,
                     "method": "ambiguous" if len(hands) > 1 else "no hand in source", "matched_on": best[3]})
out = pd.DataFrame(rows)
out.to_csv(ROOT / "data" / "batting_hand.csv", index=False)
print(out.method.value_counts().to_dict(), "| known:", int(out.hand.notna().sum()), "of", len(out),
      "| L:", int((out.hand == "L").sum()), "R:", int((out.hand == "R").sum()))
