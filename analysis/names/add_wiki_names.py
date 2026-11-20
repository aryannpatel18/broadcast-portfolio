"""Adds full names matched from Wikipedia team T20I list pages (one unique initial+surname match per team) to
data/player_names.csv. Rows already present are left alone. Source per row = the list page."""
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[2]
W = "https://en.wikipedia.org/wiki/List_of_{}_Twenty20_International_cricketers"
ROWS = {
    "Zimbabwe": "B Muzarabani=Blessing Muzarabani; D Myers=Dion Myers; RP Burl=Ryan Burl; T Marumani=Tadiwanashe Marumani; TT Maposa=Tinotenda Maposa; W Madhevere=Wessly Madhevere",
    "West_Indies": "AJ Hosein=Akeal Hosein; BA King=Brandon King; G Motie=Gudakesh Motie; RL Chase=Roston Chase; S Joseph=Shamar Joseph",
    "Australia": "SA Abbott=Sean Abbott; XC Bartlett=Xavier Bartlett; MR Marsh=Mitchell Marsh",
    "England": "AU Rashid=Adil Rashid; LA Dawson=Liam Dawson",
    "New_Zealand": "KA Jamieson=Kyle Jamieson; MJ Henry=Matt Henry; MS Chapman=Mark Chapman",
    "South_Africa": "KA Maharaj=Keshav Maharaj; L Ngidi=Lungi Ngidi",
    "Sri_Lanka": "K Mishara=Kamil Mishara",
    "India": "Rm Bishnoi=Ravi Bishnoi",
    "Australia_women": "A Gardner=Ashleigh Gardner; A Sutherland=Annabel Sutherland; AJ Healy=Alyssa Healy; BL Mooney=Beth Mooney; EA Perry=Ellyse Perry; KJ Garth=Kim Garth; P Litchfield=Phoebe Litchfield; G Wareham=Georgia Wareham; GM Harris=Grace Harris; MM Lanning=Meg Lanning",
    "England_women": "CE Dean=Charlie Dean; LCN Smith=Linsey Smith; NR Sciver-Brunt=Nat Sciver-Brunt; S Ecclestone=Sophie Ecclestone; S Glenn=Sarah Glenn",
    "New_Zealand_women": "AC Kerr=Amelia Kerr; BM Halliday=Brooke Halliday; JM Kerr=Jess Kerr; NH Patel=Nensi Patel; RA Mair=Rosemary Mair; SFM Devine=Sophie Devine; SW Bates=Suzie Bates",
    "South_Africa_women": "A Khaka=Ayabonga Khaka; CL Tryon=Chloe Tryon; K Reyneke=Kayla Reyneke; L Wolvaardt=Laura Wolvaardt; M Klaas=Masabata Klaas; N Mlaba=Nonkululeko Mlaba; N de Klerk=Nadine de Klerk; S Jafta=Sinalo Jafta; T Brits=Tazmin Brits; S Ismail=Shabnim Ismail",
    "Sri_Lanka_women": "I Dulani=Imesha Dulani; NND de Silva=Nilakshi de Silva",
    "West_Indies_women": "ASS Fletcher=Afy Fletcher; CA Henry=Chinelle Henry; DJS Dottin=Deandra Dottin; HK Matthews=Hayley Matthews; K Ramharack=Karishma Ramharack",
    "Zimbabwe_women": "B Biza=Beloved Biza; K Chigora=Kudzai Chigora; M Mupachikwa=Modester Mupachikwa; N Gwanzura=Nyasha Gwanzura; N Sibanda=Nomvelo Sibanda; T Makusha=Tendai Makusha",
    "Ireland_women": "C Murray=Cara Murray; GH Lewis=Gaby Lewis; O Prendergast=Orla Prendergast",
    "Bangladesh_women": "S Mostary=Sobhana Mostary",
    "India_women": "A Reddy=Arundhati Reddy; DB Sharma=Deepti Sharma; JI Rodrigues=Jemimah Rodrigues; RM Ghosh=Richa Ghosh; H Kaur=Harmanpreet Kaur; S Rana=Sneh Rana; RS Gayakwad=Rajeshwari Gayakwad; H Deol=Harleen Deol; S Pandey=Shikha Pandey; AB Kaur=Amanjot Kaur; KP Navgire=Kiran Navgire; YH Bhatia=Yastika Bhatia; NSS Sharma=Nandani Sharma; D Hemalatha=Dayalan Hemalatha; KS Gautam=Kashvee Gautam; G Kamalini=Gunalan Kamalini; M Mani=Minnu Mani; KS Ahuja=Kanika Ahuja",
}
UNSURE = ["PVD Chameera", "LK Bell", "DN Wyatt", "AC Jayangani", "H Madavi", "RMVD Gunaratne", "K Ndlovu",
          "N Shree Charani", "S Asha", "K Goud", "S Sehrawat", "K Anjali Sarvani", "SG Satghare", "AB Sharma"]
rows = []
for page, s in ROWS.items():
    for pair in s.split("; "):
        a, b = pair.split("=")
        rows.append({"player": a, "full_name": b, "full_name_source": "Wikipedia team T20I list, unique initial+surname match: " + W.format(page),
                     "aliases": f"{a} | {b}"})
n = pd.read_csv(R / "data" / "player_names.csv")
new = pd.DataFrame(rows)
new = new[~new.player.isin(n.player)]
pd.concat([n, new]).to_csv(R / "data" / "player_names.csv", index=False)
print(len(new), "added; unsure (left as scorecard names):", ", ".join(UNSURE))
