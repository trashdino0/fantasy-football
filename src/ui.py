"""Shared Streamlit UI helpers. UI-only, no scoring logic."""

import os

import streamlit as st
from dotenv import load_dotenv

load_dotenv()


def connection_sidebar(extra=None):
    """Render ESPN fields with stable labels. Returns creds dict.

    Labels are preserved intentionally: League ID, Season, espn_s2, SWID.
    Call inside `with st.sidebar:`.
    """
    league_id = st.text_input("League ID", value=os.getenv("ESPN_LEAGUE_ID", ""))
    year = st.number_input("Season", value=int(os.getenv("ESPN_YEAR", "2026")), step=1)
    s2 = st.text_input("espn_s2", value=os.getenv("ESPN_S2", ""), type="password")
    swid = st.text_input("SWID", value=os.getenv("ESPN_SWID", ""), type="password")
    st.caption("Private leagues need espn_s2 + SWID cookies. Public: ID only.")
    if extra:
        st.divider()
        extra()
    return {"league_id": league_id, "year": year, "s2": s2, "swid": swid}


@st.cache_resource(ttl=300, show_spinner=False)
def _cached_league(league_id, year, s2, swid):
    from src import espn_client

    return espn_client.connect_league(league_id, year, s2 or None, swid or None)


def clear_league_cache():
    try:
        _cached_league.clear()
    except Exception:
        pass


def team_selector(creds):
    """Show Your team dropdown when ESPN is reachable.

    Returns (team_index or None, league or None) using one cached connection.
    Errors are shown visibly instead of failing silent.
    """
    league_id = (str(creds.get("league_id") or "")).strip()
    if not league_id:
        st.caption("Add a League ID to pick your team automatically.")
        return None, None
    s2 = (str(creds.get("s2") or "")).strip()
    swid = (str(creds.get("swid") or "")).strip()
    if bool(s2) != bool(swid):
        st.warning(
            "You entered only one of espn_s2 / SWID. "
            "Private leagues need both, otherwise ESPN may refuse or show public data."
        )
    try:
        league = _cached_league(league_id, creds.get("year"), s2, swid)
        from src import espn_client

        options = espn_client.list_teams(league)
    except Exception as e:
        st.warning(f"Could not load ESPN teams: {str(e)[:200]}. Check ID and cookies.")
        if st.button("Retry ESPN connection"):
            clear_league_cache()
        return None, None
    if not options:
        st.warning("ESPN connected but returned no teams.")
        if st.button("Retry ESPN connection"):
            clear_league_cache()
        return None, league
    labels = [o["label"] for o in options]
    default_idx = 0
    env_team = (os.getenv("ESPN_TEAM", "") or "").strip().lower()
    if env_team:
        for i, o in enumerate(options):
            if env_team in o["team_name"].lower() or env_team in o["label"].lower():
                default_idx = i
                break
    saved = st.session_state.get("espn_team_index", default_idx)
    try:
        saved = int(saved)
    except (TypeError, ValueError):
        saved = default_idx
    if not 0 <= saved < len(labels):
        saved = default_idx
    picked = st.selectbox(
        "Your team", range(len(labels)), format_func=lambda i: labels[i], index=saved
    )
    st.session_state["espn_team_index"] = int(picked)
    return int(picked), league


def source_caption(source):
    st.caption(f"Source: {source}")


def empty_state(title, body, icon="inbox"):
    with st.container(border=True):
        st.markdown(f"**{title}**")
        st.write(body)
        st.caption(f"Icon hint: {icon} (replace with Phosphor glyph in React build)")


POSITIONS = ["QB", "RB", "WR", "TE", "K", "DEF"]
SKILL_POSITIONS = ["QB", "RB", "WR", "TE"]


def pos_filter(default=None):
    return st.multiselect(
        "Positions",
        POSITIONS,
        default=default or ["RB", "WR", "TE", "QB"],
    )


def numeric_columns():
    """Consistent number formatting for dataframes."""
    return {
        "proj": st.column_config.NumberColumn("Proj", format="%.1f"),
        "vor": st.column_config.NumberColumn("VOR", format="%.1f"),
        "tier": st.column_config.NumberColumn("Tier", format="%d"),
        "auction_$": st.column_config.NumberColumn("Auct $", format="$%d"),
        "adp": st.column_config.NumberColumn("ADP", format="%.1f"),
        "adp_diff": st.column_config.NumberColumn("ADP diff", format="%+.1f"),
        "vor_rank": st.column_config.NumberColumn("VOR rank", format="%d"),
        "roster_pct": st.column_config.NumberColumn("Rost %", format="%.0f%%"),
        "trend": st.column_config.NumberColumn("Trend", format="%+.1f"),
        "upgrade": st.column_config.NumberColumn("Upgrade", format="%+.1f"),
        "waiver_score": st.column_config.NumberColumn("Score", format="%.1f"),
        "faab_$": st.column_config.NumberColumn("FAAB $", format="$%d"),
    }


def format_table(df, columns, width=True):
    """Render dataframe with shared number config, safe on empty input."""
    if df is None or df.empty:
        return False
    cols = numeric_columns()
    cfg = {c: cols[c] for c in columns if c in cols}
    st.dataframe(
        df[columns],
        use_container_width=width,
        hide_index=True,
        column_config=cfg,
    )
    return True
