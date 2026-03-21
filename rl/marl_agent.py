import random
import numpy as np

import torch
import torch.nn as nn
import torch.optim as optim


# ------------------------------------------------
# Neural Network for Q-learning
# ------------------------------------------------

class QNetwork(nn.Module):

    def __init__(self, state_size, action_size):

        super(QNetwork, self).__init__()

        self.fc1 = nn.Linear(state_size, 64)
        self.fc2 = nn.Linear(64, 64)
        self.fc3 = nn.Linear(64, action_size)

    def forward(self, x):

        x = torch.relu(self.fc1(x))
        x = torch.relu(self.fc2(x))
        return self.fc3(x)


# ------------------------------------------------
# MARL Signal Agent
# ------------------------------------------------

class MARLAgent:

    def __init__(self, state_size, action_size):

        self.state_size = state_size
        self.action_size = action_size

        self.gamma = 0.99
        self.learning_rate = 0.001

        self.epsilon = 1.0
        self.epsilon_decay = 0.995
        self.epsilon_min = 0.05

        self.device = torch.device("cpu")

        self.model = QNetwork(state_size, action_size).to(self.device)

        self.optimizer = optim.Adam(self.model.parameters(), lr=self.learning_rate)

        self.loss_fn = nn.MSELoss()

    # ------------------------------------------------

    def act(self, state):

        # epsilon-greedy exploration

        if random.random() < self.epsilon:
            return random.randrange(self.action_size)

        state = torch.FloatTensor(state).unsqueeze(0)

        with torch.no_grad():
            q_values = self.model(state)

        return torch.argmax(q_values).item()

    # ------------------------------------------------

    def train(self, state, action, reward, next_state):

        state = torch.FloatTensor(state).unsqueeze(0)
        next_state = torch.FloatTensor(next_state).unsqueeze(0)

        reward = torch.FloatTensor([reward])

        # current Q value
        q_values = self.model(state)
        current_q = q_values[0][action]

        # next Q value
        with torch.no_grad():
            next_q_values = self.model(next_state)
            max_next_q = torch.max(next_q_values)

        target_q = reward + self.gamma * max_next_q

        loss = self.loss_fn(current_q, target_q)

        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()

        # epsilon decay

        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay