"""Central config: PPR redraft defaults + env handling."""

import os

SEASON = int(os.getenv("ESPN_YEAR", "2026"))

SCORING = {
    "reception": 1.0,  # full PPR
    "rec_yard": 0.1,
    "rush_yard": 0.1,
    "pass_yard": 0.04,
    "pass_td": 4.0,
    "rush_rec_td": 6.0,
    "turnover": -2.0,
}

# Default starter slots for standard 10/12-team PPR, 1QB, no superflex
STARTER_SLOTS = ["QB", "RB", "RB", "WR", "WR", "TE", "FLEX", "K", "DEF"]
BENCH_SIZE = 6
TEAMS_DEFAULT = 12
AUCTION_BUDGET = 200

FLEX_ELIGIBLE = {"RB", "WR", "TE"}


def replacement_counts(num_teams: int = TEAMS_DEFAULT) -> dict:
    """How many players at each pos are 'startable' league-wide (for VOR)."""
    return {
        "QB": num_teams * 1,
        "RB": num_teams * 3,  # 2 RB + ~1 FLEX
        "WR": num_teams * 3,
        "TE": num_teams * 1,
        "K": num_teams * 1,
        "DEF": num_teams * 1,
    }
