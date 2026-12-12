## Table A. Median runtime (ms), uniform scores, k = 10 (best in bold)
| n | k | k/n | Full sort (baseline) | Size-k min-heap (primary) | Quickselect + sort k (safeguarded) |
|---|---|---|---|---|---|
| 1,000 | 10 | 0.01 | 0.14 | 0.10 | **0.09** |
| 10,000 | 10 | 0.001 | 1.83 | **0.69** | 1.98 |
| 100,000 | 10 | 0.0001 | 24.87 | **6.24** | 23.59 |
| 1,000,000 | 10 | 1e-05 | 455.45 | **60.87** | 70.75 |

## Table B. Median runtime (ms) vs k, n = 100,000, uniform
| n | k | k/n | Full sort (baseline) | Size-k min-heap (primary) | Quickselect + sort k (safeguarded) |
|---|---|---|---|---|---|
| 100,000 | 1 | 1e-05 | 25.49 | **6.30** | 23.95 |
| 100,000 | 100 | 0.001 | 24.85 | **7.11** | 24.25 |
| 100,000 | 1,000 | 0.01 | 24.84 | **17.14** | 28.89 |
| 100,000 | 10,000 | 0.1 | **25.52** | 96.31 | 35.94 |
| 100,000 | 50,000 | 0.5 | **25.89** | 284.50 | 43.96 |
| 100,000 | 100,000 | 1 | **25.35** | 356.14 | 25.95 |

## Table C. Comparison counts (instrumented runs), uniform
| n | k | k/n | Full sort (baseline) | Size-k min-heap (primary) | Quickselect + sort k (safeguarded) |
|---|---|---|---|---|---|
| 1,000 | 10 | 0.01 | 8,653 | **1,219** | 1,392 |
| 10,000 | 10 | 0.001 | 120,147 | **10,297** | 25,861 |
| 100,000 | 1 | 1e-05 | 1,531,592 | **99,999** | 301,500 |
| 100,000 | 10 | 0.0001 | 1,531,592 | **100,524** | 301,773 |
| 100,000 | 100 | 0.001 | 1,531,592 | **108,093** | 302,707 |
| 100,000 | 1,000 | 0.01 | 1,531,592 | **193,751** | 386,955 |
| 100,000 | 10,000 | 0.1 | 1,531,592 | 874,109 | **545,018** |
| 100,000 | 50,000 | 0.5 | 1,531,592 | 2,444,735 | **1,058,350** |
| 100,000 | 100,000 | 1 | **1,531,592** | 3,019,661 | 1,531,592 |

## Table D. Peak auxiliary memory (KiB, tracemalloc), n = 100,000
| n | k | k/n | Full sort (baseline) | Size-k min-heap (primary) | Quickselect + sort k (safeguarded) |
|---|---|---|---|---|---|
| 100,000 | 10 | 0.0001 | 10,937.4 | **0.5** | 785.5 |
| 100,000 | 1,000 | 0.01 | 10,937.4 | **15.8** | 891.3 |
| 100,000 | 100,000 | 1 | 10,937.4 | **1,562.7** | 11,718.7 |

## Table E. Median runtime (ms) by input order, n = 100,000, k = 100
| distribution | Full sort (baseline) | Size-k min-heap (primary) | Quickselect + sort k (safeguarded) |
|---|---|---|---|
| ascending | 6.83 | 134.21 | 19.22 |
| descending | 7.64 | 6.64 | 15.22 |
| duplicates | 30.45 | 7.07 | 22.53 |
| uniform | 25.55 | 7.12 | 23.58 |

## Table F. Pre-ranked (descending) input, k = 10: comparisons / median ms
| n | naive, no safeguard | naive + introselect | random + introselect | heap |
|---|---|---|---|---|
| 1,000 | 499,473 / 38.7 | 18,851 / 1.6 | 2,458 / 0.2 | 1,031 / 0.1 |
| 2,000 | 1,998,973 / 163.5 | 41,810 / 4.2 | 3,623 / 0.3 | 2,031 / 0.1 |
| 4,000 | 7,997,973 / 681.6 | 91,765 / 8.0 | 7,231 / 0.5 | 4,031 / 0.3 |
| 8,000 | 31,995,973 / 2,755.1 | 199,716 / 17.3 | 14,499 / 1.1 | 8,031 / 0.5 |

## Table G. Heap on worst-first (ascending) input, n = 100,000: comparisons / median ms
| input | k | heap | heap after O(n) shuffle |
|---|---|---|---|
| ascending | 10 | 606,641 / 67.9 | 100,500 / 18.3 |
| ascending | 100 | 1,246,851 / 133.6 | 108,275 / 19.2 |
| ascending | 1,000 | 1,892,582 / 207.9 | 194,876 / 29.4 |
| uniform | 10 | 100,524 / 9.3 | 100,528 / 20.6 |
| uniform | 100 | 108,093 / 7.4 | 108,191 / 19.5 |
| uniform | 1,000 | 193,751 / 17.3 | 193,816 / 29.6 |

All 106 benchmark configurations passed the oracle check (column `correct`).
