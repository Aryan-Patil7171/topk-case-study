import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "data"))

import functools
import pytest
from topk import topk_full_sort, topk_heap, topk_quickselect

ALL_ALGOS = {
    "full_sort": topk_full_sort,
    "heap": topk_heap,
    "qs_random_safe": topk_quickselect,
    "qs_naive": functools.partial(topk_quickselect, pivot="naive", safeguard=False),
    "qs_median3": functools.partial(topk_quickselect, pivot="median3"),
}


@pytest.fixture(params=list(ALL_ALGOS), ids=list(ALL_ALGOS))
def algo(request):
    return ALL_ALGOS[request.param]
