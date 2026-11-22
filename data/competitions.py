"""
The one list of competitions this project downloads from Cricsheet.

key       our competition key (used in file names and as part of every team key)
zip       Cricsheet csv2 zip base name: https://cricsheet.org/downloads/<zip>.zip
gender    "male" / "female" (men's and women's numbers are never mixed)
format    "T20" / "ODI" / "Test" / "100" (The Hundred) (formats are never mixed)
name      display name
season    "year"  = label seasons by match year (single-calendar-year leagues)
          "label" = keep Cricsheet's label, e.g. "2025/26" (seasons that cross New Year)
renames   old team name -> current name, within this competition only
"""

BASE_URL = "https://cricsheet.org/downloads/"

COMPETITIONS = [
    # Internationals
    dict(key="t20i_m", zip="t20s_male_csv2", gender="male", format="T20", name="Men's T20Is", season="label"),
    dict(key="t20i_w", zip="t20s_female_csv2", gender="female", format="T20", name="Women's T20Is", season="label"),
    dict(key="odi_m", zip="odis_male_csv2", gender="male", format="ODI", name="Men's ODIs", season="label"),
    dict(key="odi_w", zip="odis_female_csv2", gender="female", format="ODI", name="Women's ODIs", season="label"),
    dict(key="test_m", zip="tests_male_csv2", gender="male", format="Test", name="Men's Tests", season="label"),
    dict(key="test_w", zip="tests_female_csv2", gender="female", format="Test", name="Women's Tests", season="label"),
    # Franchise leagues
    dict(key="ipl", zip="ipl_male_csv2", gender="male", format="T20", name="IPL", season="year",
         renames={"Delhi Daredevils": "Delhi Capitals",
                  "Kings XI Punjab": "Punjab Kings",
                  "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
                  "Rising Pune Supergiants": "Rising Pune Supergiant"}),
    dict(key="wpl", zip="wpl_female_csv2", gender="female", format="T20", name="WPL", season="year",
         renames={"Royal Challengers Bangalore": "Royal Challengers Bengaluru"}),
    dict(key="bbl", zip="bbl_male_csv2", gender="male", format="T20", name="BBL", season="label"),
    dict(key="wbbl", zip="wbb_female_csv2", gender="female", format="T20", name="WBBL", season="label"),
    dict(key="sa20", zip="sat_male_csv2", gender="male", format="T20", name="SA20", season="label"),
    dict(key="hundred_m", zip="hnd_male_csv2", gender="male", format="100", name="The Hundred (men)", season="year"),
    dict(key="hundred_w", zip="hnd_female_csv2", gender="female", format="100", name="The Hundred (women)", season="year"),
    dict(key="cpl", zip="cpl_male_csv2", gender="male", format="T20", name="CPL", season="year"),
    dict(key="wcpl", zip="wcl_female_csv2", gender="female", format="T20", name="WCPL", season="year"),
    dict(key="mlc", zip="mlc_male_csv2", gender="male", format="T20", name="MLC", season="year"),
    dict(key="ilt20", zip="ilt_male_csv2", gender="male", format="T20", name="ILT20", season="label"),
]

BY_KEY = {c["key"]: c for c in COMPETITIONS}
