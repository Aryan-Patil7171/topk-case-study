"""Property-based cross-check against an independent oracle (heapq.nlargest)."""
import heapq

from hypothesis import HealthCheck, given, settings, strategies as st
from topk import Product, check_invariants


def oracle(products, k):
    # Independent of our code: standard-library heap selection with a key that
    # encodes the same ranking rule (higher score, then smaller id).
    return heapq.nlargest(k, products, key=lambda p: (p.score, -p.product_id))


@st.composite
def inputs(draw):
    n = draw(st.integers(0, 60))
    ids = draw(st.permutations(list(range(n))))
    # few distinct values -> lots of ties; also allow general floats
    score = st.one_of(st.integers(-3, 3).map(float),
                      st.floats(-1e6, 1e6, allow_nan=False, allow_infinity=False))
    scores = draw(st.lists(score, min_size=n, max_size=n))
    k = draw(st.integers(0, n + 3))
    return [Product(i, s) for i, s in zip(ids, scores)], k


@settings(max_examples=600, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])  # fixture is a stateless function
@given(inputs())
def test_all_algorithms_agree_with_oracle(algo, data):
    products, k = data
    out = algo(products, k)
    assert out == oracle(products, k)
    check_invariants(products, k, out)
