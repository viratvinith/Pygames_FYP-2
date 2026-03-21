import numpy as np
from stable_baselines3 import PPO


class DRLPolicy:

    def __init__(self, model_path="models/mcars.zip"):

        try:
            self.model = PPO.load(model_path)
            print("✅ DRL2 model loaded:", model_path)

        except Exception as e:

            print("⚠️ DRL2 model not found — using random policy")
            print(e)
            self.model = None

    # --------------------------------------------------

    def act(self, state):

        # If model failed to load → random fallback
        if self.model is None:
            return np.random.randint(0, 4)

        state = np.array(state, dtype=np.float32)

        # PPO expects batch dimension
        state = state.reshape(1, -1)

        action, _ = self.model.predict(state, deterministic=True)

        return int(action[0])