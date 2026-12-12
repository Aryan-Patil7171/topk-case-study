---
title: "Top-K Product Search Results — Algorithm Design Document"
subtitle: "DSA 2 Case Study · Topic: Heaps, selection algorithms"
---

# 1. Problem definition

An online store receives a large result set of n products for a query and must return the k highest-ranked products. When k is small relative to n, fully sorting all n products does unnecessary work: we only need the *top k, in order*, not the order of the remaining n − k items.

**Computational problem (Top-K selection).** Given a sequence P = (p<sub>1</sub>, …, p<sub>n</sub>) of products and an integer k ≥ 0, return the min(k, n) best products of P, listed best-first, under a fixed total order called the *ranking rule*.

# 2. Input / output specification

| Item | Specification |
|---|---|
| Product | Record `(product_id, score)`. `product_id` is a unique `int` or `str` (one type per input); `score` is a finite `int` or `float`. |
| Input | A list/tuple of n ≥ 0 products and an integer k ≥ 0. |
| Output | A new list of exactly min(k, n) products in best-first order. The caller's list is never modified. |
| Ranking rule | a ranks better than b ⇔ a.score > b.score, **or** a.score = b.score and a.product_id < b.product_id. |
| k > n | Allowed: all n products are returned, fully ranked (a documented design choice, matching how a search page behaves when fewer results exist than the page size). |
| Invalid input | `k < 0` → `ValueError`; non-integer or boolean k → `TypeError`; NaN or ±∞ score → `ValueError`; non-numeric score, invalid/mixed-type id, or a non-Product item → `TypeError`; duplicate id → `ValueError`. |

**Why a tie-break?** Real scores are often repeated (ratings, rounded relevance). Without a tie-break, "the top k" is not uniquely defined when ties straddle the k-th position, and different algorithms (or two runs of a randomised algorithm) could return different products. Breaking ties by `product_id` turns the ranking into a *strict total order*, so every algorithm returns the identical, deterministic answer. This is what "stable ordering" means in this design: it does not depend on input position, so it stays consistent across pagination, caching and A/B comparisons.

**Assumptions.** Data fits in memory; ids are unique; comparing two products costs O(1); single-threaded execution. **Constraints.** The answer must equal the first min(k, n) items of a full sort under the ranking rule; work should be sub-n log n when k ≪ n.

# 3. Correctness invariants and validation rules

| ID | Invariant / rule | Where enforced |
|---|---|---|
| I1 | Output length = min(k, n). | `validate.check_invariants` |
| I2 | Output is strictly best-first (each item ranks better than the next). | `check_invariants` |
| I3 | Every output item comes from the input; no duplicates. | `check_invariants` |
| I4 | No excluded input item ranks better than the last output item. | `check_invariants` |
| I5 | Heap order: every parent ranks no better than its children, so the root is the *worst* stored item. | `MinHeap.is_valid`, `test_heap.py` |
| I6 | After partitioning around pivot at index p: a[lo..p−1] all rank better than a[p], a[p+1..hi] all rank worse. | `_partition` post-condition, oracle tests |
| V | Input validation rules of §2 (k type/range, finite numeric scores, unique same-type ids). | `model.validate_input` |

I1–I4 together are a complete specification: any output satisfying them *is* the correct top-k list. The checker uses only the ranking rule, never the algorithms, so it is an independent validator.

<div style="page-break-before:always"></div>

# 4. Pseudocode

```text
RANK_BETTER(a, b):
    if a.score ≠ b.score: return a.score > b.score
    return a.id < b.id

-------- A. Baseline: full sort ------------------------------------------
TOPK_FULL_SORT(P, k):
    VALIDATE(P, k);  k ← min(k, |P|);  if k = 0: return []
    S ← SORT(copy of P) best-first by RANK_BETTER        // Timsort
    return S[0 .. k−1]

-------- B. Primary: size-k min-heap --------------------------------------
TOPK_HEAP(P, k):
    VALIDATE(P, k);  k ← min(k, |P|);  if k = 0: return []
    H ← HEAPIFY(P[0 .. k−1])          // bottom-up, root = worst of the k
    for i ← k to n−1:                 // invariant: H = best k of P[0..i−1]
        if RANK_BETTER(P[i], H.root):
            H.REPLACE_ROOT(P[i])      // root ← P[i]; SIFT_DOWN(0)
    R ← []
    while H not empty: R.append(H.POP())     // worst-first
    return REVERSE(R)                         // best-first

SIFT_DOWN(H, i):
    loop:
        c ← 2i+1;  if c ≥ |H|: stop
        if c+1 < |H| and WORSE(H[c+1], H[c]): c ← c+1   // pick worse child
        if WORSE(H[c], H[i]): swap H[c], H[i]; i ← c else stop

-------- C. Alternative: quickselect + sort the k selected ----------------
TOPK_QUICKSELECT(P, k, pivot_rule, safeguard):
    VALIDATE(P, k);  k ← min(k, |P|);  if k = 0: return []
    A ← copy of P;  lo ← 0;  hi ← n−1;  target ← k−1
    limit ← 2·⌊log2 n⌋;  depth ← 0
    if k < n:
      while lo < hi:
        if safeguard and depth ≥ limit:            // introselect fallback
            put best (target−lo+1) of A[lo..hi] first using TOPK_HEAP; break
        p ← PARTITION(A, lo, hi, CHOOSE_PIVOT(A, lo, hi, pivot_rule))
        depth ← depth + 1
        if p = target: break
        else if p > target: hi ← p−1
        else: lo ← p+1
    return SORT(A[0 .. k−1]) best-first

PARTITION(A, lo, hi, q):                     // Lomuto, best-first
    swap A[q], A[hi];  pivot ← A[hi];  s ← lo
    for j ← lo to hi−1:
        if RANK_BETTER(A[j], pivot): swap A[s], A[j]; s ← s+1
    swap A[s], A[hi];  return s
```

Pivot rules: `naive` (last element; used only to demonstrate the worst case), `random` (seeded RNG, default), `median3` (median of first, middle, last).

# 5. Correctness reasoning

**Full sort.** Sorting by a strict total order yields the unique best-first permutation; its first min(k, n) items satisfy I1–I4 by definition.

**Heap — loop invariant.** *Before iteration i, H contains exactly the k best items of P[0..i−1], and its root is the worst of them (I5).* Initialisation: after HEAPIFY, H holds P[0..k−1], which are trivially the k best of themselves. Maintenance: let r be the root. If P[i] does not rank better than r, then P[i] is worse than all k items in H (r is the worst of them), so the best k of P[0..i] are unchanged. If P[i] ranks better than r, the best k of P[0..i] are H − {r} + {P[i]}: r is now beaten by k items. REPLACE_ROOT followed by SIFT_DOWN restores I5. Termination: at i = n, H holds the k best of P. Popping repeatedly returns them worst-first (each POP removes the current root, the worst), so reversing gives the best-first order (I2). Because the order is total, the answer is unique — it does not matter which equal-score item was seen first.

**Quickselect.** By I6, after each partition the pivot sits at its final sorted position p, with only better items to its left. If p = target, A[0..k−1] are exactly the k best. If p > target, all k best lie in A[lo..p−1] (everything left of lo has already been fixed as better), so recursing left is sound; symmetrically for p < target. The search range strictly shrinks each step, so the loop terminates. The introselect fallback calls the (already-proven) heap method on the remaining range. Finally only those k items are sorted.

**Validation in practice.** All algorithms are checked against (i) hand-worked expected outputs, (ii) an independent oracle (`heapq.nlargest`, standard library) on 600 random inputs per algorithm, and (iii) the I1–I4 checker; see `tests/`.

# 6. Complexity analysis

| Method | Time (best / expected / worst) | Auxiliary space | Notes |
|---|---|---|---|
| Full sort | O(n) on pre-sorted runs / O(n log n) / O(n log n) | O(n) | Timsort is adaptive; Python's key-based sort also stores n key tuples. |
| Size-k heap | O(n + k log k) / O(n + k log k · log(n/k)) on random order / O(n log k) | O(k) | Root check is 1 comparison per item; only "record-breaking" items cause an O(log k) sift. |
| Quickselect + sort k (random pivot) | O(n + k log k) / O(n + k log k) / O(n²) without safeguard | O(n) copy (in-place on the copy) | Expected ≈ 2n–3.4n comparisons for selection. |
| Quickselect + introselect safeguard | — / O(n + k log k) / O(n log n) | O(n) | Depth limit 2⌊log₂ n⌋ then heap fallback. |

Heap expected-case derivation: on a uniformly random order, item i (i > k) enters the heap only if it is among the k best of the first i items, probability k/i. The expected number of replacements is Σ k/i ≈ k ln(n/k), each costing O(log k), plus n − k root comparisons. This is why the measured heap count is far below n log k (report, Fig 3).

Worst cases: the heap reaches O(n log k) when the input arrives *worst-first* (ascending), because every item beats the root. Naive-pivot quickselect is O(n²) when the input is already *best-first* (descending), because each partition removes only one element.

# 7. Data-structure justification

* **Array-based binary heap.** The tree is implicit (children of i are 2i+1, 2i+2), so no pointers are stored, memory is one contiguous list, and root access is O(1). Heapify of the first k items costs O(k) (Floyd's bottom-up method) rather than O(k log k).
* **Min-heap of size k, not a max-heap of size n.** A max-heap of all n items needs O(n) memory and O(n + k log n) time; the size-k min-heap keeps only the current candidates and exposes exactly the item we need to compare against and evict — the k-th best so far. It also works on *streaming* input where n is unknown in advance.
* **Quickselect on an array copy.** Partitioning needs random access and in-place swaps, so a Python list is the natural representation. Copying protects the caller's data.
* **Records as immutable `NamedTuple`s.** Lightweight, hashable (used by the validator), and moving a record is moving one reference.

# 8. Hand-worked examples

**HW1 (heap, k = 3).** Input in order: (1, 4.2), (2, 3.9), (3, 4.8), (4, 2.5), (5, 4.5), (6, 3.1), (7, 4.9), (8, 1.0).

| Step | Item | Compare with root | Action | Heap after (root first) |
|---|---|---|---|---|
| 0 | 1, 2, 3 | — | heapify | [2:3.9, 1:4.2, 3:4.8] |
| 1 | 4 : 2.5 | 2.5 < 3.9 | discard | unchanged |
| 2 | 5 : 4.5 | 4.5 > 3.9 | replace root, sift down (swap with 1) | [1:4.2, 5:4.5, 3:4.8] |
| 3 | 6 : 3.1 | 3.1 < 4.2 | discard | unchanged |
| 4 | 7 : 4.9 | 4.9 > 4.2 | replace root, sift down (swap with 5) | [5:4.5, 7:4.9, 3:4.8] |
| 5 | 8 : 1.0 | 1.0 < 4.5 | discard | unchanged |

Pop worst-first: 5, 3, 7 → reverse → **[7, 3, 5]**.

**HW1 (quickselect, naive pivot, k = 3).** With id 5 (4.5) as the last element, one Lomuto pass moves the items better than 4.5 (ids 3 and 7) to the front and places the pivot at p = 2 = k − 1, so the loop stops after one partition: A[0..2] = {3, 7, 5}; sorting gives **[7, 3, 5]** (Fig 6 in the report shows this pass).

**HW2 (ties at the boundary, k = 3).** Scores: 10:5, 11:3, 12:5, 13:4, 14:5, 15:3, 16:4, 17:2, 18:5. Four products tie at 5 for three places; the tie-break keeps the three smallest ids → **[10, 12, 14]**; product 18 is excluded even though its score equals the 3rd item's.

**HW3 (all equal, k = 2).** Ids 5, 3, 9, 1, 7 all score 2.0 → ranking is purely by id → **[1, 3]**.

**HW4 (negatives, k > n).** (1, −1.5), (2, 0.0), (3, −0.5), k = 5 → all three, **[2, 3, 1]**.

**HW5 (string ids, k = n).** sku-b:7, sku-a:7, sku-d:9.5, sku-c:1 → **[sku-d, sku-a, sku-b, sku-c]**.

These expected outputs were computed by hand above and stored in `data/small/`; the tests check every algorithm against them.

# 9. Expected behaviour for edge and invalid cases

| Case | Expected behaviour | Test |
|---|---|---|
| k = 0 | `[]` | `test_k_zero_returns_empty` |
| k = 1 | single best item (tie → smallest id) | `test_k_one_returns_single_best` |
| k = n | all n items, fully ranked | `test_k_equals_n_returns_full_ranking` |
| k > n | all n items | `test_k_greater_than_n_returns_all` |
| n = 0 / n = 1 | `[]` / that item | `test_empty_input`, `test_minimal_input` |
| All scores tied | ids ascending | `test_all_tied_orders_by_id` |
| Ties straddle position k | tie-break decides membership | `test_ties_straddling_kth_boundary`, HW2 |
| Heavy duplicates | deterministic, passes I1–I4 | `test_heavy_duplicates_deterministic` |
| ±1e308, −0.0 vs 0.0, subnormal | numeric order; 0.0 = −0.0 tie → id | `test_extreme_values` |
| k = −1, 2.5, "3", True, None | `ValueError` / `TypeError` | `test_invalid_k_rejected` |
| NaN, ∞, non-numeric score, duplicate id, mixed id types, wrong record type | `ValueError` / `TypeError` | `test_invalid_products_rejected` |
| Input list after the call | unchanged | `test_input_not_mutated` |
| Adversarial orders (ascending, descending, duplicates) | correct; naive pivot quadratic, safeguard bounded | `test_adversarial_orders_correct`, `test_naive_pivot_quadratic_on_presorted_but_safeguard_is_not` |
