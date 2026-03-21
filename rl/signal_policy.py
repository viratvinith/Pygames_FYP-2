import torch
import numpy as np

from rl.marl_agent import MARLAgent


class SignalPolicy:

    def __init__(self, model_path="models/signal_agent.pth"):

        self.state_size = 12
        self.action_size = 3

        self.agent = MARLAgent(self.state_size, self.action_size)

        self.agent.model.load_state_dict(
            torch.load(model_path, map_location="cpu")
        )

        self.agent.model.eval()

    def act(self, state):

        state = torch.FloatTensor(state)

        with torch.no_grad():

            q_values = self.agent.model(state)

        return torch.argmax(q_values).item()