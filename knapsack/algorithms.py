"""The three prescribed algorithms (exhaustive search, dynamic programming, greedy) plus two small extras.

Every function takes an Instance and returns a Solution. Complexities refer to n items and capacity W.
"""
from __future__ import annotations

import time

import numpy as np

from .core import Instance, Solution, make_solution


# ----------------------------------------------------------------------------------------------
# 1. Exhaustive search (exact)
# ----------------------------------------------------------------------------------------------
class TimeLimitExceeded(RuntimeError):
    pass


def exhaustive(inst: Instance, time_limit: float | None = None) -> Solution:
    """Try all 2^n subsets as bitmasks. Each subset is summed from scratch: Theta(n * 2^n) time, O(n) space."""
    n, W, wts, vals = inst.n, inst.capacity, inst.weights, inst.values
    if n > 30:
        raise ValueError("exhaustive search is limited to n <= 30")
    start = time.perf_counter()
    best_mask, best_value = 0, 0
    for mask in range(1 << n):                       # every subset exactly once
        if time_limit is not None and (mask & 0xFFFF) == 0 and time.perf_counter() - start > time_limit:
            raise TimeLimitExceeded(f"stopped after {mask} of {1 << n} subsets")
        w = v = 0
        for i in range(n):                           # n bit tests per subset
            if mask >> i & 1:
                w += wts[i]
                v += vals[i]
        if w <= W and v > best_value:
            best_mask, best_value = mask, v
    items = [i for i in range(n) if best_mask >> i & 1]
    return make_solution(inst, "exhaustive", items, exact=True, subsets=1 << n)


def exhaustive_gray(inst: Instance, time_limit: float | None = None) -> Solution:
    """Exhaustive search in Gray-code order: consecutive subsets differ by one item, so each step is O(1).
    Theta(2^n) time instead of Theta(n * 2^n), same answer."""
    n, W, wts, vals = inst.n, inst.capacity, inst.weights, inst.values
    if n > 30:
        raise ValueError("exhaustive search is limited to n <= 30")
    start = time.perf_counter()
    mask = w = v = 0
    best_mask, best_value = 0, 0
    for k in range(1, 1 << n):
        if time_limit is not None and (k & 0xFFFF) == 0 and time.perf_counter() - start > time_limit:
            raise TimeLimitExceeded(f"stopped after {k} of {1 << n} subsets")
        i = (k & -k).bit_length() - 1                # the single bit that flips between Gray codes k-1 and k
        if mask >> i & 1:
            w -= wts[i]; v -= vals[i]
        else:
            w += wts[i]; v += vals[i]
        mask ^= 1 << i
        if w <= W and v > best_value:
            best_mask, best_value = mask, v
    items = [i for i in range(n) if best_mask >> i & 1]
    return make_solution(inst, "exhaustive_gray", items, exact=True, subsets=1 << n)


# ----------------------------------------------------------------------------------------------
# 2. Dynamic programming (exact, pseudo-polynomial)
# ----------------------------------------------------------------------------------------------
def dp_table(inst: Instance) -> Solution:
    """Classic (n+1) x (W+1) table as a 2-D Python list, then backtracking. Theta(nW) time and space.
    T[i][c] = best value using the first i items with capacity c."""
    n, W, wts, vals = inst.n, inst.capacity, inst.weights, inst.values
    T = [[0] * (W + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        wi, vi = wts[i - 1], vals[i - 1]
        prev, row = T[i - 1], T[i]
        for c in range(W + 1):
            row[c] = prev[c]                                  # skip item i
            if wi <= c and prev[c - wi] + vi > row[c]:
                row[c] = prev[c - wi] + vi                    # take item i
    items, c = [], W
    for i in range(n, 0, -1):                                 # walk back: a change in value means item i was taken
        if T[i][c] != T[i - 1][c]:
            items.append(i - 1)
            c -= wts[i - 1]
    return make_solution(inst, "dp", items, exact=True, cells=(n + 1) * (W + 1))


def dp_numpy(inst: Instance) -> Solution:
    """Same recurrence, one vectorised NumPy operation per row: Theta(nW) work, 8(n+1)(W+1) bytes."""
    n, W = inst.n, inst.capacity
    T = np.zeros((n + 1, W + 1), dtype=np.int64)
    for i in range(1, n + 1):
        wi, vi = inst.weights[i - 1], inst.values[i - 1]
        T[i] = T[i - 1]
        if wi <= W:
            np.maximum(T[i - 1, wi:], T[i - 1, :W + 1 - wi] + vi, out=T[i, wi:])
    items, c = [], W
    for i in range(n, 0, -1):
        if T[i, c] != T[i - 1, c]:
            items.append(i - 1)
            c -= inst.weights[i - 1]
    return make_solution(inst, "dp_numpy", items, exact=True, cells=(n + 1) * (W + 1))


def dp_1d(inst: Instance) -> Solution:
    """Space-saving DP: one value row of W+1 integers plus a packed bit matrix that remembers each
    take/skip decision (1 bit per cell instead of 64). Theta(nW) time, Theta(W + nW/8) bytes."""
    n, W = inst.n, inst.capacity
    best = np.zeros(W + 1, dtype=np.int64)
    take_bits = np.zeros((n, (W + 8) // 8), dtype=np.uint8)
    for i in range(n):
        wi, vi = inst.weights[i], inst.values[i]
        if wi > W:
            continue
        cand = best[:W + 1 - wi] + vi                         # computed from the old row before it is overwritten
        better = cand > best[wi:]
        best[wi:] = np.where(better, cand, best[wi:])
        take = np.zeros(W + 1, dtype=bool)
        take[wi:] = better
        take_bits[i] = np.packbits(take)
    items, c = [], W
    for i in range(n - 1, -1, -1):
        if (take_bits[i, c >> 3] >> (7 - (c & 7))) & 1:       # was item i taken at capacity c?
            items.append(i)
            c -= inst.weights[i]
    return make_solution(inst, "dp_1d", items, exact=True, cells=n * (W + 1))


# ----------------------------------------------------------------------------------------------
# 3. Greedy heuristic (not exact)
# ----------------------------------------------------------------------------------------------
def _ratio_order(inst: Instance):
    # highest value per unit weight first; ties broken by the larger value, then by index (deterministic)
    return sorted(range(inst.n), key=lambda i: (-inst.values[i] / inst.weights[i], -inst.values[i], i))


def greedy(inst: Instance) -> Solution:
    """Sort by value/weight ratio and take every item that still fits. Theta(n log n) for the sort + Theta(n)."""
    room, items = inst.capacity, []
    for i in _ratio_order(inst):
        if inst.weights[i] <= room:
            items.append(i)
            room -= inst.weights[i]
    return make_solution(inst, "greedy", items, exact=False)


def greedy_plus(inst: Instance) -> Solution:
    """Extra: the better of greedy and the single most valuable item that fits.
    This small change guarantees at least half of the optimum (a 1/2-approximation); plain greedy has no bound."""
    g = greedy(inst)
    fits = [i for i in range(inst.n) if inst.weights[i] <= inst.capacity]
    if fits:
        j = max(fits, key=lambda i: inst.values[i])
        if inst.values[j] > g.value:
            return make_solution(inst, "greedy_plus", [j], exact=False)
    return make_solution(inst, "greedy_plus", g.items, exact=False)


def fractional_bound(inst: Instance) -> float:
    """Dantzig upper bound: the optimum of the fractional knapsack (take a fraction of the first item that
    does not fit). Every 0/1 solution is at most this, so it bounds the greedy gap when DP is too big to run."""
    room, total = inst.capacity, 0.0
    for i in _ratio_order(inst):
        if inst.weights[i] <= room:
            room -= inst.weights[i]; total += inst.values[i]
        else:
            total += inst.values[i] * room / inst.weights[i]
            break
    return total


ALGORITHMS = {
    "exhaustive": exhaustive,
    "exhaustive_gray": exhaustive_gray,
    "dp": dp_table,
    "dp_numpy": dp_numpy,
    "dp_1d": dp_1d,
    "greedy": greedy,
    "greedy_plus": greedy_plus,
}
