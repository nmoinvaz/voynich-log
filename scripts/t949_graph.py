"""T949 graph: V per cell against the call bar and control texts. Usage: t949_graph.py RESULTSDIR"""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

out = Path(sys.argv[1])
gate, score = (json.loads((out / f"{n}.json").read_text()) for n in ("gate", "score"))
cells, bar = score["cells"], .015
groups = [(name, [c["V"]], D.SERIES[0]) for name, c in cells.items()]
texts = [(name, [r["V"] for r in t["stretches"]], D.SERIES[-1]) for name, t in gate["natural"].items()]
texts.append(("Timm (20)", [r["V"] for r in gate["timm"].values()], D.SERIES[2]))
rows = groups + texts
planted = [(label, gate["arms"][k]["mean_V"]) for label, k in (("7% planted longer", "plant -.07"), ("7% planted shorter", "plant +.07"))]

values = [v for _, vs, _ in rows for v in vs] + [v for _, v in planted]
lim = max(.04, max(abs(v) for v in values) + .005)
x, y, w, step = 110, 84, 640, 30
h = step * len(rows)
svg = D.Svg(820)
D.caption(svg, 16, 24, "Neither form of a one-glyph pair tends to come first on a page",
          "V above 0 means the longer of two forms one glyph apart comes first. Dotted lines are the call bar. "
          "Whiskers are 95% of page shuffles around 0.")
X, _ = D.axes(svg, x, y, w, h, (-lim, lim), (0, 1), "V (share of pairs, longer form first minus matched unrelated pairs)",
              "text", xfmt=lambda v: f"{v:+.2f}", yfmt=lambda v: "")
svg.parts.pop()
svg.add(f'<line x1="{X(0):.1f}" y1="{y}" x2="{X(0):.1f}" y2="{y + h}" stroke="{D.INK}" stroke-width="1.5"/>')
for v in (-bar, bar):
    svg.add(f'<line x1="{X(v):.1f}" y1="{y}" x2="{X(v):.1f}" y2="{y + h}" stroke="{D.INK_SOFT}" stroke-dasharray="2 3"/>')
print("| Row | V, mean | min | max | sd | p |\n|---|---:|---:|---:|---:|---:|")
for i, (name, vs, color) in enumerate(rows):
    cy = y + step * (i + .5)
    svg.text(x - 10, cy + 4, name, size=12, fill=D.INK, anchor="end")
    cell = cells.get(name)
    if cell:
        lo, hi = -1.96 * cell["sd"], 1.96 * cell["sd"]
        svg.line(X(lo), cy, X(hi), cy, D.INK_SOFT)
        for v in (lo, hi):
            svg.line(X(v), cy - 6, X(v), cy + 6, D.INK_SOFT)
    for v in vs:
        title = f"{name}: V {v:+.4f}"
        svg.add(f'<circle cx="{X(v):.1f}" cy="{cy:.1f}" r="{5.5 if cell else 3}" fill="{color}" '
                f'opacity="{1 if cell else .6}"><title>{title}</title></circle>')
    print(f"| {name} | {sum(vs) / len(vs):+.4f} | {min(vs):+.4f} | {max(vs):+.4f} | "
          f"{cell['sd'] if cell else ''} | {cell['p'] if cell else ''} |")
top = y + step * .5
for label, v in planted:
    svg.add(f'<path d="M{X(v):.1f} {top - 6:.1f} l5 6 -5 6 -5 -6 z" fill="none" stroke="{D.SERIES[1]}" '
            f'stroke-width="1.5"><title>{label}: mean V {v:+.4f}</title></path>')
    svg.text(X(v), top - 9, label, size=10, anchor="middle")
    print(f"| {label} | {v:+.4f} | | | | |")
D.legend(svg, x + w, 66, [("Voynich", D.SERIES[0]), ("natural text, 10 stretches", D.SERIES[-1]),
                         ("Timm generator", D.SERIES[2])])
height = D.footnote(svg, ["scripts/t949_run.py", "ZL3b-n and IT2a-n P loci", "10,000 within-page shuffles",
                          "Bibles and Pliny poured into the ZL3b B layout"], "", [], y + h + 44)
(out / "t949.svg").write_text(svg.finish(height))
