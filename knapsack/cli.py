"""Command-line interface.

    run_algorithm --algorithm dp --input data/relief_truck.json
    run_algorithm --algorithm all --input data/relief_truck.json
    run_algorithm --generate strongly_correlated --n 15 --seed 3 --save data/sc15.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import tracemalloc

from .algorithms import ALGORITHMS, fractional_bound, TimeLimitExceeded
from .core import Instance, check
from .generators import FAMILIES, generate


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="run_algorithm", description="Solve a 0/1 knapsack instance.")
    p.add_argument("--algorithm", "-a", choices=list(ALGORITHMS) + ["all"], default="dp")
    p.add_argument("--input", "-i", help="instance JSON: {weights, values, capacity[, labels, name]}")
    p.add_argument("--generate", choices=FAMILIES, help="generate an instance instead of reading one")
    p.add_argument("--n", type=int, default=20)
    p.add_argument("--R", type=int, default=1000)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--save", help="write the generated instance to this file")
    p.add_argument("--time-limit", type=float, default=60.0, help="seconds, for exhaustive search")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    args = p.parse_args(argv)

    if args.generate:
        inst = generate(args.generate, args.n, R=args.R, seed=args.seed)
        if args.save:
            inst.to_json(args.save)
    elif args.input:
        inst = Instance.from_json(args.input)
    else:
        p.error("give --input FILE or --generate FAMILY")

    names = list(ALGORITHMS) if args.algorithm == "all" else [args.algorithm]
    rows = []
    for name in names:
        if name.startswith("exhaustive") and inst.n > 25:
            rows.append({"algorithm": name, "skipped": f"n={inst.n} is too large for exhaustive search"})
            continue
        kwargs = {"time_limit": args.time_limit} if name.startswith("exhaustive") else {}
        tracemalloc.start()
        t0 = time.perf_counter_ns()
        try:
            sol = ALGORITHMS[name](inst, **kwargs)
        except TimeLimitExceeded as e:
            tracemalloc.stop()
            rows.append({"algorithm": name, "skipped": str(e)})
            continue
        ms = (time.perf_counter_ns() - t0) / 1e6
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        check(inst, sol)
        rows.append({"algorithm": name, "value": sol.value, "weight": sol.weight, "capacity": inst.capacity,
                     "items": sol.items, "exact": sol.exact, "time_ms": round(ms, 3), "peak_kib": round(peak / 1024, 1),
                     "labels": [inst.labels[i] for i in sol.items] if inst.labels else None})

    if args.json:
        print(json.dumps({"instance": inst.name, "n": inst.n, "capacity": inst.capacity,
                          "upper_bound": fractional_bound(inst), "results": rows}, indent=1))
        return 0
    print(f"instance {inst.name}: n={inst.n}, W={inst.capacity}, fractional upper bound {fractional_bound(inst):.1f}")
    for r in rows:
        if "skipped" in r:
            print(f"  {r['algorithm']:>16}: skipped ({r['skipped']})")
            continue
        tag = "exact" if r["exact"] else "heuristic"
        print(f"  {r['algorithm']:>16}: value {r['value']:>8}  weight {r['weight']:>8}/{r['capacity']}  "
              f"{r['time_ms']:>10.3f} ms  peak {r['peak_kib']:>9.1f} KiB  [{tag}]  {len(r['items'])} items")
    return 0


if __name__ == "__main__":
    sys.exit(main())
