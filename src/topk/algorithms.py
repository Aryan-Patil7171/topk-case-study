"""Top-k selection algorithms.

All public functions share the signature
    f(products, k, counter=None, validate=True) -> list[Product]
and return exactly min(k, n) products in best-first order under the ranking
rule in model.py. None of them mutates the caller's list.

  topk_full_sort    baseline      O(n log n) time, O(n) aux space
  topk_heap         primary       O(n log k) time, O(k) aux space
  topk_quickselect  alternative   expected O(n + k log k), worst O(n^2) with a
                                  naive pivot; O(n log n) worst with the
                                  introselect safeguard (default)
"""
from __future__ import annotations

import functools
import math
import random
from typing import List, Optional, Sequence

from .heap import MinHeap
from .model import Counter, Product, better, rank_key, validate_input


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def _sort_best_first(items: List[Product], counter: Optional[Counter]) -> List[Product]:
    """Sort best-first. With a counter, count comparisons via cmp_to_key."""
    if counter is None:
        return sorted(items, key=rank_key)

    def cmp(x: Product, y: Product) -> int:
        counter.comparisons += 1
        if better(x, y):
            return -1
        if better(y, x):
            return 1
        return 0

    return sorted(items, key=functools.cmp_to_key(cmp))


def _prepare(products: Sequence[Product], k: int, validate: bool) -> int:
    if validate:
        validate_input(products, k)
    return min(k, len(products))


# --------------------------------------------------------------------------
# A. Baseline: full sort
# --------------------------------------------------------------------------
def topk_full_sort(products: Sequence[Product], k: int,
                   counter: Optional[Counter] = None, validate: bool = True) -> List[Product]:
    k = _prepare(products, k, validate)
    if k == 0:
        return []
    return _sort_best_first(list(products), counter)[:k]


# --------------------------------------------------------------------------
# B. Primary: size-k min-heap
# --------------------------------------------------------------------------
def topk_heap(products: Sequence[Product], k: int,
              counter: Optional[Counter] = None, validate: bool = True) -> List[Product]:
    k = _prepare(products, k, validate)
    if k == 0:
        return []
    n = len(products)
    # 1. Build a heap from the first k items in O(k).
    heap = MinHeap.heapify(list(products[:k]), counter)
    # 2. Scan the rest. Loop invariant: heap holds the k best of products[0:i].
    for i in range(k, n):
        p = products[i]
        root = heap.a[0]
        if counter is not None:
            counter.comparisons += 1
        if better(p, root):          # p beats the current k-th best -> evict root
            heap.replace_root(p)
    # 3. Pop worst-first, then reverse to best-first. O(k log k).
    out = [heap.pop() for _ in range(len(heap))]
    out.reverse()
    return out


# --------------------------------------------------------------------------
# C. Alternative: quickselect, then sort the selected k
# --------------------------------------------------------------------------
def _choose_pivot(a: List[Product], lo: int, hi: int, strategy: str,
                  rng: random.Random, counter: Optional[Counter]) -> int:
    if strategy == "naive":
        return hi
    if strategy == "random":
        return rng.randint(lo, hi)
    if strategy == "median3":
        mid = (lo + hi) // 2
        x, y, z = a[lo], a[mid], a[hi]
        if counter is not None:
            counter.comparisons += 3
        # index of the median of three under the ranking rule
        if better(x, y):
            if better(y, z):
                return mid
            return hi if better(x, z) else lo
        if better(x, z):
            return lo
        return hi if better(y, z) else mid
    raise ValueError(f"unknown pivot strategy {strategy!r}")


def _partition(a: List[Product], lo: int, hi: int, pivot_idx: int,
               counter: Optional[Counter]) -> int:
    """Lomuto partition, best-first.

    Post-condition (invariant I6): a[lo:p] all rank better than a[p] (the
    pivot) and a[p+1:hi+1] all rank worse. Returns p.
    """
    a[pivot_idx], a[hi] = a[hi], a[pivot_idx]
    pivot = a[hi]
    store = lo
    for j in range(lo, hi):
        if counter is not None:
            counter.comparisons += 1
        if better(a[j], pivot):
            a[store], a[j] = a[j], a[store]
            if counter is not None:
                counter.moves += 1
            store += 1
    a[store], a[hi] = a[hi], a[store]
    return store


def _heap_select_range(a: List[Product], lo: int, hi: int, target: int,
                       counter: Optional[Counter]) -> None:
    """Fallback for introselect: put the best (target-lo+1) items of a[lo:hi+1]
    at a[lo:target+1] using the size-k heap method. O(m log m) worst case."""
    seg = a[lo:hi + 1]
    need = target - lo + 1
    best = topk_heap(seg, need, counter=counter, validate=False)
    chosen = set(p.product_id for p in best)
    rest = [p for p in seg if p.product_id not in chosen]
    a[lo:hi + 1] = best + rest


def topk_quickselect(products: Sequence[Product], k: int,
                     counter: Optional[Counter] = None, validate: bool = True,
                     pivot: str = "random", safeguard: bool = True,
                     seed: int = 12345) -> List[Product]:
    """Quickselect the k best into a[0:k], then sort only those k.

    pivot:     "naive" (last element), "random", or "median3".
    safeguard: introselect depth limit of 2*floor(log2 n); when exceeded the
               remaining range is finished with the heap method, bounding the
               worst case at O(n log n).
    """
    k = _prepare(products, k, validate)
    if k == 0:
        return []
    a = list(products)          # work on a copy -> caller's list is not mutated
    n = len(a)
    if k < n:
        rng = random.Random(seed)
        target = k - 1           # want a[0:k] to be the k best
        lo, hi = 0, n - 1
        depth_limit = 2 * max(1, int(math.log2(n))) if safeguard else -1
        depth = 0
        while lo < hi:
            if safeguard and depth >= depth_limit:
                _heap_select_range(a, lo, hi, target, counter)
                break
            p = _partition(a, lo, hi, _choose_pivot(a, lo, hi, pivot, rng, counter), counter)
            depth += 1
            if p == target:
                break
            if p > target:
                hi = p - 1
            else:
                lo = p + 1
    return _sort_best_first(a[:k], counter)
