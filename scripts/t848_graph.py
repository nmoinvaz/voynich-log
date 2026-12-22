"""Plot T848's Voynich rho against natural Bible, Timm and Naibbe stretches at the same sizes."""
import csv
import sys
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

OUT = Path(__file__).resolve().parents[1] / "results/t848"


def rows(name):
    with (OUT / name).open() as f:
        return list(csv.reader(f))[1:]


def render():
    sc = {r[0]: r for r in rows("scores.csv")}
    bs = {(r[0], r[1]): r for r in rows("beside.csv") if r[0].split("-")[0] in ("bible", "timm", "naibbe")}
    svg = g.Svg(900)
    svg.text(20, 29, "Frequent Voynich words are shorter, but less so than in Bible text", 19, g.INK, weight="bold")
    svg.text(20, 51, "Spearman rho of log type count and glyph length, types with 3+ tokens. Bar: supported at -.15.", 13)
    box = (63, 83, 788, 300)
    x, y = g.axes(svg, *box, (-.6, 10.6), (-.55, .02), "text and reading", "rho (negative: frequent words are shorter)", lambda a: "", lambda a: f"{a:+.1f}")
    for v, lab in ((-.15, "bar for supported, -.15"), (0.0, "no link")):
        svg.line(box[0], y(v), box[0] + box[2], y(v), g.SERIES[-1], 1)
        svg.text(box[0] + box[2] - 4, y(v) - 5, lab, 11, g.INK_SOFT, "end")
    print("size | group | min | mean | max / rho | 95% interval")
    for off, size in ((0, "A"), (6, "B")):
        for i, (lbl, shape, color) in enumerate((("bible", "square", g.SERIES[2]), ("timm", "triangle", g.SERIES[3]), ("naibbe", "diamond", g.SERIES[4]))):
            r = bs.get((f"{lbl}-{size}", "rho_all"))
            if not r: continue
            lo, mean, hi = float(r[3]), float(r[4]), float(r[5])
            svg.line(x(off + i), y(lo), x(off + i), y(hi), color, 4)
            g.marker(svg, shape, x(off + i), y(mean), color, f"{lbl} {size}-size stretches ({r[2]}): min {lo:.3f}, mean {mean:.3f}, max {hi:.3f}")
            svg.text(x(off + i), box[1] + box[3] + 17, f"{lbl} ({r[2]})", 12, g.INK, "middle")
            print(size, lbl, lo, mean, hi)
        for j, rd in enumerate(("ZL3b", "IT2a")):
            r = sc[f"{rd}-{size}"]; v, lo, hi = float(r[3]), float(r[6]), float(r[7]); color = g.SERIES[0] if rd == "ZL3b" else g.SERIES[1]
            xx = x(off + 3 + j); svg.line(xx, y(lo), xx, y(hi), color, 2)
            g.marker(svg, "circle" if rd == "ZL3b" else "diamond", xx, y(v), color, f"{rd}-{size}: rho {v:.3f} [{lo:.3f}, {hi:.3f}]")
            svg.text(xx + 14, y(v) + 4, f"{v:.2f}", 12, g.INK, "start", "bold", tabular=True)
            svg.text(xx, box[1] + box[3] + 17, rd, 12, g.INK, "middle")
            print(size, rd, v, f"[{lo:.3f}, {hi:.3f}]")
        svg.text(x(off + 2), box[1] + box[3] + 35, "A size (11,200 tokens)" if size == "A" else "B size (23,000 tokens)", 12, g.INK_SOFT, "middle")
    g.better_hint(svg, *box, "right", label="stronger law", reverse=False)
    g.legend(svg, 851, 69, [("ZL3b", g.SERIES[0]), ("IT2a", g.SERIES[1])])
    height = g.footnote(svg, ["results/t848/scores.csv, beside.csv", "ZL3b-n, IT2a-n, Bible corpus, Timm texts, Naibbe Pliny ciphertext", "scripts/t848_brevity.py"],
                        "Apple M5 Pro, 48 GB, macOS 27.2.1", ["Naibbe has 4 stretches at A size and 2 at B size; Timm 60 and 20. Bars on Bible, Timm and Naibbe show min to max, markers the mean."], 480,
                        repo_url="https://github.com/nmoinvaz/voynich-log")
    body = svg.finish(height)
    ElementTree.fromstring(body)
    if "prefers-color-scheme: dark" not in body: raise ValueError("dark theme")
    return body.encode()


if __name__ == "__main__":
    output = OUT / "abbreviation.svg"
    content = render()
    if "--verify" in sys.argv:
        if output.read_bytes() != content: raise ValueError("chart differs")
    else: output.write_bytes(content)
