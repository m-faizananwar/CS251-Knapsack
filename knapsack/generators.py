"""Instance generators: the five classic families of Pisinger (2005) and hand-built adverse cases.

R is the data range. Pisinger's capacity rule for test h out of H is c = h/(H+1) * sum(w); we expose it as
`fill` (the fraction of the total weight that fits), defaulting to 0.5.
"""
from __future__ import annotations

import numpy as np

from .core import Instance

FAMILIES = ["uncorrelated", "weakly_correlated", "strongly_correlated", "inverse_strongly_correlated", "subset_sum"]


def generate(family: str, n: int, R: int = 1000, fill: float = 0.5, seed: int = 0, capacity: int | None = None) -> Instance:
    rng = np.random.default_rng(seed)
    if family == "uncorrelated":                       # value unrelated to weight: the easy case for greedy
        w = rng.integers(1, R + 1, n); v = rng.integers(1, R + 1, n)
    elif family == "weakly_correlated":                # v within w +/- R/10
        w = rng.integers(1, R + 1, n)
        v = np.maximum(1, w + rng.integers(-(R // 10), R // 10 + 1, n))
    elif family == "strongly_correlated":              # v = w + R/10: all ratios similar, ties everywhere
        w = rng.integers(1, R + 1, n); v = w + R // 10
    elif family == "inverse_strongly_correlated":      # w = v + R/10
        v = rng.integers(1, R + 1, n); w = v + R // 10
    elif family == "subset_sum":                       # v = w: every ratio is exactly 1
        w = rng.integers(1, R + 1, n); v = w.copy()
    else:
        raise ValueError(f"unknown family {family!r}; choose from {FAMILIES}")
    cap = int(fill * w.sum()) if capacity is None else capacity
    return Instance([int(x) for x in w], [int(x) for x in v], max(cap, 0), name=f"{family}_n{n}_s{seed}")


# ------------------------------------------------------------------------------------------------
# Adverse cases
# ------------------------------------------------------------------------------------------------
def greedy_trap(W: int = 1000) -> Instance:
    """A tiny item with the best ratio blocks one big item that alone fills the knapsack.
    Greedy takes the tiny item (value 2) and then the big one no longer fits, so it scores 2 instead of W:
    the ratio of greedy to optimum tends to 0 as W grows. greedy_plus repairs it."""
    return Instance([1, W], [2, W], W, name=f"greedy_trap_W{W}")


def greedy_trap_family(k: int = 10, W: int = 1000, seed: int = 0) -> Instance:
    """k small high-ratio 'decoy' items plus one valuable item of weight W: a noisier version of the trap."""
    rng = np.random.default_rng(seed)
    small_w = rng.integers(1, max(2, W // (10 * k)) + 1, k)
    small_v = small_w * 2
    return Instance([int(x) for x in small_w] + [W], [int(x) for x in small_v] + [int(1.5 * W)], W,
                    name=f"greedy_trap_k{k}_W{W}")


def large_capacity(n: int = 200, W: int = 10**6, seed: int = 0) -> Instance:
    """Few items but a huge capacity: DP's table has (n+1)(W+1) cells even though n is tiny."""
    rng = np.random.default_rng(seed)
    w = rng.integers(W // (n // 2 + 1), W // 2, n)
    v = rng.integers(1, 1000, n)
    return Instance([int(x) for x in w], [int(x) for x in v], W, name=f"large_W{W}_n{n}")
