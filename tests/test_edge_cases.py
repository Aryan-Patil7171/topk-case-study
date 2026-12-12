"""Every edge case listed in the brief, with the expected behaviour stated."""
import math
import random

import pytest
from generate import make_dataset
from topk import Counter, Product, check_invariants, topk_quickselect

P = Product


def ids(out):
    return [p.product_id for p in out]


# --- k boundaries ---------------------------------------------------------
def test_k_zero_returns_empty(algo):            # expected: []
    assert algo([P(1, 3.0), P(2, 4.0)], 0) == []


def test_k_one_returns_single_best(algo):       # expected: the max (tie -> smaller id)
    assert ids(algo([P(3, 4.0), P(1, 2.0), P(2, 4.0)], 1)) == [2]


def test_k_equals_n_returns_full_ranking(algo):  # expected: all items, ranked
    prods = make_dataset(200, "uniform", seed=7)
    out = algo(prods, 200)
    assert len(out) == 200
    check_invariants(prods, 200, out)


def test_k_greater_than_n_returns_all(algo):    # expected: min(k, n) = n items
    assert ids(algo([P(1, 1.0), P(2, 2.0)], 10)) == [2, 1]


def test_empty_input(algo):                     # expected: []
    assert algo([], 5) == []


def test_minimal_input(algo):                   # expected: the single item
    assert ids(algo([P(42, -7.5)], 1)) == [42]


# --- ties and repeated scores ---------------------------------------------
def test_all_tied_orders_by_id(algo):           # expected: ids ascending
    prods = [P(i, 1.0) for i in random.Random(1).sample(range(50), 50)]
    assert ids(algo(prods, 10)) == list(range(10))


def test_ties_straddling_kth_boundary(algo):    # tie-break decides membership
    prods = [P(9, 5.0), P(4, 7.0), P(2, 5.0), P(7, 5.0), P(1, 3.0)]
    assert ids(algo(prods, 3)) == [4, 2, 7]


def test_heavy_duplicates_deterministic(algo):
    prods = make_dataset(2000, "duplicates", seed=3)
    out = algo(prods, 150)
    check_invariants(prods, 150, out)


def test_extreme_values(algo):
    prods = [P(1, 1e308), P(2, -1e308), P(3, 0.0), P(4, -0.0), P(5, 5e-324)]
    # 0.0 == -0.0, so ids 3 and 4 are tied and ordered by id
    assert ids(algo(prods, 5)) == [1, 5, 3, 4, 2]


# --- invalid input --------------------------------------------------------
@pytest.mark.parametrize("bad_k, exc", [(-1, ValueError), (2.5, TypeError),
                                        ("3", TypeError), (True, TypeError), (None, TypeError)])
def test_invalid_k_rejected(algo, bad_k, exc):
    with pytest.raises(exc):
        algo([P(1, 1.0)], bad_k)


@pytest.mark.parametrize("bad, exc", [
    ([P(1, float("nan"))], ValueError),
    ([P(1, math.inf)], ValueError),
    ([P(1, "high")], TypeError),
    ([P(1, 1.0), P(1, 2.0)], ValueError),       # duplicate id
    ([P(1, 1.0), P("a", 2.0)], TypeError),      # mixed id types
    ([(1, 1.0, "extra")], TypeError),           # not a Product
    ("not a list", TypeError),
])
def test_invalid_products_rejected(algo, bad, exc):
    with pytest.raises(exc):
        algo(bad, 1)


# --- input must not be mutated --------------------------------------------
def test_input_not_mutated(algo):
    prods = make_dataset(500, "uniform", seed=11)
    before = list(prods)
    algo(prods, 50)
    assert prods == before


# --- adversarial input ----------------------------------------------------
@pytest.mark.parametrize("dist", ["ascending", "descending", "duplicates"])
def test_adversarial_orders_correct(algo, dist):
    prods = make_dataset(1500, dist, seed=5)
    check_invariants(prods, 10, algo(prods, 10))


def test_naive_pivot_quadratic_on_presorted_but_safeguard_is_not():
    n, k = 2000, 10
    prods = make_dataset(n, "descending", seed=5)   # already best-first
    naive, safe = Counter(), Counter()
    topk_quickselect(prods, k, counter=naive, pivot="naive", safeguard=False)
    topk_quickselect(prods, k, counter=safe, pivot="naive", safeguard=True)
    assert naive.comparisons > n * n / 4             # ~n^2/2: quadratic
    assert safe.comparisons < 40 * n                 # bounded by introselect fallback
