import streamlit as st
import plotly.graph_objects as go
import json
import numpy as np

DATA_FILE = "visualization/shared_data.json"


def load_metrics():

    try:

        with open(DATA_FILE) as f:
            data = json.load(f)

        return data["metrics"]

    except:

        return {"speed": [], "throughput": []}


def smooth(data, window=5):

    if len(data) < window:
        return data

    return np.convolve(data, np.ones(window)/window, mode='valid')


# ---------------- SPEED GRAPH ----------------

def speed_graph():

    metrics = load_metrics()

    speeds = metrics["speed"]

    speeds = smooth(speeds)

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            y=speeds,
            mode="lines",
            line=dict(color="lime", width=3)
        )
    )

    fig.update_layout(
        template="plotly_dark",
        xaxis_title="Time Step",
        yaxis_title="km/h",
        title="Emergency Vehicle Speed"
    )

    st.plotly_chart(fig, use_container_width=True)


# ---------------- THROUGHPUT GRAPH ----------------

def throughput_graph():

    metrics = load_metrics()

    throughput = metrics["throughput"]

    throughput = smooth(throughput)

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            y=throughput,
            mode="lines",
            line=dict(color="orange", width=3)
        )
    )

    fig.update_layout(
        template="plotly_dark",
        xaxis_title="Time Step",
        yaxis_title="Vehicles/sec",
        title="Vehicle Throughput"
    )

    st.plotly_chart(fig, use_container_width=True)