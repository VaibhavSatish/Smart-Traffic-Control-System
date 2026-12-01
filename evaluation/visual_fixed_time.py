from pathlib import Path
import sys
import gymnasium as gym
import sumo_rl

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from controllers.fixed_time import fixed_time_action

env = gym.make(
    "sumo-rl-v0",
    net_file=str(ROOT / "sumo/intersection.net.xml"),
    route_file=str(ROOT / "sumo/routes.rou.xml"),
    use_gui=True,
    num_seconds=600,
    sumo_seed=42,
)

obs, info = env.reset()
done = False
step = 0

while not done:
    action = fixed_time_action(step)
    obs, reward, terminated, truncated, info = env.step(action)
    done = terminated or truncated
    step += 1

env.close()
