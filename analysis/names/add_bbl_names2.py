"""BBL full names sourced from ESPNcricinfo profiles (one search each, 21 Nov 2026) -> data/player_names.csv.
Also re-sources the four names first matched from a summary of a Wikipedia page (now confirmed on Cricinfo)."""
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[2]
C = "https://www.espncricinfo.com/cricketers/"
ROWS = [("A Zampa", "Adam Zampa", "adam-zampa-379504"), ("PM Siddle", "Peter Siddle", "peter-siddle-7898 (australia/content/player/7898.html)"),
        ("SH Johnson", "Spencer Johnson", "spencer-johnson-1123718"), ("T Shamsi", "Tabraiz Shamsi", "tabraiz-shamsi-379145"),
        ("CJ Jordan", "Chris Jordan", "chris-jordan-288992"), ("TK Curran", "Tom Curran", "tom-curran-550235"),
        ("RJW Topley", "Reece Topley", "reece-topley-461632"), ("SW Billings", "Sam Billings", "sam-billings-297628"),
        ("T Sangha", "Tanveer Sangha", "tanveer-sangha-1170471"), ("L Wood", "Luke Wood", "luke-wood-573170"),
        ("HJ Manenti", "Harry Manenti", "harry-manenti-1323417"), ("OJ Peake", "Ollie Peake", "oliver-peake-1418371"),
        ("J Brown", "Josh Brown", "josh-brown-1223047"), ("AJ Tye", "Andrew Tye", "andrew-tye-459508"),
        ("DR Sams", "Daniel Sams", "daniel-sams-826901"), ("JA Richardson", "Jhye Richardson", "jhye-richardson-774223 (australia/content/player/774223.html)"),
        ("L Pope", "Lloyd Pope", "lloyd-pope-1076721"), ("PI Walter", "Paul Walter", "paul-walter-909225"),
        ("TS Rogers", "Tom Rogers", "tom-rogers-627627 (Thomas Stewart Rogers, Melbourne Renegades)"),
        ("W Sutherland", "Will Sutherland", "will-sutherland-1076722")]
CONFIRM = {"C Munro": "colin-munro-232359", "MJ Owen": "mitchell-owen-1213979", "DA Payne": "david-payne-362710",
           "M Beardman": "mahli-beardman-1393948"}
n = pd.read_csv(R / "data" / "player_names.csv")
for k, slug in CONFIRM.items():
    n.loc[n.player == k, "full_name_source"] = f"ESPNcricinfo profile: {C}{slug}"
new = pd.DataFrame([{"player": a, "full_name": b, "full_name_source": f"ESPNcricinfo profile: {C}{s}", "aliases": f"{a} | {b}"} for a, b, s in ROWS])
new = new[~new.player.isin(n.player)]
pd.concat([n, new]).to_csv(R / "data" / "player_names.csv", index=False)
print(len(new), "added;", len(CONFIRM), "re-sourced")
