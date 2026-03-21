from stable_baselines3 import PPO
import numpy as np


class DRLPolicy:

    def __init__(self, model_path="models/drl_lane_agent_v2.zip"):

        self.model = None

        try:
            self.model = PPO.load(model_path)
            print("✅ DRL model loaded:", model_path)

        except Exception as e:
            print("⚠️ DRL model not found — using random policy")
            print(e)

    # --------------------------------------------------

    def act(self, state):

        # fallback if model not loaded
        if self.model is None:
            return np.random.randint(0, 4)

        state = np.array(state).astype(np.float32)

        action, _ = self.model.predict(state, deterministic=True)

        return int(action)