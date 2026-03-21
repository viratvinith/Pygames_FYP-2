import streamlit as st


def agent_color(agent):

    agent = agent.lower()

    if "ambulance" in agent:
        return "#ff4b4b"

    if "police" in agent:
        return "#3aa0ff"

    if "signal" in agent:
        return "#ffd400"

    return "#888888"


def render_card(event, idx):

    color = agent_color(event["agent"])

    st.markdown(
        f"""
        <div style="
        border-left:6px solid {color};
        padding:10px;
        margin-bottom:10px;
        background:#222;
        border-radius:6px;">
        <b>{event["agent"]}</b><br>
        Position: {event["position"]}<br>
        Action: {event["action"]}<br>
        Reward/Penalty: {event["reward"]}<br>
        Reason: {event["reason"]}
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button("👁 Details", key=f"detail_{idx}"):

        st.session_state.selected_event = event
        st.session_state.view_mode = "details"