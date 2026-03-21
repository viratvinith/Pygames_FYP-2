import random
import math

from env.config import LANE_MODE
from drl2.policy import DRLPolicy
from drl2.state import StateEncoder


class VehicleController:

    def __init__(self, vehicle, lane, graph):

        self.vehicle = vehicle
        self.lane = lane
        self.graph = graph
        self.t = 0

        self.stopped = False

        self.desired_speed = vehicle.speed
        self.current_speed = vehicle.speed

        self.lane_changing = False
        self.target_lane = None
        self.lane_change_progress = 0
        self.lane_change_speed = 0.035

        if vehicle.vehicle_type == "truck":
            self.safe_distance = 45
        elif vehicle.vehicle_type == "car":
            self.safe_distance = 45
        else:
            self.safe_distance = 45

        self.vehicle.lane_change_cooldown = 0

        self.front_vehicle = None
        self.front_distance = None

        self.drl_policy = None
        self.drl_encoder = None

        # logging throttles
        self.log_timer = 0
        self.detect_timer = 0

    # --------------------------------------------------
    # TERMINAL LOGGING
    # --------------------------------------------------

    def print_emv_detection(self):

        if not self.vehicle.is_emergency:
            return

        self.detect_timer += 1

        if self.detect_timer < 30:
            return

        self.detect_timer = 0

        distance_pixels = (1 - self.t) * self.lane.length
        distance = distance_pixels * 0.25   # convert px → meters
        speed = max(self.current_speed, 0.1)
        fps = 60
        eta = (distance / speed) / fps

        print("\n================================================")
        print("             EMERGENCY VEHICLE DETECTED")
        print("------------------------------------------------")
        print(f"Agent                | {self.vehicle.vehicle_type.upper()}")
        print(f"Lane                 | {self.lane.lane_id}")
        print(f"Distance to Junction | {round(distance,2)} m")
        print(f"Estimated Arrival    | {round(eta,2)} sec")
        print("================================================\n")

    # --------------------------------------------------

    def print_emv_decision(self, state, action):

        action_map = {
            0: "KEEP LANE",
            1: "CHANGE LANE",
            2: "BRAKE",
            3: "ACCELERATE"
        }

        print("\n================================================")
        print("        EMERGENCY VEHICLE AGENT DECISION")
        print("------------------------------------------------")
        print(f"Agent                | {self.vehicle.vehicle_type.upper()}")
        print(f"Current Lane         | {self.lane.lane_id}")
        print(f"Speed                | {round(self.current_speed,2)} m/s")
        print(f"Action ID            | {action}")
        print(f"Action Meaning       | {action_map.get(action,'UNKNOWN')}")
        print("================================================")

        print("\nSTATE VECTOR DESCRIPTION")
        print("[front_dist, rear_dist, vehicles_ahead, vehicles_behind, lane_density, blocked_time, speed, slow_vehicle_ahead, adjacent_lane_free, front_vehicle_type]")

        print("\nSTATE VECTOR VALUES")
        print(state)
        print("\n")

    # --------------------------------------------------

    def vehicle_priority(self, v):

        if v.vehicle_type == "truck":
            return 1
        if v.vehicle_type == "car":
            return 2
        if v.vehicle_type == "police":
            return 10
        if v.vehicle_type == "ambulance":
            return 12

        return 1

    # --------------------------------------------------

    def lane_weight(self, lane_id, vehicles):

        weight = 0

        for v, c in vehicles:

            if c.lane.lane_id == lane_id:
                weight += self.vehicle_priority(v)

        return weight

    # --------------------------------------------------

    def get_lane_by_id(self, lane_id):

        for lane in self.graph.lanes:
            if lane.lane_id == lane_id:
                return lane

        return None

    # --------------------------------------------------

    def get_adjacent_lane(self):

        lane_id = self.lane.lane_id

        if lane_id.endswith("0"):
            return lane_id[:-1] + "1"

        if lane_id.endswith("1"):
            return lane_id[:-1] + "0"

        return None

    # --------------------------------------------------

    def start_lane_change(self, target_lane):

        if self.lane_changing:
            return

        self.lane_changing = True
        self.target_lane = target_lane
        self.lane_change_progress = 0

    # --------------------------------------------------

    def apply_lane_change(self):

        self.lane_change_progress += self.lane_change_speed

        if self.lane_change_progress >= 1:

            self.lane = self.target_lane
            self.lane_changing = False
            self.target_lane = None
            self.lane_change_progress = 0
            return

        x1, y1 = self.lane.interpolate(self.t)
        x2, y2 = self.target_lane.interpolate(self.t)

        p = self.lane_change_progress

        self.vehicle.x = (1 - p) * x1 + p * x2
        self.vehicle.y = (1 - p) * y1 + p * y2

    # --------------------------------------------------

    def drl_lane_decision(self, vehicles):

        if self.drl_policy is None:
            self.drl_policy = DRLPolicy()
            self.drl_encoder = StateEncoder()

        state = self.drl_encoder.encode(self, vehicles)
        action = self.drl_policy.act(state)

        # print decision occasionally
        self.log_timer += 1
        if self.log_timer >= 20:
            self.print_emv_decision(state, action)
            self.log_timer = 0

        # --------------------------------------------------
        # EMERGENCY OVERTAKE OVERRIDE
        # --------------------------------------------------

        if self.front_vehicle and self.front_distance:

            if self.front_distance < 100:

                if self.front_vehicle.vehicle_type in ["car", "truck"]:

                    if self.adjacent_lane_safe(vehicles):

                        if self.vehicle.lane_change_cooldown == 0:

                            target_lane = self.get_lane_by_id(
                                self.get_adjacent_lane()
                            )

                            if target_lane:

                                self.start_lane_change(target_lane)
                                self.vehicle.lane_change_cooldown = 120
                                return

        # ---------------------------------------------
        # LANE CHANGE
        # ---------------------------------------------

        if action == 1:

            if self.front_vehicle is None:
                return

            if self.front_distance is None:
                return

            if self.front_distance > 120:
                return

            if self.vehicle.lane_change_cooldown > 0:
                return

            if self.adjacent_lane_safe(vehicles):

                target_lane = self.get_lane_by_id(
                    self.get_adjacent_lane()
                )

                if target_lane:
                    self.start_lane_change(target_lane)
                    self.vehicle.lane_change_cooldown = 120

        # ---------------------------------------------
        # BRAKE
        # ---------------------------------------------

        elif action == 2:
            self.current_speed *= 0.7

        # ---------------------------------------------
        # ACCELERATE
        # ---------------------------------------------

        elif action == 3:
            self.current_speed = min(
                self.current_speed * 1.1,
                self.desired_speed * 1.5
            )

    # --------------------------------------------------

    def vehicle_ahead(self, vehicles):

        nearest = None
        nearest_vehicle = None

        for v, c in vehicles:

            if c is self:
                continue

            if c.lane == self.lane and c.t > self.t:

                d = (c.t - self.t) * self.lane.length

                if nearest is None or d < nearest:
                    nearest = d
                    nearest_vehicle = v

        self.front_vehicle = nearest_vehicle
        self.front_distance = nearest

        return nearest

    # --------------------------------------------------

    def adjacent_lane_safe(self, vehicles):

        target_lane_id = self.get_adjacent_lane()

        if target_lane_id is None:
            return False

        for v, c in vehicles:

            if c is self:
                continue

            if c.lane.lane_id != target_lane_id:
                continue

            d = abs((c.t - self.t) * self.lane.length)

            if d < self.safe_distance:
                return False

        return True

    # --------------------------------------------------

    def emergency_vehicle_behind(self, vehicles):

        for v, c in vehicles:

            if c is self:
                continue

            if not (v.is_emergency or v.vehicle_type == "police"):
                continue

            if c.lane.lane_id[0] != self.lane.lane_id[0]:
                continue

            if c.t < self.t:

                d = (self.t - c.t) * self.lane.length

                if d < 250:
                    return True

        return False

    # --------------------------------------------------

    def cooperative_yield(self, vehicles):

        if not self.emergency_vehicle_behind(vehicles):
            return

        adj = self.get_adjacent_lane()

        if adj is None:
            return

        w1 = self.lane_weight(self.lane.lane_id, vehicles)
        w2 = self.lane_weight(adj, vehicles)

        if w1 < w2:
            self.current_speed *= 0.6

    # --------------------------------------------------

    def update(self, signal=None, vehicles=None):

        prev_x = self.vehicle.x
        prev_y = self.vehicle.y

        if self.vehicle.lane_change_cooldown > 0:
            self.vehicle.lane_change_cooldown -= 1

        # EMV detection logging
        self.print_emv_detection()

        cx = 512
        cy = 384

        STOP_LEFT = cx - 165
        STOP_RIGHT = cx + 145
        STOP_TOP = cy - 235
        STOP_BOTTOM = cy + 70

        lane_id = self.lane.lane_id

        horizontal = ["W0", "W1", "E0", "E1"]
        vertical = ["N0", "N1", "S0", "S1"]

        x = self.vehicle.x
        y = self.vehicle.y

        # SIGNAL STOP

        if signal:

            if lane_id in ["W0","W1"] and not signal.is_horizontal_green():
                if x < STOP_LEFT and (x + self.current_speed) >= STOP_LEFT:
                    self.current_speed = 0
                    self.stopped = True
                    return

            if lane_id in ["E0","E1"] and not signal.is_horizontal_green():
                if x > STOP_RIGHT and (x - self.current_speed) <= STOP_RIGHT:
                    self.current_speed = 0
                    self.stopped = True
                    return

            if lane_id in ["N0","N1"] and not signal.is_vertical_green():
                if y < STOP_TOP and (y + self.current_speed) >= STOP_TOP:
                    self.current_speed = 0
                    self.stopped = True
                    return

            if lane_id in ["S0","S1"] and not signal.is_vertical_green():
                if y > STOP_BOTTOM and (y - self.current_speed) <= STOP_BOTTOM:
                    self.current_speed = 0
                    self.stopped = True
                    return

        if self.stopped:

            if lane_id in horizontal and signal.is_horizontal_green():
                self.stopped = False
            elif lane_id in vertical and signal.is_vertical_green():
                self.stopped = False
            else:
                return

        if vehicles:

            d = self.vehicle_ahead(vehicles)

            if d and d < self.safe_distance:

                self.current_speed *= 0.7

                if self.vehicle.is_emergency:
                    self.vehicle.blocked_time += 1

            else:

                self.current_speed = self.desired_speed
                self.vehicle.blocked_time = 0

        if vehicles and self.vehicle.is_emergency and LANE_MODE == "DRL":

            if not self.lane_changing:

                if self.vehicle.blocked_time > 12:

                    if self.adjacent_lane_safe(vehicles):

                        target_lane = self.get_lane_by_id(
                            self.get_adjacent_lane()
                        )

                        if target_lane:

                            self.start_lane_change(target_lane)
                            self.vehicle.blocked_time = 0

                else:

                    self.drl_lane_decision(vehicles)

        if vehicles and not self.vehicle.is_emergency:
            self.cooperative_yield(vehicles)

        safe_lane_zone = 0.15 < self.t < 0.85

        if vehicles and not self.vehicle.is_emergency and safe_lane_zone:

            if not self.lane_changing and self.vehicle.lane_change_cooldown == 0:

                if self.front_vehicle and self.front_distance < 120:

                    if self.front_distance < self.safe_distance * 2:

                        if self.adjacent_lane_safe(vehicles):

                            target_lane = self.get_lane_by_id(
                                self.get_adjacent_lane()
                            )

                            if target_lane:

                                self.start_lane_change(target_lane)
                                self.vehicle.lane_change_cooldown = 120

        self.t += self.current_speed / self.lane.length

        if self.t >= 1:

            if self.lane.next_lanes:
                self.lane = random.choice(self.lane.next_lanes)

            self.t = 0.02

        if self.lane_changing:

            self.apply_lane_change()

        else:

            x, y = self.lane.interpolate(self.t)
            self.vehicle.x = x
            self.vehicle.y = y

        dx = self.vehicle.x - prev_x
        dy = self.vehicle.y - prev_y

        if abs(dx) > 0.001 or abs(dy) > 0.001:
            self.vehicle.angle = math.degrees(math.atan2(-dx, -dy))