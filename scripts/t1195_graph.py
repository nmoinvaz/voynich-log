"""Plot T859's positive control: rho_c of 190 natural Bible stretches by language."""
import csv
import statistics
import sys
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

OUT = Path(__file__).resolve().parents[1] / "results/t1195/replay"


def render():
    nat = [r for f in sorted(OUT.glob("controls_part*.csv")) for r in csv.reader(open(f)) if r[0] == "nat"]
    langs = sorted({r[1] for r in nat}, key=lambda l: statistics.mean(float(r[5]) for r in nat if r[1] == l))
    bars = {r["cell"]: float(r["bar_rho"]) for r in csv.DictReader(open(OUT / "nullsd.csv"))}
    svg = g.Svg(900)
    svg.text(20, 29, "Natural text does not show the effect: rho_c is mostly negative", 19, g.INK, weight="bold")
    svg.text(20, 51, "Partial rho of letter length with mean bigram surprisal given frequency, 190 Bible stretches, types with 5+ tokens.", 13)
    box = (63, 83, 788, 330)
    x, y = g.axes(svg, *box, (-.6, len(langs) - .4), (-.4, .2), "language (sorted by mean rho_c)", "rho_c (positive: longer words carry more information)", lambda a: "", lambda a: f"{a:+.1f}")
    for v, lab in ((bars["ZL3b-A"], "bar for supported, A cells"), (bars["ZL3b-B"], "bar, B cells"), (0.0, "no link")):
        svg.line(box[0], y(v), box[0] + box[2], y(v), g.SERIES[-1], 1)
        svg.text(box[0] + box[2] - 4, y(v) - 5, lab, 11, g.INK_SOFT, "end")
    print("language | mean rho_c | min | max")
    for i, l in enumerate(langs):
        for size, shape, color, off in (("A", "circle", g.SERIES[0], -.17), ("B", "square", g.SERIES[1], .17)):
            for r in [r for r in nat if r[1] == l and r[2] == size]:
                g.marker(svg, shape, x(i + off), y(float(r[5])), color, f"{l} {size} stretch {r[3]}: rho_c {float(r[5]):.3f}")
        v = [float(r[5]) for r in nat if r[1] == l]
        svg.text(x(i), box[1] + box[3] + 14 + 12 * (i % 2), l[:9], 10, g.INK, "middle")
        print(l, f"{statistics.mean(v):.3f}", f"{min(v):.3f}", f"{max(v):.3f}")
    g.better_hint(svg, *box, "right", label="effect present", reverse=False)
    g.legend(svg, 851, 69, [("A size (11,200 tokens)", g.SERIES[0]), ("B size (23,000 tokens)", g.SERIES[1])])
    height = g.footnote(svg, ["results/t859/controls_part*.csv, nullsd.csv", "Bible corpus, 19 languages by 5 stretches by 2 sizes", "scripts/t859_surprisal.py"],
                        "Apple M5 Pro, 48 GB, macOS 27.2.1", ["0 of 190 stretches are called supported (bar 152); no Voynich number was computed."], 480,
                        repo_url="https://github.com/nmoinvaz/voynich-log")
    body = svg.finish(height)
    ElementTree.fromstring(body)
    if "prefers-color-scheme: dark" not in body: raise ValueError("dark theme")
    return body.encode()


if __name__ == "__main__":
    output = OUT / "control.svg"
    content = render()
    if "--verify" in sys.argv:
        if output.read_bytes() != content: raise ValueError("chart differs")
    else: output.write_bytes(content)
