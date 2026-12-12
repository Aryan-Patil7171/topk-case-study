"""Data model, ranking rule and input validation for Top-K product search.

Ranking rule (a strict total order, so every algorithm returns the SAME answer):
    product a ranks better than product b  iff
        a.score > b.score, or
        a.score == b.score and a.product_id < b.product_id   (tie-break: smaller id wins)

This module contains no I/O and no algorithm logic.
"""
from __future__ import annotations

import math
from typing import NamedTuple, Sequence, Union

ProductId = Union[int, str]


class Product(NamedTuple):
    product_id: ProductId
    score: float


class Counter:
    """Optional operation counter. Algorithms increment it when one is supplied."""

    __slots__ = ("comparisons", "moves")

    def __init__(self) -> None:
        self.comparisons = 0
        self.moves = 0

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"Counter(comparisons={self.comparisons}, moves={self.moves})"


def better(a: Product, b: Product) -> bool:
    """True iff a ranks strictly better than b under the ranking rule."""
    if a.score != b.score:
        return a.score > b.score
    return a.product_id < b.product_id


def worse(a: Product, b: Product) -> bool:
    """True iff a ranks strictly worse than b (mirror of better)."""
    return better(b, a)


def rank_key(p: Product):
    """Sort key giving best-first order: higher score first, then smaller id."""
    return (-p.score, p.product_id)


def validate_input(products: Sequence[Product], k: int) -> None:
    """Raise TypeError/ValueError for invalid input. O(n) time, O(n) space (id set)."""
    if isinstance(k, bool) or not isinstance(k, int):
        raise TypeError(f"k must be an int, got {type(k).__name__}")
    if k < 0:
        raise ValueError(f"k must be >= 0, got {k}")
    if not isinstance(products, (list, tuple)):
        raise TypeError("products must be a list or tuple of Product")
    seen = set()
    id_type = None
    for i, p in enumerate(products):
        if not isinstance(p, Product):
            raise TypeError(f"item {i} is not a Product: {p!r}")
        s = p.score
        if isinstance(s, bool) or not isinstance(s, (int, float)):
            raise TypeError(f"item {i} has non-numeric score {s!r}")
        if not math.isfinite(s):
            raise ValueError(f"item {i} has non-finite score {s!r}")
        pid = p.product_id
        if isinstance(pid, bool) or not isinstance(pid, (int, str)):
            raise TypeError(f"item {i} has invalid product_id {pid!r}")
        if id_type is None:
            id_type = type(pid)
        elif type(pid) is not id_type:
            raise TypeError("all product_ids must have the same type (int or str)")
        if pid in seen:
            raise ValueError(f"duplicate product_id {pid!r}")
        seen.add(pid)
