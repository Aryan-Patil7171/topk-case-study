"""The independent checker itself must catch each kind of wrong answer."""
import pytest
from topk import Product, check_invariants

P = Product
DATA = [P(1, 5.0), P(2, 4.0), P(3, 3.0), P(4, 2.0)]


def test_correct_output_passes():
    check_invariants(DATA, 2, [P(1, 5.0), P(2, 4.0)])


@pytest.mark.parametrize("bad, which", [
    ([P(1, 5.0)], "I1"),                             # too short
    ([P(2, 4.0), P(1, 5.0)], "I2"),                  # wrong order
    ([P(1, 5.0), P(9, 4.5)], "I3"),                  # not from input
    ([P(1, 5.0), P(3, 3.0)], "I4"),                  # skipped a better item
])
def test_checker_catches_errors(bad, which):
    with pytest.raises(AssertionError, match=which):
        check_invariants(DATA, 2, bad)
