"""Graph of T486 misses on Voynich A by chart. Usage: t486_plot.py results/t486/t486.json results/t467/t467.json OUT.svg"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from data_graphs import (SERIES, INK, INK_SOFT, GRID, Svg, axes, better_hint, callout, caption,  # noqa: E402
                         footnote, legend, marker)

NAMES = ["abc", "r1", "r2", "r3", "r4", "r5", "fitted"]
NEAR, FAR = SERIES[0], SERIES[9]
d, old = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
E = d["voynich_edge"]["A"]
W, H, X, Y = 940, 300, 60, 92
svg = Svg(W)
caption(svg, 16, 24, "T486: sheet walk with a junction chart drawn up in advance, scan on Voynich A",
        "one mark per setting of j, s and move (18 per chart), seed 455; fitted = T467's chart at the same settings")
legend(svg, W - 16, 66, [("edge MI excess within 25% of Voynich A", NEAR), ("outside", FAR)])
vals = {n: [] for n in NAMES}
for n in NAMES[:-1]:
    vals[n] = [(k, v["miss"], v["edge"]) for k, v in d["grid"].items() if k.startswith(n + "_")]
for k, g in old["grid"].items():
    if "_s08_" not in k: vals["fitted"].append(("fitted " + k, g["seeds"][0], g["edge"][0]))
top = max(m for v in vals.values() for _, m, _ in v) + 1
bottom = min(m for v in vals.values() for _, m, _ in v) - 1
xm, ym = axes(svg, X, Y, 840, H, (-.5, len(NAMES) - .5), (bottom, top), "junction chart", "traits missed (of 12)",
              xfmt=lambda v: "", yfmt=lambda v: f"{v:.0f}")
for i, n in enumerate(NAMES):
    svg.text(xm(i), Y + H + 16, n, size=11, anchor="middle")
svg.line(xm(5.5), Y, xm(5.5), Y + H, INK_SOFT)
print("chart setting misses edge")
for i, n in enumerate(NAMES):
    seen = {}
    for k, m, e in sorted(vals[n], key=lambda t: (t[1], abs(t[2] - E))):
        c = seen[m] = seen.get(m, -1) + 1
        near = abs(e - E) / E <= .25
        marker(svg, "circle" if near else "square", xm(i) + (c % 9 - 4) * 11, ym(m) + (c // 9) * 11,
               NEAR if near else FAR, f"{k}: {m} missed, edge excess {e:+.3f}")
        print(n, k, m, f"{e:+.3f}")
c = d["chosen"]
key = f"{c['chart']}_j{int(c['j'] * 100):03d}_s{int(c['s'] * 10):02d}_{c['move']}"
m = d["grid"][key]["miss"]
i = NAMES.index(c["chart"])
seen = sum(v[1] == m for v in vals[c["chart"]])
callout(svg, xm(i) - 44, ym(m), f"chosen; {d['results']['B']['median']} on held-out B", dx=18, dy=28)
better_hint(svg, X, Y, 840, H, "inside", label="better", reverse=True)
h = footnote(svg, ["scripts/t486_walk_unfitted.py", "T448 12-trait harness", "fitted from T467"], "", [], Y + H + 44,
             "https://github.com/nmoinvaz/voynich-log")
Path(sys.argv[3]).write_text(svg.finish(h))
