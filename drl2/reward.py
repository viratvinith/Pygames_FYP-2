import math


class RewardFunction:

    def compute(self, vehicle, prev_pos, action):

        prev_x, prev_y = prev_pos

        dx = vehicle.x - prev_x
        dy = vehicle.y - prev_y

        progress = math.sqrt(dx * dx + dy * dy)

        reward = 0

        # --------------------------------
        # MOVEMENT REWARD
        # --------------------------------

        reward += progress * 8

        # --------------------------------
        # SPEED REWARD
        # --------------------------------

        reward += vehicle.speed * 0.5

        # --------------------------------
        # EMERGENCY PRIORITY
        # --------------------------------

        if vehicle.is_emergency:
            reward += progress * 8

        # --------------------------------
        # BLOCKED PENALTY
        # --------------------------------

        reward -= vehicle.blocked_time * 0.1

        if vehicle.blocked_time > 20:
            reward -= 3

        if vehicle.blocked_time > 40:
            reward -= 8

        # --------------------------------
        # LANE CHANGE REWARD
        # --------------------------------

        if action == 1:
            reward += 3

            if vehicle.blocked_time > 5:
                reward += 5

        # --------------------------------
        # OVERTAKE REWARD
        # --------------------------------

        if vehicle.is_emergency:

            if vehicle.blocked_time > 5 and vehicle.speed > 1.2:
                reward += 6

        # --------------------------------
        # BRAKING PENALTY
        # --------------------------------

        if action == 2:
            reward -= 1

        # --------------------------------
        # NON-EMV COOPERATION
        # --------------------------------

        if not vehicle.is_emergency:

            if vehicle.blocked_time == 0:
                reward += 2

        return reward