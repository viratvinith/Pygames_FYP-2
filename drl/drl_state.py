import numpy as np


class DRLStateEncoder:

    def encode(self, controller, vehicles):

        front_dist = 999
        front_speed = 0

        adj_free = 1
        adj_front_dist = 999
        adj_back_dist = 999

        lane_len = controller.lane.length

        # ------------------------------------------------
        # detect vehicle in front
        # ------------------------------------------------

        for v, c in vehicles:

            if c is controller:
                continue

            if c.lane == controller.lane and c.t > controller.t:

                d = (c.t - controller.t) * lane_len

                if d < front_dist:
                    front_dist = d
                    front_speed = c.current_speed

        # ------------------------------------------------
        # adjacent lane safety
        # ------------------------------------------------

        adj = controller.get_adjacent_lane()

        if adj is not None:

            for v, c in vehicles:

                if c.lane.lane_id != adj:
                    continue

                d = (c.t - controller.t) * lane_len

                if d > 0:
                    adj_front_dist = min(adj_front_dist, d)
                else:
                    adj_back_dist = min(adj_back_dist, abs(d))

                if abs(d) < controller.safe_distance:
                    adj_free = 0

        # ------------------------------------------------
        # vehicle priority (ambulance > police)
        # ------------------------------------------------

        if controller.vehicle.vehicle_type == "ambulance":
            priority = 2
        else:
            priority = 1

        # ------------------------------------------------
        # normalize state
        # ------------------------------------------------

        state = np.array([
            front_dist / 300,
            front_speed / 2,
            adj_free,
            adj_front_dist / 300,
            adj_back_dist / 300,
            controller.current_speed / 2,
            controller.t,
            priority
        ], dtype=np.float32)

        return state