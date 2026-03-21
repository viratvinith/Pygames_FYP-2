import random
import json
import time

from env.vehicle import Vehicle
from env.road import Road
from env.lane_graph import LaneGraph
from env.vehicle_controller import VehicleController
from env.signal import TrafficSignal
from env.config import LANE_MODE


class Simulation:

    def __init__(self, width, height):

        self.width = width
        self.height = height

        self.road = Road(width, height)
        self.graph = LaneGraph(width // 2, height // 2)
        self.signal = TrafficSignal()

        self.vehicles = []

        # EMV PREEMPTION STATE
        self.emv_active = False
        self.emv_direction = None
        self.emv_extend_time = 0
        self.emv_extend_done = False

        # SIMULATION CONSTANTS
        self.PIXEL_TO_METER = 0.25
        self.FPS = 60

        # METRIC TRACKING
        self.metrics = {
            "horizontal": {"time": [], "speed": []},
            "vertical": {"time": [], "speed": []}
        }

        self.spawn_time = {}

        self.metric_timer = 0
        self.metric_interval = 10 * self.FPS

        # BASELINE METRICS
        self.baseline_metrics = {
            "horizontal": {"speed": 0, "time": 0},
            "vertical": {"speed": 0, "time": 0}
        }

        # VEHICLE SPAWN
        vehicle_types = (
            ["truck"] * 5 +
            ["car"] * 10 +
            ["police"] * 3 +
            ["ambulance"] * 2
        )

        random.shuffle(vehicle_types)

        for vtype in vehicle_types:

            is_emergency = vtype in ["police", "ambulance"]

            lane = self.graph.random_lane()

            vehicle = Vehicle(
                lane.start[0],
                lane.start[1],
                vehicle_type=vtype,
                is_emergency=is_emergency
            )

            controller = VehicleController(vehicle, lane, self.graph)

            self.spawn_time[vehicle] = time.time()

            self.vehicles.append((vehicle, controller))

    # --------------------------------------------------
    # EMV DETECTION
    # --------------------------------------------------

    def check_emergency_preemption(self):

        if self.emv_active:
            return

        cx = self.road.cx
        cy = self.road.cy

        left_safe = cx - self.road.SAFE_LEFT_OFFSET
        right_safe = cx + self.road.SAFE_RIGHT_OFFSET
        top_safe = cy - self.road.SAFE_TOP_OFFSET
        bottom_safe = cy + self.road.SAFE_BOTTOM_OFFSET

        for vehicle, controller in self.vehicles:

            if not vehicle.is_emergency:
                continue

            x = vehicle.x
            y = vehicle.y
            speed = controller.current_speed
            lane = controller.lane.lane_id

            if lane in ["W0", "W1"] and x > left_safe:
                self.trigger_emv(vehicle, speed, abs(cx - x), "WEST")

            elif lane in ["E0", "E1"] and x < right_safe:
                self.trigger_emv(vehicle, speed, abs(x - cx), "EAST")

            elif lane in ["N0", "N1"] and y > top_safe:
                self.trigger_emv(vehicle, speed, abs(cy - y), "NORTH")

            elif lane in ["S0", "S1"] and y < bottom_safe:
                self.trigger_emv(vehicle, speed, abs(y - cy), "SOUTH")

    # --------------------------------------------------

    def trigger_emv(self, vehicle, speed, dist_pixels, direction):

        dist_m = dist_pixels * self.PIXEL_TO_METER

        time_frames = dist_pixels / max(speed, 0.1)
        time_seconds = round(time_frames / self.FPS, 2)

        print("\n🚑 EMV detected from", direction)
        print("Distance:", round(dist_m, 2), "meters")
        print("Time to intersection:", time_seconds, "seconds")

        self.emv_active = True
        self.emv_direction = direction
        self.emv_extend_time = int(time_seconds) + 1

        msg = f"EMV ({vehicle.vehicle_type}) approaching — extending {self.emv_extend_time}s"
        self.road.set_emv_message(direction, msg)

    # --------------------------------------------------

    def apply_emv_preemption(self):

        if not self.emv_active:
            return

        if self.emv_direction in ["WEST", "EAST"]:

            if self.signal.is_horizontal_green() and not self.emv_extend_done:

                print("🚦 Extending HORIZONTAL GREEN")

                self.signal.timer += self.emv_extend_time
                self.emv_extend_done = True

        else:

            if self.signal.is_vertical_green() and not self.emv_extend_done:

                print("🚦 Extending VERTICAL GREEN")

                self.signal.timer += self.emv_extend_time
                self.emv_extend_done = True

    # --------------------------------------------------
    # METRIC COMPUTATION
    # --------------------------------------------------

    def compute_metrics(self):

        cx = self.road.cx
        cy = self.road.cy

        left_entry = cx - self.road.SAFE_LEFT_OFFSET
        right_entry = cx + self.road.SAFE_RIGHT_OFFSET
        top_entry = cy - self.road.SAFE_TOP_OFFSET
        bottom_entry = cy + self.road.SAFE_BOTTOM_OFFSET

        for vehicle, controller in self.vehicles:

            if not vehicle.is_emergency:
                continue

            x = vehicle.x
            y = vehicle.y

            if vehicle not in self.spawn_time:
                continue

            start = self.spawn_time[vehicle]

            if x < 0 or x > self.width:

                travel_time = time.time() - start
                if travel_time < 5:
                    continue

                distance_pixels = self.width
                distance_m = distance_pixels * self.PIXEL_TO_METER
                speed_kmh = (distance_m / travel_time) * 3.6

                self.metrics["horizontal"]["time"].append(round(travel_time, 2))
                self.metrics["horizontal"]["speed"].append(round(speed_kmh, 2))

                del self.spawn_time[vehicle]

            elif y < 0 or y > self.height:

                travel_time = time.time() - start
                if travel_time < 5:
                    continue

                distance_pixels = self.height
                distance_m = distance_pixels * self.PIXEL_TO_METER
                speed_kmh = (distance_m / travel_time) * 3.6

                self.metrics["vertical"]["time"].append(round(travel_time, 2))
                self.metrics["vertical"]["speed"].append(round(speed_kmh, 2))

                del self.spawn_time[vehicle]

    # --------------------------------------------------

    def get_lane_statistics(self):

        stats = {}

        lane_ids = ["W0","W1","E0","E1","N0","N1","S0","S1"]

        for lid in lane_ids:
            stats[lid] = {
                "cars":0,
                "trucks":0,
                "police":0,
                "ambulance":0,
                "queue":0,
                "speed_sum":0,
                "count":0
            }

        for vehicle, controller in self.vehicles:

            lane = controller.lane.lane_id

            if lane not in stats:
                continue

            stats[lane]["count"] += 1
            stats[lane]["speed_sum"] += controller.current_speed

            if vehicle.vehicle_type == "car":
                stats[lane]["cars"] += 1
            elif vehicle.vehicle_type == "truck":
                stats[lane]["trucks"] += 1
            elif vehicle.vehicle_type == "police":
                stats[lane]["police"] += 1
            elif vehicle.vehicle_type == "ambulance":
                stats[lane]["ambulance"] += 1

            if controller.stopped:
                stats[lane]["queue"] += 1

        return stats

    # --------------------------------------------------

    def update(self):

        self.signal.update()

        for vehicle, controller in self.vehicles:
            controller.update(self.signal, self.vehicles)

        self.check_emergency_preemption()
        self.apply_emv_preemption()

        self.compute_metrics()

        # BASELINE METRIC FETCH
        self.metric_timer += 1

        if self.metric_timer >= self.metric_interval:

            self.metric_timer = 0

            try:
                with open("/home/vinith/Desktop/SEM-8/demo/MARL5/MARL4/MARL/baseline_metrics.json") as f:
                    self.baseline_metrics = json.load(f)
            except:
                pass

    # --------------------------------------------------

    def detect_ev_lanes(self):

        data = {
            "NORTH": False,
            "SOUTH": False,
            "EAST": False,
            "WEST": False,
            "ev_count": 0,
            "total": len(self.vehicles)
        }

        for vehicle, controller in self.vehicles:
            if vehicle.is_emergency:
                data["ev_count"] += 1

        return data

    # --------------------------------------------------

    def draw(self, screen):

        ev_data = self.detect_ev_lanes()

        lane_stats = self.get_lane_statistics()

        ev_data["signal_phase"] = self.signal.phase
        ev_data["signal_timer"] = self.signal.timer

        ev_data["marl_metrics"] = self.metrics
        ev_data["baseline_metrics"] = self.baseline_metrics

        self.road.draw(screen, ev_data, lane_stats)

        for vehicle, controller in self.vehicles:
            vehicle.draw(screen)