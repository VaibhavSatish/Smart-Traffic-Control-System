from pathlib import Path
import csv

import agent.custom_reward as reward_module
from training.train import train


CANDIDATES = {
    "A": {
        "waiting": 0.5,
        "queue": 1.0,
        "throughput": 1.0,
        "switching": 1.0,
    },
    "B": {
        "waiting": 0.5,
        "queue": 1.0,
        "throughput": 1.5,
        "switching": 1.0,
    },
    "C": {
        "waiting": 0.5,
        "queue": 1.0,
        "throughput": 0.5,
        "switching": 1.0,
    },
}


def main():
    tuning_dir = Path("results/quick_tuning")
    tuning_dir.mkdir(parents=True, exist_ok=True)

    summary = []

    for name, weights in CANDIDATES.items():
        print(f"\n{'=' * 50}")
        print(f"TESTING CANDIDATE {name}")
        print(weights)
        print("=" * 50)

        reward_module.WAITING_WEIGHT = weights["waiting"]
        reward_module.QUEUE_WEIGHT = weights["queue"]
        reward_module.THROUGHPUT_WEIGHT = weights["throughput"]
        reward_module.SWITCHING_WEIGHT = weights["switching"]

        _, output_dir = train(num_episodes=10)

        summary.append({
            "candidate": name,
            **weights,
            "output_dir": str(output_dir),
        })

    summary_path = tuning_dir / "candidates.csv"

    with summary_path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=summary[0].keys())
        writer.writeheader()
        writer.writerows(summary)

    print("\nAll candidates trained.")
    print(f"Candidate summary saved to {summary_path}")


if __name__ == "__main__":
    main()