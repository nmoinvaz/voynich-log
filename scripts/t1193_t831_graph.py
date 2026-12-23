"""Plot T831's square share against its glyph-chain null for the manuscript and the controls."""
import csv
import sys
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

OUT = Path(__file__).resolve().parents[1] / "results/t1193/replay"
NAMES = ["ZL3b", "IT2a", "Naibbe Pliny", "Latin Bible", "Timm texts (20)"]


def rows(name):
    with (OUT / name).open() as f:
        return {r.get("set") or r["control"]: r for r in csv.DictReader(f)}


def render():
    sc, be, ct = rows("scores.csv"), rows("beside.csv"), rows("controls.csv")
    q1 = {0: float(sc["ZL3b"]["Q"]), 1: float(sc["IT2a"]["Q"]), 2: float(be["naibbe"]["Q"]), 3: float(ct["latin"]["Q"])}
    q2 = {0: float(be["ZL3b-order2"]["Q"]), 1: float(be["IT2a-order2"]["Q"])}
    timm = sorted(float(r["Q"]) for k, r in ct.items() if k.startswith("timm:"))
    svg = g.Svg(900)
    svg.text(20, 29, "Voynich words hold fewer repeated chunks than a glyph chain predicts", 19, g.INK, weight="bold")
    svg.text(20, 51, "Q is the share of words with a doubled 2 or 3 glyph chunk over the chain null's share. The bar for an excess is 1.25.", 13)
    box = (63, 83, 788, 300)
    x, y = g.axes(svg, *box, (-.5, 4.5), (0, 1.4), "Text", "Q = observed share / null share (1.0 = as the chain predicts)", lambda a: "", lambda a: f"{a:.1f}")
    for v, lab in ((1.25, "bar for an excess, Q 1.25"), (1.0, "null")):
        svg.line(box[0], y(v), box[0] + box[2], y(v), g.SERIES[-1], 1)
        svg.text(box[0] + box[2] - 4, y(v) - 5, lab, 11, g.INK_SOFT, "end")
    print("Text | order-1 Q | order-2 Q")
    for i, nm in enumerate(NAMES):
        svg.text(x(i), box[1] + box[3] + 17, nm, 12, g.INK, "middle")
        if i < 4:
            g.marker(svg, "circle", x(i) - 8, y(q1[i]), g.SERIES[0], f"{nm}: Q {q1[i]:.3f} under the order-1 chain")
            svg.text(x(i) - 20, y(q1[i]) + 4, f"{q1[i]:.2f}", 12, g.INK, "end", "bold", tabular=True)
        if i in q2:
            g.marker(svg, "diamond", x(i) + 8, y(q2[i]), g.SERIES[1], f"{nm}: Q {q2[i]:.3f} under the order-2 chain")
            svg.text(x(i) + 20, y(q2[i]) + 4, f"{q2[i]:.2f}", 12, g.INK, "start", "bold", tabular=True)
        print(f"{nm} | {q1.get(i, '')} | {q2.get(i, '')}")
    for j, v in enumerate(timm):
        g.marker(svg, "circle", x(4) - 36 + j * 72 / 19, y(v), g.SERIES[0], f"Timm text {j + 1}: Q {v:.3f}")
    print(f"Timm | {timm[0]:.3f} to {timm[-1]:.3f} | ")
    g.better_hint(svg, *box, "right", label="more squares")
    g.legend(svg, 851, 69, [("order-1 chain null", g.SERIES[0]), ("order-2 chain null", g.SERIES[1])])
    height = g.footnote(svg, ["results/t831/scores.csv, beside.csv, controls.csv", "ZL3b-n, IT2a-n, T795 texts, Latin.xml", "scripts/t831_squares.py"],
                        "Apple M5 Pro, 48 GB, macOS 27.2.1", ["Latin and the Timm texts sit below 1.0 too: the chain null overpredicts squares in texts with no planted repeats."], 480,
                        repo_url="https://github.com/nmoinvaz/voynich-log")
    body = svg.finish(height)
    ElementTree.fromstring(body)
    if "prefers-color-scheme: dark" not in body:
        raise ValueError("dark theme")
    return body.encode()


if __name__ == "__main__":
    output = OUT / "squares.svg"
    content = render()
    if "--verify" in sys.argv:
        if output.read_bytes() != content:
            raise ValueError("chart differs")
    else:
        output.write_bytes(content)
