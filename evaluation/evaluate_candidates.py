import csv
from pathlib import Path

from evaluation.evaluate_agent import evaluate as evaluate_q_learning
from evaluation.evaluate_fixed_time import evaluate as evaluate_fixed_time
from evaluation.output_paths import create_run_directory


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]

SEEDS = [42, 43, 44, 45, 46]

CANDIDATES = {
    "A": "results/q_learning_training_20261130_223447/q_table.pkl",
    "B": "results/q_learning_training_20261130_223517/q_table.pkl",
    "C": "results/q_learning_training_20261130_223545/q_table.pkl",
    "D": "results/q_learning_training_20261130_224927/q_table.pkl",
    "E": "results/q_learning_training_20261130_230705/q_table.pkl",
}


def main():
    output_dir = create_run_directory("candidate_evaluations")
    all_results = []

    for candidate, q_table in CANDIDATES.items():
        print(f"\n{'=' * 50}")
        print(f"EVALUATING CANDIDATE {candidate}")
        print(f"{'=' * 50}")

        for seed in SEEDS:
            print(f"\nCandidate {candidate} | Seed {seed}")

            results = evaluate_q_learning(
    sumo_seed=seed,
    output_dir=output_dir / f"candidate_{candidate}",
    q_table_path=REPOSITORY_ROOT / q_table,
    label=f"candidate_{candidate}",
)

            all_results.append({
                "candidate": candidate,
                "seed": seed,
                **results,
            })

    # Evaluate fixed-time baseline once per seed
    for seed in SEEDS:
        print(f"\nFixed-time baseline | Seed {seed}")

        results = evaluate_fixed_time(
            sumo_seed=seed,
            output_dir=output_dir,
        )

        all_results.append({
            "candidate": "Fixed-time",
            "seed": seed,
            **results,
        })

    filename = output_dir / "candidate_comparison.csv"

    fieldnames = [
        "candidate",
        "seed",
        "total_reward",
        "avg_waiting_time",
        "avg_total_waiting_time",
        "avg_vehicle_waiting_time",
        "avg_stopped",
        "avg_speed",
    ]

    with filename.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_results)

    print(f"\nAll candidate results saved to {filename}")


if __name__ == "__main__":
    main()