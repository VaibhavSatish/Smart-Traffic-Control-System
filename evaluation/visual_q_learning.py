from pathlib import Path
import sys
import pickle
import gymnasium as gym
import sumo_rl

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from agent.q_learning import QLearningTrafficAgent, get_state
from agent.custom_reward import custom_reward

Q_TABLE = ROOT / "results/q_learning_training_20261130_224927/q_table.pkl"

env = gym.make(
    "sumo-rl-v0",
    net_file=str(ROOT / "sumo/intersection.net.xml"),
    route_file=str(ROOT / "sumo/routes.rou.xml"),
    use_gui=True,
    num_seconds=600,
    sumo_seed=42,
    reward_fn=custom_reward,
)

agent = QLearningTrafficAgent()
with Q_TABLE.open("rb") as f:
    agent.q_table.update(pickle.load(f))

agent.epsilon = 0
obs, info = env.reset()
done = False

while not done:
    state = get_state(obs)
    action = agent.choose_action(state)
    obs, reward, terminated, truncated, info = env.step(action)
    done = terminated or truncated

env.close()
