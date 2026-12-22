"""Matching score of each control against its within-line shuffles. Usage: t491_graph.py RESULTSDIR"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

root = Path(sys.argv[1])
res = json.load(open(root / "t491.json"))
names = {"rec": "relabeled Latin", "timm": "Timm", "walk": "table walk", "V": "Voynich"}
kinds = {"rec": ("circle", D.SERIES[0]), "timm": ("square", D.SERIES[1]), "walk": ("diamond", D.SERIES[2]), "V": ("triangle", D.SERIES[3])}
svg = D.Svg(860)
x, y, w, row = 200, 74, 560, 28
h = row * len(res)
D.caption(svg, 16, 24, "Matching score of each text against its own within-line shuffles",
          "Line = 299 shuffled copies from lowest to 99th percentile, tick = their mean, mark = the unshuffled text.")
svg.text(16, 56, "A mark right of its line beats the null. The meaningless texts should not.", size=10)
X, _ = D.axes(svg, x, y, w, h, (-.1, .65), (0, len(res)), "matching score S (mean cosine of 30 matched profiles)", "test",
              xfmt=lambda v: f"{v:g}", yfmt=lambda v: "")
for i, (job, r) in enumerate(res.items()):
    kind, L, *ref = job.split("_"); shape, color = kinds[kind]
    cy = y + row * i + row / 2
    label = f"{names[kind]} {L}" + (f" vs {ref[0]}" if ref else " vs Bible")
    svg.text(x - 8, cy + 4, label, size=11, fill=D.INK, anchor="end")
    null = sorted(r["null"]); q99 = null[int(.99 * (len(null) - 1))]; mean = statistics.mean(null)
    p = (1 + sum(v >= r["S"] - 1e-12 for v in null)) / (1 + len(null))
    svg.line(X(null[0]), cy, X(q99), cy, D.INK_SOFT, 3)
    svg.line(X(mean), cy - 6, X(mean), cy + 6, D.INK, 2)
    D.marker(svg, shape, X(r["S"]), cy, color, f"{label}: S {r['S']:.3f}, p {p:.3f}")
    svg.text(X(r["S"]) + 11, cy + 4, f"{r['S']:.3f}", size=10, tabular=True)
    print(f"{label:28s} S {r['S']:.3f}  shuffled mean {mean:.3f}  q99 {q99:.3f}  p {p:.3f}")
svg.parts = [p for p in svg.parts if ">test</text>" not in p]  # rows are named, so no y title
D.better_hint(svg, x, y, w, h, "axis", label="higher S")
height = D.footnote(svg, ["t491_tironian.py", "200 annealed starts of 20,000 swaps", "references: Latin Bible, Pliny"],
                    D.host_specs(), ["shared Mac under heavy load (affects run time only)"], y + h + 30, "github.com/nmoinvaz/voynich-log")
(root / "t491.svg").write_text(svg.finish(height))
