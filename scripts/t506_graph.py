"""Distinct words in each quire's first 1,000 tokens, A layout. Usage: t506_graph.py RESULTSDIR"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

root = Path(sys.argv[1]) / "t506"
res = json.load(open(root / "t506.json"))
series = (("voynich", "Voynich A", "circle", D.SERIES[0]), ("t503", "common-part revisions (T503)", "square", D.SERIES[1]),
          ("t467", "no drift (T467)", "diamond", D.SERIES[2]), ("t498", "uniform revisions (T498)", "triangle", D.SERIES[3]),
          ("timm", "Timm", "cross", D.SERIES[4]), ("narrow", "narrowing control", "triangle-down", D.SERIES[-1]))
svg = D.Svg(860)
x, y, w, h = 70, 110, 690, 330
D.caption(svg, 16, 24, "Distinct words in the first 1,000 tokens of each quire, A layout",
          "Median of 5 seeds; Voynich and Timm are one text each. Quires under 1,000 tokens are left out.")
for i, (_, label, shape, color) in enumerate(series):
    lx, ly = x + 6 + 230 * (i % 3), 62 + 18 * (i // 3)
    D.marker(svg, shape, lx, ly, color, label); svg.text(lx + 10, ly + 4, label, size=11, fill=D.INK)
X, Y = D.axes(svg, x, y, w, h, (.7, 6.3), (300, 900), "quire of 1,000 tokens or more, in order",
              "distinct words per 1,000 tokens", xfmt=lambda v: f"{v:g}" if v == int(v) else "", yfmt=lambda v: f"{v:g}")
print("| Text | " + " | ".join(f"Quire {i}" for i in range(1, 7)) + " |\n|---|" + "---:|" * 6)
for key, label, shape, color in series:
    types = [statistics.median(c) for c in zip(*(g["types"] for g in res[key]["A"]))]
    svg.add(f'<polyline points="{" ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(types, 1))}" fill="none" '
            f'stroke="{color}" stroke-width="2"/>')
    for i, v in enumerate(types, 1): D.marker(svg, shape, X(i), Y(v), color, f"{label}, quire {i}: {v:g}")
    print(f"| {label} | " + " | ".join(f"{v:g}" for v in types) + " |" + " - |" * (6 - len(types)))
    if key == "t503": D.callout(svg, X(6), Y(types[-1]), f"T503 falls to {types[-1]:g}", dx=-40, dy=-105)
    if key == "voynich": D.callout(svg, X(6), Y(types[-1]), f"Voynich holds at {types[-1]:g}", dx=-60, dy=65)
height = D.footnote(svg, ["scripts/t506_quire_stock.py, seeds 455-459"], D.host_specs(), [], y + h + 50,
                    repo_url="github.com/nmoinvaz/voynich-log")
(root / "quire_types.svg").write_text(svg.finish(height))
