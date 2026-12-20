"""Correctness tests: hand-checked edge cases plus randomised cross-checks between the exact methods."""
import itertools
import random

import pytest

from knapsack import (Instance, check, exhaustive, exhaustive_gray, dp_table, dp_numpy, dp_1d, greedy, greedy_plus,
                      fractional_bound, generate, greedy_trap, FAMILIES)

EXACT = [exhaustive, exhaustive_gray, dp_table, dp_numpy, dp_1d]
ALL = EXACT + [greedy, greedy_plus]


def brute_force(inst):
    # independent reference written with itertools, not with bitmasks
    best = 0
    for r in range(inst.n + 1):
        for combo in itertools.combinations(range(inst.n), r):
            if sum(inst.weights[i] for i in combo) <= inst.capacity:
                best = max(best, sum(inst.values[i] for i in combo))
    return best


# ---------------------------------------------------------------- edge cases (checked by hand)
@pytest.mark.parametrize("alg", ALL)
def test_no_items(alg):
    s = alg(Instance([], [], 10)); check(Instance([], [], 10), s)
    assert s.value == 0 and s.items == []


@pytest.mark.parametrize("alg", ALL)
def test_zero_capacity(alg):
    inst = Instance([1, 2], [5, 6], 0)
    s = alg(inst); check(inst, s)
    assert s.value == 0


@pytest.mark.parametrize("alg", ALL)
def test_everything_too_heavy(alg):
    inst = Instance([11, 12, 50], [5, 6, 7], 10)
    assert alg(inst).value == 0


@pytest.mark.parametrize("alg", ALL)
def test_everything_fits(alg):
    inst = Instance([1, 2, 3], [4, 5, 6], 100)
    s = alg(inst)
    assert s.value == 15 and s.items == [0, 1, 2]


@pytest.mark.parametrize("alg", EXACT)
def test_textbook_example(alg):
    # weights 10, 20, 30, values 60, 100, 120, W = 50: optimum 220 with items 2 and 3 (indices 1, 2)
    inst = Instance([10, 20, 30], [60, 100, 120], 50)
    s = alg(inst); check(inst, s)
    assert s.value == 220 and s.items == [1, 2]


def test_greedy_misses_textbook_optimum():
    inst = Instance([10, 20, 30], [60, 100, 120], 50)
    assert greedy(inst).value == 160          # takes the best-ratio items 1 and 2, then item 3 no longer fits


@pytest.mark.parametrize("alg", ALL)
def test_ratio_ties_are_deterministic(alg):
    inst = Instance([2, 2, 2, 2], [4, 4, 4, 4], 4)
    assert alg(inst).items == alg(inst).items and alg(inst).value == 8


def test_greedy_trap_and_repair():
    inst = greedy_trap(1000)
    assert dp_table(inst).value == 1000
    assert greedy(inst).value == 2            # ratio 2/1000: plain greedy can be arbitrarily bad
    assert greedy_plus(inst).value == 1000    # taking the best single item repairs it


def test_invalid_input_rejected():
    with pytest.raises(ValueError):
        Instance([1, 0], [1, 1], 5)
    with pytest.raises(ValueError):
        Instance([1], [1, 2], 5)


# ---------------------------------------------------------------- randomised cross-checks (n <= 20)
@pytest.mark.parametrize("seed", range(40))
def test_exact_methods_agree_random(seed):
    rng = random.Random(seed)
    n = rng.randint(1, 12)
    inst = Instance([rng.randint(1, 30) for _ in range(n)], [rng.randint(1, 30) for _ in range(n)], rng.randint(0, 80))
    ref = brute_force(inst)
    for alg in EXACT:
        s = alg(inst); check(inst, s)
        assert s.value == ref, alg.__name__
    for alg in (greedy, greedy_plus):
        s = alg(inst); check(inst, s)
        assert s.value <= ref
    assert greedy_plus(inst).value * 2 >= ref                 # the 1/2-approximation guarantee
    assert fractional_bound(inst) >= ref - 1e-9               # Dantzig bound is a true upper bound


@pytest.mark.parametrize("family", FAMILIES)
@pytest.mark.parametrize("seed", range(3))
def test_exact_methods_agree_on_pisinger_families(family, seed):
    inst = generate(family, 18, R=100, seed=seed)
    values = {alg.__name__: alg(inst).value for alg in EXACT}
    assert len(set(values.values())) == 1, values
    for alg in ALL:
        check(inst, alg(inst))
