"""Build results/summary.csv, results/results_table.md and labelled figures."""
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

R = Path(__file__).resolve().parent.parent / "results"
F = R / "figures"
F.mkdir(parents=True, exist_ok=True)
COL = {"full_sort": "#7a7a7a", "heap": "#c0392b", "quickselect": "#2471a3"}
LBL = {"full_sort": "Full sort (baseline)", "heap": "Size-k min-heap (primary)",
       "quickselect": "Quickselect + sort k (safeguarded)"}

df = pd.concat([pd.read_csv(p) for p in sorted(R.glob("raw_*.csv"))], ignore_index=True)
df["median_ms"] = df["median_s"] * 1000
df["stdev_ms"] = df["stdev_s"] * 1000
cols = ["experiment", "method", "distribution", "n", "k", "k_over_n", "repeats",
        "median_ms", "stdev_ms", "comparisons", "peak_aux_kib", "correct"]
df[cols].to_csv(R / "summary.csv", index=False)
assert df["correct"].all(), "a configuration failed the oracle check"


def md_table(sub, value, fmt):
    piv = sub.pivot_table(index=["n", "k"], columns="method", values=value).reset_index()
    methods = [m for m in ("full_sort", "heap", "quickselect") if m in piv]
    lines = ["| n | k | k/n | " + " | ".join(LBL[m] for m in methods) + " |",
             "|" + "---|" * (3 + len(methods))]
    for _, r in piv.iterrows():
        vals = [fmt(r[m]) for m in methods]
        best = min(range(len(methods)), key=lambda i: r[methods[i]])
        vals[best] = f"**{vals[best]}**"
        lines.append(f"| {int(r.n):,} | {int(r.k):,} | {r.k/r.n:g} | " + " | ".join(vals) + " |")
    return "\n".join(lines)


tables = ["## Table A. Median runtime (ms), uniform scores, k = 10 (best in bold)",
          md_table(df[df.experiment == "scaling"], "median_ms", lambda v: f"{v:,.2f}"),
          "\n## Table B. Median runtime (ms) vs k, n = 100,000, uniform",
          md_table(df[df.experiment == "ratio"], "median_ms", lambda v: f"{v:,.2f}"),
          "\n## Table C. Comparison counts (instrumented runs), uniform",
          md_table(df[df.experiment == "counts"], "comparisons", lambda v: f"{int(v):,}"),
          "\n## Table D. Peak auxiliary memory (KiB, tracemalloc), n = 100,000",
          md_table(df[df.experiment == "memory"], "peak_aux_kib", lambda v: f"{v:,.1f}")]
d = df[df.experiment == "dist"].pivot_table(index="distribution", columns="method", values="median_ms")
tables += ["\n## Table E. Median runtime (ms) by input order, n = 100,000, k = 100",
           "| distribution | " + " | ".join(LBL[m] for m in d.columns) + " |", "|---|---|---|---|"]
tables += [f"| {i} | " + " | ".join(f"{v:,.2f}" for v in r) + " |" for i, r in d.iterrows()]
a = df[df.experiment == "adversary"].pivot_table(index="n", columns="method", values=["comparisons", "median_ms"])
tables += ["\n## Table F. Pre-ranked (descending) input, k = 10: comparisons / median ms",
           "| n | naive, no safeguard | naive + introselect | random + introselect | heap |", "|---|---|---|---|---|"]
for n, r in a.iterrows():
    cells = [f"{int(r[('comparisons', m)]):,} / {r[('median_ms', m)]:,.1f}" for m in
             ("qs_naive_unsafe", "qs_naive_safeguard", "qs_random_safeguard", "heap")]
    tables.append(f"| {n:,} | " + " | ".join(cells) + " |")
h = df[df.experiment == "heapworst"]
tables += ["\n## Table G. Heap on worst-first (ascending) input, n = 100,000: comparisons / median ms",
           "| input | k | heap | heap after O(n) shuffle |", "|---|---|---|---|"]
for (dist, k), g in h.groupby(["distribution", "k"]):
    g = g.set_index("method")
    tables.append(f"| {dist} | {k:,} | {int(g.loc['heap','comparisons']):,} / {g.loc['heap','median_ms']:.1f} | "
                  f"{int(g.loc['heap_shuffled','comparisons']):,} / {g.loc['heap_shuffled','median_ms']:.1f} |")
tables.append(f"\nAll {len(df)} benchmark configurations passed the oracle check (column `correct`).")
(R / "results_table.md").write_text("\n".join(tables) + "\n")

plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.alpha": .3})

# Fig 1: runtime vs n
fig, ax = plt.subplots(figsize=(6.4, 4))
s = df[df.experiment == "scaling"]
for m in COL:
    g = s[s.method == m]
    ax.errorbar(g.n, g.median_ms, yerr=g.stdev_ms, marker="o", color=COL[m], label=LBL[m], capsize=3)
ax.set(xscale="log", yscale="log", xlabel="n (number of products, log scale)",
       ylabel="median runtime (ms, log scale)", title="Fig 1. Runtime vs n (k = 10, uniform scores)")
ax.legend(); fig.tight_layout(); fig.savefig(F / "fig1_runtime_vs_n.png", dpi=160); plt.close(fig)

# Fig 2: runtime vs k/n
fig, ax = plt.subplots(figsize=(6.4, 4))
s = df[df.experiment == "ratio"]
for m in COL:
    g = s[s.method == m]
    ax.plot(g.k_over_n, g.median_ms, marker="o", color=COL[m], label=LBL[m])
ax.axvspan(0.01, 0.1, color="#f4d03f", alpha=.25, label="crossover region")
ax.set(xscale="log", xlabel="k / n (log scale), n = 100,000", ylabel="median runtime (ms)",
       title="Fig 2. Runtime vs k/n: where the best method changes")
ax.legend(); fig.tight_layout(); fig.savefig(F / "fig2_runtime_vs_kn.png", dpi=160); plt.close(fig)

# Fig 3: comparisons vs theory
fig, ax = plt.subplots(figsize=(6.4, 4))
s = df[(df.experiment == "counts") & (df.n == 100_000)]
ks = sorted(s.k.unique())
for m in COL:
    g = s[s.method == m].sort_values("k")
    ax.plot(g.k, g.comparisons, marker="o", color=COL[m], label=LBL[m] + " (measured)")
n = 100_000
ax.plot(ks, [n * math.log2(n)] * len(ks), "--", color=COL["full_sort"], label="n log2 n")
ax.plot(ks, [n * max(1, math.log2(k)) for k in ks], "--", color=COL["heap"], label="n log2 k (heap worst case)")
# expected on random order: n root checks + ~k ln(n/k) replacements, each ~2 log2 k
ax.plot(ks, [n + 2 * k * max(0, math.log(n / k)) * max(1, math.log2(k)) + (2 * k * math.log2(k) if k > 1 else 0)
             for k in ks], ":", color=COL["heap"], label="n + k ln(n/k)·2log2 k (heap, random order)")
ax.plot(ks, [2 * n + k * max(1, math.log2(k)) for k in ks], "--", color=COL["quickselect"], label="2n + k log2 k")
ax.set(xscale="log", yscale="log", xlabel="k (log scale), n = 100,000",
       ylabel="key comparisons (log scale)", title="Fig 3. Measured comparisons vs theoretical growth")
ax.legend(fontsize=6.5, loc="lower right"); fig.tight_layout(); fig.savefig(F / "fig3_comparisons_vs_theory.png", dpi=160); plt.close(fig)

# Fig 4: adversarial quickselect
fig, ax = plt.subplots(figsize=(6.4, 4))
s = df[df.experiment == "adversary"]
style = {"qs_naive_unsafe": ("Naive pivot, no safeguard", "#8e44ad"),
         "qs_naive_safeguard": ("Naive pivot + introselect", "#2471a3"),
         "qs_random_safeguard": ("Random pivot + introselect", "#17a589"),
         "heap": ("Size-k heap", "#c0392b")}
for m, (lab, c) in style.items():
    g = s[s.method == m]
    ax.plot(g.n, g.comparisons, marker="o", color=c, label=lab)
nn = sorted(s.n.unique())
ax.plot(nn, [x * x / 2 for x in nn], ":", color="black", label="n²/2")
ax.set(xscale="log", yscale="log", xlabel="n (log scale)", ylabel="comparisons (log scale)",
       title="Fig 4. Pre-ranked input (k = 10): quadratic worst case and its safeguard")
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(F / "fig4_adversarial_quickselect.png", dpi=160); plt.close(fig)

# Fig 5: memory
fig, ax = plt.subplots(figsize=(6.4, 4))
s = df[df.experiment == "memory"]
ks = sorted(s.k.unique()); w = .27
for i, m in enumerate(COL):
    g = s[s.method == m].set_index("k").loc[ks]
    ax.bar([j + (i - 1) * w for j in range(len(ks))], g.peak_aux_kib, w, color=COL[m], label=LBL[m])
ax.set_xticks(range(len(ks)), [f"k = {k:,}" for k in ks])
ax.set(yscale="log", ylabel="peak auxiliary memory (KiB, log scale)",
       title="Fig 5. Peak auxiliary memory, n = 100,000 (tracemalloc)")
ax.set_ylim(0.2, 1e6)
ax.legend(fontsize=8, loc="upper center", ncol=2); fig.tight_layout(); fig.savefig(F / "fig5_memory.png", dpi=160); plt.close(fig)
print((R / "results_table.md").read_text())
