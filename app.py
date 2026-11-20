"""Home: connection, scoring, how-to."""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from src import espn_client
from src.config import SCORING, STARTER_SLOTS
from src.ui import connection_sidebar

st.set_page_config(page_title="Fantasy Football Tool", page_icon="🏈", layout="wide")
st.title("Fantasy Football Tool - PPR Redraft")
st.write(
    "Local helper for redraft PPR: draft, starters, waivers, trades. Demo data included until ESPN connects."
)

with st.sidebar:
    st.header("ESPN Connection")
    creds = connection_sidebar()
    league_id = creds["league_id"]
    year = creds["year"]
    s2 = creds["s2"]
    swid = creds["swid"]
    if st.button("Test connection"):
        with st.spinner("Checking ESPN connection..."):
            ok_test, msg_test = espn_client.connection_status(league_id, year, s2, swid)
        (st.success if ok_test else st.warning)(msg_test)
    st.divider()
    st.write(f"Scoring: **Full PPR** (reception = {SCORING['reception']})")
    st.write(f"Starters: {', '.join(STARTER_SLOTS)}")

with st.spinner("Checking data source..."):
    ok, msg = espn_client.connection_status(league_id, year, s2, swid)
if ok:
    st.success(msg)
else:
    st.info(msg + " Pages will use demo data until connected.")

st.subheader("Tools")
c1, c2, c3, c4 = st.columns(4)
with c1:
    with st.container(border=True):
        st.markdown("**Draft Helper**")
        st.caption("VOR tiers, auction values, ADP steals.")
        st.page_link("pages/1_Draft_Helper.py", label="Open Draft Helper")
with c2:
    with st.container(border=True):
        st.markdown("**Lineup Optimizer**")
        st.caption("Optimal starters from projections.")
        st.page_link("pages/2_Lineup_Optimizer.py", label="Open Lineup Optimizer")
with c3:
    with st.container(border=True):
        st.markdown("**Waiver Wire**")
        st.caption("Ranked pickups, FAAB bids, drops.")
        st.page_link("pages/3_Waiver_Wire.py", label="Open Waiver Wire")
with c4:
    with st.container(border=True):
        st.markdown("**Trade Analyzer**")
        st.caption("Fairness check with positional need.")
        st.page_link("pages/4_Trade_Analyzer.py", label="Open Trade Analyzer")

st.divider()
st.subheader("How to get ESPN cookies")
with st.container(border=True):
    st.markdown(
        "1. Log in to fantasy.espn.com in Chrome\n"
        "2. F12 then Application then Cookies then copy `espn_s2` and `SWID`\n"
        "3. Paste above (or into `.env`), plus your numeric League ID from the URL."
    )
st.subheader("Weekly loop")
w1, w2, w3, w4 = st.columns(4)
with w1:
    with st.container(border=True):
        st.markdown("**Tue: Waivers**")
        st.caption("Claim top waiver_score upgrades.")
with w2:
    with st.container(border=True):
        st.markdown("**Thu and Sun: Lineup**")
        st.caption("Set starters in Optimizer.")
with w3:
    with st.container(border=True):
        st.markdown("**Anytime: Trades**")
        st.caption("Check Analyzer before accepting.")
with w4:
    with st.container(border=True):
        st.markdown("**Preseason: Draft**")
        st.caption("Use tiers, auction dollars, steals.")
