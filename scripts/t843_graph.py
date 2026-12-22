"""Plot T843's size-length rho with 95% intervals, and the post hoc split into lines and words per line."""
import csv
import sys
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

OUT = Path(__file__).resolve().parents[1] / "results/t843"


def read(path, key):
    with (OUT / path).open() as f:
        return {r[key]: r for r in csv.DictReader(f)}


def post_hoc():
    out = {}
    for line in (OUT / "logs/beside_lines.log").read_text().splitlines():
        p = line.split(",")
        if len(p) == 5 and p[0] in ("ZL3b", "IT2a"):
            out[(p[0], p[1])] = float(p[3])
    return out


def render():
    sc, ph = read("scores.csv", "reading"), post_hoc()
    svg = g.Svg(900)
    svg.text(20, 29, "Longer paragraphs hold shorter words; words per line shows the same link", 19, g.INK, weight="bold")
    svg.text(20, 51, "Combined within-stratum Spearman rho against mean glyph length. Bars: supported at -.15, refuted inside +-.20.", 13)
    box = (63, 83, 788, 300)
    x, y = g.axes(svg, *box, (-.5, 5.5), (-.5, .1), "x measured on each paragraph", "rho with mean word length (glyphs)", lambda a: "", lambda a: f"{a:+.1f}")
    for v, lab in ((-.15, "bar for supported, -.15"), (0.0, "no link")):
        svg.line(box[0], y(v), box[0] + box[2], y(v), g.SERIES[-1], 1)
        svg.text(box[0] + box[2] - 4, y(v) - 5, lab, 11, g.INK_SOFT, "end")
    cols = [("ZL3b", "words"), ("IT2a", "words"), ("ZL3b", "lines"), ("IT2a", "lines"), ("ZL3b", "words-per-line"), ("IT2a", "words-per-line")]
    print("reading | x | rho | 95% interval")
    for i, (r, k) in enumerate(cols):
        v = float(sc[r]["rho"]) if k == "words" else ph[(r, k)]
        color = g.SERIES[0] if r == "ZL3b" else g.SERIES[1]
        shape = "circle" if r == "ZL3b" else "diamond"
        iv = ""
        if k == "words":
            lo, hi = float(sc[r]["ci_lo"]), float(sc[r]["ci_hi"])
            svg.line(x(i), y(lo), x(i), y(hi), color, 2)
            iv = f"[{lo:.3f}, {hi:.3f}]"
        g.marker(svg, shape, x(i), y(v), color, f"{r}, x = {k}: rho {v:.3f} {iv}")
        svg.text(x(i) + 16, y(v) + 4, f"{v:.2f}", 12, g.INK, "start", "bold", tabular=True)
        svg.text(x(i), box[1] + box[3] + 17, "words per paragraph" if k == "words" else "lines per paragraph" if k == "lines" else "words per line", 12, g.INK, "middle")
        print(f"{r} | {k} | {v:.4f} | {iv}")
    svg.text(x(.5), box[1] + box[3] + 35, "frozen test (95% interval)", 11, g.INK_SOFT, "middle")
    svg.text(x(3.5), box[1] + box[3] + 35, "post hoc split, no interval", 11, g.INK_SOFT, "middle")
    g.better_hint(svg, *box, "right", label="stronger link", reverse=False)
    g.legend(svg, 851, 69, [("ZL3b", g.SERIES[0]), ("IT2a", g.SERIES[1])])
    height = g.footnote(svg, ["results/t843/scores.csv, logs/beside_lines.log", "ZL3b-n, IT2a-n", "scripts/t843_menzerath.py, t843_beside_lines.py"],
                        "Apple M5 Pro, 48 GB, macOS 27.2.1", ["Lines and words per line are a post hoc split, not part of the frozen rule; words and lines correlate .86."], 480,
                        repo_url="https://github.com/nmoinvaz/voynich-log")
    body = svg.finish(height)
    ElementTree.fromstring(body)
    if "prefers-color-scheme: dark" not in body:
        raise ValueError("dark theme")
    return body.encode()


if __name__ == "__main__":
    output = OUT / "menzerath.svg"
    content = render()
    if "--verify" in sys.argv:
        if output.read_bytes() != content:
            raise ValueError("chart differs")
    else:
        output.write_bytes(content)
