"""Draw T760's observed over expected by subset from results/t760/tables.md."""
from pathlib import Path

import data_graphs as G

OUT = Path(__file__).resolve().parents[1] / "results/t760"
SERIES = (("A", "Currier A (ZL gate failed, no call)"), ("B", "Currier B"))
ROWS = ("ZL3b-n, all pairs", "IT2a-n, all pairs", "recto pages", "verso pages", "first to second head",
        "later heads only")


def rows_of(title):
    lines = (OUT / "tables.md").read_text().split(f"## {title}")[1].split("\n## ")[0].splitlines()
    return [[c.strip() for c in line.strip("|").split("|")] for line in lines if line.startswith("|")][2:]


def values():
    """{(row label, language): (O/E, low, high)}"""
    out = {}
    for c in rows_of("Same-class pairs"):
        out[f"{'ZL3b-n' if c[0] == 'ZL' else 'IT2a-n'}, all pairs", c[1]] = c[6], c[8], c[9]
    for c in rows_of("Recto and verso"):
        if c[0] == "ZL":
            out[f"{c[2]} pages", c[1]] = c[7], c[9], c[10]
    for c in rows_of("First head against the rest"):
        if c[0] == "ZL":
            label = "first to second head" if c[2] == "first to second" else c[2]
            out[label, c[1]] = c[7], c[9], c[10]
    return {k: tuple(map(float, v)) for k, v in out.items()}


def panel(svg, data, labels, box):
    left, top, width, height = box
    span = lambda v: left + (v - .5) * width
    svg.add(f'<rect x="{span(.8):.1f}" y="{top}" width="{span(1.25) - span(.8):.1f}" height="{height}" '
            f'fill="{G.GRID}" opacity="0.55"/>')
    last = len(labels) - 1
    x, y = G.axes(svg, *box, (.5, 1.5), (-.5, last + .5), "observed / expected same-class pairs", "heads compared",
                  xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: labels[last - int(v)] if v == int(v) and v >= 0 else "")
    svg.line(x(1), top, x(1), top + height, G.INK_SOFT, 1.5)
    for k in range(0, height, 9):
        svg.line(x(1.3), top + k, x(1.3), top + k + 5, G.INK_SOFT, 1.5)
    for i, label in enumerate(labels):
        for j, (lg, _) in enumerate(SERIES):
            ratio, lo, hi = data[label, lg]
            py = y(last - i) + (j * 2 - 1) * 8
            svg.line(x(lo), py, x(hi), py, G.SERIES[j], 2)
            G.marker(svg, "circle", x(ratio), py, G.SERIES[j], f"{lg}, {label}: {ratio:.2f} ({lo:.2f}-{hi:.2f})")
            svg.text(x(hi) + 8, py + 4, f"{ratio:.2f}", size=11, tabular=True)
            print(label, lg, f"{ratio:.3f} {lo:.3f} {hi:.3f}")
    return x, y


def main():
    data = values()
    W, left, top, step = 900, 210, 108, 50
    width = W - left - 40
    svg = G.Svg(W)
    svg.text(16, 26, "In B, a paragraph's first gallows does not follow the one before it", size=16, fill=G.INK,
             weight="bold")
    svg.text(16, 47, "Consecutive paragraph heads of one class, observed over expected when heads are exchanged "
                     "within the page. Bars: 95% page-bootstrap interval.")
    svg.text(16, 63, "Shaded: the rule's independence band, .8 to 1.25. Dashed: the planted 1.3.")
    G.legend(svg, W - 40, 90, [(label, G.SERIES[i]) for i, (_, label) in enumerate(SERIES)])
    x, y = panel(svg, data, ROWS[:2], (left, top, width, step * 2))
    G.callout(svg, x(data[ROWS[0], "B"][0]), y(1) + 8, "B: independent", dx=190, dy=34)
    lower = top + step * 2 + 74
    svg.text(16, lower - 14, "Beside, ZL3b-n only", size=13, fill=G.INK, weight="bold")
    panel(svg, data, ROWS[2:], (left, lower, width, step * 4))
    height = G.footnote(svg, ["ZL3b-n, IT2a-n", "t760_heads.py", "Random(760)"], G.host_specs(), [],
                        lower + step * 4 + 46, repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "t760.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    main()
