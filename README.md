# Smart Traffic Control System

A reinforcement-learning traffic controller for a four-way intersection built with **SUMO-RL**, **Gymnasium**, and a tabular **Q-learning** agent.

The agent observes the current signal phase and normalized traffic state, then chooses between the two available green-phase actions. Its custom reward penalizes accumulated waiting time and queued vehicles, rewards throughput, and discourages signal switching. The learned agent is evaluated against a fixed-time baseline across multiple SUMO seeds.

## Features

- Four-way SUMO intersection with four incoming vehicle flows
- Tabular Q-learning agent with epsilon-greedy exploration
- Queue-based state discretization
- Custom weighted reward function
- Fixed-time 12-step controller baseline
- Repeated controller and candidate evaluation across seeds 42–46
- Timestamped training and evaluation artifacts
- Matplotlib result summaries and SUMO-GUI visualization scripts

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

## Project structure

```text
Smart-Traffic-Control-System/
├── agent/
│   ├── q_learning.py          # State representation and tabular Q-learning
│   ├── custom_reward.py       # Waiting, queue, throughput, and switching reward
│   └── tune.py                # Trains reward-weight candidates
├── controllers/
│   └── fixed_time.py          # Alternating fixed-time baseline controller
├── evaluation/
│   ├── evaluate_agent.py      # Evaluates a trained Q-table
│   ├── evaluate_fixed_time.py # Evaluates the fixed-time baseline
│   ├── run_comparison.py      # Compares controllers over seeds 42–46
│   ├── evaluate_candidates.py # Evaluates saved reward-tuning candidates
│   ├── generate_results.py    # Generates final candidate summary graphs
│   ├── plot_comparison.py     # Plots controller comparison metrics
│   ├── plot_training.py       # Plots a training reward curve
│   ├── visual_q_learning.py   # Runs a trained agent in SUMO-GUI
│   └── visual_fixed_time.py   # Runs the fixed-time controller in SUMO-GUI
├── inspection_files/          # Environment, agent, reward, and throughput checks
├── sumo/
│   ├── nodes.nod.xml
│   ├── edges.edg.xml
│   ├── intersection.net.xml
│   ├── routes.rou.xml
│   ├── simulation.sumocfg
│   └── gui_settings.xml
├── training/
│   └── train.py               # 600-second, epsilon-greedy training episodes
├── results/                   # Timestamped runs and generated graphs
├── INSTRUCTIONS.md            # SUMO, SUMO-RL, and macOS setup guide
├── requirements.txt
└── README.md
```

## Requirements

- Python 3
- A working SUMO installation
- `SUMO_HOME` and `PYTHONPATH` configured to the local SUMO tools directory
- Python dependencies listed in `requirements.txt`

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

## Train the agent

```bash
python training/train.py
```

The default is 50 episodes. Pass a custom episode count as an argument:

```bash
python training/train.py 100
```

Each episode lasts 600 simulation seconds using `sumo/intersection.net.xml` and `sumo/routes.rou.xml`. Training uses seed `123` and deterministic episode resets (`123 + episode`).

Training creates a timestamped directory such as:

```text
results/q_learning_training_20261130_223447/
├── q_table.pkl
└── training_rewards.csv
```

## Custom reward

`agent/custom_reward.py` combines four components:

- Waiting-time increase: default weight `0.5`
- Total queue length: default weight `1.0`
- New vehicles reaching outgoing lanes: default weight `0.5`
- Green-phase switching: default penalty weight `1.0`

The reward is:

```text
0.5 * (-waiting_time_delta)
+ 1.0 * (-queue_length)
+ 0.5 * (new_throughput)
+ 1.0 * (-phase_switch)
```

## Tune reward weights

```bash
python agent/tune.py
```

This script trains three reward-weight candidates for 10 episodes each and writes `results/quick_tuning/candidates.csv` plus the normal timestamped training directories.

Candidate Q-tables can then be evaluated with:

```bash
python evaluation/evaluate_candidates.py
```

This evaluates candidates A–E across seeds 42–46 and writes `candidate_comparison.csv` in a timestamped `candidate_evaluations_*` directory.

To summarize the most recent candidate-comparison CSV and generate final graphs:

```bash
python evaluation/generate_results.py
```

Results are written to `results/final_graphs/`.

## Evaluate and compare controllers

Evaluate the configured Q-learning table:

```bash
python evaluation/evaluate_agent.py
```

Evaluate the fixed-time baseline:

```bash
python evaluation/evaluate_fixed_time.py
```

By default, `evaluate_agent.py` loads `results/q_learning_training_20261130_222041/q_table.pkl`. To evaluate another trained table, pass `q_table_path` to the `evaluate()` function or update that default in the script.

Compare both controllers over seeds 42–46:

```bash
python evaluation/run_comparison.py
```

The command creates a timestamped `controller_comparison_*` directory containing a combined CSV and one JSON metric file per controller and seed.

## Plot results

Plot the latest controller comparison:

```bash
python evaluation/plot_comparison.py
```

The script finds the newest `controller_comparison_*/comparison_results.csv` and writes charts to a timestamped `comparison_plots_*` directory.

Plot a training reward CSV:

```bash
python evaluation/plot_training.py
```

Set `TRAINING_REWARD_CSV` in `evaluation/plot_training.py` to the desired timestamped training CSV. The script writes charts to a timestamped `training_plots_*` directory.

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

## Inspect the environment

Print the SUMO-RL observation, reward, phase, lane densities, and lane queues over 20 steps:

```bash
python inspection_files/inspect_env.py
```

Additional scripts are available for testing agents, rewards, and throughput:

```bash
python inspection_files/test_agent.py
python inspection_files/test_reward.py
python inspection_files/test_throughput.py
```

## Run the SUMO network directly

Headless:

```bash
sumo -c sumo/simulation.sumocfg
```

Graphical:

```bash
sumo-gui -c sumo/simulation.sumocfg
```
