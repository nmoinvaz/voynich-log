"""Graph of the T504 f grid on Voynich B. Usage: t504_plot.py results/t504/t504.json OUT.svg"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from data_graphs import (SERIES, INK, INK_SOFT, Svg, axes, callout, caption, footnote, legend,  # noqa: E402
                         marker)

d = json.load(open(sys.argv[1])); V = d["voynich"]["B"]; grid, med, best = d["grid"], d["median"], d["best"]
FS = [0, .03, .06, .09, .12, .18]
W, H, Y, PW = 1240, 260, 92, 310
at = lambda f: grid[f"B|{f}"]
svg = Svg(W)
svg.text(16, 24, f"T504: run-together words on Currier B's fitted deck (s = {d['deck']['B']})", size=15, fill=INK, weight="bold")
legend(svg, W - 16, 24, [("cipher, or h2 of characters", SERIES[0]), ("h2 of glyphs", SERIES[1])])


def dashed(x, y, label, color=INK_SOFT, dy=-5):
    svg.add(f'<line x1="{x}" x2="{x + PW}" y1="{y:.1f}" y2="{y:.1f}" stroke="{color}" stroke-width="1" stroke-dasharray="4 3"/>')
    svg.text(x + PW - 4, y + dy, label, size=10, anchor="end")


def series(xm, ym, key, color, shape, fmt):
    pts = [(xm(f), ym(at(f)[key])) for f in FS]
    svg.add(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="none" stroke="{color}" stroke-width="2"/>')
    for f, (px, py) in zip(FS, pts):
        marker(svg, shape, px, py, color, f"f {f}, seed 469: {fmt(at(f)[key])}")
    for f in sorted({0, best}):
        v = med[f"B|{f}"][key]
        marker(svg, "diamond", xm(f), ym(v), color, f"f {f}, median of seeds 470-474: {fmt(v)}")


def panel(x, title, sub, yr, ylabel, yfmt):
    caption(svg, x - 40, 52, title, sub)
    return axes(svg, x, Y, PW, H, (0, .18), yr, "f, share of word pairs run together", ylabel,
                xfmt=lambda v: f"{v:g}", yfmt=yfmt)


pc = lambda v: f"{v:.1%}"
x = 60
xm, ym = panel(x, "One-off words", "share of types seen once", (.4, .8), "singletons (%)", lambda v: f"{v * 100:.0f}")
dashed(x, ym(V["single"]), f"Voynich B {V['single']:.1%}")
dashed(x, ym(V["single"] * .9), "within 10%", dy=12)
series(xm, ym, "single", SERIES[0], "circle", pc)
callout(svg, xm(best), ym(med[f"B|{best}"]["single"]), f"f chosen on A: {med[f'B|{best}']['single']:.1%}", dx=-150, dy=-34)
x = 470
xm, ym = panel(x, "Split share", "one-off words that split into two common words", (0, .5), "split share (%)",
               lambda v: f"{v * 100:.0f}")
dashed(x, ym(V["split"]), f"Voynich B {V['split']:.1%}")
dashed(x, ym(V["split"] * .75), "within 25%", dy=12)
dashed(x, ym(V["split"] * .5), "half: refutation line", dy=12)
series(xm, ym, "split", SERIES[0], "circle", pc)
callout(svg, xm(best), ym(med[f"B|{best}"]["split"]), f"{med[f'B|{best}']['split']:.1%}", dx=-70, dy=-34)
x = 880
xm, ym = panel(x, "h2", "bits per symbol given the one before", (1.8, 2.4), "h2 (bit)", lambda v: f"{v:.2f}")
for key, color, shape, name in (("h2c", SERIES[0], "circle", "characters"), ("h2g", SERIES[1], "square", "glyphs")):
    dashed(x, ym(V[key]), f"Voynich B {name} {V[key]:.3f}", color, dy=12 if key == "h2c" else -5)
    series(xm, ym, key, color, shape, lambda v: f"{v:.3f}")
h = footnote(svg, ["scripts/t504_deck_fusion.py", "line: seed 469", "diamonds: median of seeds 470-474",
                   "plaintext: Latin Bible"], "", [] if d["verdict"] != "control-failed" else ["reader control failed"],
             Y + H + 40, "https://github.com/nmoinvaz/voynich-log")
Path(sys.argv[2]).write_text(svg.finish(h))
print("| f | singletons | split share | h2 chars | h2 glyphs |\n|---:|---:|---:|---:|---:|")
for f in FS:
    r = at(f); print(f"| {f} | {r['single']:.1%} | {r['split']:.1%} | {r['h2c']:.3f} | {r['h2g']:.3f} |")
