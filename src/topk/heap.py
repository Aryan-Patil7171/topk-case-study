"""Array-based binary MIN-heap ordered by the ranking rule.

"Min" means the ROOT is the WORST-ranked item currently stored. For top-k
selection this is exactly what we need: the root is the k-th best candidate,
the item to evict when something better arrives.

Heap invariant (I5): for every index i > 0,
    a[parent(i)] ranks no better than a[i]   (i.e. not better(a[parent], a[i]))
with parent(i) = (i - 1) // 2, children 2i+1 and 2i+2.
"""
from __future__ import annotations

from typing import List, Optional

from .model import Counter, Product, worse


class MinHeap:
    __slots__ = ("a", "c")

    def __init__(self, counter: Optional[Counter] = None) -> None:
        self.a: List[Product] = []
        self.c = counter

    # ---- comparison with optional counting -------------------------------
    def _worse(self, x: Product, y: Product) -> bool:
        if self.c is not None:
            self.c.comparisons += 1
        return worse(x, y)

    def __len__(self) -> int:
        return len(self.a)

    def peek(self) -> Product:
        if not self.a:
            raise IndexError("peek from empty heap")
        return self.a[0]

    # ---- core sift operations -------------------------------------------
    def _sift_up(self, i: int) -> None:
        a = self.a
        item = a[i]
        while i > 0:
            parent = (i - 1) >> 1
            if self._worse(item, a[parent]):
                a[i] = a[parent]
                if self.c is not None:
                    self.c.moves += 1
                i = parent
            else:
                break
        a[i] = item

    def _sift_down(self, i: int) -> None:
        a = self.a
        n = len(a)
        item = a[i]
        while True:
            child = 2 * i + 1
            if child >= n:
                break
            right = child + 1
            if right < n and self._worse(a[right], a[child]):
                child = right
            if self._worse(a[child], item):
                a[i] = a[child]
                if self.c is not None:
                    self.c.moves += 1
                i = child
            else:
                break
        a[i] = item

    # ---- public operations ----------------------------------------------
    def push(self, item: Product) -> None:
        """O(log m)."""
        self.a.append(item)
        self._sift_up(len(self.a) - 1)

    def pop(self) -> Product:
        """Remove and return the worst item. O(log m)."""
        a = self.a
        if not a:
            raise IndexError("pop from empty heap")
        last = a.pop()
        if not a:
            return last
        root = a[0]
        a[0] = last
        self._sift_down(0)
        return root

    def replace_root(self, item: Product) -> Product:
        """Pop the worst item and push `item` in one O(log m) sift-down."""
        if not self.a:
            raise IndexError("replace on empty heap")
        root = self.a[0]
        self.a[0] = item
        self._sift_down(0)
        return root

    @classmethod
    def heapify(cls, items: List[Product], counter: Optional[Counter] = None) -> "MinHeap":
        """Bottom-up (Floyd) heap construction in O(m). Takes ownership of `items`."""
        h = cls(counter)
        h.a = items
        for i in range(len(items) // 2 - 1, -1, -1):
            h._sift_down(i)
        return h

    def is_valid(self) -> bool:
        """Check invariant I5 (used by tests, not by the algorithm)."""
        a = self.a
        return all(not worse(a[i], a[(i - 1) >> 1]) for i in range(1, len(a)))
