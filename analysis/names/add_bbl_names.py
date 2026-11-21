"""BBL full names from Wikipedia team player lists (unique initial+surname match per team) -> data/player_names.csv.
Rows marked (summary) were matched from a part of the page read as a summary, not verbatim: check before air."""
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[2]
W = "https://en.wikipedia.org/wiki/"
ROWS = [
    ("CJ Boyce", "Cameron Boyce", "List_of_Adelaide_Strikers_players", ""),
    ("C Munro", "Colin Munro", "List_of_Brisbane_Heat_cricketers", " (summary)"),
    ("M Bryant", "Max Bryant", "List_of_Brisbane_Heat_cricketers", ""),
    ("MP Kuhnemann", "Matthew Kuhnemann", "List_of_Brisbane_Heat_cricketers", ""),
    ("BR McDermott", "Ben McDermott", "List_of_Hobart_Hurricanes_cricketers", ""),
    ("MJ Owen", "Mitchell Owen", "List_of_Hobart_Hurricanes_cricketers", " (summary)"),
    ("MS Wade", "Matthew Wade", "List_of_Hobart_Hurricanes_cricketers", ""),
    ("NT Ellis", "Nathan Ellis", "List_of_Hobart_Hurricanes_cricketers", ""),
    ("RP Meredith", "Riley Meredith", "List_of_Hobart_Hurricanes_cricketers", ""),
    ("DA Payne", "David Payne", "List_of_Perth_Scorchers_cricketers", " (summary)"),
    ("JP Behrendorff", "Jason Behrendorff", "List_of_Perth_Scorchers_cricketers", ""),
    ("M Beardman", "Mahli Beardman", "List_of_Perth_Scorchers_cricketers", " (summary)"),
    ("M Klinger", "Michael Klinger", "List_of_Perth_Scorchers_cricketers", ""),
    ("BAD Manenti", "Ben Manenti", "List_of_Sydney_Sixers_cricketers", ""),
    ("BJ Dwarshuis", "Ben Dwarshuis", "List_of_Sydney_Sixers_cricketers", ""),
    ("J Edwards", "Jack Edwards", "List_of_Sydney_Sixers_cricketers", ""),
    ("JA Davies", "Joel Davies", "List_of_Sydney_Sixers_cricketers", ""),
    ("T Murphy", "Todd Murphy", "List_of_Sydney_Sixers_cricketers", ""),
]
UNSURE = ["HJ Manenti", "L Wood", "T Shamsi", "SH Johnson", "CJ Jordan", "A Zampa", "OJ Peake", "J Brown", "PM Siddle",
          "TK Curran", "RJW Topley", "SW Billings", "T Sangha"]
n = pd.read_csv(R / "data" / "player_names.csv")
new = pd.DataFrame([{"player": a, "full_name": b, "full_name_source": f"Wikipedia BBL team list, unique initial+surname match{s}: {W}{p}",
                     "aliases": f"{a} | {b}"} for a, b, p, s in ROWS])
new = new[~new.player.isin(n.player)]
pd.concat([n, new]).to_csv(R / "data" / "player_names.csv", index=False)
print(len(new), "added; still unsure:", ", ".join(UNSURE))
