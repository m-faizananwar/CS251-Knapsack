# CS251 Project, T7: 0/1 Knapsack (Group 04)

Rana Hammad (475203) · Syed M. Ahmed (465025) · Faizan Anwar (455259)

We solve the 0/1 knapsack problem three ways: exhaustive search, dynamic programming and a greedy heuristic. We measure
all three on the five Pisinger (2005) instance families and on adverse cases. We then apply them to a real decision:
loading one 2,000 kg flood-relief truck so that it supports as many people as possible.

## Layout

| Path | What it holds |
|---|---|
| `knapsack/algorithms.py` | `exhaustive` (bitmask, Θ(n·2ⁿ)), `exhaustive_gray` (Gray code, Θ(2ⁿ)), `dp_table` (2-D list), `dp_numpy` (2-D NumPy), `dp_1d` (1-D row + bit matrix), `greedy`, `greedy_plus`, `fractional_bound` |
| `knapsack/generators.py` | Pisinger families and adverse cases (greedy trap, very large W) |
| `knapsack/cli.py` | the `run_algorithm` command |
| `tests/test_knapsack.py` | 98 tests: hand-checked edge cases and randomised cross-checks against an independent brute force |
| `experiments/run_experiments.py` | every experiment, writing CSVs and figures to `results/` |
| `case_study/build_data.py` | builds `data/relief_truck.json` (40 bundles) and the reduced n = 20 instance, with every assumption |
| `visualizer/index.html` | interactive demo (one file, works offline): load the truck, watch the DP table fill, the greedy trap, a cost explorer. Source in `app/` (React, Motion, beUI, React Bits) |
| `report/` and `slides/` | final report and presentation |

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[test]"
pytest -q                                                   # 98 tests
run_algorithm --algorithm all --input data/relief_truck_reduced.json
run_algorithm --algorithm dp --input data/relief_truck.json
run_algorithm --algorithm greedy --generate strongly_correlated --n 1000 --seed 1
python case_study/build_data.py                             # rebuild the case-study data
python experiments/run_experiments.py                       # full experiments (about 15 minutes)
python visualizer/build.py                                  # bake fresh results into the visualizer
open visualizer/index.html
```

Instance files are JSON: `{"weights": [...], "values": [...], "capacity": W, "labels": [...]}` (labels optional).

## Measurement rules

- Timing uses `time.perf_counter_ns`. Instance generation and file I/O are excluded.
- Every timed call follows one warm-up call. Each instance is timed 5 times and the median is kept, over 10 seeded instances per setting.
- Peak memory is measured with `tracemalloc` in a separate untimed run.
- The optimality gap is (OPT − greedy) / OPT, with OPT from DP. Seeds are 0–9, and the machine details are written to `results/environment.json`.
