from visualization.data_logger import log_event


def track_vehicle_decision(vehicle, action, reward, reason, state):

    agent_name = vehicle.vehicle_type.capitalize()

    position = f"Lane {vehicle.controller.lane.lane_id}"

    log_event(
        agent=agent_name,
        position=position,
        action=action,
        reward=reward,
        reason=reason,
        state=state
    )


def track_signal_decision(signal_name, action, reward, reason, state):

    log_event(
        agent=f"Signal {signal_name}",
        position="Intersection",
        action=action,
        reward=reward,
        reason=reason,
        state=state
    )