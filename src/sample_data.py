"""Demo data so the app works without ESPN creds."""

import pandas as pd


def sample_players(n_teams_demo: bool = False) -> pd.DataFrame:
    rows = [
        # name, pos, team, proj, avg, roster_pct, trend
        ("J. Allen", "QB", "BUF", 22.5, 23.1, 99, 0.5),
        ("J. Hurts", "QB", "PHI", 22.1, 21.8, 99, 0.3),
        ("L. Jackson", "QB", "BAL", 21.9, 22.4, 99, 0.2),
        ("D. Prescott", "QB", "DAL", 18.2, 17.9, 92, -0.2),
        ("B. Purdy", "QB", "SF", 17.5, 18.0, 85, 0.1),
        ("C. McCaffrey", "RB", "SF", 21.0, 20.2, 99, 0.4),
        ("B. Robinson", "RB", "ATL", 17.8, 17.2, 99, 0.6),
        ("J. Gibbs", "RB", "DET", 17.5, 16.9, 99, 0.5),
        ("S. Barkley", "RB", "PHI", 17.2, 18.1, 99, -0.3),
        ("D. Henry", "RB", "BAL", 15.8, 16.5, 98, -0.4),
        ("K. Walker", "RB", "SEA", 14.2, 13.5, 95, 0.7),
        ("D. Achane", "RB", "MIA", 16.5, 15.9, 99, 0.2),
        ("J. Cook", "RB", "BUF", 14.0, 14.4, 94, 0.1),
        ("C. Brown", "RB", "CIN", 13.2, 12.1, 88, 1.2),
        ("J. Mason", "RB", "MIN", 11.5, 10.2, 65, 1.5),
        ("C. Lamb", "WR", "DAL", 20.1, 19.4, 99, 0.3),
        ("J. Chase", "WR", "CIN", 19.8, 20.5, 99, -0.1),
        ("J. Jefferson", "WR", "MIN", 19.2, 18.8, 99, 0.1),
        ("A. St. Brown", "WR", "DET", 18.5, 18.0, 99, 0.2),
        ("T. Hill", "WR", "MIA", 16.8, 15.2, 98, -0.8),
        ("P. Nacua", "WR", "LAR", 17.9, 17.5, 99, 0.4),
        ("M. Nabers", "WR", "NYG", 16.2, 16.0, 98, 0.0),
        ("D. Smith", "WR", "PHI", 14.5, 14.0, 96, 0.3),
        ("Z. Flowers", "WR", "BAL", 13.8, 13.2, 90, 0.8),
        ("J. Reed", "WR", "GB", 13.0, 12.5, 87, 0.6),
        ("W. McConkey", "WR", "LAC", 13.5, 12.8, 89, 0.9),
        ("T. McLaurin", "WR", "WAS", 13.2, 13.8, 91, -0.3),
        ("S. LaPorta", "TE", "DET", 12.5, 11.8, 97, 0.4),
        ("T. Kelce", "TE", "KC", 12.0, 11.5, 97, -0.2),
        ("M. Andrews", "TE", "BAL", 11.2, 10.8, 93, 0.2),
        ("B. Bowers", "TE", "LV", 13.1, 13.5, 99, 0.5),
        ("T. McBride", "TE", "ARI", 12.8, 12.9, 98, 0.1),
        ("J. Ferguson", "TE", "DAL", 10.5, 10.1, 82, 0.3),
        ("T. Kraft", "TE", "GB", 10.2, 9.5, 75, 0.9),
        ("B. Aubrey", "K", "DAL", 9.2, 9.5, 88, 0.0),
        ("J. Bates", "K", "DET", 8.8, 8.9, 80, 0.1),
        ("49ers", "DEF", "SF", 8.5, 8.0, 85, 0.2),
        ("Ravens", "DEF", "BAL", 8.2, 8.4, 82, 0.0),
        ("Bills", "DEF", "BUF", 7.8, 7.5, 70, 0.4),
        ("E. Mitchell", "RB", "GB", 9.5, 7.2, 35, 2.1),
        ("K. Shakir", "WR", "BUF", 11.8, 10.9, 68, 1.1),
        ("R. Pearsall", "WR", "SF", 10.5, 8.9, 45, 1.4),
    ]
    df = pd.DataFrame(
        rows, columns=["name", "position", "team", "proj", "avg", "roster_pct", "trend"]
    )
    df["adp"] = range(1, len(df) + 1)
    return df


def sample_my_roster() -> pd.DataFrame:
    df = sample_players()
    picks = [
        "J. Allen",
        "B. Robinson",
        "K. Walker",
        "C. Lamb",
        "Z. Flowers",
        "T. Kraft",
        "J. Reed",
        "B. Aubrey",
        "Bills",
        "D. Prescott",
        "E. Mitchell",
        "K. Shakir",
        "R. Pearsall",
        "J. Ferguson",
    ]
    return df[df["name"].isin(picks)].copy()
