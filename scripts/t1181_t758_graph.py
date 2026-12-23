"""Draw T758's odds by step from results/t758/tables.md."""
from pathlib import Path

import data_graphs as G

OUT = Path(__file__).resolve().parents[1] / "results/t1181/replay"
READINGS = (("ZL", "ZL3b-n"), ("GC", "GC2a-n"))
STEPS = (("T749", "T749: page strata, no length"), ("a", "(a) section strata, no length"),
         ("b", "(b) section strata, length"), ("c", "(c) length, IT2a's word list"))


def ladder():
    lines = (OUT / "tables.md").read_text().split("## Ladder")[1].split("## Share")[0].splitlines()
    cells = [[c.strip() for c in line.strip("|").split("|")] for line in lines if line.startswith("|")]
    return {c[0]: {r: tuple(map(float, c[4 + 3 * i:7 + 3 * i])) for i, (r, _) in enumerate(READINGS)} for c in cells[2:]}


def main():
    data = ladder()
    W, left, top, step = 900, 230, 100, 62
    box = (left, top, W - left - 40, step * len(STEPS))
    svg = G.Svg(W)
    svg.text(16, 26, "Holding word length fixed removes most of the lexical doubt odds", size=16, fill=G.INK, weight="bold")
    svg.text(16, 47, "Odds of a doubtful mark where the joined spelling is common against never seen. "
                     "Bars: 95% page-bootstrap interval. 1 = no effect.")
    G.legend(svg, W - 40, 80, [(label, G.SERIES[i]) for i, (_, label) in enumerate(READINGS)])
    last = len(STEPS) - 1
    x, y = G.axes(svg, *box, (1, 10, "log"), (-.5, last + .5), "odds ratio (log scale)", "model step",
                  xfmt=lambda v: f"{v:g}", yfmt=lambda v: STEPS[last - round(v)][1])
    svg.line(x(1), top, x(1), top + box[3], G.INK_SOFT, 1.5)
    for i, (key, label) in enumerate(STEPS):
        for j, (reading, name) in enumerate(READINGS):
            odds, lo, hi = data[key][reading]
            py = y(last - i) + (j * 2 - 1) * 9
            svg.line(x(lo), py, x(hi), py, G.SERIES[j], 2)
            G.marker(svg, "circle", x(odds), py, G.SERIES[j], f"{name}, {label}: {odds:.2f} ({lo:.2f}-{hi:.2f})")
            svg.text(x(hi) + 8, py + 4, f"{odds:.2f}", size=11, tabular=True)
            print(key, reading, f"{odds:.2f} {lo:.2f} {hi:.2f}")
    G.callout(svg, x(data["b"]["GC"][0]), y(last - 2) + 9, "length bins added to (a)", dx=190, dy=-24)
    height = G.footnote(svg, ["ZL3b-n, GC2a-n, IT2a-n", "t758_odds.py on T749's, T753's and T756's code", "Random(758)"],
                        G.host_specs(), [], top + box[3] + 46, repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "t758.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    main()
