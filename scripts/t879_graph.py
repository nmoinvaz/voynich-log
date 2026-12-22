"""Plot T879: T865's delta, arm J's delta and the pooled lag 2 to 5 delta in each Voynich cell."""
import csv
import sys
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/t879"
CELLS = ("ZL3b-A", "ZL3b-B", "IT2a-A", "IT2a-B")


def render():
    sc = {(r["cell"], r["arm"]): r for r in csv.DictReader(open(OUT / "scores.csv")) if r["arm"] in ("N", "J", "L")}
    filed = {r["cell"]: float(r["delta"]) for r in csv.DictReader(open(ROOT / "results/t865/scores.csv")) if r["cell"] in CELLS}
    svg = g.Svg(900)
    svg.text(20, 29, "Holding the junction fixed leaves most of the reversal; the link also reaches lags 2 to 5", 19, g.INK, weight="bold")
    svg.text(20, 51, "delta = rho of type-count ranks minus its within-page shuffle mean. Ticks: accounts bar h (half the T865 delta) and the +.02 lag bar. Arm N is control-failed.", 13)
    box = (63, 83, 788, 300)
    x, y = g.axes(svg, *box, (-.5, 3.5), (0.0, .075), "Voynich cell", "delta (positive: frequent follows frequent)", lambda a: "", lambda a: f"{a:+.3f}")
    series = (("T865 full delta", g.SERIES[0], "circle", -.27, lambda n: filed[n]), ("arm J: junction held", g.SERIES[1], "diamond", 0.0, lambda n: float(sc[(n, "J")]["delta"])),
              ("lags 2 to 5 pooled", g.SERIES[2], "square", .27, lambda n: float(sc[(n, "L")]["delta"])))
    print("cell | T865 full | h | arm J | lags 2-5")
    for i, n in enumerate(CELLS):
        h = filed[n] / 2; svg.line(x(i) - 14, y(h), x(i) + 14, y(h), g.INK_SOFT, 2); svg.line(x(i + .27) - 14, y(.02), x(i + .27) + 14, y(.02), g.INK_SOFT, 2)
        for lbl, color, shape, off, f in series:
            v = f(n); g.marker(svg, shape, x(i + off), y(v), color, f"{n} {lbl}: {v:+.4f}"); svg.text(x(i + off), y(v) - 12, f"{v:+.3f}", 11, g.INK, "middle", tabular=True)
        svg.text(x(i), box[1] + box[3] + 17, n, 12, g.INK, "middle"); print(n, f"{filed[n]:+.4f}", f"{h:.4f}", sc[(n, "J")]["delta"], sc[(n, "L")]["delta"])
    g.better_hint(svg, *box, "right", label="stronger positive link")
    g.legend(svg, 851, 69, [(l, c) for l, c, *_ in series])
    height = g.footnote(svg, ["results/t879/scores.csv, results/t865/scores.csv", "ZL3b-n, IT2a-n", "scripts/t879_decomp.py"], "Apple M5 Pro, 48 GB, macOS 27.2.1",
                        ["Arm N (near relatives dropped) failed a gate on IT2a-A and has no scores.", "Natural text (Bible) medians: arm J -.043, lags 2 to 5 +.006, T865 -.155."], 480, repo_url="https://github.com/nmoinvaz/voynich-log")
    body = svg.finish(height); ElementTree.fromstring(body)
    if "prefers-color-scheme: dark" not in body: raise ValueError("dark theme")
    return body.encode()


if __name__ == "__main__":
    output = OUT / "decomposition.svg"; content = render()
    if "--verify" in sys.argv:
        if output.read_bytes() != content: raise ValueError("chart differs")
    else: output.write_bytes(content)
