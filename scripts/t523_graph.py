"""S of each text per cell, with the generator null's spread. Usage: t523_graph.py RESULTSDIR"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

root = Path(sys.argv[1]); res = json.load(open(root / "t523.json"))
CELLS = [(L, n) for L in "AB" for n in ("Bible", "Pliny")]
SERIES = [("timm", "Timm", "circle", D.SERIES[0], -.28), ("walk", "sheet walk", "square", D.SERIES[1], -.17),
          ("common", "common-weighted", "diamond", D.SERIES[2], -.06), ("naibbe", "Naibbe, random text", "triangle", D.SERIES[3], .05),
          ("Bible", "relabeled Latin Bible", "cross", D.SERIES[4], .19), ("Pliny", "relabeled Pliny", "triangle-down", D.SERIES[-1], .30)]

svg = D.Svg(900)
x, y, w, h = 70, 100, 800, 360
D.caption(svg, 16, 24, "Sign-word score S: meaningless generators set a null that one of them breaks",
          "Shaded = middle 80% of the 20 generator runs, dashed line = their 99th percentile. The Voynich was not scored.")
for i, (_, label, shape, color, _) in enumerate(SERIES):
    lx, ly = 76 + 190 * (i % 4), 58 + 18 * (i // 4)
    D.marker(svg, shape, lx, ly, color, label); svg.text(lx + 10, ly + 4, label, size=11, fill=D.INK)
X, Y = D.axes(svg, x, y, w, h, (0, 4), (0, .65), "layout size and reference book", "matching score S (top 30 words)",
              xfmt=lambda v: "", yfmt=lambda v: f"{v:.1f}")


def rel(book, L, ref):
    return res["relabeled"][f"rel{book}_{L}_0_{'held' + ref if ref == book else ref}"]


print("| Size | Reference | " + " | ".join(s[1] for s in SERIES) + " | q99 |\n|---|---|" + "---:|" * (len(SERIES) + 1))
for i, (L, n) in enumerate(CELLS):
    d = res["null"][f"{L}_{n}"]; mid = i + .5
    svg.add(f'<rect x="{X(i + .12):.1f}" y="{Y(d["q90"]):.1f}" width="{X(i + .88) - X(i + .12):.1f}" '
            f'height="{Y(d["q10"]) - Y(d["q90"]):.1f}" fill="{D.GRID}"><title>q10 {d["q10"]:.3f} to q90 {d["q90"]:.3f}</title></rect>')
    svg.add(f'<line x1="{X(i + .1):.1f}" y1="{Y(d["q99"]):.1f}" x2="{X(i + .9):.1f}" y2="{Y(d["q99"]):.1f}" '
            f'stroke="{D.INK}" stroke-width="1.5" stroke-dasharray="5 4"/>')
    svg.text(X(mid), y + h + 15, f"{L} vs {n}", size=11, anchor="middle", fill=D.INK)
    cells = []
    for g, label, shape, color, off in SERIES:
        values = [rel(g, L, n)] if g in ("Bible", "Pliny") else res["generators"][f"{g}_{L}_{n}"]
        for k, v in enumerate(values):
            D.marker(svg, shape, X(mid + off + (k - (len(values) - 1) / 2) * .014), Y(v), color, f"{label}, {L} vs {n}: {v:.3f}")
        cells.append(" ".join(f"{v:.3f}" for v in values))
    print(f"| {L} | {n} | " + " | ".join(cells) + f" | {d['q99']:.3f} |")
held = res["held_out"]["timm_B_Bible"]
D.callout(svg, X(2.5 - .28), Y(held["median"]), f"Timm above the other three's q99 ({held['q99']:.3f})", dx=-40, dy=-78)
D.better_hint(svg, x, y, w, h, "inside", label="more Latin-like")
height = D.footnote(svg, ["scripts/t523_signs_vs_generators.py: T491 matcher, generator seeds as in results/t523/plan.md"],
                    D.host_specs(), [], y + h + 50, repo_url="github.com/nmoinvaz/voynich-log")
(root / "t523.svg").write_text(svg.finish(height))
