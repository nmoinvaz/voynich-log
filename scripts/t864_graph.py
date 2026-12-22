"""Plot T864's conditional glyph entropy curves, Voynich cells against Bible, Timm and Naibbe."""
import csv
import sys
from pathlib import Path
from xml.etree import ElementTree

import statistics

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

OUT = Path(__file__).resolve().parents[1] / "results/t864"


def render():
    rows = [r for r in csv.DictReader(open(OUT / "curves.csv")) if r["stream"] == "space"]
    def med(sel): return [statistics.median(float(r[f"h{n}"]) for r in sel) for n in range(7)]
    series = [
        ("Voynich A (ZL3b, IT2a)", [r for r in rows if r["kind"] == "voynich" and r["name"].endswith("A")], g.SERIES[0], "circle"),
        ("Voynich B (ZL3b, IT2a)", [r for r in rows if r["kind"] == "voynich" and r["name"].endswith("B")], g.SERIES[1], "diamond"),
        ("Bible A size, 38 stretches", [r for r in rows if r["kind"] == "bible" and r["size"] == "A"], g.SERIES[2], "square"),
        ("Bible B size, 38 stretches", [r for r in rows if r["kind"] == "bible" and r["size"] == "B"], g.SERIES[3], "triangle"),
        ("Timm, 20 texts", [r for r in rows if r["kind"] == "timm"], g.SERIES[4], "circle"),
        ("Naibbe ciphertext", [r for r in rows if r["kind"] == "naibbe"], g.SERIES[-1], "diamond"),
    ]
    svg = g.Svg(900)
    svg.text(20, 29, "Voynich glyph entropy stops falling at context order 2; natural text goes on to 3 or 4", 19, g.INK, weight="bold")
    svg.text(20, 51, "Conditional entropy of the next glyph given the previous n, leave-one-out interpolated model, space between words. Median per group.", 13)
    box = (63, 83, 788, 330)
    x, y = g.axes(svg, *box, (-.2, 6.2), (1.7, 3.5), "context order n (preceding glyphs)", "h_n (bits per glyph, lower is more predictable)", lambda a: f"{a:.0f}", lambda a: f"{a:.1f}")
    print("group | texts | h0..h6 (median) | min order counts")
    for name, sel, color, shape in series:
        h = med(sel)
        for n in range(6): svg.line(x(n), y(h[n]), x(n + 1), y(h[n + 1]), color, 2)
        for n in range(7): g.marker(svg, shape, x(n), y(h[n]), color, f"{name}, order {n}: {h[n]:.3f} bits")
        print(name, len(sel), " ".join(f"{v:.3f}" for v in h), sorted({r["min_order"] for r in sel}))
    g.better_hint(svg, *box, "right", label="more predictable", reverse=True)
    g.legend(svg, 851, 69, [(s[0], s[2]) for s in series])
    height = g.footnote(svg, ["results/t864/curves.csv", "ZL3b-n, IT2a-n, Bible corpus, Timm texts, Naibbe Pliny ciphertext", "scripts/t864_curves.py"],
                        "Apple M5 Pro, 48 GB, macOS 27.2.1", ["Exploratory: the A curves were seen before any rule was fixed. No gate, bar or p."], 480,
                        repo_url="https://github.com/nmoinvaz/voynich-log")
    body = svg.finish(height)
    ElementTree.fromstring(body)
    if "prefers-color-scheme: dark" not in body: raise ValueError("dark theme")
    return body.encode()


if __name__ == "__main__":
    output = OUT / "curves.svg"
    content = render()
    if "--verify" in sys.argv:
        if output.read_bytes() != content: raise ValueError("chart differs")
    else: output.write_bytes(content)
