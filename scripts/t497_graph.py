"""Graph of the T497 fusion grid against T489's. Usage: t497_graph.py RESULTS_DIR (results/t497)"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t497.json")); O = json.load(open(out.parent / "t489/t489.json"))
C = {"new": dg.SERIES[0], "old": dg.SERIES[1]}
fs = sorted({float(k.split("|")[1]) for k in R["grid"]})
PANELS = [("split", "Split share: the concentrated deck passes half of Voynich B", "split share of one-off types", (0, .5)),
          ("single", "Singleton types", "singleton types (share)", (.4, .72))]
svg = dg.Svg(900)
dg.caption(svg, 60, 24, "On the T490 deck, joined words split into common words far more often (Currier B)",
           "Seed 461. Line: Voynich B. Shaded: the pass band (singletons ±10%, split share ±25%). Rates above .06 failed the reading control.")
dg.legend(svg, 880, 62, [("T490 deck (alpha heavy)", C["new"]), ("Greshko deck (T489)", C["old"])])
for i, (k, title, ylab, lim) in enumerate(PANELS):
    x, y, w, h = 70 + i * 440, 105, 340, 300
    svg.text(x, y - 14, title, size=11, fill=dg.INK)
    X, Y = dg.axes(svg, x, y, w, h, (-.005, .065), lim, "fusion rate f", ylab, xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:.0%}")
    t = R["voynich"]["B"][k]; tol = .25 if k == "split" else .10
    top = max(y, Y(t * (1 + tol)))
    svg.add(f'<rect x="{x}" y="{top:.1f}" width="{w}" height="{Y(t * (1 - tol)) - top:.1f}" fill="{C["new"]}" fill-opacity="0.10"/>')
    svg.line(x, Y(t), x + w, Y(t), dg.INK_SOFT, 1)
    for key, data, shape in (("old", O, "square"), ("new", R, "circle")):
        pts = [(X(f), Y(data["grid"][f"B|{f:g}"][k])) for f in fs]
        for a, b in zip(pts, pts[1:]): svg.line(*a, *b, C[key], 1.5)
        for f, p in zip(fs, pts): dg.marker(svg, shape, *p, C[key], f"{key} deck, f {f:g}: {data['grid'][f'B|{f:g}'][k]:.1%}")
    f = R["best"]
    dg.callout(svg, X(f), Y(R["grid"][f"B|{f:g}"][k]), "f chosen on A", dx=-70, dy=[-55, -50][i])
print("deck f split single")
for name, data in (("greshko", O), ("t490", R)):
    for f in fs: print(name, f, f"{data['grid'][f'B|{f:g}']['split']:.1%} {data['grid'][f'B|{f:g}']['single']:.1%}")
height = dg.footnote(svg, ["scripts/t497_fusion_deck.py", "Greshko Naibbe tables", "Latin Bible, first 56,000 letters"], dg.host_specs(),
                     ["control failed: 3 of 5 verdict seeds read under 99% at f = .06 (lowest 98.96%)"], 450, "github.com/nmoinvaz/voynich-log")
(out / "t497.svg").write_text(svg.finish(height))
