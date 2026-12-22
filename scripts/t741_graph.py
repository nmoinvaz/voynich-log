"""Draw T741's lean along the line, from results/t741/observed.json and after.md."""
import json
from pathlib import Path

import data_graphs as G

OUT = Path(__file__).resolve().parents[1] / "results/t741"
SAMPLES = (("All", "All pages"), ("A", "A (gate failed)"), ("B", "B pages"))
READINGS = (("ZL", "ZL3b-n"), ("GC", "GC2a-n"))


def last_gap_removed():
    text = (OUT / "after.md").read_text().split("## Last gap removed from every line")[1].split("\n## ")[0]
    out = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 8 and cells[4] == "Pooled":
            out[cells[0], cells[1]] = tuple(float(v) for v in cells[5:])
    return out


def main():
    saved = json.loads((OUT / "observed.json").read_text())["cells"]
    short = last_gap_removed()

    def position(stat):
        return {(r, s): tuple(saved[f"{r} {s}"]["position"][stat][k] for k in ("point", "lo", "hi"))
                for r, _ in READINGS for s, _ in SAMPLES}

    panels = (("Recto minus verso", "wear predicts right of 0", position("D")),
              ("Toward the line's end", "both sides together", position("Pooled")),
              ("Last gap removed", "added after the result", short))
    W, L, gap, Ri, Top, step = 900, 112, 28, 20, 138, 52
    width = (W - L - Ri - 2 * gap) / 3
    h = step * len(SAMPLES)
    lo, hi = -.11, .11

    svg = G.Svg(W)
    svg.text(16, 26, "Doubtful spaces: no lean of 0.05 toward the leaf's outer edge", size=16, weight="bold")
    svg.text(16, 47, "Mark position minus the line's average gap position (0 = first gap, 1 = last), "
                     "with 95% page intervals.")
    svg.text(16, 64, "ZL's lean toward the line's end comes from the last gap. GC2a shows none over all gaps.")
    G.legend(svg, W - Ri, 86, [(label, G.SERIES[i]) for i, (_, label) in enumerate(READINGS)])
    for p, (title, sub, values) in enumerate(panels):
        x0 = L + p * (width + gap)

        def X(v):
            return x0 + (v - lo) / (hi - lo) * width

        svg.text(x0, Top - 30, title, size=13, fill=G.INK, weight="bold")
        svg.text(x0, Top - 14, sub, size=11)
        for v, tick in ((-.1, "-0.1"), (-.05, "-0.05"), (0, "0"), (.05, "+0.05"), (.1, "+0.1")):
            svg.line(X(v), Top, X(v), Top + h, G.GRID)
            svg.text(X(v), Top + h + 15, tick, size=11, anchor="middle", tabular=True)
        svg.line(X(0), Top, X(0), Top + h, G.INK_SOFT, 1)
        svg.text(x0 + width / 2, Top + h + 32, "excess position (share of line)", size=11, anchor="middle")
        for i, (sample, name) in enumerate(SAMPLES):
            y = Top + step * i + step / 2 - 8
            if not p:
                svg.text(L - 12, y + 12, name, anchor="end", size=12)
            for j, (reading, label) in enumerate(READINGS):
                point, low, high = values[reading, sample]
                at = y + 16 * j
                svg.line(X(low), at, X(high), at, G.SERIES[j], 2)
                G.marker(svg, "circle", X(point), at, G.SERIES[j],
                         f"{label}, {name}, {title}: {point:+.3f} ({low:+.3f} to {high:+.3f})")
                print(title, reading, sample, f"{point:+.4f} {low:+.4f} {high:+.4f}")
    height = G.footnote(svg, ["ZL3b-n, GC2a-n", "t741_edges.py, t741_after.py"], G.host_specs(), [],
                        Top + h + 46, repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "t741.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    main()
