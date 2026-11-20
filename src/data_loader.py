"""Shared loader: ESPN if creds work, else demo data."""

import pandas as pd
from .sample_data import sample_players, sample_my_roster
from .projections import ensure_projection_column
from . import espn_client


def load_universe(
    league_id="",
    year=2026,
    s2="",
    swid="",
    num_teams=12,
    team_name=None,
    team_index=None,
):
    """Returns (universe_df, my_roster_df, source_label)."""
    if league_id:
        try:
            league = espn_client.connect_league(
                league_id, year, s2 or None, swid or None
            )
            my = espn_client.league_to_my_roster(
                league, team_name=team_name, team_index=team_index
            )
            fa = espn_client.league_to_free_agents(league)
            frames = [d for d in [my, fa] if d is not None and not d.empty]
            if frames:
                uni = pd.concat(frames, ignore_index=True).drop_duplicates("name")
                uni = ensure_projection_column(uni)
                team_suffix = ""
                if not my.empty:
                    try:
                        from .espn_client import list_teams

                        options = list_teams(league)
                        if team_index is not None and 0 <= int(team_index) < len(
                            options
                        ):
                            team_suffix = f" - {options[int(team_index)]['label']}"
                    except Exception:
                        pass
                if my.empty:
                    my = sample_my_roster()
                return uni, my, f"ESPN league {league_id}{team_suffix}"
        except Exception:
            pass
    uni = ensure_projection_column(sample_players())
    return uni, sample_my_roster(), "Demo data (set ESPN ID in sidebar)"


def load_universe_with_league(league, league_id="", team_index=None):
    """Same as load_universe but reuses an existing League object (no reconnect).

    Returns (universe_df, my_roster_df, source_label, used_espn).
    Fallbacks are labeled visibly so the UI can warn instead of looking stuck.
    """
    if league is None:
        uni = ensure_projection_column(sample_players())
        return uni, sample_my_roster(), "Demo data (set ESPN ID in sidebar)", False
    try:
        my = espn_client.league_to_my_roster(league, team_index=team_index)
        fa = espn_client.league_to_free_agents(league)
        frames = [d for d in [my, fa] if d is not None and not d.empty]
        if not frames:
            uni = ensure_projection_column(sample_players())
            return (
                uni,
                sample_my_roster(),
                f"ESPN league {league_id} - ESPN returned no players, showing demo",
                False,
            )
        uni = pd.concat(frames, ignore_index=True).drop_duplicates("name")
        uni = ensure_projection_column(uni)
        suffix = ""
        try:
            options = espn_client.list_teams(league)
            if team_index is not None and 0 <= int(team_index) < len(options):
                suffix = f" - {options[int(team_index)]['label']}"
        except Exception:
            pass
        if my.empty:
            return (
                uni,
                sample_my_roster(),
                f"ESPN league {league_id}{suffix} - roster empty, showing demo",
                False,
            )
        return uni, my, f"ESPN league {league_id}{suffix}", True
    except Exception as e:
        uni = ensure_projection_column(sample_players())
        return (
            uni,
            sample_my_roster(),
            f"Demo data - ESPN read failed: {str(e)[:150]}",
            False,
        )
