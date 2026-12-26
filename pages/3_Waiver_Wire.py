"""Waiver Wire: ranked pickups + FAAB + drops."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import streamlit as st

from src.data_loader import load_universe
from src.ui import connection_sidebar, empty_state, format_table, source_caption
from src.waivers import drop_candidates, score_pickups

st.set_page_config(page_title="Waiver Wire", page_icon="🎯", layout="wide")
st.title("Waiver Wire")
st.write("Ranked pickups with FAAB guidance, plus drop candidates.")

_state = {}


def _extra():
    _state["pos"] = st.multiselect(
        "Positions",
        ["QB", "RB", "WR", "TE", "K", "DEF"],
        default=["RB", "WR", "TE", "QB"],
    )
    _state["max_roster_pct"] = st.slider(
        "Max roster percent to show",
        10,
        100,
        80,
        help="Only show players rostered in fewer leagues than this.",
    )


with st.sidebar:
    creds = connection_sidebar(extra=_extra)
pos = _state["pos"]
max_roster_pct = _state["max_roster_pct"]

with st.spinner("Scoring waiver targets..."):
    uni, my, source = load_universe(
        creds["league_id"], creds["year"], creds["s2"], creds["swid"]
    )
source_caption(source)
if uni.empty:
    empty_state(
        "No players loaded",
        "Connect ESPN in the sidebar or check demo data.",
    )
    st.stop()

my_names = my["name"].tolist() if not my.empty else []
fa = uni[~uni["name"].isin(my_names)] if my_names else uni  # type: ignore[call-overload]
fa = fa[(fa["position"].isin(pos)) & (fa["roster_pct"] <= max_roster_pct)]  # type: ignore[call-overload]

ranked = score_pickups(fa, my)  # type: ignore[arg-type]
st.subheader("Top pickups")
st.caption(
    "Score blends projection, trend, and roster need. FAAB dollars assume $100 budget."
)
if not format_table(
    ranked.head(20),
    [
        "name",
        "position",
        "team",
        "proj",
        "trend",
        "roster_pct",
        "upgrade",
        "waiver_score",
        "faab_$",
    ],
):
    empty_state(
        "No pickups match these filters",
        "Raise Max roster percent or add Positions in the sidebar.",
    )

st.subheader("Drop candidates (your lowest projections)")
if not my.empty:
    format_table(
        drop_candidates(my),
        ["name", "position", "team", "proj"],
    )
else:
    st.caption(
        "Connect ESPN to see personalized drops. Showing demo roster drops below."
    )
    format_table(
        drop_candidates(my),
        ["name", "position", "team", "proj"],
    )
