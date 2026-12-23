"""T1667 graph: R with its page-bootstrap interval against 1 and the 1.5 bar. Usage: t1667_graph.py"""
import json
import platform
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as g  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "results" / "t1667"
ROWS = (("all", "all pages", True), ("A", "Currier A", False), ("B", "Currier B", False),
        ("literal_inner", "literal inner null", False))

if __name__ == "__main__":
    data = json.loads((OUT / "score.json").read_text())
    svg = g.Svg(920)
    svg.text(16, 24, "T1667: line-turn repeats do not exceed the inner-line rate by half", size=14,
             fill=g.INK, weight="bold")
    g.legend(svg, 904, 46, [("decides", g.SERIES[0]), ("reported only", g.SERIES[-1])])
    print("transcription\trows\tturn O/E\tinner O/E\tR\tlo\thi")
    for n, name in enumerate(("ZL3b", "IT2a")):
        x, y, w, h = 144 + n * 344, 100, 310, 220
        g.caption(svg, x, y - 38, name, "R with its 95% page-bootstrap interval")
        xm, ym = g.axes(svg, x, y, w, h, (0, 2.5), (0, 4), "R: turn O/E over inner O/E (ratio)",
                        "row", yfmt=lambda v: " " * (26 if n == 0 else 0))
        for ref, label in ((1, "R = 1"), (1.5, "bar 1.5")):
            svg.line(xm(ref), y, xm(ref), y + h, g.INK_SOFT, 1.5)
            svg.text(xm(ref) + 4, y + 11, label, size=10)
        for k, (key, label, decides) in enumerate(ROWS):
            m, py = data[name][key], ym(3.5 - k)
            color = g.SERIES[0] if decides else g.SERIES[-1]
            svg.line(xm(m["lo"]), py, xm(m["hi"]), py, color, 3)
            for end in (m["lo"], m["hi"]):
                svg.line(xm(end), py - 6, xm(end), py + 6, color, 2)
            g.marker(svg, "circle", xm(m["R"]), py, color,
                     f"{name} {label}: R {m['R']:.2f} [{m['lo']:.2f}, {m['hi']:.2f}]")
            svg.text(xm(m["R"]), py - 10, f"{m['R']:.2f} [{m['lo']:.2f}, {m['hi']:.2f}]", size=10,
                     fill=g.INK, anchor="middle", tabular=True)
            if n == 0:
                svg.text(x - 10, py + 4, label, size=11, fill=g.INK, anchor="end")
            print(f"{name}\t{label}\t{m['OE_turn']:.2f}\t{m['OE_inner']:.2f}\t{m['R']:.2f}"
                  f"\t{m['lo']:.2f}\t{m['hi']:.2f}")
    g.better_hint(svg, x, y, w, h, "axis", label="more at turn")
    height = g.footnote(svg, ["ZL3b and IT2a", "score.json, commit 7af1f7bb",
                              f"Python {platform.python_version()}"], g.host_specs(),
                        ["The literal inner null lets a word match itself; under it the verdict is mixed."],
                        390, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "turn_ratio.svg").write_text(svg.finish(height))
