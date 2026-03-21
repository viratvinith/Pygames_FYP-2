class DRLReward:

    def compute(self, controller, vehicles):

        reward = 0

        # ------------------------------------------------
        # reward forward progress
        # ------------------------------------------------

        reward += controller.current_speed * 0.5

        # ------------------------------------------------
        # penalize blocking vehicle
        # ------------------------------------------------

        if controller.front_distance and controller.front_distance < 50:
            reward -= 2

        # ------------------------------------------------
        # reward successful overtaking
        # ------------------------------------------------

        if controller.front_distance and controller.front_distance > 120:
            reward += 1

        # ------------------------------------------------
        # reward lane change success
        # ------------------------------------------------

        if controller.lane_changing:
            reward += 0.5

        # ------------------------------------------------
        # penalize dangerous situation
        # ------------------------------------------------

        if controller.front_distance and controller.front_distance < 20:
            reward -= 5

        return reward