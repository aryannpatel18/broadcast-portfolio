# External reference files (copied read-only from F:\Portfolio\cricket-portfolio on 21 Nov 2026; that folder is never modified)
- hackathon_players.csv  <- cricket-portfolio/data/auction/clean/players.csv (hackathon players file: batting_hand, bowling type)
- cricsheet_register_names.csv <- cricket-portfolio/data/register/names.csv (Cricsheet register: identifier -> every name variant)
Used by analysis/names/batting_hand.py to build data/batting_hand.csv (Cricsheet id -> L/R), matched with the
cricket-portfolio namelib rules (exact / manual / alias / tokens / initials; ambiguous matches left out).
