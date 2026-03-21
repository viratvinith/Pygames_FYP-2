import json
import streamlit as st

DATA_FILE = "visualization/shared_data.json"


def load_events():

    try:

        with open(DATA_FILE) as f:
            data = json.load(f)

        return data.get("events", [])

    except:

        return []


def render_table():

    events = load_events()

    st.markdown("### Live Agent Decisions")

    container = st.container(height=400)

    with container:

        header = st.columns([1,1,1,1,2,1])

        header[0].markdown("**Agent**")
        header[1].markdown("**Position**")
        header[2].markdown("**Action**")
        header[3].markdown("**Reward**")
        header[4].markdown("**Reason**")
        header[5].markdown("**Details**")

        for i, e in enumerate(events):

            row = st.columns([1,1,1,1,2,1])

            row[0].write(e["agent"])
            row[1].write(e["position"])
            row[2].write(e["action"])
            row[3].write(e["reward"])
            row[4].write(e["reason"])

            if row[5].button("👁", key=f"view_{i}"):

                st.session_state.selected_event = e
                st.session_state.view_mode = "details"