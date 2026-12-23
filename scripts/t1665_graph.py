"""T1665 graph: turn repeats against the page null in the Latin control copies. Usage: t1665_graph.py"""
import json
import platform
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as g  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "results" / "t1665"
ARMS = (("latin_plain", "Latin as poured", g.SERIES[0], "circle"),
        ("latin_planted", "Latin with 1% planted", g.SERIES[1], "circle"))

if __name__ == "__main__":
    data = json.loads((OUT / "controls.json").read_text())
    svg = g.Svg(900)
    svg.text(16, 24, "T1665 positive control: a 1% plant still leaves Latin below the null", size=14, fill=g.INK, weight="bold")
    for right, (_, label, color, _) in zip((700, 884), ARMS):
        g.legend(svg, right, 46, [(label, color)])
    print("transcription\tarm\tmean O\tmean E\tcopies p<.01")
    for n, name in enumerate(("ZL3b", "IT2a")):
        x, y, w, h = 56 + n * 430, 110, 350, 330
        g.caption(svg, x, y - 40, f"{name} line layout", "20 copies per arm; dots on the diagonal equal the null")
        xm, ym = g.axes(svg, x, y, w, h, (25, 70), (0, 70), "expected repeats under the null (count)", "observed turn repeats (count)")
        svg.line(xm(25), ym(25), xm(70), ym(70), g.INK_SOFT, 1.5)
        svg.text(xm(69), ym(69) - 6, "O = E", size=11, anchor="end")
        for key, label, color, shape in ARMS:
            for k, row in enumerate(data[name][f"{key}_rows"]):
                g.marker(svg, shape, xm(row["E"]), ym(row["O"]), color,
                         f"{label}, copy {k}: O {row['O']}, E {row['E']:.1f}, p {row['p']:.4f}")
            s = data[name][key]
            print(f"{name}\t{key}\t{s['mean_O']:.1f}\t{s['mean_E']:.1f}\t{s['p_below_01']}/{s['copies']}")
        svg.text(x + 8, y + 18, f"copies with p < .01: {data[name]['latin_planted']['p_below_01']} of 20 planted (bar 18)",
                 size=11, fill=g.INK)
        g.better_hint(svg, x, y, w, h, "right", label="more repeats")
    height = g.footnote(svg, ["Latin Vulgate poured into ZL3b and IT2a lines", "controls.json, commit 76ec4676",
                              f"Python {platform.python_version()}"], g.host_specs(), [], 490,
                        "https://github.com/nmoinvaz/voynich-log")
    (OUT / "latin_control.svg").write_text(svg.finish(height))
