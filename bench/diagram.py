"""Fig 6: worked diagram of the size-k heap step and a quickselect partition (HW1 data)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = Path(__file__).resolve().parent.parent / "results" / "figures" / "fig6_diagram.png"
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2))
for ax in (a1, a2):
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")


def node(ax, x, y, text, fc):
    ax.add_patch(plt.Circle((x, y), .62, fc=fc, ec="black", lw=1.2))
    ax.text(x, y, text, ha="center", va="center", fontsize=9)


def tree(ax, x0, items, fc_root, title):
    pos = [(x0 + 1.6, 4.3), (x0 + .7, 2.6), (x0 + 2.5, 2.6)]
    for (x, y) in pos[1:]:
        ax.plot([pos[0][0], x], [pos[0][1], y], "k-", zorder=0)
    for i, ((x, y), t) in enumerate(zip(pos, items)):
        node(ax, x, y, t, fc_root if i == 0 else "#fdebd0")
    ax.text(x0 + 1.6, 5.4, title, ha="center", fontsize=9, weight="bold")


a1.set_title("(a) Size-k min-heap, k = 3 (HW1): root = worst of current top 3", fontsize=10)
tree(a1, 0.2, ["id2\n3.9", "id1\n4.2", "id3\n4.8"], "#f5b7b1", "")
a1.text(1.8, 5.4, "heapify first 3 ->\nroot = id2 (3.9)", ha="center", fontsize=8.5)
a1.annotate("", xy=(6.1, 3.5), xytext=(4.2, 3.5), arrowprops=dict(arrowstyle="->", lw=1.6))
a1.text(5.15, 4.0, "id5 (4.5) beats root\nreplace_root + sift_down", ha="center", fontsize=8)
tree(a1, 6.0, ["id1\n4.2", "id5\n4.5", "id3\n4.8"], "#f5b7b1", "")
a1.text(7.6, 5.4, "new root = id1 (4.2)", ha="center", fontsize=8.5)
a1.text(5, .7, "Items that do not beat the root cost one comparison and are discarded.\n"
        "Final heap {id5, id3, id7} -> pop worst-first, reverse -> [7, 3, 5]",
        ha="center", fontsize=8.5)

a2.set_title("(b) One Lomuto partition, best-first (naive pivot = last item, id5 = 4.5)", fontsize=10)
before = [(1, 4.2), (2, 3.9), (3, 4.8), (4, 2.5), (8, 1.0), (6, 3.1), (7, 4.9), (5, 4.5)]
after = [(3, 4.8), (7, 4.9), (5, 4.5), (4, 2.5), (8, 1.0), (6, 3.1), (2, 3.9), (1, 4.2)]
for row, (y, arr, lab) in enumerate([(4.3, before, "before"), (1.9, after, "after")]):
    a2.text(.05, y + .55, lab, fontsize=9, weight="bold")
    for i, (pid, sc) in enumerate(arr):
        if row == 1:
            fc = "#abebc6" if i < 2 else ("#f9e79f" if i == 2 else "#d6dbdf")
        else:
            fc = "#f9e79f" if pid == 5 else "white"
        a2.add_patch(plt.Rectangle((.3 + i * 1.18, y - .45), 1.1, .9, fc=fc, ec="black"))
        a2.text(.85 + i * 1.18, y, f"id{pid}\n{sc}", ha="center", va="center", fontsize=8)
a2.text(5, .55, "green = rank better than pivot | yellow = pivot at p = 2 | grey = worse\n"
        "target index k-1 = 2 = p -> a[0:3] is the top-3 set; sort only those 3",
        ha="center", fontsize=8.5)
fig.suptitle("Fig 6. How the two selection algorithms work on hand-worked example HW1", fontsize=11)
fig.tight_layout(); fig.savefig(out, dpi=160)
