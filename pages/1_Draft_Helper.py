"""Draft Helper: VOR rankings, tiers, auction values, steals."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import streamlit as st

from src.data_loader import load_universe
from src.ui import connection_sidebar, empty_state, format_table, source_caption
from src.value import auction_values, compute_vor, adp_steals

st.set_page_config(page_title="Draft Helper", page_icon="📋", layout="wide")
st.title("Draft Helper - PPR VOR")
st.write("Rank players by value over replacement, then target tiers and ADP steals.")

_state = {}


def _extra():
    _state["num_teams"] = st.slider("League size", 8, 14, 12)
    _state["pos_filter"] = st.multiselect(
        "Positions",
        ["QB", "RB", "WR", "TE", "K", "DEF"],
        default=["RB", "WR", "TE", "QB"],
    )


with st.sidebar:
    creds = connection_sidebar(extra=_extra)
num_teams = _state["num_teams"]
pos_filter = _state["pos_filter"]

with st.spinner("Loading player universe..."):
    uni, _, source = load_universe(
        creds["league_id"], creds["year"], creds["s2"], creds["swid"]
    )
source_caption(source)
if uni.empty:
    empty_state(
        "No players loaded",
        "Connect ESPN in the sidebar or check demo data in src/sample_data.py.",
    )
    st.stop()

ranked = auction_values(compute_vor(uni, num_teams))
ranked = ranked[ranked["position"].isin(pos_filter)].reset_index(drop=True)  # type: ignore[call-overload]

if ranked.empty:
    empty_state(
        "No players match this filter",
        "Widen Positions in the sidebar to see rankings.",
    )
    st.stop()

st.subheader("Rankings (VOR)")
st.caption(
    "Sorted by VOR. Tier groups similar value. Auction dollars assume $200 budget."
)
format_table(
    ranked, ["name", "position", "team", "proj", "vor", "tier", "auction_$", "adp"]
)

c1, c2 = st.columns(2)
with c1:
    st.subheader("Top steals (ADP vs VOR)")
    st.caption("Positive diff means VOR rank is better than ADP.")
    steals = adp_steals(ranked)  # type: ignore[arg-type]
    if "adp_diff" in steals.columns and not steals.empty:
        format_table(
            steals.head(10),
            ["name", "position", "adp", "vor_rank", "adp_diff"],
        )
    else:
        st.caption("ADP data missing for this source.")
with c2:
    st.subheader("Top targets by tier 1-2")
    st.caption("Best available in the top two tiers.")
    early = ranked[ranked["tier"] <= 2].head(15)  # type: ignore[call-overload]
    if not format_table(early, ["name", "position", "proj", "vor", "tier"]):
        st.caption("No tier 1-2 players in this filter.")

st.download_button(
    "Download rankings CSV", ranked.to_csv(index=False), "rankings_ppr.csv"
)
