"""T1606: dBIC of every control draw against the bar of 10."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g  # noqa: E402

root = Path(__file__).resolve().parents[1] / "results/t1606"
res = {(c, f): json.loads((root / f"{c}_{f}.json").read_text()) for c in ("pos", "neg") for f in ("GC2a", "ZL3b")}
cells = [(f, lang) for f in ("GC2a", "ZL3b") for lang in "AB"]
draws = {(c, f, lang): res[c, f]["languages"][lang] for c in ("pos", "neg") for f, lang in cells}
values = [d["dbic"] for v in draws.values() for d in v["draws"]]
lo, hi = 5 * (min(values) // 5), 5 * (max(max(values), 10) // 5 + 1)

svg = g.Svg(760)
svg.text(16, 26, "The planted two-state switch is not found: control-failed", 17, g.INK, weight="bold")
svg.text(16, 46, "dBIC = BIC(one state) minus BIC(two states), 20 draws a cell. A planted draw passes above 10")
svg.text(16, 61, "with 85% of pages placed; an unplanted draw passes below 10.")
g.legend(svg, 700, 84, [("planted switch", g.SERIES[0]), ("no switch", g.SERIES[1])])
x0, y0, w, h = 70, 96, 630, 340
names = {i + 1: f"{f} {lang}" for i, (f, lang) in enumerate(cells)}
x, y = g.axes(svg, x0, y0, w, h, (.5, 4.5), (lo, hi), "transcription and Currier language", "dBIC (BIC points)",
              xfmt=lambda v: names.get(round(v), ""), yfmt=lambda v: f"{v:+.0f}" if v else "0")
svg.add(f'<line x1="{x0}" y1="{y(10):.1f}" x2="{x0 + w}" y2="{y(10):.1f}" stroke="{g.INK}" '
        f'stroke-width="1.5" stroke-dasharray="6 4"/>')
svg.text(x0 + 6, y(10) - 6, "bar: 10", 11, g.INK)
print("| Cell | Control | Passes | Bar | Median dBIC | Max dBIC |\n|---|---|---:|---:|---:|---:|")
for i, (f, lang) in enumerate(cells):
    for c, off, shape, color in (("pos", -.17, "circle", g.SERIES[0]), ("neg", .17, "square", g.SERIES[1])):
        v = draws[c, f, lang]
        for j, d in enumerate(v["draws"]):
            px = x(i + 1 + off + (j % 5 - 2) * .045)
            g.marker(svg, shape, px, y(d["dbic"]), color, f"{f} {lang} {c} draw {j}: dBIC {d['dbic']:+.2f}")
        s = sorted(d["dbic"] for d in v["draws"])
        svg.text(x(i + 1 + off), y0 + 14, f"{v['passes']}/20", 11, g.INK, "middle", tabular=True)
        print(f"| {f} {lang} | {c} | {v['passes']} | {v['bar']} | {(s[9] + s[10]) / 2:+.2f} | {s[-1]:+.2f} |")
best = max(range(20), key=lambda j: draws["pos", "ZL3b", "B"]["draws"][j]["dbic"])
d = draws["pos", "ZL3b", "B"]["draws"][best]["dbic"]
g.callout(svg, x(4 - .17 + (best % 5 - 2) * .045), y(d), "best planted draw", dx=-60, dy=-22)
g.better_hint(svg, x0, y0, w, h, "right", label="power*")
foot = g.footnote(svg, ["t1606_gate.py, seed 1606, on ZL3b and GC2a (v101 rendered with the T442b table)",
                        "* higher is more power for a planted switch only"], g.host_specs(),
                  ["The manuscript was not scored."], y0 + h + 56, "https://github.com/nmoinvaz/voynich-log")
(root / "controls.svg").write_text(svg.finish(foot))
