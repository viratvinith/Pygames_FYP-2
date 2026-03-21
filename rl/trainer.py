# rl/trainer.py

import numpy as np
import os
import torch

from rl.traffic_env import TrafficEnv
from rl.marl_agent import MARLAgent
from rl.replay_buffer import ReplayBuffer


class Trainer:

    def __init__(self):

        # environment
        self.env = TrafficEnv()

        # state + action sizes
        self.state_size = 12
        self.action_size = 3

        # MARL agents (4 signals)
        self.agents = [
            MARLAgent(self.state_size, self.action_size),
            MARLAgent(self.state_size, self.action_size),
            MARLAgent(self.state_size, self.action_size),
            MARLAgent(self.state_size, self.action_size)
        ]

        # replay memory
        self.buffer = ReplayBuffer(capacity=10000)

        self.batch_size = 64

    # ------------------------------------------------

    def train(self, episodes=10):

        print("Starting training...")

        for episode in range(episodes):

            state = self.env.reset()

            total_reward = 0
            done = False

            while not done:

                actions = []

                # each agent decides action
                for agent in self.agents:
                    action = agent.act(state)
                    actions.append(action)

                # simple coordination: choose majority action
                action = max(set(actions), key=actions.count)

                next_state, reward, done, _ = self.env.step(action)

                # store experience
                self.buffer.push(state, action, reward, next_state)

                state = next_state
                total_reward += reward

                # train agents if enough samples
                if len(self.buffer) >= self.batch_size:

                    states, actions_b, rewards, next_states = \
                        self.buffer.sample(self.batch_size)

                    for i in range(self.batch_size):

                        for agent in self.agents:
                            agent.train(
                                states[i],
                                actions_b[i],
                                rewards[i],
                                next_states[i]
                            )

            print(f"Episode {episode}  Reward: {total_reward}")

        # ------------------------------------------------
        # SAVE TRAINED MODEL
        # ------------------------------------------------

        os.makedirs("models", exist_ok=True)

        torch.save(
            self.agents[0].model.state_dict(),
            "models/signal_agent.pth"
        )

        print("\nTraining finished.")
        print("Model saved to: models/signal_agent.pth")