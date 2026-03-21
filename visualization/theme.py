import streamlit as st


def apply_theme():

    st.markdown(
        """
        <style>

        .center-panel {
            height:500px;
            overflow-y:auto;
            border:1px solid #444;
            padding:10px;
            border-radius:8px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )