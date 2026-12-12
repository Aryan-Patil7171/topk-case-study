# Top-K Product Search Results — DSA 2 Case Study

Returns the k highest-ranked products from n without fully sorting. Three methods,
all implemented from scratch: full sort (baseline), size-k min-heap (primary),
quickselect + sort the k selected (alternative, with random / median-of-3 / naive
pivots and an introselect safeguard).

## Run
```
pip install -r requirements.txt
python run_all.py          # data -> tests -> benchmarks (~2 min) -> tables & figures -> PDFs
python run_all.py --quick  # skip benchmarks; rebuild tables/figures from existing CSVs
python -m pytest -q        # tests only (199 tests)
```
PDF building needs `pandoc` and `wkhtmltopdf`; the slide deck is `docs/presentation.pptx`.

## Layout
| Path | Contents |
|---|---|
| `src/topk/model.py` | Product record, ranking rule, input validation (no I/O) |
| `src/topk/heap.py` | Array-based binary min-heap (root = worst), comparison counters |
| `src/topk/algorithms.py` | `topk_full_sort`, `topk_heap`, `topk_quickselect` |
| `src/topk/validate.py` | Independent invariant checker I1–I4 |
| `src/topk/io_utils.py` | Dataset load/save (kept separate from algorithms) |
| `data/` | Seeded generator; hand-worked (`small/`), `boundary/`, `normal/`, `stress/` datasets |
| `tests/` | Hand-worked, oracle (hypothesis), edge cases, heap, checker tests |
| `bench/` | Environment record, benchmark harness, plots, diagram |
| `results/` | Raw CSVs, `summary.csv`, `results_table.md`, figures, test report |
| `docs/` | Design document, final report, presentation, viva prep, traceability |

## API
`f(products, k, counter=None, validate=True) -> list[Product]` for all three methods.
Ranking: higher score first; ties broken by smaller `product_id`.

## Assumptions
Data fits in memory; ids are unique and of one type (int or str); scores are finite
numbers; comparisons are O(1); single-threaded. k > n returns all n items.

## Known limitations
- Benchmarks were run on one 1-CPU VM with CPython 3.12; absolute times are machine-specific.
- Python's built-in sort is C code while the heap/quickselect are interpreted, which
  favours full sort in wall-clock time; comparison counts are the fairer comparison.
- The heap degrades to O(n log k) on worst-first input (a pre-shuffle helper is
  benchmarked in `bench/run_benchmarks.py`). Naive-pivot quickselect is O(n²) on
  pre-ranked input — it exists only to demonstrate that case.
- Memory figures are tracemalloc Python allocations, not process RSS.
- Synthetic data only.
