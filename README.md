# Smart Traffic Control System

A reinforcement-learning traffic controller for a four-way SUMO intersection. The project compares a tabular **Q-learning** agent against a configurable **fixed-time** baseline using the Gymnasium/SUMO-RL environment.

The agent observes normalized traffic and signal-state information, then chooses between the available green phases. Its custom reward penalizes accumulated waiting time and queued vehicles, rewards throughput, and discourages unnecessary signal switching. Trained agents and fixed-time controllers are evaluated across repeated SUMO seeds.

## Features

- Four-way SUMO intersection with four incoming vehicle flows
- Tabular Q-learning with epsilon-greedy exploration
- Queue- and waiting-time-based state discretization
- Custom weighted reward function
- Configurable fixed-time and asymmetric phase splits
- Time-of-day fixed-time plans with shorter nighttime phases
- Scenario support for different traffic volumes and flow patterns
- Fixed-time and candidate-controller evaluation across seeds 42–46
- Timestamped training and evaluation artifacts
- Matplotlib result summaries and optional SUMO-GUI visualization

## Technologies

| Technology | Purpose |
|---|---|
| Python | Agent, training, evaluation, and plotting |
| SUMO 1.28.0 | Traffic simulation |
| SUMO-RL | Gymnasium integration for traffic signals |
| Gymnasium | Reinforcement-learning environment API |
| NumPy | Q-table and numerical operations |
| Pandas | Result tables and summaries |
| Matplotlib | Charts and graphs |
| SUMO-GUI / XQuartz | Optional graphical visualization on macOS |

## Project Structure

```text
Smart-Traffic-Control-System/
├── agent/
│   ├── q_learning.py          # State representation and tabular Q-learning
│   ├── custom_reward.py       # Waiting, queue, throughput, and switching reward
│   └── tune.py                # Trains reward-weight candidates
├── controllers/
│   └── fixed_time.py          # Fixed-time controller with asymmetric and time-of-day plans
├── evaluation/
│   ├── evaluate_agent.py      # Evaluates a trained Q-table
│   ├── evaluate_fixed_time.py # Evaluates fixed-time controllers and scenarios
│   ├── evaluate_candidates.py # Evaluates reward-tuning candidates
│   ├── run_comparison.py      # Compares controllers across seeds 42–46
│   ├── generate_results.py    # Generates final candidate summary graphs
│   ├── plot_comparison.py     # Plots controller comparison metrics
│   ├── plot_training.py       # Plots a training reward curve
│   ├── visual_q_learning.py   # Runs a trained agent in SUMO-GUI
│   └── visual_fixed_time.py   # Runs the fixed-time controller in SUMO-GUI
├── inspection_files/          # Environment, agent, reward, and throughput diagnostics
├── sumo/
│   ├── nodes.nod.xml
│   ├── edges.edg.xml
│   ├── intersection.net.xml
│   ├── routes.rou.xml
│   ├── simulation.sumocfg
│   └── gui_settings.xml
├── training/
│   └── train.py               # 600-second epsilon-greedy training episodes
├── results/                   # Timestamped runs and generated graphs
├── INSTRUCTIONS.md            # Detailed SUMO, SUMO-RL, and macOS setup guide
├── requirements.txt
└── README.md
```

## Requirements

- Python 3
- A working SUMO installation
- `SUMO_HOME` and `PYTHONPATH` configured for the local SUMO tools directory
- Python dependencies from `requirements.txt`

For macOS installation and environment setup, including SUMO-GUI and XQuartz, see [INSTRUCTIONS.md](INSTRUCTIONS.md).

## Setup

Create a virtual environment and install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Verify that SUMO and SUMO-RL are available:

```bash
sumo --version
python -c "import gymnasium, sumo_rl; print('Environment ready')"
```

Run commands from the repository root.

## Train the Agent

```bash
python training/train.py
```

The default is 350 episodes. Pass a custom episode count as an argument:

```bash
python training/train.py 100
```

Each episode lasts 600 simulation seconds using `sumo/intersection.net.xml` and `sumo/routes.rou.xml`. Training uses seed `123` and deterministic episode resets (`123 + episode`). Timestamped output directories contain the Q-table and reward CSV.

Training creates results similar to:

```text
results/q_learning_training_YYYYMMDD_HHMMSS/
├── q_table.pkl
└── training_rewards.csv
```

## Custom Reward

`agent/custom_reward.py` combines:

- Waiting-time increase: default weight `0.5`
- Total queue length: default weight `1.0`
- New throughput: default weight `0.5`
- Green-phase switching: default penalty weight `1.0`

The reward is:

```text
0.5 * (-waiting_time_delta)
+ 1.0 * (-queue_length)
+ 0.5 * (new_throughput)
- 1.0 * (phase_switch)
```

## Tune Reward Weights

```bash
python agent/tune.py
```

The script trains three reward-weight candidates for 10 episodes each and writes `results/quick_tuning/candidates.csv` plus normal timestamped training directories.

Evaluate the saved candidates across seeds 42–46:

```bash
python evaluation/evaluate_candidates.py
```

To summarize the latest candidate comparison and generate final graphs:

```bash
python evaluation/generate_results.py
```

Graphs are written to `results/final_graphs/`.

## Fixed-Time Controller

`controllers/fixed_time.py` supports:

- Symmetric phase durations
- Optional asymmetric phase durations
- Separate nighttime phase durations
- Automatic time-of-day plan switching
- Stateless fallback behavior for scenario and evaluation scripts

Example controller configuration:

```python
from controllers.fixed_time import FixedTimeController

controller = FixedTimeController(
    phase0_steps=6,
    phase1_steps=6,
    night_start_step=300,
    night_phase0_steps=3,
    night_phase1_steps=3,
)
```

Evaluate the fixed-time baseline:

```bash
python evaluation/evaluate_fixed_time.py
```

## Evaluate and Compare Controllers

Evaluate the configured trained Q-table:

```bash
python evaluation/evaluate_agent.py
```

Evaluate the fixed-time baseline:

```bash
python evaluation/evaluate_fixed_time.py
```

Compare both controllers across seeds 42–46:

```bash
python evaluation/run_comparison.py
```

The comparison creates a timestamped directory containing a combined CSV and one JSON metric file per controller and seed.

Plot the latest controller comparison:

```bash
python evaluation/plot_comparison.py
```

Plot a training reward CSV:

```bash
python evaluation/plot_training.py
```

Set `TRAINING_REWARD_CSV` in `evaluation/plot_training.py` to a desired timestamped training CSV.

## Run with SUMO-GUI

For the trained Q-learning agent:

```bash
python evaluation/visual_q_learning.py
```

For the fixed-time controller:

```bash
python evaluation/visual_fixed_time.py
```

A graphical setup such as XQuartz may be required on macOS. The visualization scripts use seed 42 and run for 600 seconds.

## Inspect the Environment

Print the SUMO-RL observation, reward, phase, lane density, and queue information:

```bash
python inspection_files/inspect_env.py
```

Additional diagnostic scripts are available for testing agents, rewards, and throughput:

```bash
python inspection_files/test_agent.py
python inspection_files/test_reward.py
python inspection_files/test_throughput.py
```

## Run the SUMO Network Directly

Headless:

```bash
sumo -c sumo/simulation.sumocfg
```

Graphical:

```bash
sumo-gui -c sumo/simulation.sumocfg
```
