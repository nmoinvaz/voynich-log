"""Plot T865: delta of adjacent-word type frequency against natural, Timm and Naibbe texts."""
import csv
import statistics
import sys
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

OUT = Path(__file__).resolve().parents[1] / "results/t865"


def render():
    nat = list(csv.DictReader(open(OUT / "controls_stretches.csv"))); be = list(csv.DictReader(open(OUT / "beside.csv"))); sc = {r["cell"]: r for r in csv.DictReader(open(OUT / "scores.csv"))}
    svg = g.Svg(900)
    svg.text(20, 29, "Voynich neighbors do not alternate frequent and rare: delta is positive in every cell", 19, g.INK, weight="bold")
    svg.text(20, 51, "delta = adjacent-word rho of type-count ranks minus its mean over within-page shuffles. Bar: supported at -.05 or lower.", 13)
    box = (63, 83, 788, 300)
    x, y = g.axes(svg, *box, (-.6, 9.6), (-.28, .10), "text group", "delta (negative: frequent words followed by rarer ones)", lambda a: "", lambda a: f"{a:+.2f}")
    for v, lab in ((-.05, "bar for supported, -.05"), (0.0, "no link")):
        svg.line(box[0], y(v), box[0] + box[2], y(v), g.SERIES[-1], 1)
        svg.text(box[0] + box[2] - 4, y(v) - 5, lab, 11, g.INK_SOFT, "end")
    print("group | texts | min | median | max")
    groups = [("Bible A", [float(r["delta"]) for r in nat if r["size"] == "A"], g.SERIES[2], "square"), ("Bible B", [float(r["delta"]) for r in nat if r["size"] == "B"], g.SERIES[3], "triangle"),
              ("Timm", [float(r["delta"]) for r in be if r["text"].startswith("timm")], g.SERIES[4], "diamond"), ("Naibbe", [float(r["delta"]) for r in be if r["text"] == "naibbe"], g.SERIES[-1], "diamond")]
    for i, (lbl, v, color, shape) in enumerate(groups):
        for j, d in enumerate(sorted(v)): g.marker(svg, shape, x(i + ((j % 7) - 3) * .06), y(d), color, f"{lbl}: delta {d:.3f}")
        svg.text(x(i), box[1] + box[3] + 17, f"{lbl} ({len(v)})", 12, g.INK, "middle"); print(lbl, len(v), f"{min(v):.3f}", f"{statistics.median(v):.3f}", f"{max(v):.3f}")
    for i, name in enumerate(("ZL3b-A", "IT2a-A", "ZL3b-B", "IT2a-B")):
        r = sc[name]; d, lo, hi = float(r["delta"]), float(r["lower_2.5"]), float(r["upper_97.5"]); color = g.SERIES[0] if name.startswith("ZL") else g.SERIES[1]; xx = x(5.5 + i)
        svg.line(xx, y(lo), xx, y(hi), color, 2); g.marker(svg, "circle" if name.startswith("ZL") else "diamond", xx, y(d), color, f"{name}: delta {d:.3f} [{lo:.3f}, {hi:.3f}]")
        svg.text(xx + 12, y(d) + 4, f"{d:+.3f}", 12, g.INK, "start", "bold", tabular=True); svg.text(xx, box[1] + box[3] + 17, name, 12, g.INK, "middle"); print(name, d, lo, hi)
    g.better_hint(svg, *box, "right", label="stronger alternation", reverse=True)
    g.legend(svg, 851, 69, [("ZL3b", g.SERIES[0]), ("IT2a", g.SERIES[1])])
    height = g.footnote(svg, ["results/t865/scores.csv, beside.csv, controls_stretches.csv", "ZL3b-n, IT2a-n, Bible corpus, Timm texts, Naibbe Pliny ciphertext", "scripts/t865_alternation.py"],
                        "Apple M5 Pro, 48 GB, macOS 27.2.1", ["Bible, Timm and Naibbe use 400-word pseudo-pages; Voynich bars are page-bootstrap 95% intervals."], 480, repo_url="https://github.com/nmoinvaz/voynich-log")
    body = svg.finish(height); ElementTree.fromstring(body)
    if "prefers-color-scheme: dark" not in body: raise ValueError("dark theme")
    return body.encode()


if __name__ == "__main__":
    output = OUT / "alternation.svg"; content = render()
    if "--verify" in sys.argv:
        if output.read_bytes() != content: raise ValueError("chart differs")
    else: output.write_bytes(content)
