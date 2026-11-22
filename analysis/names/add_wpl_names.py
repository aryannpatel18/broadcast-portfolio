"""WPL full names (21 Nov 2026) -> data/player_names.csv.
Players linked to an official TATA WPL 2027 squad (analysis/wpl_preview: squad matching, aliases checked on ESPNcricinfo)
get the name exactly as on the official squad list. Only rows with no full name yet are added; nothing is overwritten.
Run after analysis/wpl_preview/analysis.py (needs outputs/squad_status.csv)."""
import re
import sys
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R))
from packs.data import player_names  # noqa: E402

SRC = "Official TATA WPL 2027 Playing Squads PDF (28 Oct 2026): https://www.wplt20.com/cms/files/vnnp2s7xqnss/11URzu4iuoeht1sY581WOV/1313ebbc0893401f90101682f5e32a9b/TATA_WPL_2027_-_Playing_Squad_-_28.10.2026.pdf"
names = player_names()
st = pd.read_csv(R / "analysis" / "wpl_preview" / "outputs" / "squad_hits.csv")
n = pd.read_csv(R / "data" / "player_names.csv")
have = set(n.dropna(subset=["full_name"]).player)
rows = []
for r in st.itertuples():
    sc = names.get(r.pid, r.pid)
    full = re.sub(r"\s+", " ", r.squad_player).strip()
    if sc in have or sc == full or sc in {x["player"] for x in rows}:
        continue
    rows.append({"player": sc, "full_name": full, "full_name_source": SRC, "aliases": f"{sc} | {full}"})
new = pd.DataFrame(rows)
n = n[~n.player.isin(new.player)] if len(new) else n
pd.concat([n, new]).to_csv(R / "data" / "player_names.csv", index=False)
print(len(new), "added"); print(new[["player", "full_name"]].to_string() if len(new) else "")
