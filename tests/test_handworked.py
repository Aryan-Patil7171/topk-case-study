"""Outputs must match expected answers that were worked out by hand."""
import json
from pathlib import Path

import pytest
from topk import check_invariants
from topk.io_utils import load_case

DATA = Path(__file__).resolve().parent.parent / "data"
CASES = sorted((DATA / "small").glob("*.json")) + sorted((DATA / "boundary").glob("*.json"))


@pytest.mark.parametrize("path", CASES, ids=[p.stem for p in CASES])
def test_matches_hand_worked(algo, path):
    case = load_case(path)
    out = algo(case["products"], case["k"])
    assert [p.product_id for p in out] == case["expected_ids"]
    check_invariants(case["products"], case["k"], out)
