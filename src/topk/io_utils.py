"""Dataset loading/saving. Kept separate from algorithm logic."""
from __future__ import annotations

import json
from pathlib import Path
from typing import List

from .model import Product


def save_products(path, products: List[Product]) -> None:
    Path(path).write_text(json.dumps([list(p) for p in products]))


def load_products(path) -> List[Product]:
    return [Product(pid, score) for pid, score in json.loads(Path(path).read_text())]


def load_case(path) -> dict:
    """A test case file: {"name", "k", "products": [[id, score],...], "expected_ids": [...]}"""
    d = json.loads(Path(path).read_text())
    d["products"] = [Product(pid, s) for pid, s in d["products"]]
    return d
