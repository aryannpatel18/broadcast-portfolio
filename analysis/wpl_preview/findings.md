# WPL 2027 preview: findings for review

Data through 2026-12-16 (Cricsheet ball-by-ball). WPL in the data: 4 seasons (2023-2026), all
88 matches. Women's T20 only; standard T20 phases (powerplay 1-6, middle 7-15, death 16-20). Men's IPL
appears only as a labelled comparison, never in the same stat. "Last season" = 2026. **Champions: 2023 MI, 2024 RCB, 2025 MI, 2026 RCB.**
Coverage: WPL is complete in the data (22 matches a season, as scheduled), but it has not been audited against an official
match list, so every WPL fact below carries the tag **not checked** on the site.

## 1. Format check (official sources)

| Item | WPL 2027 | Status | Source |
|---|---|---|---|
| Season dates | 14 January to 7 February 2027, 22 matches | official | [wplt20.com, 16 Sep 2026](https://www.wplt20.com/news/article/tata-wpl-2027-season-and-player-auction-dates-announced); [4 Nov 2026](https://www.wplt20.com/news/article/tata-wpl-2027-vadodara-and-mumbai-to-host-fifth-edition) |
| Host cities | Vadodara (11 matches, 14-24 Jan), Mumbai (11 matches from 26 Jan, incl. Eliminator 5 Feb and Final 7 Feb) | official | [4 Nov 2026](https://www.wplt20.com/news/article/tata-wpl-2027-vadodara-and-mumbai-to-host-fifth-edition) |
| Mumbai ground | Wankhede Stadium (moved from Brabourne; dates and fixtures unchanged) | official | [wplt20.com, 15 Nov 2026](https://www.wplt20.com/news/article/wankhede-stadium-to-host-mumbai-leg-of-tata-womens-premier-league-2027) |
| Vadodara ground | Kotambi Stadium (BCA Stadium, Kotambi); the release names the city only | **confirmed by Aryan** (21 Nov 2026) | as above |
| Opening match | Royal Challengers Bengaluru v Mumbai Indians, Thu 14 Jan 2027, Vadodara, 7:30 PM IST | official | [4 Nov 2026](https://www.wplt20.com/news/article/tata-wpl-2027-vadodara-and-mumbai-to-host-fifth-edition) |
| Full fixture list | 22 matches (20 league, Eliminator 5 Feb, Final 7 Feb at the Wankhede), all in data/fixtures.csv | official (PDF read with pdftotext, 23 Nov 2026) | [schedule PDF](https://www.wplt20.com/cms/files/vnnp2s7xqnss/hirRCGHhg7hoLrEfALEkB/58dbe35f7511d66b68d036b70e10a472/TATA_WPL_2027_Schedule_02.pdf) |
| Teams | 5: Delhi Capitals, Gujarat Giants, Mumbai Indians, Royal Challengers Bengaluru, UP Warriorz | official | [squads PDF](https://www.wplt20.com/cms/files/vnnp2s7xqnss/11URzu4iuoeht1sY581WOV/1313ebbc0893401f90101682f5e32a9b/TATA_WPL_2027_-_Playing_Squad_-_28.10.2026.pdf) |
| Squads | 88 players: 17-18 per team, 6 overseas each (after the 28 Oct 2026 auction) | official | squads PDF; [auction page](https://www.wplt20.com/auction/2027) |
| Retentions / trade | retentions 28 Sep 2026; Tara Norris traded UP Warriorz -> Mumbai Indians (12 Oct 2026) | official | [retentions](https://www.wplt20.com/news/article/tata-wpl-2027-player-retention-list-announced); news index (trade article listed, not opened) |
| Overseas players in the XI | 4 (a 5th allowed if from an Associate nation) | **secondary sources only (2026 season)**: to confirm | not on wplt20.com/playing-conditions |
| Impact Player | none in the WPL | **secondary (2024 coverage)**: to confirm | not found officially |
| DRS, incl. reviewing wides and no-balls | introduced 2023 | **secondary (2023)**: 2027 review count not found | not found officially |

The official playing-conditions page (wplt20.com/playing-conditions) gives no season-specific rules; ESPNcricinfo pages
are blocked for automated reading. Nothing above about XI make-up affects the numbers in this file.

**WPL matches in the data:**

| Season | Matches | Playoffs (no match number) | First | Last | No result |
|---|---|---|---|---|---|
| 2023 | 22 | 2 | 2023-03-04 | 2023-03-26 | 0 |
| 2024 | 22 | 2 | 2024-02-23 | 2024-03-17 | 0 |
| 2025 | 22 | 2 | 2025-02-14 | 2025-03-15 | 1 |
| 2026 | 22 | 2 | 2026-01-09 | 2026-02-05 | 0 |

## 2. Team by team (2026)

| Team | 2026 W-L | Bat 1st won | Chasing won | Scored an over PP / mid / death | Conceded an over PP / mid / death | Titles | 2026 players still in the 2027 squad | 2027 squad (overseas) |
|---|---|---|---|---|---|---|---|---|
| Royal Challengers Bengaluru | 7-2 | 2/3 | 5/6 | 8.43 / 8.83 / 10.48 | 7.07 / 7.90 / 9.22 | 2024, 2026 | 10 of 14 | 17 (6) |
| Delhi Capitals | 5-5 | 0/2 | 5/8 | 8.33 / 7.70 / 10.95 | 7.75 / 8.47 / 8.98 | – | 10 of 12 | 17 (6) |
| Gujarat Giants | 5-4 | 5/7 | 0/2 | 8.74 / 7.77 / 9.95 | 7.93 / 8.51 / 11.79 | – | 12 of 15 | 18 (6) |
| Mumbai Indians | 3-5 | 2/5 | 1/3 | 6.02 / 9.04 / 11.11 | 8.27 / 7.49 / 11.42 | 2023, 2025 | 11 of 15 | 18 (6) |
| UP Warriorz | 2-6 | 1/5 | 1/3 | 7.48 / 7.69 / 8.50 | 8.40 / 8.48 / 10.05 | – | 10 of 16 | 18 (6) |

Phase rates are runs an over from all balls in that phase (extras included); league in 2026: powerplay 7.86,
middle 8.18, death 10.21. Legal balls batted: Royal Challengers Bengaluru 980, Delhi Capitals 1128, Gujarat Giants 1073, Mumbai Indians 956, UP Warriorz 934.
"Still in the 2027 squad" = players who batted or bowled for the team in 2026 and are on its official 2027 list.

**Home grounds:** the WPL has no home grounds. Each season is played at two host venues for everyone (2026: DY Patil Stadium,
Navi Mumbai and Kotambi Stadium, Vadodara; 2027: Vadodara and Wankhede). So "home record" is replaced by record per host ground:

- Royal Challengers Bengaluru: Dr DY Patil Sports Academy, Navi Mumbai 4/4; Kotambi Stadium, Vadodara 3/5. All seasons: batting first 6/16, chasing 12/19.
- Delhi Capitals: Dr DY Patil Sports Academy, Navi Mumbai 1/4; Kotambi Stadium, Vadodara 4/6. All seasons: batting first 6/14, chasing 16/23.
- Gujarat Giants: Dr DY Patil Sports Academy, Navi Mumbai 2/4; Kotambi Stadium, Vadodara 3/5. All seasons: batting first 10/24, chasing 3/10.
- Mumbai Indians: Dr DY Patil Sports Academy, Navi Mumbai 2/5; Kotambi Stadium, Vadodara 1/3. All seasons: batting first 9/18, chasing 14/19.
- UP Warriorz: Dr DY Patil Sports Academy, Navi Mumbai 2/5; Kotambi Stadium, Vadodara 0/3. All seasons: batting first 4/16, chasing 7/17.

**Squads (88 players, official PDF).** Linked to a player in the WPL data: 72
(by name, initials + surname when unique, and three spellings checked on ESPNcricinfo profiles: Tanuja Kanwer = TP Kanwar,
Asha Sobhana = S Asha, Vrinda Dinesh = D Vrinda). The other 16 have not played a WPL match
in the data: Akshita Bhagat (Mumbai Indians), Bharti Rawal (Mumbai Indians), Deeya Yadav (Delhi Capitals), Kirstie Gordon (Delhi Capitals), Latika Inamdar (Mumbai Indians), Mamatha Madiwala (Delhi Capitals), Manali Dakshini (UP Warriorz), Nazma Khan (Delhi Capitals), Orla Prendergast (Gujarat Giants), Prathyoosha Kumar (Royal Challengers Bengaluru), Pratika Rawal (UP Warriorz), Saanika Chalke (Mumbai Indians), Samaira Raghav (Gujarat Giants), Sushma Verma (UP Warriorz), Tejal Hasabnis (Royal Challengers Bengaluru), Uma Kashvi (Delhi Capitals). "S Verma" in the data was **not** linked to Sushma Verma: the register
alias ("S Verma Devi") does not clearly point to her. To check.

## 3. Players to watch

**Match Swingers on the WPL (indicative: 4 seasons; win-chance look-up = WPL + WBBL)**, role-adjusted against players in the
same role. "Clearly" only beyond the 95% margin. Squad players ranked; others named below each table.

Batters, 2023-26 (min matches as in Match Swingers):

48 ranked.

| Player | Team then | 2027 | Role | M | Role-adjusted swing (wins) | Verdict |
|---|---|---|---|---|---|---|
| Grace Harris | UP Warriorz | UPW | opener | 30 | +2.26 ± 2.10 | clearly positive |
| Nat Sciver-Brunt | Mumbai Indians | MI | top order | 35 | +2.11 ± 1.61 | clearly positive |
| Harmanpreet Kaur | Mumbai Indians | MI | middle order | 33 | +2.02 ± 2.36 | within margin |
| Beth Mooney | Gujarat Giants | GG | opener | 26 | +0.79 ± 1.16 | within margin |
| Richa Ghosh | Royal Challengers Bengaluru | RCB | middle order | 31 | +0.70 ± 1.62 | within margin |
| Shafali Verma | Delhi Capitals | DC | opener | 36 | +0.65 ± 0.87 | within margin |
| Jess Jonassen | Delhi Capitals | RCB | finisher | 18 | +0.65 ± 1.50 | within margin |
| Shikha Pandey | Delhi Capitals | UPW | finisher | 15 | +0.63 ± 0.49 | clearly positive |

High on the list but not in a 2027 squad: Lizelle Lee (+0.22), Deandra Dottin (+0.17), Alyssa Healy (+0.11), S Meghana (-0.18)

Bowlers, 2023-26:

42 ranked.

| Player | Team then | 2027 | Role | M | Role-adjusted swing (wins) | Verdict |
|---|---|---|---|---|---|---|
| Sophie Devine | Gujarat Giants | GG | mostly powerplay | 22 | +1.88 ± 2.26 | within margin |
| Marizanne Kapp | Delhi Capitals | DC | mostly powerplay | 33 | +1.64 ± 1.59 | clearly positive |
| Hayley Matthews | Mumbai Indians | MI | mostly middle | 33 | +1.39 ± 1.60 | within margin |
| Sophie Ecclestone | UP Warriorz | UPW | mostly middle | 33 | +1.00 ± 1.31 | within margin |
| Shikha Pandey | Delhi Capitals | UPW | mostly powerplay | 34 | +1.00 ± 1.36 | within margin |
| Georgia Wareham | Royal Challengers Bengaluru | GG | mostly middle | 27 | +0.86 ± 1.56 | within margin |
| Jess Jonassen | Delhi Capitals | RCB | mostly death | 23 | +0.82 ± 1.10 | within margin |
| Sophie Molineux | Royal Challengers Bengaluru | UPW | mostly powerplay | 10 | +0.80 ± 1.31 | within margin |

High on the list but not in a 2027 squad: Issy Wong (+0.44), Saika Ishaque (+0.26), Meghna Singh (+0.00), Alice Capsey (-0.30)

Last season (2026), batters then bowlers:

40 ranked.

| Player | Team then | 2027 | Role | M | Role-adjusted swing (wins) | Verdict |
|---|---|---|---|---|---|---|
| Nadine de Klerk | Royal Challengers Bengaluru | RCB | finisher | 6 | +0.87 ± 1.97 | within margin |
| Laura Wolvaardt | Delhi Capitals | DC | top order | 10 | +0.76 ± 1.07 | within margin |
| Smriti Mandhana | Royal Challengers Bengaluru | RCB | opener | 9 | +0.61 ± 1.01 | within margin |
| Harmanpreet Kaur | Mumbai Indians | MI | middle order | 8 | +0.55 ± 0.80 | within margin |
| Grace Harris | Royal Challengers Bengaluru | UPW | opener | 9 | +0.54 ± 0.80 | within margin |
| Jemimah Rodrigues | Delhi Capitals | DC | middle order | 10 | +0.50 ± 0.74 | within margin |

High on the list but not in a 2027 squad: Lizelle Lee (+0.17)

33 ranked.

| Player | Team then | 2027 | Role | M | Role-adjusted swing (wins) | Verdict |
|---|---|---|---|---|---|---|
| Sophie Devine | Gujarat Giants | GG | mostly middle | 9 | +1.89 ± 2.06 | within margin |
| Amelia Kerr | Mumbai Indians | MI | mostly middle | 7 | +0.63 ± 1.32 | within margin |
| Lauren Bell | Royal Challengers Bengaluru | RCB | mostly powerplay | 9 | +0.51 ± 0.42 | clearly positive |
| Minnu Mani | Delhi Capitals | DC | mostly middle | 9 | +0.48 ± 0.45 | clearly positive |
| Sayali Satghare | Royal Challengers Bengaluru | RCB | mostly powerplay | 6 | +0.33 ± 0.56 | within margin |
| Georgia Wareham | Gujarat Giants | GG | mostly middle | 8 | +0.26 ± 0.44 | within margin |

**Death bowlers** (overs 16-20, all 4 WPL seasons, 60+ death balls, best economy first; league death economy
9.33; 60 balls = 10 overs, so read the top as small samples):

| Bowler | 2027 | Death balls | M | Economy | Wickets an over | Runs saved an over v league |
|---|---|---|---|---|---|---|
| Sophie Molineux | UPW | 60 | 8 | 7.20 | 0.60 | +2.13 |
| Nandani Sharma | DC | 90 | 10 | 7.67 | 0.80 | +1.66 |
| Hayley Matthews | MI | 182 | 23 | 8.04 | 0.43 | +1.29 |
| Sophie Ecclestone | UPW | 207 | 29 | 8.09 | 0.55 | +1.24 |
| Saika Ishaque | not in a 2027 squad | 95 | 14 | 8.21 | 0.57 | +1.12 |
| Shreyanka Patil | RCB | 147 | 18 | 8.24 | 0.69 | +1.08 |
| Minnu Mani | DC | 72 | 11 | 8.25 | 0.42 | +1.08 |
| Amelia Kerr | MI | 190 | 26 | 8.43 | 0.63 | +0.90 |
| Alice Capsey | not in a 2027 squad | 63 | 7 | 8.57 | 0.48 | +0.76 |
| Georgia Wareham | GG | 125 | 18 | 8.74 | 0.67 | +0.59 |
| Shikha Pandey | UPW | 192 | 24 | 8.75 | 0.44 | +0.58 |
| Asha Sobhana | UPW | 66 | 11 | 8.91 | 0.55 | +0.42 |
| Jess Jonassen | RCB | 213 | 22 | 8.99 | 0.51 | +0.34 |
| Sophie Devine | GG | 83 | 11 | 9.04 | 0.87 | +0.29 |
| Nat Sciver-Brunt | MI | 132 | 19 | 9.45 | 0.55 | -0.13 |
| N Sree Charani | DC | 70 | 10 | 9.51 | 0.77 | -0.18 |
| Marizanne Kapp | DC | 66 | 11 | 9.64 | 0.36 | -0.31 |
| Annabel Sutherland | DC | 108 | 14 | 10.17 | 0.39 | -0.84 |
| Nadine de Klerk | RCB | 72 | 8 | 10.17 | 0.42 | -0.84 |
| Tanuja Kanwer | GG | 103 | 16 | 10.19 | 0.29 | -0.86 |
| Rajeshwari Gayakwad | GG | 72 | 12 | 10.42 | 0.42 | -1.09 |
| Chinelle Henry | DC | 78 | 9 | 10.46 | 0.77 | -1.13 |
| Deepti Sharma | UPW | 258 | 27 | 10.53 | 0.40 | -1.21 |
| Shabnim Ismail | MI | 69 | 11 | 10.96 | 0.26 | -1.63 |
| Kashvee Gautam | GG | 78 | 11 | 11.08 | 0.54 | -1.75 |
| Amanjot Kaur | MI | 78 | 9 | 11.15 | 0.31 | -1.82 |
| Sneh Rana | UPW | 82 | 14 | 11.20 | 0.29 | -1.87 |
| Arundhati Reddy | RCB | 113 | 18 | 11.26 | 0.16 | -1.93 |
| Ashleigh Gardner | GG | 153 | 19 | 11.69 | 0.47 | -2.36 |

**Boundary denial** (240+ balls, all seasons; expected = league boundary rate in the phases each bowler bowled):

| Bowler | 2027 | Balls | Boundary % | Expected % | Boundaries denied per 100 balls |
|---|---|---|---|---|---|
| Marizanne Kapp | DC | 798 | 15.2 | 20.0 | +4.8 ± 2.8 |
| Minnu Mani | DC | 300 | 14.7 | 18.9 | +4.2 ± 4.4 |
| Sophie Ecclestone | UPW | 762 | 15.7 | 19.5 | +3.7 ± 2.8 |
| Jess Jonassen | RCB | 531 | 16.6 | 20.2 | +3.7 ± 3.4 |
| Hayley Matthews | MI | 680 | 16.9 | 19.8 | +2.9 ± 3.0 |
| Shikha Pandey | UPW | 780 | 17.4 | 20.2 | +2.8 ± 2.8 |
| Shabnim Ismail | MI | 639 | 17.8 | 19.9 | +2.1 ± 3.1 |
| Arundhati Reddy | RCB | 449 | 17.1 | 19.1 | +1.9 ± 3.6 |
| Deepti Sharma | UPW | 722 | 17.7 | 19.7 | +1.9 ± 2.9 |
| Tanuja Kanwer | GG | 595 | 17.6 | 19.3 | +1.7 ± 3.2 |
| Nat Sciver-Brunt | MI | 714 | 18.6 | 19.9 | +1.2 ± 2.9 |
| N Sree Charani | DC | 274 | 17.5 | 18.7 | +1.2 ± 4.6 |

Clearly above expected (beyond the margin): Marizanne Kapp, Sophie Ecclestone, Jess Jonassen.

**Overseas players in 2027 squads, other competitions since 1 Jan 2024** (30+ balls faced / 60+ balls bowled; The Hundred is
shown per ball, because its overs are 5 balls; competitions are never added together):

| Player | 2027 | Country | WBBL | The Hundred | Women's T20Is |
|---|---|---|---|---|---|
| Annabel Sutherland | DC | Australia | 443 off 365 (SR 121); 25 wkts in 485 balls, 7.97 an over | 733 off 520 (SR 141); 37 wkts in 520 balls, 1.07 a ball | 189 off 137 (SR 138); 41 wkts in 671 balls, 6.29 an over |
| Chinelle Henry | DC | West Indies | 236 off 190 (SR 124); 7 wkts in 152 balls, 9.35 an over | 178 off 128 (SR 139); 1 wkts in 65 balls, 1.54 a ball | 353 off 275 (SR 128); 21 wkts in 450 balls, 6.37 an over |
| Laura Wolvaardt | DC | South Africa | 1049 off 760 (SR 138) | 651 off 522 (SR 125) | 1687 off 1252 (SR 135) |
| Lucy Hamilton | DC | Australia | 127 off 104 (SR 122); 38 wkts in 612 balls, 7.18 an over | – | 3 wkts in 126 balls, 5.66 an over |
| Marizanne Kapp | DC | South Africa | 232 off 175 (SR 133); 17 wkts in 336 balls, 6.71 an over | 561 off 421 (SR 133); 31 wkts in 440 balls, 1.04 a ball | 551 off 399 (SR 138); 24 wkts in 558 balls, 5.39 an over |
| Ashleigh Gardner | GG | Australia | 678 off 486 (SR 140); 64 wkts in 678 balls, 7.39 an over | 470 off 339 (SR 139); 29 wkts in 432 balls, 1.26 a ball | 475 off 352 (SR 135); 27 wkts in 554 balls, 6.88 an over |
| Beth Mooney | GG | Australia | 1289 off 944 (SR 136) | 529 off 438 (SR 121) | 1352 off 1022 (SR 132) |
| Georgia Wareham | GG | Australia | 760 off 552 (SR 138); 42 wkts in 662 balls, 6.34 an over | 254 off 192 (SR 132); 13 wkts in 301 balls, 1.19 a ball | 316 off 230 (SR 137); 40 wkts in 667 balls, 5.74 an over |
| Kim Garth | GG | Ireland | 182 off 156 (SR 117); 31 wkts in 521 balls, 7.36 an over | 13 wkts in 300 balls, 1.19 a ball | 17 wkts in 407 balls, 7.09 an over |
| Sophie Devine | GG | New Zealand | 746 off 631 (SR 118); 44 wkts in 657 balls, 7.88 an over | 412 off 353 (SR 117); 16 wkts in 255 balls, 1.25 a ball | 710 off 547 (SR 130); 17 wkts in 353 balls, 8.60 an over |
| Amelia Kerr | MI | New Zealand | 326 off 283 (SR 115); 38 wkts in 520 balls, 7.67 an over | 245 off 205 (SR 120); 12 wkts in 295 balls, 1.21 a ball | 1273 off 1028 (SR 124); 53 wkts in 925 balls, 6.86 an over |
| Hayley Matthews | MI | West Indies | 563 off 443 (SR 127); 22 wkts in 376 balls, 7.37 an over | 457 off 419 (SR 109); 35 wkts in 422 balls, 1.28 a ball | 1430 off 1165 (SR 123); 40 wkts in 843 balls, 6.85 an over |
| Nat Sciver-Brunt | MI | England | 205 off 148 (SR 138); 6 wkts in 114 balls, 8.42 an over | 756 off 512 (SR 148); 6 wkts in 137 balls, 1.25 a ball | 864 off 634 (SR 136); 7 wkts in 252 balls, 7.03 an over |
| Nicola Carey | MI | Australia | 703 off 563 (SR 125); 33 wkts in 584 balls, 8.08 an over | 152 off 116 (SR 131); 10 wkts in 249 balls, 1.37 a ball | 99 off 76 (SR 130) |
| Shabnim Ismail | MI | South Africa | 18 off 33 (SR 54); 22 wkts in 443 balls, 7.23 an over | 14 wkts in 241 balls, 1.09 a ball | 8 wkts in 132 balls, 6.95 an over |
| Tara Norris | MI | United States of America | small sample | 11 wkts in 200 balls, 1.17 a ball | 73 off 71 (SR 103); 17 wkts in 228 balls, 4.73 an over |
| Chloe Tryon | RCB | South Africa | 243 off 174 (SR 140); 6 wkts in 180 balls, 7.13 an over | 222 off 177 (SR 125); 7 wkts in 160 balls, 1.20 a ball | 355 off 306 (SR 116); 20 wkts in 665 balls, 6.77 an over |
| Ellyse Perry | RCB | Australia | 1270 off 946 (SR 134); 9 wkts in 228 balls, 8.00 an over | 634 off 494 (SR 128); 10 wkts in 195 balls, 1.46 a ball | 821 off 649 (SR 126); 8 wkts in 108 balls, 5.61 an over |
| Georgia Voll | RCB | Australia | 570 off 433 (SR 132); 16 wkts in 278 balls, 7.96 an over | 361 off 282 (SR 128); 2 wkts in 90 balls, 1.53 a ball | 604 off 400 (SR 151) |
| Jess Jonassen | RCB | Australia | 312 off 248 (SR 126); 22 wkts in 384 balls, 7.45 an over | 377 off 288 (SR 131); 31 wkts in 464 balls, 1.19 a ball | – |
| Lauren Bell | RCB | England | 3 wkts in 201 balls, 10.42 an over | 34 wkts in 508 balls, 1.10 a ball | 49 wkts in 752 balls, 7.36 an over |
| Nadine de Klerk | RCB | South Africa | 314 off 233 (SR 135); 16 wkts in 372 balls, 8.56 an over | 165 off 132 (SR 125); 9 wkts in 141 balls, 1.53 a ball | 443 off 388 (SR 114); 30 wkts in 708 balls, 8.14 an over |
| Grace Harris | UPW | Australia | 786 off 549 (SR 143); 7 wkts in 118 balls, 7.88 an over | 327 off 199 (SR 164); 5 wkts in 65 balls, 1.49 a ball | 210 off 155 (SR 136) |
| Kathryn Bryce | UPW | Scotland | 84 off 63 (SR 133); 5 wkts in 135 balls, 7.91 an over | 319 off 291 (SR 110); 21 wkts in 313 balls, 1.26 a ball | 862 off 689 (SR 125); 44 wkts in 672 balls, 6.17 an over |
| Meg Lanning | UPW | Australia | 1024 off 794 (SR 129) | 600 off 465 (SR 129) | – |
| Phoebe Litchfield | UPW | Australia | 918 off 633 (SR 145) | 766 off 501 (SR 153) | 588 off 453 (SR 130) |
| Sophie Ecclestone | UPW | England | 95 off 78 (SR 122); 21 wkts in 445 balls, 7.64 an over | 112 off 93 (SR 120); 23 wkts in 440 balls, 1.09 a ball | 158 off 102 (SR 155); 45 wkts in 840 balls, 6.40 an over |
| Sophie Molineux | UPW | Australia | 413 off 327 (SR 126); 30 wkts in 514 balls, 7.27 an over | 128 off 129 (SR 99); 11 wkts in 155 balls, 0.97 a ball | 71 off 42 (SR 169); 31 wkts in 492 balls, 6.43 an over |

## 4. Indian players: uncapped and newly capped

**Uncapped** = in a 2027 squad, not overseas, and no India international in the data (Cricsheet women's internationals can miss
matches: **may be incomplete**). Only 9 of them have played a WPL match; several 2025-26 breakthrough players have since been capped.

| Player | 2027 | WPL M | Batting | Bowling | Swing bat / bowl (2023-26) |
|---|---|---|---|---|---|
| Shweta Sehrawat | MI | 26 | 307 off 298, out 25 | – | -0.82 / – |
| Simran Shaikh | UPW | 14 | 115 off 117, out 12 | – | -0.74 / – |
| Sanskriti Gupta | MI | 14 | 33 off 24, out 4 | 5 wkts, 7.33 an over in 16.3 overs | – / +0.21 |
| Vrinda Dinesh | RCB | 9 | 102 off 118, out 9 | – | – / – |
| Disha Kasat | MI | 4 | 11 off 25, out 5 | – | – / – |
| Sahana Pawar | UPW | 1 | 0 off 1, out 1 | 0 wkts, 11.00 an over in 1.0 overs | – / – |
| Rahila Firdous | MI | 1 | 1 off 1, out 0 | – | – / – |
| Happy Kumari | GG | 1 | – | 0 wkts, 10.00 an over in 1.0 overs | – / – |
| Shipra Giri | UPW | 1 | 9 off 8, out 1 | – | – / – |

Samples are tiny except Shweta Sehrawat and Simran Shaikh; neither has a positive role-adjusted swing.

**Newly capped** (first India match in the data in 2025 or 2026), WPL against women's T20Is for India:

| Player | 2027 | First India match in the data | WPL batting | T20I batting (India) | WPL bowling | T20I bowling (India) |
|---|---|---|---|---|---|---|
| Sayali Satghare | RCB | 2025-01-10 | 23 off 24 (SR 96), out 2 | – | 10 wkts, 9.19 an over (26.0 ov) | – |
| N Sree Charani | DC | 2025-04-27 | 24 off 21 (SR 114), out 0 | 15 off 15 (SR 100), out 2 | 18 wkts, 8.41 an over (45.4 ov) | 64 wkts, 6.21 an over (131.1 ov) |
| Kashvee Gautam | GG | 2025-04-27 | 110 off 90 (SR 122), out 10 | 10 off 8 (SR 125), out 1 | 19 wkts, 7.95 an over (60.0 ov) | 1 wkts, 10.88 an over (8.0 ov) |
| Kranti Goud | UPW | 2025-05-11 | 9 off 9 (SR 100), out 1 | 32 off 21 (SR 152), out 2 | 9 wkts, 8.78 an over (45.0 ov) | 14 wkts, 7.03 an over (71.0 ov) |
| Vaishnavi Sharma | MI | 2025-12-21 | – | – | 1 wkts, 7.00 an over (8.0 ov) | 5 wkts, 6.26 an over (19.0 ov) |
| Gunalan Kamalini | GG | 2025-12-30 | 107 off 102 (SR 105), out 7 | 30 off 29 (SR 103), out 3 | – | – |
| Anushka Sharma | GG | 2026-04-19 | 177 off 137 (SR 129), out 7 | 105 off 97 (SR 108), out 5 | – | 0 wkts, 24.00 an over (0.1 ov) |
| Nandani Sharma | DC | 2026-05-28 | 1 off 4 (SR 25), out 2 | 1 off 4 (SR 25), out 1 | 17 wkts, 8.32 an over (38.0 ov) | 23 wkts, 6.48 an over (52.1 ov) |
| Prema Rawat | RCB | 2026-06-21 | 8 off 4 (SR 200), out 0 | 13 off 9 (SR 144), out 2 | 3 wkts, 10.17 an over (6.0 ov) | 7 wkts, 5.74 an over (23.0 ov) |
| Niki Prasad | DC | 2026-10-16 | 153 off 128 (SR 120), out 5 | 48 off 47 (SR 102), out 1 | – | 3 wkts, 3.00 an over (4.0 ov) |
| Jintimani Kalita | GG | 2026-10-23 | 6 off 8 (SR 75), out 2 | – | 1 wkts, 8.29 an over (7.0 ov) | – |

Domestic numbers (Senior Women's T20 Trophy etc.) are **not in the data** (Cricsheet has no Indian women's domestic cricket),
so the domestic comparison asked for can't be made from ball-by-ball data. Ages are not in the data either; "young" is
approximated by "first capped in 2025 or later".

## 5. Women's game storylines

**WPL v men's IPL, same seasons, by phase** (separate stats side by side; never combined):

| Season | Phase | WPL runs an over (balls) | IPL men runs an over (balls) | Gap | Balls per boundary WPL / IPL |
|---|---|---|---|---|---|
| 2023 | powerplay | 7.57 (1584) | 8.72 (5292) | 1.15 | 4.7 / 4.4 |
| 2023 | middle | 7.73 (2277) | 8.43 (7893) | 0.70 | 5.8 / 6.4 |
| 2023 | death | 9.71 (995) | 10.49 (3952) | 0.78 | 4.4 / 4.6 |
| 2024 | powerplay | 7.23 (1584) | 9.47 (5112) | 2.24 | 5.2 / 4.0 |
| 2024 | middle | 7.69 (2347) | 8.83 (7556) | 1.14 | 5.9 / 6.0 |
| 2024 | death | 9.13 (1093) | 11.21 (3631) | 2.08 | 5.0 / 4.1 |
| 2025 | powerplay | 7.55 (1584) | 9.61 (5226) | 2.06 | 4.9 / 4.0 |
| 2025 | middle | 8.20 (2373) | 9.03 (7701) | 0.83 | 5.7 / 5.5 |
| 2025 | death | 9.97 (1080) | 10.96 (3580) | 0.99 | 4.1 / 4.2 |
| 2026 | powerplay | 7.86 (1584) | 10.10 (5278) | 2.24 | 4.7 / 3.7 |
| 2026 | middle | 8.18 (2348) | 9.31 (7755) | 1.13 | 5.7 / 5.3 |
| 2026 | death | 10.21 (1139) | 10.79 (3631) | 0.58 | 4.2 / 4.2 |

- The powerplay gap has grown: 1.15 runs an over in 2023, 2.24 in 2026. The death gap
  went from 0.78 to 0.58: WPL death overs are the closest phase to the men's game.

**WPL across seasons:**

| Season | M | Avg 1st inns | Runs an over | Sixes a match | Chasing side won | Toss winners who bowled | Toss winner won | 1st inns 180+ |
|---|---|---|---|---|---|---|---|---|
| 2023 | 22 | 156.6 | 8.08 | 7.2 | 15/22 | 12/22 | 7/22 | 6 |
| 2024 | 22 | 153.1 | 7.86 | 7.6 | 11/22 | 13/22 | 14/22 | 6 |
| 2025 | 22 | 163.7 | 8.37 | 8.8 | 14/21 | 22/22 | 14/21 | 6 |
| 2026 | 22 | 169.1 | 8.54 | 8.4 | 12/22 | 21/22 | 13/22 | 8 |

- First-innings average rose from 156.6 (2023) to 169.1 (2026).
- Toss: winners chose to bowl 67 times in 87 results and won 40
  (60%); after choosing to bat they won 8 of 20.
- Chasing sides won 52 of 87 results overall.

## 6. Unique stats (WPL)

**Rivalries** (all ten pairs):

| Pair | M | Wins | Playoffs | Current run | Last meeting |
|---|---|---|---|---|---|
| Delhi Capitals v Gujarat Giants | 9 | DC 5 – GG 4 | 1 | Delhi Capitals 1 | 03 Feb 2026: Delhi Capitals won by 7 wickets |
| Delhi Capitals v Mumbai Indians | 10 | DC 5 – MI 5 | 2 | Delhi Capitals 1 | 20 Jan 2026: Delhi Capitals won by 7 wickets |
| Delhi Capitals v Royal Challengers Bengaluru | 10 | DC 6 – RCB 4 | 2 | Royal Challengers Bengaluru 1 | 05 Feb 2026: Royal Challengers Bengaluru won by 6 wickets |
| Delhi Capitals v UP Warriorz | 8 | DC 6 – UPW 2 | 0 | Delhi Capitals 2 | 01 Feb 2026: Delhi Capitals won by 5 wickets |
| Gujarat Giants v Mumbai Indians | 9 | GG 1 – MI 8 | 1 | Gujarat Giants 1 | 30 Jan 2026: Gujarat Giants won by 11 runs |
| Gujarat Giants v Royal Challengers Bengaluru | 8 | GG 3 – RCB 5 | 0 | Royal Challengers Bengaluru 2 | 19 Jan 2026: Royal Challengers Bengaluru won by 61 runs |
| Gujarat Giants v UP Warriorz | 8 | GG 5 – UPW 3 | 0 | Gujarat Giants 5 | 22 Jan 2026: Gujarat Giants won by 45 runs |
| Mumbai Indians v Royal Challengers Bengaluru | 9 | MI 5 – RCB 4 | 1 | Mumbai Indians 1 | 26 Jan 2026: Mumbai Indians won by 15 runs |
| Mumbai Indians v UP Warriorz | 9 | MI 5 – UPW 4 | 1 | UP Warriorz 2 | 17 Jan 2026: UP Warriorz won by 22 runs |
| Royal Challengers Bengaluru v UP Warriorz | 8 | RCB 5 – UPW 2, 1 NR | 0 | Royal Challengers Bengaluru 2 | 29 Jan 2026: Royal Challengers Bengaluru won by 8 wickets |

**Titles, finals and runs** (runs at the end of 2026):

| Team | Titles | Finals | Current run | Longest winning run | Seasons since a title |
|---|---|---|---|---|---|
| Delhi Capitals | none | 4 | 1 defeat | 4 | never (4 seasons) |
| Gujarat Giants | none | 0 | 1 defeat | 3 | never (4 seasons) |
| Mumbai Indians | 2023, 2025 | 2 | 1 defeat | 5 | 1 |
| Royal Challengers Bengaluru | 2024, 2026 | 2 | 2 wins | 6 | 0 |
| UP Warriorz | none | 0 | 3 defeats | 2 | never (4 seasons) |

- Delhi Capitals have reached 4 finals and won none.
- Mumbai Indians lead Gujarat Giants 8-1.
- The 2026 final (2026-02-05, Kotambi Stadium, Vadodara): Royal Challengers Bengaluru won it chasing — the highest successful chase in the WPL: 204/4 Royal Challengers Bengaluru, 05 Feb 2026.

**Firsts and records:**
- Hundreds: Nat Sciver-Brunt 100 off 57, Mumbai Indians, 26 Jan 2026 (1 in the data).
- Five-wicket hauls: Tara Norris 5/29, Delhi Capitals, 05 Mar 2023; Kim Garth 5/36, Gujarat Giants, 05 Mar 2023; Marizanne Kapp 5/15, Delhi Capitals, 11 Mar 2023; Asha Sobhana 5/22, Royal Challengers Bengaluru, 24 Feb 2024; Ellyse Perry 6/15, Royal Challengers Bengaluru, 12 Mar 2024; Amelia Kerr 5/38, Mumbai Indians, 06 Mar 2025; Nandani Sharma 5/33, Delhi Capitals, 11 Jan 2026; Shreyanka Patil 5/23, Royal Challengers Bengaluru, 16 Jan 2026.
- Highest totals: 225/5 UP Warriorz, 08 Mar 2025; 223/2 Delhi Capitals, 05 Mar 2023; 213/10 Royal Challengers Bengaluru, 08 Mar 2025.
- Highest successful chases: 204/4 Royal Challengers Bengaluru, 05 Feb 2026; 202/4 Royal Challengers Bengaluru, 14 Feb 2025; 193/3 Mumbai Indians, 13 Jan 2026.
- Lowest totals defended: 135/6 Royal Challengers Bengaluru, 15 Mar 2024; 138/8 UP Warriorz, 08 Mar 2024; 147/4 Gujarat Giants, 16 Mar 2023.
- Fastest fifties (balls): Chinelle Henry 62 off 23, 22 Feb 2025; Bharti Fulmali 61 off 25, 10 Mar 2025; Grace Harris 59 off 26, 05 Mar 2023; Kiran Navgire 51 off 27, 19 Feb 2025; Richa Ghosh 64 off 27, 14 Feb 2025.

**Grounds:**

| Ground | M | Seasons | Avg 1st inns | Batting first won | Highest |
|---|---|---|---|---|---|
| Dr DY Patil Sports Academy, Navi Mumbai | 22 | 2023, 2026 | 162.5 | 8/22 | 211 |
| M Chinnaswamy Stadium, Bengaluru | 19 | 2024, 2025 | 150.4 | 5/18 | 198 |
| Kotambi Stadium, Vadodara | 17 | 2025, 2026 | 159.1 | 5/17 | 204 |
| Brabourne Stadium, Mumbai | 15 | 2023, 2025 | 170.7 | 8/15 | 223 |
| Arun Jaitley Stadium | 11 | 2024 | 154.5 | 7/11 | 199 |
| Bharat Ratna Shri Atal Bihari Vajpayee Ekana Cricket Stadium, Lucknow | 4 | 2025 | 184.5 | 2/4 | 225 |

## 7. Opening fixture pack: RCB v MI, Match 1, Vadodara, 14 Jan 2027

Fixture added to `data/fixtures.csv` as official (source: the 4 Nov 2026 release); built as a **draft** in
`data/packs_draft/2027-01-14-royal-challengers-bengaluru-v-mumbai-indians-match-1.json` (not published until you approve).
The ground is mapped to Kotambi Stadium (`data/grounds.csv`); the release names the city only, and Aryan confirmed the ground (21 Nov 2026).

- Vadodara (Kotambi) in the data: 17 WPL matches; records there: DC 6/9, GG 4/8, MI 2/5, RCB 5/7, UPW 0/5 (won/played).
- What the pack has: head-to-head, form, venue record, phases, matchups, facts. **What needs work before publishing:**
  1. Squads in the pack are "players from the last 2 matches", not the official 2027 lists.
  2. Captains are not in `data/captains.csv` for WPL teams.
  3. Coverage is "not checked" for WPL (no official match-list audit yet).
  4. Bowler types for WPL bowlers are outside the scope you set for pace v spin, so pace v spin is partial.
  5. Its top facts are a six drought (Shabnim Ismail) and Nat Sciver-Brunt's average at the ground on 5 innings: small, and they
     need the "to verify" check.

## Names, sources and limitations
- Full names: 27 added from the official 2027 squad list (exact spelling), and Alice Capsey, Saika Ishaque, Lizelle Lee and Issy Wong from
  ESPNcricinfo profiles (`analysis/names/add_wpl_names.py`). Scorecard names shared by two registry players stay as they are.
- Fixed this session: "Royal Challengers Bangalore" (2023-24) is now renamed to Bengaluru for the WPL in `data/competitions.py`
  (it already was for the IPL), so team records join up. The site's Match Swingers outputs still carry the old label until
  that analysis is rerun.
- Match Swingers for the WPL are reused from `analysis/match_swingers` (2023-26 and 2026 views), not recomputed.
- Toss and chasing figures exclude matches in `source_gaps.csv`; none are WPL.
