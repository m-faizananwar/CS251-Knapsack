"""Experiment runner: timings, memory, greedy gaps and adverse cases. Writes CSVs and figures to results/.

    python experiments/run_experiments.py            # full run (about 10-15 minutes on a laptop)
    python experiments/run_experiments.py --quick    # small smoke run

Timing rules (from the proposal): instance generation and I/O are excluded, every timed call is preceded by one
warm-up call, each instance is timed several times and the median is kept, all seeds are fixed and recorded.
"""
from __future__ import annotations

import argparse
import json
import platform
import statistics
import sys
import time
import tracemalloc
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from knapsack import (Instance, check, exhaustive, exhaustive_gray, dp_table, dp_numpy, dp_1d, greedy, greedy_plus,
                      fractional_bound, generate, greedy_trap, greedy_trap_family, large_capacity, FAMILIES)

OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)
INK, MUTED = "#1F2937", "#6B7280"
C = {"exhaustive": "#7C3AED", "exhaustive_gray": "#C4B5FD", "dp": "#DC2626", "dp_table": "#DC2626", "dp_numpy": "#F97316",
     "dp_1d": "#F59E0B", "greedy": "#059669", "greedy_plus": "#0EA5E9"}
FAM_C = dict(zip(FAMILIES, ["#059669", "#0EA5E9", "#DC2626", "#F59E0B", "#7C3AED"]))
plt.rcParams.update({"figure.dpi": 140, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.alpha": 0.25, "font.size": 9.5, "axes.titleweight": "bold", "axes.titlesize": 10.5,
                     "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})


def timed(fn, inst, reps):
    fn(inst)                                                  # warm-up
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter_ns(); sol = fn(inst); ts.append(time.perf_counter_ns() - t0)
    check(inst, sol)
    return statistics.median(ts) / 1e6, sol                  # milliseconds


def peak_kib(fn, inst):
    tracemalloc.start(); fn(inst); peak = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
    return peak / 1024


def save(fig, name):
    fig.tight_layout(); fig.savefig(OUT / f"{name}.png", bbox_inches="tight"); plt.close(fig)


# ----------------------------------------------------------------------------------------------- E1
def exp_exhaustive(q):
    rows = []
    for n in range(5, 21 if not q else 15):
        k, reps = (10, 5) if not q else (3, 3)
        for seed in range(k):
            inst = generate("uncorrelated", n, R=1000, seed=seed)
            for fn in (exhaustive, exhaustive_gray):
                ms, sol = timed(fn, inst, reps)
                rows.append({"n": n, "seed": seed, "algorithm": fn.__name__, "ms": ms, "value": sol.value})
    df = pd.DataFrame(rows); df.to_csv(OUT / "e1_exhaustive.csv", index=False)
    g = df.groupby(["algorithm", "n"]).ms.median().unstack(0)
    fig, ax = plt.subplots(1, 2, figsize=(9.6, 3.4))
    for a in g:
        ax[0].semilogy(g.index, g[a], "o-", ms=3.5, color=C[a], label=a.replace("_", " "))
    ax[0].set(xlabel="items n", ylabel="median time (ms, log)", title="Exhaustive search grows as 2^n")
    ax[0].legend(frameon=False)
    plain = g["exhaustive"]
    ax[1].plot(g.index, plain / (g.index * 2.0 ** g.index) * 1e6, "o-", ms=3.5, color=C["exhaustive"], label="time / (n 2^n)")
    ax[1].plot(g.index, g["exhaustive_gray"] / (2.0 ** g.index) * 1e6, "o-", ms=3.5, color="#8B5CF6", label="Gray code: time / 2^n")
    ax[1].set(xlabel="items n", ylabel="ns per unit of work", title="Constant ratio confirms the bound")
    ax[1].legend(frameon=False)
    save(fig, "fig_e1_exhaustive")
    return g


# ----------------------------------------------------------------------------------------------- E2
def exp_greedy(q):
    rows = []
    sizes = [100, 300, 1000, 3000, 10_000, 30_000, 100_000] if not q else [100, 1000, 10_000]
    for n in sizes:
        for seed in range(10):
            inst = generate("uncorrelated", n, R=10_000, seed=seed)
            ms, _ = timed(greedy, inst, 5)
            rows.append({"n": n, "seed": seed, "ms": ms})
    df = pd.DataFrame(rows); df.to_csv(OUT / "e2_greedy.csv", index=False)
    g = df.groupby("n").ms.median()
    fig, ax = plt.subplots(figsize=(4.8, 3.4))
    ax.loglog(g.index, g.values, "o-", color=C["greedy"], label="greedy (median)")
    ref = g.values[-1] * (g.index * np.log2(g.index)) / (g.index[-1] * np.log2(g.index[-1]))
    ax.loglog(g.index, ref, ":", color=MUTED, label="n log n reference")
    ax.set(xlabel="items n (log)", ylabel="median time (ms, log)", title="Greedy follows n log n")
    ax.legend(frameon=False)
    save(fig, "fig_e2_greedy")
    return g


# ----------------------------------------------------------------------------------------------- E3/E4
def capped(n, W, R=1000, seed=0):
    """Random uncorrelated instance whose capacity is set directly to W (to vary n and W independently)."""
    return generate("uncorrelated", n, R=R, seed=seed, capacity=W)


def exp_dp(q):
    rows = []
    reps, seeds = (5, 10) if not q else (2, 2)
    # vary n with W fixed, and W with n fixed; n x W <= 10^7 (pure-Python table only up to 2 x 10^6 cells)
    grid = [("n", n, 1000) for n in ([500, 1000, 2000, 4000, 7000, 10_000] if not q else [500, 2000])] + \
           [("W", 100, W) for W in ([1000, 3000, 10_000, 30_000, 100_000] if not q else [1000, 10_000])]
    for vary, n, W in grid:
        for seed in range(seeds):
            inst = capped(n, W, seed=seed)
            fns = [dp_numpy, dp_1d] + ([dp_table] if n * W <= 2_000_000 else [])
            for fn in fns:
                ms, sol = timed(fn, inst, reps if fn is not dp_table else max(1, reps // 2))
                rows.append({"vary": vary, "n": n, "W": W, "seed": seed, "cells": (n + 1) * (W + 1), "algorithm": fn.__name__,
                             "ms": ms, "value": sol.value,
                             "peak_kib": peak_kib(fn, inst) if seed == 0 else np.nan})
    df = pd.DataFrame(rows); df.to_csv(OUT / "e3_dp.csv", index=False)
    fig, ax = plt.subplots(1, 3, figsize=(13.2, 3.5))
    for i, vary in enumerate(["n", "W"]):
        sub = df[df.vary == vary]
        for a, gg in sub.groupby("algorithm"):
            m = gg.groupby(vary).ms.median()
            ax[i].loglog(m.index, m.values, "o-", ms=3.5, color=C[a], label=a.replace("_", " "))
        ax[i].set(xlabel=f"{vary} (log)", ylabel="median time (ms, log)",
                  title=f"DP time is linear in {vary}" + (" (W = 1,000)" if vary == "n" else " (n = 100)"))
        ax[i].legend(frameon=False)
    mem = df[(df.vary == "W") & df.peak_kib.notna()]
    for a, gg in mem.groupby("algorithm"):
        ax[2].loglog(gg.W, gg.peak_kib, "o-", ms=3.5, color=C[a], label=a.replace("_", " "))
    ax[2].set(xlabel="capacity W (log), n = 100", ylabel="peak memory (KiB, log)", title="Memory: full table vs 1-D + bits")
    ax[2].legend(frameon=False)
    save(fig, "fig_e3_dp")
    return df


# ----------------------------------------------------------------------------------------------- E5
def exp_gap(q):
    rows = []
    for n, R in ([(20, 1000), (100, 1000), (1000, 100)] if not q else [(20, 1000), (100, 100)]):
        for fam in FAMILIES:
            for seed in range(10 if not q else 3):
                inst = generate(fam, n, R=R, seed=seed)
                opt = dp_1d(inst).value
                g, gp = greedy(inst).value, greedy_plus(inst).value
                ub = fractional_bound(inst)
                rows.append({"n": n, "family": fam, "seed": seed, "opt": opt, "greedy": g, "greedy_plus": gp,
                             "gap": (opt - g) / opt if opt else 0.0, "gap_plus": (opt - gp) / opt if opt else 0.0,
                             "bound_gap": (ub - g) / ub if ub else 0.0})
    df = pd.DataFrame(rows); df.to_csv(OUT / "e5_gap.csv", index=False)
    fig, ax = plt.subplots(figsize=(8.6, 3.6))
    ns = sorted(df.n.unique()); width = 0.8 / len(FAMILIES)
    for j, fam in enumerate(FAMILIES):
        sub = df[df.family == fam]
        data = [100 * sub[sub.n == n].gap.values for n in ns]
        pos = np.arange(len(ns)) + (j - 2) * width
        bp = ax.boxplot(data, positions=pos, widths=width * 0.85, patch_artist=True, showfliers=True,
                        flierprops={"markersize": 2})
        for b in bp["boxes"]:
            b.set_facecolor(FAM_C[fam]); b.set_alpha(0.75)
        for m in bp["medians"]:
            m.set_color(INK)
        ax.plot([], [], "s", color=FAM_C[fam], label=fam.replace("_", " "))
    ax.set_xticks(range(len(ns)), [f"n = {n}" for n in ns])
    ax.set(ylabel="greedy optimality gap (%)", title="Greedy is near-optimal on random data and shrinks with n, except on correlated families")
    ax.legend(frameon=False, fontsize=8, ncol=3)
    save(fig, "fig_e5_gap")
    return df


# ----------------------------------------------------------------------------------------------- E6
def exp_adverse(q):
    rows = []
    for W in [10, 100, 1000, 10_000, 100_000]:
        inst = greedy_trap(W)
        rows.append({"case": "trap", "W": W, "opt": dp_1d(inst).value, "greedy": greedy(inst).value,
                     "greedy_plus": greedy_plus(inst).value})
    for k in [5, 20, 50]:
        inst = greedy_trap_family(k, 1000, seed=0)
        rows.append({"case": f"trap_k{k}", "W": 1000, "opt": dp_1d(inst).value, "greedy": greedy(inst).value,
                     "greedy_plus": greedy_plus(inst).value})
    df = pd.DataFrame(rows); df["greedy/opt"] = df.greedy / df.opt; df["greedy_plus/opt"] = df.greedy_plus / df.opt
    df.to_csv(OUT / "e6_adverse.csv", index=False)
    # exhaustive at its time limit: how far does a 10 s budget get?
    lim = []
    for n in range(18, 33 if not q else 20):
        inst = generate("uncorrelated", n, seed=0)
        t0 = time.perf_counter()
        try:
            exhaustive_gray(inst, time_limit=10.0); status = "finished"
        except Exception:
            status = "hit 10 s limit"
        lim.append({"n": n, "seconds": time.perf_counter() - t0, "status": status})
        if status != "finished":
            break
    pd.DataFrame(lim).to_csv(OUT / "e6_time_limit.csv", index=False)
    # very large W: few items, huge capacity. DP is pseudo-polynomial, so here exhaustive search wins.
    big = []
    for W in [10**4, 10**5, 10**6]:
        inst = large_capacity(n=10, W=W, seed=0)
        for fn in (exhaustive_gray, dp_numpy, dp_1d):
            ms, sol = timed(fn, inst, 3)
            big.append({"n": 10, "W": W, "algorithm": fn.__name__, "ms": ms, "value": sol.value,
                        "peak_kib": peak_kib(fn, inst)})
    pd.DataFrame(big).to_csv(OUT / "e6_large_W.csv", index=False)
    trap = df[df.case == "trap"]
    fig, ax = plt.subplots(figsize=(4.8, 3.4))
    ax.semilogx(trap.W, 100 * trap["greedy/opt"], "o-", color=C["greedy"], label="greedy")
    ax.semilogx(trap.W, 100 * trap["greedy_plus/opt"], "s--", color=C["greedy_plus"], label="greedy + best single item")
    ax.set(xlabel="capacity W (log)", ylabel="% of the optimum reached", ylim=(-5, 105),
           title="The trap: greedy falls to 2/W of optimal")
    ax.legend(frameon=False)
    save(fig, "fig_e6_trap")
    return df, pd.DataFrame(lim)


# ----------------------------------------------------------------------------------------------- E7 case study
def exp_case_study():
    full = Instance.from_json(ROOT / "data" / "relief_truck.json")
    red = Instance.from_json(ROOT / "data" / "relief_truck_reduced.json")
    rows = []
    for W in range(100, 2501, 50):
        inst = Instance(full.weights, full.values, W, labels=full.labels)
        opt, g = dp_1d(inst), greedy(inst)
        rows.append({"W": W, "opt": opt.value, "greedy": g.value, "lost_people": opt.value - g.value})
    df = pd.DataFrame(rows); df.to_csv(OUT / "e7_truck_sweep.csv", index=False)
    checks = {}
    for name, inst in [("full", full), ("reduced", red)]:
        sols = {fn.__name__: fn(inst) for fn in ([exhaustive_gray, exhaustive] if inst.n <= 20 else []) + [dp_table, dp_numpy, dp_1d, greedy, greedy_plus]}
        for s in sols.values():
            check(inst, s)
        checks[name] = {k: {"value": s.value, "weight": s.weight, "items": [inst.labels[i] for i in s.items]} for k, s in sols.items()}
    (OUT / "e7_case_study.json").write_text(json.dumps(checks, indent=1))
    fig, ax = plt.subplots(figsize=(8.6, 3.4))
    ax.plot(df.W, df.opt, color="#DC2626", lw=2, label="optimal load (DP)")
    ax.plot(df.W, df.greedy, color="#059669", lw=1.6, ls="--", label="greedy load")
    ax2 = ax.twinx(); ax2.bar(df.W, df.lost_people, width=38, color="#F59E0B", alpha=0.45, label="people lost by greedy")
    ax2.set_ylabel("people lost by greedy", color="#B45309"); ax2.grid(False); ax2.spines["right"].set_visible(True)
    ax.axvline(2000, color=MUTED, ls=":"); ax.text(2020, df.opt.min() + 60, "our truck\n2,000 kg", color=MUTED, fontsize=8)
    ax.set(xlabel="truck capacity W (kg)", ylabel="people supported for a week", title="Flood-relief truck: optimal versus greedy across truck sizes")
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, frameon=False, loc="upper left")
    save(fig, "fig_e7_truck")
    return df, checks


def main():
    p = argparse.ArgumentParser(); p.add_argument("--quick", action="store_true"); p.add_argument("--only", nargs="*")
    a = p.parse_args()
    meta = {"python": sys.version.split()[0], "numpy": np.__version__, "platform": platform.platform(),
            "processor": platform.processor(), "machine": platform.machine(), "quick": a.quick,
            "date": time.strftime("%Y-%m-%d %H:%M")}
    (OUT / "environment.json").write_text(json.dumps(meta, indent=1))
    steps = {"e1": exp_exhaustive, "e2": exp_greedy, "e3": exp_dp, "e5": exp_gap, "e6": exp_adverse}
    for key, fn in steps.items():
        if a.only and key not in a.only:
            continue
        t0 = time.perf_counter(); fn(a.quick); print(f"{key} done in {time.perf_counter() - t0:.0f} s", flush=True)
    if not a.only or "e7" in a.only:
        exp_case_study(); print("e7 done", flush=True)


if __name__ == "__main__":
    main()
