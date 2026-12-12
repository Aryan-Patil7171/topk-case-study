"""MinHeap operations keep invariant I5; root is always the worst item."""
import random

from topk import Product
from topk.heap import MinHeap
from topk.model import worse


def test_push_pop_returns_worst_first():
    rng = random.Random(0)
    items = [Product(i, float(rng.randrange(20))) for i in range(300)]
    h = MinHeap()
    for p in items:
        h.push(p)
        assert h.is_valid()
    out = [h.pop() for _ in range(len(h))]
    for a, b in zip(out, out[1:]):
        assert worse(a, b)                       # strictly worst-first


def test_heapify_and_replace_root_keep_invariant():
    rng = random.Random(1)
    h = MinHeap.heapify([Product(i, rng.random()) for i in range(257)])
    assert h.is_valid()
    for i in range(257, 600):
        h.replace_root(Product(i, rng.random()))
        assert h.is_valid()
        root = h.peek()
        assert all(not worse(x, root) for x in h.a)


def test_empty_heap_errors():
    import pytest
    h = MinHeap()
    for op in (h.pop, h.peek):
        with pytest.raises(IndexError):
            op()
