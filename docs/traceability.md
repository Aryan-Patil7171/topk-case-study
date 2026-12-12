# Requirements traceability — every line of the brief

| Brief section | Requirement | Where it is satisfied | Status |
|---|---|---|---|
| Problem | Return k best without fully sorting | `topk_heap`, `topk_quickselect`; report §1 | ✅ |
| Objectives | Formalise with heaps/selection; inputs, outputs, assumptions, constraints | design doc §1–2 | ✅ |
| Objectives | Correct primary solution + meaningful baseline/alternative; justify representation & algorithm | `algorithms.py`, `heap.py`; design doc §6–7 | ✅ |
| Objectives | Evaluate correctness, efficiency, edge cases, suitability with reproducible tests and measured evidence | `tests/`, `bench/`, report §3–6 | ✅ |
| Learning outcomes | Algorithmic model, data structures, invariants | design doc §1–3, §7 | ✅ |
| Learning outcomes | Time & auxiliary-space complexity; boundary cases; interpret without overstating | design doc §6, §9; report §4–5, §7 | ✅ |
| Approach | Compare full sort, size-k min-heap, quickselect + sort selected; vary n and k | `run_benchmarks.py` scaling/ratio; report Tables 1–2, Figs 1–2 | ✅ |
| Approach | Theory vs observed runtime, memory, operation counts; workload conditions that change the choice | report §4.3–4.5, Figs 3, 5; §6 | ✅ |
| Case tasks | I/O format, constraints, assumptions, ≥3 invariants | design doc §2–3 (I1–I6 + V) | ✅ |
| Case tasks | Pseudocode before implementation | design doc §4 | ✅ |
| Case tasks | Primary + ≥1 baseline/alternative implemented | 3 methods + 3 pivot variants | ✅ |
| Case tasks | Check vs hand-worked examples or independent oracle | `test_handworked.py`, `test_oracle.py` (both) | ✅ |
| Case tasks | Multiple input sizes, consistent environment, repeated timings, correctness status, memory/op counts | `raw_*.csv` (repeats, all_times_s, correct, comparisons, peak_aux_kib); `environment.json` | ✅ |
| Scenario | Test k=0, k=1, k=n, ties, repeated scores | `test_edge_cases.py`, HW2–HW5 | ✅ |
| Scenario | How best choice changes with k/n; whether stable ordering is required | report §4.2, §5 point 5, §6; design doc §2 | ✅ |
| Scenario | A case where preferred approach performs poorly / needs safeguards | report §5 points 3–4, Tables 5–6, Fig 4, Table G | ✅ |
| Scenario | Limitations + follow-up experiment | report §7–8 | ✅ |
| Guidance | Minimal input, boundaries, duplicates/ties, invalid input, adversarial cases, with expected behaviour | design doc §9 table; `test_edge_cases.py` | ✅ |
| Guidance | Algorithm logic separate from I/O; independent validation; small examples first | `model/heap/algorithms` vs `io_utils`; `validate.py`; HW cases | ✅ |
| Data | Normal, boundary and stress datasets; expected outputs for small cases | `data/normal`, `data/boundary`, `data/stress`, `data/small` | ✅ |
| Data | Document machine/software setup | `results/environment.json`; report §2 | ✅ |
| Evidence | Results table + ≥1 labelled graph or diagram | `results_table.md`, report Tables 1–6, Figs 1–6 | ✅ |
| Evidence | Explain surprising results; separate observation from guarantee | report §4.3, §5 | ✅ |
| Deliverable 1 | Design document (definition, I/O, pseudocode, correctness, complexity, DS justification) | `docs/design_document.pdf` | ✅ |
| Deliverable 2 | Source code, reproducible tests, expected outputs, validation evidence, assumptions/limitations notes | `src/`, `tests/`, `data/`, `results/test_report.txt`, README | ✅ |
| Deliverable 3 | Benchmark & analysis package, results table, graph, interpretation, comparison, conclusion, limitations; 5–7 pages | `docs/final_report.pdf` (6 pages), `results/` | ✅ |
| Deliverable 4 | 4-slide presentation: scenario, algorithms, evidence, recommendation | `docs/presentation.pptx` (4 slides, speaker notes) | ✅ |
| Viva | Individual viva preparation | `docs/viva_prep.pdf` | ✅ |
