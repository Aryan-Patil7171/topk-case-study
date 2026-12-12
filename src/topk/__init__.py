from .model import Product, Counter, better, rank_key, validate_input
from .algorithms import topk_full_sort, topk_heap, topk_quickselect
from .validate import check_invariants

ALGORITHMS = {
    "full_sort": topk_full_sort,
    "heap": topk_heap,
    "quickselect": topk_quickselect,
}
