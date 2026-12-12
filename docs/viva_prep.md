---
title: "Viva preparation — Top-K Product Search Results"
---

**1. Why not just sort?** Sorting costs O(n log n) and orders all n items, but only k are shown. At n = 1M, k = 10 the heap was 12.4× faster and used ~0.5 KiB instead of ~11 MB.

**2. Why a *min*-heap to find the *largest* items?** The root must be the item we compare against and evict: the worst of the current top k. A min-heap (ordered so the root is worst) gives that in O(1).

**3. Why not a max-heap of all n?** That needs O(n) memory and O(n + k log n) time, and cannot run on a stream. The size-k heap needs O(k) memory.

**4. State the heap loop invariant.** Before processing item i, the heap holds exactly the k best of items 0..i−1, and its root is the worst of them. Prove it by initialisation, maintenance, termination (design doc §5).

**5. Why is heapify O(k), not O(k log k)?** Bottom-up sift-down: most nodes are near the leaves and sift only a short distance; the sum of heights is O(k).

**6. Why was the heap so far below n log k on random data?** Item i enters the heap only if it is a new top-k "record", probability k/i. Expected entries ≈ k ln(n/k). Measured 108,093 comparisons at n = 100,000, k = 100 vs n log₂ k ≈ 664,000.

**7. When is the heap at its worst?** Input arriving worst-first (ascending): every item beats the root. Comparisons rose 11.5× (k = 100). Fix: shuffle first, O(n).

**8. Why is quickselect expected linear?** A random pivot splits the range roughly in half on average, so work is n + n/2 + n/4 + … ≈ 2n–4n comparisons. Measured ≈ 3n.

**9. Quickselect's worst case and when it happens?** O(n²) when the pivot is always the extreme, e.g. naive last-element pivot on already best-first input. 32M comparisons for n = 8,000.

**10. How did you prevent it?** Random pivot (seeded for reproducibility) plus an introselect depth limit of 2·log₂ n; beyond it, the remaining range is finished with the heap method, bounding the worst case at O(n log n).

**11. How do you handle ties?** Ranking rule: higher score, then smaller product id. It is a strict total order, so the top k is unique and every algorithm returns the same list.

**12. Is your output stable?** Deterministic (independent of input order) thanks to the id tie-break. Input-order stability would need the original index in the key; plain quickselect is not stable.

**13. How did you validate correctness?** Five hand-worked examples, boundary files, 3,000 random oracle comparisons against heapq.nlargest, an invariant checker (I1–I4), and oracle checks on all 106 benchmark configurations.

**14. Why is full sort faster than your heap at large k?** Python's sorted() is Timsort written in C; our heap is interpreted Python. Comparison counts remove that bias: at k = n the heap made ~3.0M comparisons vs 1.53M for sort.

**15. Why did full sort get faster on sorted input but slower with duplicates?** Timsort is adaptive (detects runs). With many equal scores, tuple keys fall through to the second field, which is a slower comparison.

**16. Where is the crossover?** Between k/n = 0.01 and 0.1 at n = 100,000. Recommend the heap below ~0.05, full sort above.

**17. What exactly did you time?** Algorithm only: validation switched off, warm-up, 7 runs, median, GC disabled. Counts and memory measured in separate runs.

**18. How was memory measured, and what's its limit?** tracemalloc peak during the call — Python allocations only, not process RSS. Product records are shared, never copied.

**19. Main limitations?** One VM and interpreter, synthetic data, in-memory, single-threaded, single score field.

**20. Follow-up experiment?** Compiled versions (C++ partial_sort / nth_element / heap) to separate interpreter overhead, and real query logs to see how often worst-first order occurs; extension: per-shard heaps plus a k-way merge for distributed top-k.
