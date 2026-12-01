
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"

# Find the latest candidate comparison CSV
csv_files = list(RESULTS_DIR.glob("candidate_evaluations_*/candidate_comparison.csv"))

if not csv_files:
    raise FileNotFoundError("No candidate_comparison.csv found in results/")

input_file = max(csv_files, key=lambda p: p.stat().st_mtime)

# Output directory
output_dir = RESULTS_DIR / "final_graphs"
output_dir.mkdir(parents=True, exist_ok=True)

# Load evaluation results
df = pd.read_csv(input_file)

# Calculate average metrics for each controller
metrics = [
    "avg_waiting_time",
    "avg_vehicle_waiting_time",
    "avg_stopped",
    "avg_speed",
]

# Combine the differently named system waiting-time columns
df["avg_waiting_time"] = df["avg_waiting_time"].fillna(
    df["avg_total_waiting_time"]
)

summary = df.groupby("candidate")[metrics].mean().reset_index()

# Save summary table
summary.to_csv(output_dir / "summary_table.csv", index=False)

# Graph labels and titles
graph_info = {
    "avg_waiting_time": (
        "Average System Waiting Time",
        "Waiting Time (seconds)",
        "lower"
    ),
    "avg_vehicle_waiting_time": (
        "Average Vehicle Waiting Time",
        "Waiting Time (seconds)",
        "lower"
    ),
    "avg_stopped": (
        "Average Number of Stopped Vehicles",
        "Stopped Vehicles",
        "lower"
    ),
    "avg_speed": (
        "Average Vehicle Speed",
        "Speed",
        "higher"
    ),
}

# Generate graphs
for metric, (title, ylabel, preference) in graph_info.items():
    plt.figure(figsize=(9, 5))

    plt.bar(summary["candidate"], summary[metric])

    plt.title(title)
    plt.xlabel("Controller")
    plt.ylabel(ylabel)
    plt.grid(axis="y", alpha=0.3)

    plt.tight_layout()

    filename = metric + ".png"
    plt.savefig(output_dir / filename, dpi=300)
    plt.close()

# Display results
print("\nAVERAGE RESULTS")
print(summary.round(3).to_string(index=False))

print(f"\nGraphs and table saved to: {output_dir}")
