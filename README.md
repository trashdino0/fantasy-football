# Fantasy Football Tool (NFL Redraft, PPR, ESPN + Streamlit)

Local season-long helper: Draft Helper, Lineup Optimizer, Waivers, Trade Analyzer.

## Setup
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# edit .env with ESPN_LEAGUE_ID, ESPN_S2, ESPN_SWID
streamlit run app.py
```

Private ESPN leagues need `espn_s2` + `SWID` cookies. Public leagues need only league ID.

## Pages
- Home (`app.py`): connection status, scoring, how-to
- `pages/1_Draft_Helper.py`: VOR rankings, tiers, auction values, ADP steals
- `pages/2_Lineup_Optimizer.py`: optimal starters, projections
- `pages/3_Waiver_Wire.py`: pickups ranked + FAAB + drop candidates
- `pages/4_Trade_Analyzer.py`: ROS fairness with positional need

## Notes
- Scoring default: full PPR. Change in `src/config.py`.
- Without ESPN creds the app runs on built-in sample data so you can explore UI.
- `nflreadpy` data is lazy-loaded and cached to `data/` when available.
