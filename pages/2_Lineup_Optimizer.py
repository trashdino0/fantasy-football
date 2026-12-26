"""Lineup Optimizer: optimal starters from projections."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import streamlit as st

from src.config import STARTER_SLOTS
from src.data_loader import load_universe, load_universe_with_league
from src.optimizer import optimize_lineup
from src.ui import (
    connection_sidebar,
    empty_state,
    format_table,
    source_caption,
    team_selector,
)

st.set_page_config(page_title="Lineup Optimizer", page_icon="⚡", layout="wide")
st.title("Lineup Optimizer - Start and Sit")
st.write("Roster loads from your selected ESPN team. Edit Proj only to model upside.")

with st.sidebar:
    creds = connection_sidebar()
    team_index, league = team_selector(creds)

with st.spinner("Loading roster..."):
    if league is not None:
        _, my, source, used_espn = load_universe_with_league(
            league,
            str(creds["league_id"] or "").strip(),
            team_index,
        )
    else:
        _, my, source = load_universe(
            creds["league_id"],
            creds["year"],
            creds["s2"],
            creds["swid"],
            team_index=team_index,
        )
        used_espn = "Demo data" not in source
source_caption(source)
if league is not None and not used_espn:
    st.warning(source + " Pick a different team or press Retry ESPN connection.")
st.caption(f"Default slots: {', '.join(STARTER_SLOTS)}")

if my.empty:
    empty_state(
        "No roster found",
        "Connect ESPN in the sidebar. Demo roster loads automatically when ESPN is not connected.",
    )
    st.stop()

st.subheader("Your roster")
st.caption(f"Roster comes from ESPN ({len(my)} players). Only Proj is editable.")
editor_key = f"roster_edit_{team_index if team_index is not None else 'demo'}"
edited = st.data_editor(  # type: ignore[call-overload]
    my[["name", "position", "team", "proj"]],
    use_container_width=True,
    num_rows="fixed",
    disabled=["name", "position", "team"],
    key=editor_key,
    column_config={
        "proj": st.column_config.NumberColumn("Proj", format="%.1f"),
    },
)
opt = optimize_lineup(edited, STARTER_SLOTS)  # type: ignore[arg-type]
starters = opt[opt["starting"]].sort_values("proj", ascending=False)  # type: ignore[call-overload]
bench = opt[~opt["starting"]].sort_values("proj", ascending=False)  # type: ignore[call-overload]

st.metric("Projected starters total", f"{starters['proj'].sum():.1f} pts")
c1, c2 = st.columns(2)
with c1:
    st.subheader("Start")
    format_table(starters, ["slot", "name", "position", "team", "proj"])
with c2:
    st.subheader("Sit")
    if not format_table(bench, ["name", "position", "team", "proj"]):
        st.caption("All rostered players are starting.")
