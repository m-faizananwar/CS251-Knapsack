"""Shared types for the 0/1 knapsack project: an instance, a solution and a feasibility check."""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path


@dataclass
class Instance:
    weights: list[int]
    values: list[int]
    capacity: int
    name: str = "instance"
    labels: list[str] | None = None          # optional item names (used by the case study)

    def __post_init__(self):
        if len(self.weights) != len(self.values):
            raise ValueError("weights and values must have the same length")
        if self.capacity < 0:
            raise ValueError("capacity must be non-negative")
        if any(w <= 0 for w in self.weights) or any(v <= 0 for v in self.values):
            raise ValueError("weights and values must be positive integers")

    @property
    def n(self) -> int:
        return len(self.weights)

    def to_json(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(asdict(self), indent=1))

    @classmethod
    def from_json(cls, path: str | Path) -> "Instance":
        d = json.loads(Path(path).read_text())
        return cls(weights=[int(w) for w in d["weights"]], values=[int(v) for v in d["values"]],
                   capacity=int(d["capacity"]), name=d.get("name", Path(path).stem), labels=d.get("labels"))


@dataclass
class Solution:
    algorithm: str
    items: list[int]                          # 0-based indices of the chosen items, ascending
    value: int
    weight: int
    exact: bool
    stats: dict = field(default_factory=dict)  # algorithm-specific counters (subsets tried, table cells, ...)


def make_solution(inst: Instance, algorithm: str, items, exact: bool, **stats) -> Solution:
    items = sorted(int(i) for i in items)
    return Solution(algorithm, items, sum(inst.values[i] for i in items), sum(inst.weights[i] for i in items),
                    exact, stats)


def check(inst: Instance, sol: Solution) -> None:
    """Re-verify a solution from scratch: valid indices, no repeats, weight within capacity, value adds up."""
    assert len(set(sol.items)) == len(sol.items), "an item was taken twice"
    assert all(0 <= i < inst.n for i in sol.items), "item index out of range"
    w = sum(inst.weights[i] for i in sol.items)
    v = sum(inst.values[i] for i in sol.items)
    assert w == sol.weight and v == sol.value, "reported totals do not match the chosen items"
    assert w <= inst.capacity, f"infeasible: weight {w} > capacity {inst.capacity}"
