"""ESPN league sync via espn_api with graceful fallback."""

import os
import pandas as pd


def get_env_creds():
    return {
        "league_id": os.getenv("ESPN_LEAGUE_ID", ""),
        "year": int(os.getenv("ESPN_YEAR", "2026")),
        "s2": os.getenv("ESPN_S2", ""),
        "swid": os.getenv("ESPN_SWID", ""),
    }


def connect_league(league_id, year, s2=None, swid=None):
    from espn_api.football import League

    kwargs = {"league_id": int(league_id), "year": int(year)}
    if s2 and swid:
        kwargs["espn_s2"] = s2
        kwargs["swid"] = swid
    return League(**kwargs)


def _player_row(p, status="ROSTER"):
    get = lambda *names, default=None: next(
        (getattr(p, n, None) for n in names if getattr(p, n, None) is not None), default
    )
    return {
        "name": get("name", default="Unknown"),
        "position": get("position", "pos", default="WR"),
        "team": get("proTeam", "pro_team", default="FA"),
        "proj": float(
            get("projected_points", "projected_total_points", default=0) or 0
        ),
        "avg": float(get("avg_points", "average_points", default=0) or 0),
        "roster_pct": float(get("percent_owned", "percentOwned", default=50) or 50),
        "injured": bool(get("injured", default=False)),
        "status": status,
    }


def league_to_my_roster(league, team_name=None, team_index=None) -> pd.DataFrame:
    """Return my roster as DataFrame. Picks selected team, name match, else first team."""
    teams = getattr(league, "teams", [])
    if not teams:
        return pd.DataFrame()
    team = teams[0]
    if team_index is not None:
        try:
            idx = int(team_index)
            if 0 <= idx < len(teams):
                team = teams[idx]
        except (TypeError, ValueError):
            pass
    elif team_name:
        for t in teams:
            if team_name.lower() in str(getattr(t, "team_name", "")).lower():
                team = t
                break
    roster = getattr(team, "roster", []) or []
    rows = [_player_row(p) for p in roster]
    return pd.DataFrame(rows)


def list_teams(league) -> list[dict]:
    """Return selectable teams as [{index, team_id, team_name, label}]. Never raises."""
    try:
        teams = getattr(league, "teams", []) or []
    except Exception:
        return []
    out = []
    for i, t in enumerate(teams):
        try:
            name = str(getattr(t, "team_name", "") or f"Team {i + 1}")
            team_id = getattr(t, "team_id", i + 1)
            owners = getattr(t, "owners", None) or []
            owner = ""
            if owners:
                first = owners[0] if isinstance(owners, list) else owners
                if isinstance(first, dict):
                    owner = f"{first.get('firstName', '')} {first.get('lastName', '')}".strip()
                else:
                    owner = str(getattr(first, "name", first))
            label = name if not owner else f"{name} ({owner})"
            out.append(
                {"index": i, "team_id": team_id, "team_name": name, "label": label}
            )
        except Exception:
            continue
    return out


def league_to_free_agents(league, size=150) -> pd.DataFrame:
    fa = (
        getattr(league, "free_agents", lambda *a, **k: [])("QB", "RB", "WR", "TE", size)
        if hasattr(league, "free_agents")
        else []
    )
    rows = [_player_row(p, status="FA") for p in fa]
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    # espn_api often returns proj=0 preseason; blend avg in that case
    df["proj"] = df.apply(
        lambda r: r["avg"] if (r["proj"] == 0 and r["avg"] > 0) else r["proj"], axis=1
    )
    return df


def connection_status(league_id, year, s2, swid) -> tuple[bool, str]:
    if not league_id:
        return (
            False,
            "No ESPN_LEAGUE_ID set - running demo data. Add ID in sidebar or .env.",
        )
    try:
        connect_league(league_id, year, s2 or None, swid or None)
        return True, f"Connected to ESPN league {league_id} ({year})."
    except Exception as e:  # noqa: BLE001 - show friendly msg in UI
        msg = str(e)[:300]
        hint = "Private league needs ESPN_S2 + SWID cookies."
        return False, f"ESPN connect failed: {msg}. {hint}"
