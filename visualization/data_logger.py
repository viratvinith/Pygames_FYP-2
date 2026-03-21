import json
import os
from datetime import datetime
from visualization.units import speed_to_kmh

DATA_FILE = "visualization/shared_data.json"


# --------------------------------------------------
# LOAD DATA (auto repair missing fields)
# --------------------------------------------------

def load_data():

    default = {
        "events": [],
        "metrics": {
            "speed": [],
            "throughput": []
        }
    }

    # create file if missing
    if not os.path.exists(DATA_FILE):

        with open(DATA_FILE, "w") as f:
            json.dump(default, f, indent=4)

        return default

    try:

        with open(DATA_FILE) as f:
            data = json.load(f)

        # ---------- auto repair structure ----------

        if "events" not in data:
            data["events"] = []

        if "metrics" not in data:
            data["metrics"] = {}

        if "speed" not in data["metrics"]:
            data["metrics"]["speed"] = []

        if "throughput" not in data["metrics"]:
            data["metrics"]["throughput"] = []

        return data

    except:

        # corrupted json recovery
        with open(DATA_FILE, "w") as f:
            json.dump(default, f, indent=4)

        return default


# --------------------------------------------------
# SAVE DATA
# --------------------------------------------------

def save_data(data):

    try:

        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=4)

    except:
        pass


# --------------------------------------------------
# LOG EVENT (table rows)
# --------------------------------------------------

def log_event(agent, position, action, reward, reason, state):

    data = load_data()

    event = {
        "agent": str(agent),
        "position": str(position),
        "action": str(action),
        "reward": float(reward),
        "reason": str(reason),
        "state": state,
        "time": str(datetime.now())
    }

    data["events"].append(event)

    # keep last 100 events
    data["events"] = data["events"][-100:]

    save_data(data)


# --------------------------------------------------
# VEHICLE DECISION LOGGER
# --------------------------------------------------

def log_vehicle_decision(vehicle_id, state, action, speed, lane):

    action_map = {
        0: "Keep Lane",
        1: "Change Lane",
        2: "Brake",
        3: "Accelerate"
    }

    # convert speed
    speed_kmh = speed_to_kmh(speed)

    # log event
    log_event(
        agent=vehicle_id,
        position=f"Lane {lane}",
        action=action_map.get(action, "Unknown"),
        reward=0,
        reason="DRL policy decision",
        state={
            "speed_kmh": speed_kmh
        }
    )

    data = load_data()

    # ---------- SPEED METRIC ----------

    data["metrics"]["speed"].append(speed_kmh)
    data["metrics"]["speed"] = data["metrics"]["speed"][-200:]

    # ---------- THROUGHPUT METRIC ----------

    throughput_value = len(data["events"])

    data["metrics"]["throughput"].append(throughput_value)
    data["metrics"]["throughput"] = data["metrics"]["throughput"][-200:]

    save_data(data)