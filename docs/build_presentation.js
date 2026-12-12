const pptxgen = require("pptxgenjs");
const { applyTheme } = require("/mnt/skills/public/pptx/scripts/apply_theme.js");
const THEME = { name: "TopK", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "1F1A1A", lt1: "FFFFFF", dk2: "3B1F1C", lt2: "F6EFEE",
    accent1: "C0392B", accent2: "2471A3", accent3: "7A7A7A", accent4: "17A589",
    accent5: "D4AC0D", accent6: "7B241C", hlink: "2471A3", folHlink: "7B241C" } };
(async () => {
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Top-K Product Search Results";
const C = pres.SchemeColor;
pres.defineSlideMaster({ title: "DARK", background: { color: "3B1F1C" },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.45, w: 12.1, h: 0.9,
    fontSize: 32, bold: true, color: "FFFFFF", fontFace: "Cambria", margin: 0, align: "left" }, text: "" } }],
  slideNumber: { x: 12.4, y: 7.0, color: "D9C9C7", fontSize: 10 } });
pres.defineSlideMaster({ title: "LIGHT", background: { color: "FFFFFF" },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.45, w: 12.1, h: 0.9,
    fontSize: 32, bold: true, color: "3B1F1C", fontFace: "Cambria", margin: 0, align: "left" }, text: "" } }],
  slideNumber: { x: 12.4, y: 7.0, color: "7A7A7A", fontSize: 10 } });

const card = (s, x, y, w, h, fill) => s.addShape(pres.shapes.ROUNDED_RECTANGLE,
  { x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { color: fill } });

// ---------- Slide 1: scenario ----------
let s = pres.addSlide({ masterName: "DARK" });
s.addText("Top-K search: return the best k without sorting all n", { placeholder: "title" });
s.addText("An online store gets n matching products but shows only one page of k results. "
  + "Sorting all n costs O(n log n); we only need the top k, in order.",
  { x: 0.6, y: 1.55, w: 7.0, h: 1.1, fontSize: 18, color: "F6EFEE", isTextBox: true, margin: 0 });
const io = [["Input", "n products (id, score), integer k ≥ 0"],
  ["Output", "min(k, n) products, best-first; input unchanged"],
  ["Ranking", "higher score wins; tie → smaller id (deterministic, stable)"],
  ["Invalid", "k < 0, non-int k, NaN/∞ score, duplicate id → error"]];
io.forEach(([a, b], i) => {
  card(s, 0.6, 2.95 + i * 0.95, 7.0, 0.8, "52302C");
  s.addText([{ text: a + "  ", options: { bold: true, color: "F5B7B1" } }, { text: b, options: { color: "FFFFFF" } }],
    { x: 0.85, y: 2.95 + i * 0.95, w: 6.6, h: 0.8, fontSize: 16, valign: "middle", isTextBox: true, margin: 0 });
});
const stats = [["1,000,000", "products in the largest test"], ["k = 10", "a typical results page"], ["199", "tests, all passing"]];
stats.forEach(([big, lab], i) => {
  card(s, 8.3, 1.55 + i * 1.8, 4.4, 1.55, "C0392B");
  s.addText(big, { x: 8.5, y: 1.65 + i * 1.8, w: 4.0, h: 0.85, fontSize: 40, bold: true, color: "FFFFFF", fontFace: "Cambria", isTextBox: true, margin: 0 });
  s.addText(lab, { x: 8.5, y: 2.45 + i * 1.8, w: 4.0, h: 0.5, fontSize: 15, color: "FDEDEC", isTextBox: true, margin: 0 });
});
s.addNotes("The scenario: a search returns a large result set, but the page only shows k items. Full sorting wastes work on the n minus k items nobody sees. I formalised it as Top-K selection with a strict total ranking rule: higher score wins, ties go to the smaller product id. That tie-break makes the answer unique, so every algorithm returns identical output, which matters for pagination and caching. Invalid inputs raise specific errors. Correctness is defined by four invariants: right length, best-first order, items from the input, and nothing excluded beats the last item.");

// ---------- Slide 2: algorithms ----------
s = pres.addSlide({ masterName: "LIGHT" });
s.addText("Three algorithms, three different cost profiles", { placeholder: "title" });
const algs = [["Full sort", "Baseline", "Sort all n, take first k", "7A7A7A"],
  ["Size-k min-heap", "Primary", "Root = worst of current top k; evict it when a better item arrives", "C0392B"],
  ["Quickselect + sort k", "Alternative", "Partition until the k best are in front, sort only those", "2471A3"]];
algs.forEach(([n, r, d, col], i) => {
  const x = 0.6 + i * 4.1;
  card(s, x, 1.5, 3.9, 2.0, "F6EFEE");
  s.addShape(pres.shapes.OVAL, { x: x + 0.25, y: 1.7, w: 0.5, h: 0.5, fill: { color: col }, line: { color: col } });
  s.addText(String(i + 1), { x: x + 0.25, y: 1.7, w: 0.5, h: 0.5, fontSize: 16, bold: true, color: "FFFFFF", align: "center", valign: "middle", isTextBox: true, margin: 0 });
  s.addText([{ text: n, options: { bold: true, fontSize: 18, color: "1F1A1A", breakLine: true } }, { text: r, options: { fontSize: 13, color: col } }],
    { x: x + 0.9, y: 1.65, w: 2.85, h: 0.7, isTextBox: true, margin: 0 });
  s.addText(d, { x: x + 0.25, y: 2.45, w: 3.45, h: 0.95, fontSize: 14, color: "3B1F1C", isTextBox: true, margin: 0, valign: "top" });
});
const H = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: "3B1F1C" } } });
s.addTable([
  [H("Method"), H("Expected time"), H("Worst time"), H("Extra space"), H("Weak spot")],
  ["Full sort", "O(n log n)", "O(n log n)", "O(n)", "wasted work when k ≪ n"],
  ["Size-k heap", "≈ n + k ln(n/k) log k", "O(n log k)", "O(k)", "input arriving worst-first"],
  ["Quickselect + sort", "O(n + k log k)", "O(n²) naive pivot", "O(n)", "pre-ranked input, fixed pivot"]],
  { x: 0.6, y: 3.85, w: 12.1, colW: [2.2, 2.7, 2.2, 1.6, 3.4], fontSize: 14, fontFace: "Calibri", color: "1F1A1A",
    border: { type: "solid", pt: 0.75, color: "D9C9C7" }, rowH: 0.5 });
s.addText("Safeguards implemented: random pivot + introselect depth limit (2·log₂ n) with heap fallback; optional O(n) pre-shuffle for the heap.",
  { x: 0.6, y: 6.35, w: 12.1, h: 0.5, fontSize: 14, italic: true, color: "7B241C", isTextBox: true, margin: 0 });
s.addNotes("Full sort is the baseline. The primary method keeps a min-heap of size k whose root is the k-th best item so far; each new item costs one comparison, and only a better item triggers an O(log k) sift. Its worst case is O(n log k), but on random order only about k ln(n/k) items ever enter the heap, so it is close to linear. Quickselect partitions around a pivot until the k best are at the front, then sorts just those k. Expected linear, but quadratic with a fixed pivot on already-ranked input, so I added a random pivot and an introselect depth limit. I chose an array-based binary heap: implicit tree, O(1) root access, O(k) heapify, and it works on streams.");

// ---------- Slide 3: evidence ----------
s = pres.addSlide({ masterName: "LIGHT" });
s.addText("Heap wins for small k, loses past k/n ≈ 0.01–0.1", { placeholder: "title" });
const labels = ["0.00001", "0.001", "0.01", "0.1", "0.5", "1"];
s.addChart(pres.charts.LINE, [
  { name: "Full sort", labels, values: [76.02, 67.87, 68.08, 72.92, 73.12, 77.14] },
  { name: "Size-k heap", labels, values: [10.25, 13.50, 28.32, 168.77, 521.42, 709.07] },
  { name: "Quickselect + sort", labels, values: [41.11, 45.77, 62.06, 74.08, 100.25, 72.95] }],
  { x: 0.6, y: 1.45, w: 7.6, h: 5.3, chartColors: ["7A7A7A", "C0392B", "2471A3"], lineSize: 2.5, lineDataSymbolSize: 7,
    showTitle: true, title: "Median runtime (ms) vs k/n, n = 100,000", titleFontSize: 14, titleColor: "1F1A1A", titleFontFace: "+mn-lt",
    showLegend: true, legendPos: "b", legendFontSize: 12, legendFontFace: "+mn-lt",
    catAxisTitle: "k / n", showCatAxisTitle: true, catAxisTitleFontSize: 12, catAxisLabelFontSize: 12, catAxisLabelColor: "3B1F1C", catAxisLabelFontFace: "+mn-lt",
    valAxisTitle: "ms", showValAxisTitle: true, valAxisTitleFontSize: 12, valAxisLabelFontSize: 12, valAxisLabelColor: "3B1F1C", valAxisLabelFontFace: "+mn-lt",
    valGridLine: { color: "E5E5E5", size: 0.5 }, catGridLine: { style: "none" } });
const ev = [["12.4×", "faster than full sort at n = 1M, k = 10 (104 ms vs 1,288 ms)", "C0392B"],
  ["0.5 KiB", "extra memory for the heap vs ≈ 11 MB for full sort (k = 10)", "C0392B"],
  ["32 M", "comparisons for naive-pivot quickselect on 8,000 pre-ranked items; safeguard: 0.2 M", "2471A3"]];
ev.forEach(([big, lab, col], i) => {
  card(s, 8.6, 1.45 + i * 1.8, 4.1, 1.6, "F6EFEE");
  s.addText(big, { x: 8.85, y: 1.5 + i * 1.8, w: 3.7, h: 0.75, fontSize: 34, bold: true, color: col, fontFace: "Cambria", isTextBox: true, margin: 0 });
  s.addText(lab, { x: 8.85, y: 2.2 + i * 1.8, w: 3.7, h: 0.8, fontSize: 13, color: "3B1F1C", isTextBox: true, margin: 0, valign: "top" });
});
s.addNotes("Setup: CPython 3.12 on a 1-CPU Xeon VM, fixed seeds, warm-up plus seven timed runs, median reported, every configuration checked against heapq.nlargest — all 106 passed. The chart shows that full sort is flat in k, the heap is fastest up to k/n = 0.01, and then degrades sharply. Surprising result: full sort is faster than theory suggests because Python's sort is Timsort in C and adaptive, while my heap is interpreted Python. That's why I also report comparison counts: on random input the heap made only about 1.08n comparisons at k = 100, far below its n log k worst-case bound. Observations are measured; the O-bounds are guarantees — I keep them separate.");

// ---------- Slide 4: recommendation ----------
s = pres.addSlide({ masterName: "DARK" });
s.addText("Use the size-k heap, with a threshold switch", { placeholder: "title" });
const rec = [["k/n ≤ 0.01", "Size-k min-heap — fastest, O(k) memory, works on streams"],
  ["k/n ≥ 0.1", "Full sort (C, adaptive) or safeguarded quickselect"],
  ["Worst-first input", "Heap degrades 11.5× (k = 100); pre-shuffle restores it"],
  ["Quickselect", "Never a fixed pivot: random pivot + introselect"]];
rec.forEach(([a, b], i) => {
  card(s, 0.6, 1.6 + i * 1.05, 7.4, 0.9, "52302C");
  s.addText([{ text: a, options: { bold: true, color: "F5B7B1", breakLine: true } }, { text: b, options: { color: "FFFFFF" } }],
    { x: 0.85, y: 1.6 + i * 1.05, w: 7.0, h: 0.9, fontSize: 15, valign: "middle", isTextBox: true, margin: 0 });
});
card(s, 8.4, 1.6, 4.3, 4.05, "F6EFEE");
s.addText([{ text: "Limitations", options: { bold: true, fontSize: 18, color: "7B241C", breakLine: true } },
  { text: "One VM and interpreter; times are not portable", options: { bullet: true, breakLine: true } },
  { text: "Synthetic data; real order may differ", options: { bullet: true, breakLine: true } },
  { text: "In-memory, single-threaded, one score", options: { bullet: true, breakLine: true } },
  { text: "Follow-up", options: { bold: true, fontSize: 18, color: "7B241C", breakLine: true } },
  { text: "Compiled versions + real query logs to find the true crossover and how often worst-first order occurs", options: { bullet: true } }],
  { x: 8.65, y: 1.75, w: 3.85, h: 3.8, fontSize: 14, color: "1F1A1A", paraSpaceAfter: 5, valign: "top", isTextBox: true, margin: 0 });
s.addNotes("For the store, k is a page size and n is the result set, so k/n is tiny: use the size-k heap, and switch to full sort above about k/n = 0.05. Each preferred approach has a weak case: the heap is slow if items arrive worst-first, where every item evicts the root — a pre-shuffle fixes it at an O(n) cost — and quickselect must never use a fixed pivot. Limitations: one machine, Python overhead, synthetic data. Follow-up: compiled implementations and real query logs to measure the true crossover and how often adversarial order happens.");

await pres.writeFile({ fileName: "presentation.pptx" });
await applyTheme("presentation.pptx", THEME);
})();
