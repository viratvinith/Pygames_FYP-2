import os

# disable graphics for faster training
os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame
pygame.init()
pygame.display.set_mode((1,1))

from stable_baselines3 import PPO

from drl2.env_emv import EMVEnvironment
from drl2.config import EPISODES, STEPS_PER_EPISODE


MODEL_NAME = "models/mcars"


def train():

    print("=================================")
    print("DRL2 TRAINING STARTED")
    print("=================================")

    env = EMVEnvironment()

    total_steps = EPISODES * STEPS_PER_EPISODE
    print("Total training steps:", total_steps)

    # Start training from scratch
    model = PPO(
        "MlpPolicy",
        env,
        verbose=1,
        learning_rate=0.0003,
        gamma=0.99,
        n_steps=256,
        batch_size=64,
        tensorboard_log="./ppo_tensorboard/"
    )

    model.learn(total_timesteps=total_steps)

    os.makedirs("models", exist_ok=True)

    model.save(MODEL_NAME)

    print("=================================")
    print("TRAINING FINISHED")
    print("Model saved →", MODEL_NAME + ".zip")
    print("=================================")


if __name__ == "__main__":
    train()