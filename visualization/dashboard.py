import streamlit as st
from streamlit_autorefresh import st_autorefresh

from visualization.event_feed import render_table
from visualization.graphs import speed_graph, throughput_graph

st.set_page_config(layout="wide")

# refresh every 3 seconds
st_autorefresh(interval=3000, key="refresh")

# session states
if "view_mode" not in st.session_state:
    st.session_state.view_mode = "table"

if "selected_event" not in st.session_state:
    st.session_state.selected_event = None

# ---------------- TOP PANEL ----------------

st.markdown("### Analytics")

col1, col2 = st.columns(2)

with col1:
    if st.button("Emergency Vehicle Speed"):
        st.session_state.view_mode = "speed_graph"

with col2:
    if st.button("Vehicle Throughput"):
        st.session_state.view_mode = "throughput_graph"


# ---------------- CENTER PANEL ----------------

st.markdown("---")

if st.session_state.view_mode == "table":

    render_table()

elif st.session_state.view_mode == "details":

    event = st.session_state.selected_event

    st.header("Agent Decision Details")

    st.json(event)

    if st.button("⬅ Back"):
        st.session_state.view_mode = "table"
        st.session_state.selected_event = None

elif st.session_state.view_mode == "speed_graph":

    st.header("Emergency Vehicle Speed")

    speed_graph()

    if st.button("⬅ Back"):
        st.session_state.view_mode = "table"

elif st.session_state.view_mode == "throughput_graph":

    st.header("Vehicle Throughput")

    throughput_graph()

    if st.button("⬅ Back"):
        st.session_state.view_mode = "table"