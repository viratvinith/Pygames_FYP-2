
import torch
import torch.optim as optim

from drl.ppo_agent import PPOAgent
from drl.drl_env import DRLEnv


class Trainer:

    def __init__(self):

        self.env = DRLEnv()

        self.agent = PPOAgent()

        self.optimizer = optim.Adam(
            self.agent.parameters(),
            lr=0.0003
        )

        self.gamma = 0.99

    # ------------------------------------------------

    def train(self, episodes=400):

        print("Starting DRL training...\n")

        for episode in range(episodes):

            state = self.env.reset()

            done = False

            total_reward = 0

            while not done:

                state_tensor = torch.FloatTensor(state)

                probs, value = self.agent(state_tensor)

                action = torch.multinomial(probs, 1).item()

                next_state, reward, done = self.env.step(action)

                # simple policy gradient loss
                loss = -torch.log(probs[action]) * reward

                self.optimizer.zero_grad()
                loss.backward()
                self.optimizer.step()

                state = next_state

                total_reward += reward

            print(f"Episode {episode} reward {round(total_reward,2)}")

        torch.save(
            self.agent.state_dict(),
            "models/drl_lane_agent.pth"
        )

        print("\nDRL model saved to models/drl_lane_agent.pth")


# ------------------------------------------------
# MAIN EXECUTION
# ------------------------------------------------

if __name__ == "__main__":

    trainer = Trainer()

    # start with small episodes for testing
    trainer.train(episodes=400)

