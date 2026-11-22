"""WPL 2027 squads from the official "TATA WPL 2027 - Playing Squads" PDF (28 Oct 2026), text extracted with pypdf into
data/external/wpl27_squads_pdf.txt. Columns in the PDF: DC, GG, MI, RCB, UPW (player counts 17/18/18/17/18 match
wplt20.com/auction/2027). Row 18 has only GG, MI, UPW. Writes data/wpl27_squads.csv (salary in INR lakh, overseas flag)."""
import re
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[2]
SRC = "https://www.wplt20.com/cms/files/vnnp2s7xqnss/11URzu4iuoeht1sY581WOV/1313ebbc0893401f90101682f5e32a9b/TATA_WPL_2027_-_Playing_Squad_-_28.10.2026.pdf"
TEAMS = ["Delhi Capitals", "Gujarat Giants", "Mumbai Indians", "Royal Challengers Bengaluru", "UP Warriorz"]
lines = (R / "data" / "external" / "wpl27_squads_pdf.txt").read_text(encoding="utf-8").splitlines()
rows = [l for l in lines if re.search(r"\d+$", l) and not l.startswith(("No of", "Total", "Salary cap"))]
out = []
for i, l in enumerate(rows):
    ents = re.findall(r"(\*\s+)?([A-Za-z][A-Za-z.' ]+?)\s+(\d+)(?=\s|$)", l)
    cols = TEAMS if len(ents) == 5 else [TEAMS[1], TEAMS[2], TEAMS[4]]
    assert len(ents) == len(cols), l
    for (ov, name, sal), t in zip(ents, cols):
        out.append({"team": t, "player": re.sub(r"\s+", " ", name).strip(), "overseas": bool(ov), "salary_lakh": int(sal), "source": SRC})
d = pd.DataFrame(out)
n = d.groupby("team").size()
assert list(n) == [17, 18, 18, 17, 18], n
assert (d.groupby("team").overseas.sum() == 6).all()
d.to_csv(R / "data" / "wpl27_squads.csv", index=False)
print(n.to_dict(), len(d))
