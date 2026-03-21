import torch
import torch.nn as nn


class PPOAgent(nn.Module):

    def __init__(self, state_size=8, action_size=4):

        super().__init__()

        self.actor = nn.Sequential(
            nn.Linear(state_size, 64),
            nn.ReLU(),
            nn.Linear(64, 64),
            nn.ReLU(),
            nn.Linear(64, action_size),
            nn.Softmax(dim=-1)
        )

        self.critic = nn.Sequential(
            nn.Linear(state_size, 64),
            nn.ReLU(),
            nn.Linear(64, 1)
        )

    def forward(self, state):

        policy = self.actor(state)
        value = self.critic(state)

        return policy, value