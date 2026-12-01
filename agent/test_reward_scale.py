import gymnasium as gym
import sumo_rl

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from agent.custom_reward import custom_reward

env = gym.make(
    "sumo-rl-v0",
    net_file=str(ROOT / "sumo/intersection.net.xml"),
    route_file=str(ROOT / "sumo/routes.rou.xml"),
    use_gui=False,
    num_seconds=30,
    sumo_seed=42,
    reward_fn=custom_reward,
)

observation, info = env.reset()

for step in range(30):
    action = env.action_space.sample()
    observation, reward, terminated, truncated, info = env.step(action)

    if terminated or truncated:
        break

env.close()