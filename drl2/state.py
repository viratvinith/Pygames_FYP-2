import numpy as np


class StateEncoder:

    def encode(self, controller, vehicles):

        vehicle = controller.vehicle

        front_dist = 9999
        rear_dist = 9999

        vehicles_ahead = 0
        vehicles_behind = 0

        lane_density = 0
        emv_distance = 9999

        slow_vehicle_ahead = 0
        adjacent_lane_free = 1

        front_vehicle_type = 0  # 0 none, 1 car, 2 truck

        current_lane = controller.lane

        adj_lane = controller.get_adjacent_lane()

        for v, c in vehicles:

            if v == vehicle:
                continue

            dist = abs(v.x - vehicle.x) + abs(v.y - vehicle.y)

            # -----------------------------
            # SAME LANE ANALYSIS
            # -----------------------------

            if c.lane == current_lane:

                lane_density += 1

                if c.t > controller.t:

                    vehicles_ahead += 1

                    if dist < front_dist:

                        front_dist = dist

                        # detect slow vehicle
                        if c.current_speed < controller.current_speed:
                            slow_vehicle_ahead = 1

                        # detect vehicle type
                        if v.vehicle_type == "truck":
                            front_vehicle_type = 2
                        elif v.vehicle_type == "car":
                            front_vehicle_type = 1

                elif c.t < controller.t:

                    vehicles_behind += 1

                    if dist < rear_dist:
                        rear_dist = dist

            # -----------------------------
            # ADJACENT LANE CHECK
            # -----------------------------

            if adj_lane and c.lane.lane_id == adj_lane:

                lane_gap = abs((c.t - controller.t) * current_lane.length)

                if lane_gap < controller.safe_distance:
                    adjacent_lane_free = 0

            # -----------------------------
            # EMERGENCY DETECTION
            # -----------------------------

            if v.is_emergency:
                emv_distance = min(emv_distance, dist)

        # -----------------------------
        # NORMALIZATION
        # -----------------------------

        front_dist = min(front_dist / 500, 1)
        rear_dist = min(rear_dist / 500, 1)

        vehicles_ahead = min(vehicles_ahead / 5, 1)
        vehicles_behind = min(vehicles_behind / 5, 1)

        lane_density = min(lane_density / 10, 1)

        blocked = min(vehicle.blocked_time / 60, 1)

        speed = min(controller.current_speed / 2, 1)

        emergency = 1 if vehicle.is_emergency else 0

        emv_distance = min(emv_distance / 500, 1)

        front_vehicle_type = front_vehicle_type / 2

        # -----------------------------
        # FINAL STATE VECTOR
        # -----------------------------

        state = np.array([
            front_dist,
            rear_dist,
            vehicles_ahead,
            vehicles_behind,
            lane_density,
            blocked,
            speed,
            slow_vehicle_ahead,
            adjacent_lane_free,
            front_vehicle_type
        ], dtype=np.float32)

        return state