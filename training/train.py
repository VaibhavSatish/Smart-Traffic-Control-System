import csv
from pathlib import Path
import pickle
import sys
import gymnasium as gym
import sumo_rl
import numpy as np

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from agent.custom_reward import custom_reward
from agent.q_learning import QLearningTrafficAgent, get_state
from evaluation.output_paths import create_run_directory


def train(
    output_dir: Path | None = None,
    num_episodes: int | None = None,
    training_seed: int = 123,
):
    if output_dir is None:
        output_dir = create_run_directory("q_learning_training")

    env = gym.make(
        "sumo-rl-v0",
        net_file=str(REPOSITORY_ROOT / "sumo/intersection.net.xml"),
        route_file=str(REPOSITORY_ROOT / "sumo/routes.rou.xml"),
        use_gui=False,
        num_seconds=600,
        reward_fn=custom_reward,
    )
    np.random.seed(training_seed)
    agent = QLearningTrafficAgent(seed=training_seed)
    if (num_episodes is None):
        num_episodes = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    episode_rewards = []

    for episode in range(num_episodes):
        observation, info = env.reset(seed=training_seed + episode)
        state = get_state(observation)
        total_reward = 0
        done = False

        while not done:
            action = agent.choose_action(state)
            next_observation, reward, terminated, truncated, info = env.step(action)
            done = terminated or truncated
            next_state = get_state(next_observation)
            agent.learn(state, action, reward, next_state, done)
            total_reward += reward
            state = next_state

        agent.decay_exploration()
        episode_rewards.append(total_reward)
        print(
            f"Episode {episode + 1}/{num_episodes} | "
            f"Total Reward: {total_reward:.2f} | "
            f"Epsilon: {agent.epsilon:.3f}"
        )

    q_table_path = output_dir / "q_table.pkl"
    with q_table_path.open("wb") as f:
        pickle.dump(dict(agent.q_table), f)

    rewards_path = output_dir / "training_rewards.csv"
    with rewards_path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["episode", "total_reward"])
        for i, reward in enumerate(episode_rewards):
            writer.writerow([i + 1, reward])

    env.close()
    print(f"\nTraining artifacts saved to {output_dir}")
    return agent, output_dir


if __name__ == "__main__":
    train()