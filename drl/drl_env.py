
import pygame

# ------------------------------------------------
# Initialize pygame safely for headless training
# ------------------------------------------------

pygame.init()
pygame.display.set_mode((1, 1))

import numpy as np

# ------------------------------------------------
# Enable training mode (disables graphics)
# ------------------------------------------------

import env.config as config
config.TRAINING_MODE = True

# ------------------------------------------------
# Import simulator components
# ------------------------------------------------

from env.simulation import Simulation
from drl.drl_state import DRLStateEncoder
from drl.drl_reward import DRLReward


class DRLEnv:

    def __init__(self):

        # create simulator
        self.sim = Simulation(1024, 768)

        # state encoder
        self.encoder = DRLStateEncoder()

        # reward calculator
        self.reward_fn = DRLReward()

        # emergency vehicle controller
        self.current_controller = None

    # ------------------------------------------------
    # RESET ENVIRONMENT
    # ------------------------------------------------

    def reset(self):

        # restart simulation
        self.sim = Simulation(1024, 768)

        self.current_controller = None

        # find first emergency vehicle
        for vehicle, controller in self.sim.vehicles:

            if vehicle.is_emergency:

                self.current_controller = controller
                break

        # fallback (should never happen)
        if self.current_controller is None:
            self.current_controller = self.sim.vehicles[0][1]

        # encode initial state
        state = self.encoder.encode(
            self.current_controller,
            self.sim.vehicles
        )

        return state

    # ------------------------------------------------
    # STEP FUNCTION
    # ------------------------------------------------

    def step(self, action):

        controller = self.current_controller

        # ------------------------------------------------
        # APPLY ACTION
        # ------------------------------------------------

        # 0 = keep lane
        # 1 = change lane
        # 2 = slow down
        # 3 = accelerate

        if action == 1:

            if controller.adjacent_lane_safe(self.sim.vehicles):

                target_lane = controller.get_lane_by_id(
                    controller.get_adjacent_lane()
                )

                if target_lane:
                    controller.start_lane_change(target_lane)

        elif action == 2:

            controller.current_speed *= 0.7

        elif action == 3:

            controller.current_speed *= 1.1

        # ------------------------------------------------
        # UPDATE SIMULATION
        # ------------------------------------------------

        self.sim.update()

        # ------------------------------------------------
        # GET NEXT STATE
        # ------------------------------------------------

        state = self.encoder.encode(
            controller,
            self.sim.vehicles
        )

        # ------------------------------------------------
        # CALCULATE REWARD
        # ------------------------------------------------

        reward = self.reward_fn.compute(
            controller,
            self.sim.vehicles
        )

        # ------------------------------------------------
        # CHECK TERMINATION
        # ------------------------------------------------

        done = False

        # episode ends when vehicle reaches end of lane
        if controller.t > 0.98:
            done = True

        return state, reward, done

