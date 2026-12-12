"""Benchmark harness.

Usage: python bench/run_benchmarks.py [exp ...]   (default: all experiments)
  scaling    runtime vs n, k=10, uniform
  ratio      runtime vs k/n at n=100,000, uniform
  dist       runtime by input distribution at n=100,000, k=100
  counts     instrumented comparison counts vs n and vs k
  adversary  naive vs safeguarded quickselect on pre-ranked input
  memory     peak auxiliary memory (tracemalloc) at n=100,000
  heapworst  heap on worst-first input, with and without a shuffle safeguard

Method: fixed seeds; 1 warm-up run then REPEATS timed runs with
time.perf_counter; gc disabled during timing; validation of input is switched
OFF inside timed calls (validate=False) so only algorithm work is measured.
Every configuration is checked once against an independent oracle
(heapq.nlargest) and the result is stored in column `correct`.
Timed runs and counted runs are separate, so instrumentation never inflates
timings.
"""
from __future__ import annotations

import csv
import functools
import gc
import heapq
import statistics
import sys
import time
import tracemalloc
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "data"))
from generate import make_dataset  # noqa: E402
from topk import Counter, topk_full_sort, topk_heap, topk_quickselect  # noqa: E402

RESULTS = ROOT / "results"
REPEATS = 7

METHODS = {
    "full_sort": topk_full_sort,
    "heap": topk_heap,
    "quickselect": topk_quickselect,  # random pivot + introselect safeguard
}


def oracle(prods, k):
    return heapq.nlargest(k, prods, key=lambda p: (p.score, -p.product_id))


def time_it(fn, prods, k, repeats):
    fn(prods, k, validate=False)  # warm-up
    times = []
    gc.disable()
    try:
        for _ in range(repeats):
            t0 = time.perf_counter()
            fn(prods, k, validate=False)
            times.append(time.perf_counter() - t0)
    finally:
        gc.enable()
    return times


def row(exp, method, dist, n, k, times, correct, comparisons="", peak_kib=""):
    return {
        "experiment": exp, "method": method, "distribution": dist, "n": n, "k": k,
        "k_over_n": round(k / n, 6) if n else 0, "repeats": len(times),
        "median_s": statistics.median(times) if times else "",
        "min_s": min(times) if times else "",
        "stdev_s": statistics.stdev(times) if len(times) > 1 else "",
        "all_times_s": ";".join(f"{t:.6f}" for t in times),
        "correct": correct, "comparisons": comparisons, "peak_aux_kib": peak_kib,
    }


def run_config(exp, methods, dist, n, k, repeats=REPEATS):
    prods = make_dataset(n, dist)
    expect = oracle(prods, k)
    rows = []
    for name, fn in methods.items():
        correct = fn(prods, k) == expect           # validated public call
        times = time_it(fn, prods, k, repeats)
        rows.append(row(exp, name, dist, n, k, times, correct))
        print(f"{exp:9s} {name:22s} {dist:10s} n={n:>8} k={k:>7} "
              f"median={statistics.median(times)*1e3:9.2f} ms correct={correct}", flush=True)
    return rows


def exp_scaling():
    out = []
    for n in (1_000, 10_000, 100_000, 1_000_000):
        out += run_config("scaling", METHODS, "uniform", n, 10, REPEATS if n < 1_000_000 else 5)
    return out


def exp_ratio():
    n, out = 100_000, []
    for k in (1, 100, 1_000, 10_000, 50_000, 100_000):
        out += run_config("ratio", METHODS, "uniform", n, k)
    return out


def exp_dist():
    out = []
    for dist in ("uniform", "duplicates", "ascending", "descending"):
        out += run_config("dist", METHODS, dist, 100_000, 100)
    return out


def exp_counts():
    out = []
    configs = [(n, 10) for n in (1_000, 10_000, 100_000)] + \
              [(100_000, k) for k in (1, 100, 1_000, 10_000, 50_000, 100_000)]
    for n, k in configs:
        prods = make_dataset(n, "uniform")
        expect = oracle(prods, k)
        for name, fn in METHODS.items():
            c = Counter()
            res = fn(prods, k, counter=c, validate=False)
            out.append(row("counts", name, "uniform", n, k, [], res == expect, c.comparisons))
            print(f"counts {name:12s} n={n:>7} k={k:>6} comparisons={c.comparisons}", flush=True)
    return out


def exp_adversary():
    variants = {
        "qs_naive_unsafe": functools.partial(topk_quickselect, pivot="naive", safeguard=False),
        "qs_naive_safeguard": functools.partial(topk_quickselect, pivot="naive", safeguard=True),
        "qs_random_safeguard": topk_quickselect,
        "heap": topk_heap,
    }
    out = []
    for n in (1_000, 2_000, 4_000, 8_000):
        prods = make_dataset(n, "descending")
        k = 10
        expect = oracle(prods, k)
        for name, fn in variants.items():
            c = Counter()
            ok = fn(prods, k, counter=c, validate=False) == expect
            times = time_it(fn, prods, k, 3)
            out.append(row("adversary", name, "descending", n, k, times, ok, c.comparisons))
            print(f"adversary {name:20s} n={n:>5} cmp={c.comparisons:>9} "
                  f"median={statistics.median(times)*1e3:8.2f} ms ok={ok}", flush=True)
    return out


def exp_memory():
    out = []
    n = 100_000
    prods = make_dataset(n, "uniform")
    for k in (10, 1_000, 100_000):
        expect = oracle(prods, k)
        for name, fn in METHODS.items():
            gc.collect()
            tracemalloc.start()
            res = fn(prods, k, validate=False)
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            out.append(row("memory", name, "uniform", n, k, [], res == expect, "", round(peak / 1024, 1)))
            print(f"memory {name:12s} k={k:>6} peak={peak/1024:10.1f} KiB", flush=True)
    return out


def exp_heapworst():
    """Heap on worst-first (ascending) input: every item evicts the root."""
    out = []
    n = 100_000
    for dist in ("uniform", "ascending"):
        prods = make_dataset(n, dist)
        for k in (10, 100, 1_000):
            expect = oracle(prods, k)
            for name, fn in (("heap", topk_heap), ("heap_shuffled", _heap_shuffled)):
                c = Counter()
                ok = fn(prods, k, counter=c, validate=False) == expect
                times = time_it(fn, prods, k, REPEATS)
                out.append(row("heapworst", name, dist, n, k, times, ok, c.comparisons))
                print(f"heapworst {name:14s} {dist:9s} k={k:>5} cmp={c.comparisons:>8} "
                      f"median={statistics.median(times)*1e3:8.2f} ms ok={ok}", flush=True)
    return out


def _heap_shuffled(prods, k, counter=None, validate=True, seed=99):
    """Safeguard: shuffle a copy first (O(n)) so input order cannot be adversarial."""
    import random
    a = list(prods)
    random.Random(seed).shuffle(a)
    return topk_heap(a, k, counter=counter, validate=validate)


EXPERIMENTS = {"heapworst": exp_heapworst, "scaling": exp_scaling, "ratio": exp_ratio, "dist": exp_dist,
               "counts": exp_counts, "adversary": exp_adversary, "memory": exp_memory}


def main(names):
    RESULTS.mkdir(exist_ok=True)
    for name in names:
        rows = EXPERIMENTS[name]()
        path = RESULTS / f"raw_{name}.csv"
        with path.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    main(sys.argv[1:] or list(EXPERIMENTS))
