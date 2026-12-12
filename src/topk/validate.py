"""Independent result checker. Uses only the ranking rule, never the algorithms.

check_invariants(products, k, output) raises AssertionError naming the first
violated invariant:
  I1  len(output) == min(k, n)
  I2  output is strictly best-first under the ranking rule
  I3  every output item comes from the input, with no duplicates
  I4  no excluded input item ranks better than the last output item
"""
from __future__ import annotations

from typing import Sequence

from .model import Product, better


def check_invariants(products: Sequence[Product], k: int, output: Sequence[Product]) -> None:
    n = len(products)
    expected_len = min(k, n)
    assert len(output) == expected_len, f"I1 violated: len {len(output)} != {expected_len}"
    for i in range(1, len(output)):
        assert better(output[i - 1], output[i]), f"I2 violated at position {i}"
    input_set = set(products)
    out_ids = [p.product_id for p in output]
    assert len(set(out_ids)) == len(out_ids), "I3 violated: duplicate in output"
    assert all(p in input_set for p in output), "I3 violated: item not from input"
    if output:
        last = output[-1]
        chosen = set(out_ids)
        for p in products:
            if p.product_id not in chosen:
                assert not better(p, last), f"I4 violated: excluded {p} beats {last}"
