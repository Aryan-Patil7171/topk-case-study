"""Reproducible dataset generator. All randomness is seeded.

Distributions
  uniform     scores ~ U[0, 100), ids are a random permutation of 0..n-1
  duplicates  scores drawn from only 100 distinct integer values (heavy ties)
  ascending   input ordered worst-first (reverse of the ranking)
  descending  input already ordered best-first (as if a search engine had
              pre-ranked it) -- adversarial for naive-pivot quickselect

Run `python data/generate.py` to (re)write the small/boundary/normal/stress
files. Benchmarks call make_dataset() directly with the same seeds, so large
inputs never need to be stored.
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "src"))
from topk.model import Product, rank_key  # noqa: E402
from topk.io_utils import save_products  # noqa: E402


def make_dataset(n: int, dist: str, seed: int = 42):
    rng = random.Random(seed * 1_000_003 + n)
    ids = list(range(n))
    rng.shuffle(ids)
    if dist == "duplicates":
        prods = [Product(i, float(rng.randrange(100))) for i in ids]
    else:
        prods = [Product(i, round(rng.uniform(0, 100), 6)) for i in ids]
    if dist == "ascending":
        prods.sort(key=rank_key, reverse=True)
    elif dist == "descending":
        prods.sort(key=rank_key)
    elif dist not in ("uniform", "duplicates"):
        raise ValueError(dist)
    return prods


# Hand-worked cases: expected_ids were worked out BY HAND (see design document
# section 7) and are not produced by any of the implemented algorithms.
HAND_WORKED = [
    {"name": "HW1_basic", "k": 3,
     "products": [[1, 4.2], [2, 3.9], [3, 4.8], [4, 2.5], [5, 4.5], [6, 3.1], [7, 4.9], [8, 1.0]],
     "expected_ids": [7, 3, 5]},
    {"name": "HW2_ties_at_boundary", "k": 3,
     "products": [[10, 5], [11, 3], [12, 5], [13, 4], [14, 5], [15, 3], [16, 4], [17, 2], [18, 5]],
     "expected_ids": [10, 12, 14]},
    {"name": "HW3_all_equal", "k": 2,
     "products": [[5, 2.0], [3, 2.0], [9, 2.0], [1, 2.0], [7, 2.0]],
     "expected_ids": [1, 3]},
    {"name": "HW4_negatives_k_gt_n", "k": 5,
     "products": [[1, -1.5], [2, 0.0], [3, -0.5]],
     "expected_ids": [2, 3, 1]},
    {"name": "HW5_k_equals_n_strings", "k": 4,
     "products": [["sku-b", 7.0], ["sku-a", 7.0], ["sku-d", 9.5], ["sku-c", 1.0]],
     "expected_ids": ["sku-d", "sku-a", "sku-b", "sku-c"]},
]

BOUNDARY = [  # (name, products, k, expected_ids)
    ("empty_k0", [], 0, []),
    ("empty_k3", [], 3, []),
    ("single_k0", [[1, 9.0]], 0, []),
    ("single_k1", [[1, 9.0]], 1, [1]),
    ("single_k5", [[1, 9.0]], 5, [1]),
    ("two_equal_k1", [[2, 1.0], [1, 1.0]], 1, [1]),
]


def main() -> None:
    for sub in ("small", "boundary", "normal", "stress"):
        (ROOT / sub).mkdir(exist_ok=True)
    for case in HAND_WORKED:
        (ROOT / "small" / f"{case['name']}.json").write_text(json.dumps(case, indent=1))
    for name, prods, k, exp in BOUNDARY:
        (ROOT / "boundary" / f"{name}.json").write_text(
            json.dumps({"name": name, "k": k, "products": prods, "expected_ids": exp}, indent=1))
    for dist in ("uniform", "duplicates", "ascending", "descending"):
        save_products(ROOT / "normal" / f"{dist}_n1000.json", make_dataset(1000, dist))
        save_products(ROOT / "stress" / f"{dist}_n100000.json", make_dataset(100_000, dist))
    print("datasets written")


if __name__ == "__main__":
    main()
