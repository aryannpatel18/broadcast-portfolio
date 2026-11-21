"""
Pace or spin for every bowler in men's T20 data since 2020: data/bowler_kind.csv (Cricsheet id -> pace / spin, source).
1) data/bowler_types.csv (sourced row by row) wins; 2) otherwise bowling_type in the hackathon players file
(data/external/hackathon_players.csv), matched with the cricket-portfolio namelib rules (read only, as batting_hand.py);
only exact / manual / alias / tokens / initials matches, and only when all matching rows agree. Unknown = left unknown.
"""
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
NAMELIB = Path(r"F:\Portfolio\cricket-portfolio\analysis\mock_auction\namelib.py")
src = NAMELIB.read_text(encoding="utf-8")
ns = {"__file__": str(NAMELIB)}
exec(src[:src.index("# --- sources")], ns)
Index, MANUAL_PLAYERS = ns["Index"], ns["MANUAL_PLAYERS"]
sys.path.insert(0, str(ROOT))
from packs.data import deliveries  # noqa: E402

SPIN = re.compile(r"spin|break|orthodox|googly|chinaman|wrist|slow left|left-arm unorthodox|leg|off", re.I)
PACE = re.compile(r"fast|medium|seam|pace", re.I)


def kind(s):
    if not isinstance(s, str) or not s.strip():
        return None
    if PACE.search(s):
        return "pace"
    if SPIN.search(s):
        return "spin"
    return None


pl = pd.read_csv(ROOT / "data" / "external" / "hackathon_players.csv")
reg = pd.read_csv(ROOT / "data" / "external" / "cricsheet_register_names.csv")
pn = pd.read_csv(ROOT / "data" / "player_names.csv").dropna(subset=["full_name"])
bt = pd.read_csv(ROOT / "data" / "bowler_types.csv")
sourced = dict(zip(bt.player_id, bt["type"]))
PLX = Index([(r.player_id, r.player_name, "name") for r in pl.itertuples()], MANUAL_PLAYERS)
btype_of = pl.set_index("player_id").bowling_type
players = pd.read_parquet(ROOT / "data" / "processed" / "players.parquet").set_index("player_id").name
full = dict(zip(pn.player, pn.full_name))
names_of = reg.groupby("identifier").name.apply(list).to_dict()

ids = set()
for c in ["t20i_m", "ipl", "bbl", "sa20", "cpl", "mlc", "ilt20"]:
    d = deliveries(c)
    ids |= set(d.loc[d.date >= "2020-01-01", "bowler_id"].dropna())
GOOD = ("exact", "manual", "alias", "tokens", "initials")
rows = []
for cid in sorted(ids):
    if cid in sourced and sourced[cid] in ("pace", "spin"):
        rows.append({"player_id": cid, "name": players.get(cid, ""), "kind": sourced[cid], "source": "bowler_types.csv"})
        continue
    cands = list(dict.fromkeys(names_of.get(cid, []) + [players.get(cid, "")] + [full.get(players.get(cid, ""), "")]))
    best = None
    for nm in [c for c in cands if c]:
        k, m, s = PLX.find(nm)
        if k and m in GOOD and (best is None or s > best[2]):
            best = (k, m, s, nm)
    kinds = {kind(btype_of.get(k)) for k in best[0]} - {None} if best else set()
    rows.append({"player_id": cid, "name": players.get(cid, ""), "kind": kinds.pop() if len(kinds) == 1 else None,
                 "source": f"hackathon players file ({best[1]} match on {best[3]})" if best and len(kinds) == 0 else
                           ("ambiguous" if len(kinds) > 1 else "no match")})
out = pd.DataFrame(rows)
# fix source label for the matched rows (kinds was popped above)
out.loc[out.kind.notna() & ~out.source.eq("bowler_types.csv") & out.source.eq("no match"), "source"] = "hackathon players file"
out.to_csv(ROOT / "data" / "bowler_kind.csv", index=False)
print(out.source.str.split(" \\(").str[0].value_counts().to_dict(), "| known:", int(out.kind.notna().sum()), "of", len(out))
