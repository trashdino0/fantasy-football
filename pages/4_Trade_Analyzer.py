"""Trade Analyzer: ROS fairness with positional need."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import streamlit as st

from src.data_loader import load_universe
from src.trades import evaluate_trade
from src.ui import connection_sidebar, empty_state, format_table, source_caption
from src.value import compute_vor

st.set_page_config(page_title="Trade Analyzer", page_icon="🔄", layout="wide")
st.title("Trade Analyzer")
st.write(
    "Compare rest of season value with positional need applied to incoming players."
)

_state: dict = {}


def _extra():
    _state["num_teams"] = st.slider("League size", 8, 14, 12)
    st.write("Positional need boost (you RECEIVE)")
    st.caption("1.00 is neutral. Raise a position you need.")
    _state["boosts"] = {
        p: st.slider(f"Need {p}", 0.8, 1.5, 1.0, 0.05) for p in ["QB", "RB", "WR", "TE"]
    }


with st.sidebar:
    creds = connection_sidebar(extra=_extra)
num_teams = _state["num_teams"]
boosts = _state["boosts"]

with st.spinner("Loading values..."):
    uni, _, source = load_universe(
        creds["league_id"], creds["year"], creds["s2"], creds["swid"]
    )
source_caption(source)
if uni.empty:
    empty_state("No players loaded", "Connect ESPN or check demo data.")
    st.stop()

valued = compute_vor(uni, num_teams)
names = valued.sort_values("proj", ascending=False)["name"].tolist()

c1, c2 = st.columns(2)
with c1:
    give = st.multiselect(
        "You give", names, default=names[5:6] if len(names) > 6 else []
    )
with c2:
    get = st.multiselect(
        "You get", names, default=names[10:11] if len(names) > 11 else []
    )

if st.button("Evaluate", type="primary"):
    if not give or not get:
        st.warning("Pick at least one player each side.")
        st.stop()
    res = evaluate_trade(valued, give, get, boosts)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("You give", res["give_value"])
    m2.metric("You get", res["get_value"])
    m3.metric("Delta", res["delta"])
    m4.metric("Verdict", res["verdict"])
    cc1, cc2 = st.columns(2)
    with cc1:
        st.write("Give details")
        st.dataframe(res["give_rows"], use_container_width=True, hide_index=True)
    with cc2:
        st.write("Get details")
        st.dataframe(res["get_rows"], use_container_width=True, hide_index=True)
else:
    empty_state(
        "Pick players to evaluate",
        "Choose at least one player on each side, then press Evaluate. Delta over +3 is a clear win, under -4 is a clear loss.",
    )
