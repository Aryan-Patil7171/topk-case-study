---
title: "Top-K Product Search Results — Benchmark and Analysis Report"
subtitle: "DSA 2 Case Study · Heaps and selection algorithms"
---

# 1. Summary

We compared three ways to return the k best products from n: **full sort** (baseline), a **size-k min-heap** (primary) and **quickselect followed by sorting the k selected items** (alternative). All three were implemented from scratch in Python (heap, partition and quickselect are our own code), validated against hand-worked answers and an independent oracle, and benchmarked for n up to 1,000,000 and k/n from 0.00001 to 1.

**Main finding.** For the store's typical case (k ≪ n, e.g. a results page of 10–100 items), the size-k heap was the fastest method in every uniform-input configuration up to k/n = 0.01: 12.4× faster than full sort at n = 1,000,000, k = 10 (103.8 ms vs 1,287.9 ms), using under 1 KiB of extra memory instead of about 11 MB. Between k/n = 0.01 and 0.1 the advantage disappears, and for k/n ≥ 0.1 full sort or quickselect should be used. We also identified a real weakness of the heap (worst-first input) and of quickselect (best-first input with a naive pivot), and measured a safeguard for each.

# 2. Experimental setup

| Item | Value |
|---|---|
| Machine | Intel Xeon @ 2.10 GHz, 1 logical CPU, 3.9 GB RAM, Linux x86_64 (sandboxed VM) |
| Software | CPython 3.12.3, matplotlib 3.11.2, pandas 3.0.6, hypothesis 6.170.40, pytest 9.2.0 |
| Data | `data/generate.py`, fixed seeds. Uniform scores U[0, 100); heavy duplicates (100 distinct values); ascending (worst-first); descending (already best-first) |
| Timing | `time.perf_counter`, 1 warm-up + 7 timed runs (5 for n = 10<sup>6</sup>, 3 for the adversarial run); median reported, stdev in `results/summary.csv`; garbage collector disabled while timing |
| What is timed | Algorithm only: input validation (O(n)) is switched off inside timed calls and tested separately |
| Operation counts | Separate instrumented runs counting key comparisons (sort comparisons counted via `cmp_to_key`) |
| Memory | Peak auxiliary allocation measured with `tracemalloc` (input list excluded) |
| Correctness | Every one of the 106 benchmark configurations was checked against `heapq.nlargest` with the same ranking rule — all passed |

Full raw data: `results/raw_*.csv`; machine record: `results/environment.json`. One command reproduces everything: `python run_all.py`.

# 3. Correctness evidence

The test suite (`pytest`, 199 tests, all passing) covers: five hand-worked examples and six boundary files with expected outputs; a property-based oracle comparison over 600 random inputs per algorithm variant (3,000 inputs in total, including many ties and k > n); every case in the brief (k = 0, k = 1, k = n, k > n, ties, repeated scores); invalid input (negative/non-integer k, NaN, ∞, non-numeric scores, duplicate or mixed-type ids); non-mutation of the input; adversarial orders; heap-invariant checks after every push, pop and replace; and tests that the independent checker itself catches each kind of wrong answer (I1–I4).

# 4. Results

## 4.1 Scaling with n (small k)

| n | Full sort (ms) | Heap (ms) | Quickselect (ms) | Heap speed-up vs sort |
|---|---|---|---|---|
| 1,000 | 0.43 | **0.29** | 0.32 | 1.5× |
| 10,000 | 3.83 | **1.11** | 3.17 | 3.5× |
| 100,000 | 72.52 | **11.18** | 41.02 | 6.5× |
| 1,000,000 | 1,287.86 | **103.83** | 143.06 | 12.4× |

*Table 1. Median runtime, uniform scores, k = 10.*

![](../results/figures/fig1_runtime_vs_n.png){width=60%}

**Observation.** On the log–log plot (Fig 1) the heap's line has slope ≈ 1 (each 10× increase in n costs ~10× time: 11.2 → 103.8 ms), while full sort grows faster (72.5 → 1,287.9 ms, ≈ 17.8×), consistent with the extra log n factor. The heap's advantage therefore *widens* as n grows.

## 4.2 How the best choice changes with k/n

| k | k/n | Full sort (ms) | Heap (ms) | Quickselect (ms) |
|---|---|---|---|---|
| 1 | 0.00001 | 76.02 | **10.25** | 41.11 |
| 100 | 0.001 | 67.87 | **13.50** | 45.77 |
| 1,000 | 0.01 | 68.08 | **28.32** | 62.06 |
| 10,000 | 0.1 | **72.92** | 168.77 | 74.08 |
| 50,000 | 0.5 | **73.12** | 521.42 | 100.25 |
| 100,000 | 1 | 77.14 | 709.07 | **72.95** |

*Table 2. Median runtime at n = 100,000, uniform scores.*

![](../results/figures/fig2_runtime_vs_kn.png){width=60%}

**Observation.** Full sort's time is flat in k (it always sorts everything). The heap is best up to k/n = 0.01, then degrades sharply: at k/n = 0.5 it is 7.1× slower than full sort. The crossover lies between k/n = 0.01 and 0.1 (shaded in Fig 2). At large k, quickselect and full sort are within ~1.4× of each other; at k = n quickselect performs no selection and simply sorts, so the two are equivalent (72.95 vs 77.14 ms is within run-to-run noise).

## 4.3 Theory vs operation counts

| k (n = 100,000) | Full sort | Heap | Quickselect |
|---|---|---|---|
| 1 | 1,528,789 | **99,999** | 301,500 |
| 100 | 1,528,789 | **108,093** | 302,704 |
| 1,000 | 1,528,789 | **193,751** | 386,930 |
| 10,000 | 1,528,789 | 874,109 | **544,678** |
| 50,000 | 1,528,789 | 2,444,735 | **1,056,896** |
| 100,000 | **1,528,789** | 3,019,661 | 1,528,789 |

*Table 3. Key comparisons (instrumented, uniform scores).*

![](../results/figures/fig3_comparisons_vs_theory.png){width=60%}

**Observation vs guarantee.** Comparison counts are independent of interpreter speed, so they are our cleanest evidence. Full sort used 1.53 M comparisons ≈ 0.92 · n log<sub>2</sub> n (Timsort's guarantee is O(n log n)). Quickselect selection used ≈ 3n comparisons for small k, consistent with the expected-linear guarantee. The heap's *worst-case* guarantee is O(n log k), but on random input it is far better: at k = 100 it made only 108,093 comparisons (1.08n), versus n log<sub>2</sub> k ≈ 664,000. This matches the expected-case model n + 2k ln(n/k) log<sub>2</sub> k (dotted line, Fig 3): only items that are a new "top-k record" enter the heap, and there are about k ln(n/k) of them. **The O(n log k) bound is a guarantee, not a prediction** — the observed behaviour depends on input order (§5).

## 4.4 Memory

| k (n = 100,000) | Full sort | Heap | Quickselect |
|---|---|---|---|
| 10 | 10,937.4 KiB | **0.5 KiB** | 785.5 KiB |
| 1,000 | 10,937.4 KiB | **15.9 KiB** | 891.3 KiB |
| 100,000 | 10,937.4 KiB | **1,562.8 KiB** | 11,718.7 KiB |

*Table 4. Peak auxiliary memory (tracemalloc).*

![](../results/figures/fig5_memory.png){width=60%}

The heap's memory follows O(k): about 16 bytes per item (an 8-byte reference plus list growth slack). Full sort allocates a new list and n key tuples (≈ 11 MB); quickselect allocates an O(n) copy of the reference list (≈ 0.8 MB). These are *Python allocation* figures: the product records themselves are shared and never copied by any method.

## 4.5 Input order and the adversarial cases

| Input order (n = 100,000, k = 100) | Full sort (ms) | Heap (ms) | Quickselect (ms) |
|---|---|---|---|
| uniform | 72.78 | **15.24** | 55.13 |
| heavy duplicates | 103.05 | **15.80** | 53.67 |
| descending (already best-first) | 33.32 | **24.72** | 38.58 |
| ascending (worst-first) | **36.51** | 245.62 | 65.28 |

*Table 5. Effect of input order.*

![](../results/figures/fig4_adversarial_quickselect.png){width=64%}

| n (descending input, k = 10) | Naive pivot, no safeguard | Naive + introselect | Random + introselect | Heap |
|---|---|---|---|---|
| 1,000 | 499,473 cmp / 63.0 ms | 18,851 / 2.4 | 2,458 / 0.3 | 1,031 / 0.1 |
| 2,000 | 1,998,973 / 247.3 | 41,810 / 5.4 | 3,623 / 0.4 | 2,031 / 0.2 |
| 4,000 | 7,997,973 / 1,031.9 | 91,765 / 11.3 | 7,231 / 0.7 | 4,031 / 0.4 |
| 8,000 | 31,995,973 / 4,514.2 | 199,716 / 26.9 | 14,499 / 1.5 | 8,031 / 0.8 |

*Table 6. Quickselect on already-ranked input.*

<div style="page-break-before:always"></div>

# 5. Interpretation and surprising results

**1. Full sort is faster than expected, and heavy duplicates slow it down.** Python's `sorted` is Timsort written in C, while our heap and quickselect run as interpreted Python. So at equal comparison counts, full sort wins on time (k = n: same 1.53 M comparisons as quickselect, similar time). Timsort is also *adaptive*: on already-ordered input (Table 5) it fell from 72.8 ms to ~35 ms by detecting runs. With heavy duplicates it became *slower* (103 ms) because ties are resolved by the second key field, a slower tuple comparison. This is an implementation effect, not an asymptotic one — the comparison counts (Table 3) show the algorithmic gap more fairly than wall-clock time.

**2. Quickselect never beat the heap for small k, despite the same O(n) expected bound.** Its constant is larger (~3n comparisons plus swaps vs ~1n comparisons and almost no data movement for the heap), and it must copy the input.

**3. The preferred approach can perform poorly: the heap on worst-first input.** When products arrive in ascending order, *every* item beats the root, so the heap does a full O(log k) sift for each of the n items. At k = 100 the comparisons rose from 108,093 to 1,246,851 (11.5×) and runtime from 15.2 to 245.6 ms — slower than full sort. **Safeguard (measured):** shuffling a copy of the input first (O(n)) restores the random-order behaviour: 108,275 comparisons, 49.8 ms. The shuffle costs ~38 ms of fixed overhead in Python, so it is only worth applying when the source order may be adversarial (Table G in `results/results_table.md`).

**4. Naive-pivot quickselect is quadratic on pre-ranked input.** Search back-ends often return results already roughly ranked — exactly the descending case. Each doubling of n multiplied comparisons by 4.0 (Table 6), matching n²/2 (Fig 4): 32 million comparisons and 4.5 s for only 8,000 items. Introselect's depth limit reduced this 160×, and a random pivot made it fast again. Quickselect must never be deployed without randomisation or a depth-limit safeguard.

**5. Stable ordering.** Because ties are broken by product id, all methods return identical output even on heavy-duplicate data (verified by the oracle on all 106 configurations). If the store instead required *input-order* stability (earlier item wins ties), the heap and quickselect would need the original index added to the key; plain quickselect is not stable on its own.

# 6. Recommendation

| Workload | Recommended method |
|---|---|
| k/n ≤ 0.01 (page of results, "top 10 of 1M") | **Size-k min-heap** — fastest, O(k) memory, works on streams |
| 0.01 < k/n < 0.1 | Measure on real data; heap and sort are close |
| k/n ≥ 0.1 | Full sort (C-implemented, adaptive) or safeguarded quickselect + sort |
| Input may arrive worst-first | Heap with a pre-shuffle, or full sort |
| Quickselect in any setting | Random pivot + introselect fallback, never a fixed pivot |

For the online store, where k is a page size and n is the full result set, the size-k min-heap is the recommended primary method, with a threshold switch to full sort when k/n exceeds about 0.05.

# 7. Limitations

* **Single machine, single interpreter.** Results are from one sandboxed 1-CPU VM with CPython; absolute times will differ elsewhere. The *ratios* and comparison counts are more transferable than the milliseconds.
* **Interpreter overhead favours the built-in sort**, so the measured crossover k/n is lower than it would be if all three were compiled.
* **Synthetic data.** Real score distributions (long-tailed, many near-ties, partially pre-sorted) may shift the results, especially the heap's expected-case behaviour, which depends on input order.
* **In-memory, single-threaded, one score field.** No sharding, no multi-key ranking, no concurrent updates.
* **Memory** is measured as Python allocations, not total process RSS.

# 8. Follow-up experiment

Re-run the k/n sweep (1) with all three methods compiled (C++ `std::partial_sort`, `std::nth_element` and a hand-written heap) to separate algorithmic cost from interpreter overhead and locate the "true" crossover, and (2) on a sample of real query result sets with their natural arrival order, to measure how often the heap's worst-first case occurs in practice and whether the pre-shuffle safeguard is needed. A further extension is distributed top-k: each shard computes a local top-k with a heap, and a final k-way merge combines them.

# 9. Conclusion

Theory predicted that a size-k heap (O(n log k)) and quickselect (expected O(n + k log k)) beat full sorting (O(n log n)) when k ≪ n. The experiments confirm this for the heap, by up to 12.4× in time and four orders of magnitude in memory, and show where the prediction stops holding: for k/n above roughly 0.01–0.1, for worst-first input order, and for quickselect without a safeguard. All conclusions are bounded by the limitations in §7.
