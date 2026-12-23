"""Plot the common counts of the two published sequential layouts."""
import csv
import sys
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

OUT = Path(__file__).resolve().parents[1] / "results/t1111/replay"
ROWS = [
    ("ZL3b turned", "Same leaf", "F743"),
    ("next readable", "Next page", "F296"),
    ("ZL3b facing", "Facing pages", "F743"),
    ("quire transition", "Quire boundary", "F296"),
    ("eligible sheets", "Eligible sheets", "F879"),
]


def render():
    with (OUT/"exposure.csv").open() as f:
        values = {(r["order"], r["frame"]): (int(r["changed"]), int(r["original"])) for r in csv.DictReader(f)}
    svg = g.Svg(900)
    svg.text(20, 29, "How much of each sample changes in quire 13?", 19, g.INK, weight="bold")
    svg.text(20, 51, "The orders in Tables 14 and 15 give identical counts here. Each denominator spans the manuscript.", 13)
    box = (63, 83, 788, 241)
    x, y = g.axes(svg, *box, (-.48, 4.48), (0, 20), "Original page pairs or sheets",
                  "Original units replaced (%)", lambda a: ROWS[int(a)][1]+" · "+ROWS[int(a)][2], lambda a: str(int(a)))
    svg.add(f'<line x1="63" y1="{y(5)}" x2="851" y2="{y(5)}" stroke="{g.INK_SOFT}" '
            'stroke-width="1.5" stroke-dasharray="5,5"/>')
    svg.text(839, y(5)-7, "Flag above 5%", 11, g.INK, "end")
    print("Finding | Unit | Changed | Original | Share")
    for i, (name, label, finding) in enumerate(ROWS):
        n, base = values["S062", name]
        if (n, base) != values["S036", name]:
            raise ValueError("published order counts differ")
        prop = 100*n/base
        text = f"{n}/{base}  ({prop:.1f}%)"
        print(f"{finding} | {label} | {n} | {base} | {prop:.1f}%")
        a, b = x(i), y(prop)
        color = g.SERIES[0] if prop > 5 else g.SERIES[-1]
        svg.line(a, y(0), a, b, color, 3)
        g.marker(svg, "circle", a, b, color, f"{finding}  {label}  {text}")
        if i == 1:
            g.callout(svg, a, b, text, -31, -42)
        else:
            svg.text(a, b-13, text, 12, g.INK, "middle", "bold", tabular=True)
    g.better_hint(svg, *box, "right", label="more stable", reverse=True)
    height = g.footnote(svg, ["S150 orders.csv rows 62 and 36", "ZL3b-n", "scripts/t808_order.py"],
                        "Apple M5 Pro, 48 GB, macOS 27.2.1", ["Changes measure sample membership only."], 390,
                        repo_url="https://github.com/nmoinvaz/voynich-log")
    body = svg.finish(height)
    ElementTree.fromstring(body)
    if "prefers-color-scheme: dark" not in body:
        raise ValueError("dark theme")
    return body.encode()


if __name__ == "__main__":
    output = OUT / "page-order.svg"
    content = render()
    if "--verify" in sys.argv:
        if output.read_bytes() != content:
            raise ValueError("chart differs")
    else:
        output.write_bytes(content)
