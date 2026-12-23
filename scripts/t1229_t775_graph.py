"""T775: q-opener share of line 2 and of later lines, by the opener class of the line above."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1229/replay"
score = {n: json.loads((out / f"score_{n}.json").read_text()) for n in ("ZL3b", "IT2a")}
gate = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in score}

GROUPS = [("under p", "p"), ("under t", "t"), ("under k", "k"), ("under f", "f"), ("under other, not o, d, s", "qXyHC"),
          ("any letter above", None)]


def counts(name, classes):
    """(line-2 q, line-2 units, later q, later lines)."""
    if classes is None:
        place = score[name]["place"]
        return tuple(sum(row[i] for row in place) for i in (2, 3, 4, 5))
    rows = [score[name]["classes"].get(c, [0, 0, 0, 0]) for c in classes]
    n2, q2, n3, q3 = (sum(r[i] for r in rows) for i in range(4))
    return q2, n2, q3, n3


svg = g.Svg(855)
svg.text(18, 26, "Line 2 opens on q less often. Is it the place, or the letter above?", 18, g.INK, weight="bold")
svg.text(18, 50, "Share of lines that open on q, by the first letter of the line above. Counts are ZL3b lines.")
g.legend(svg, 815, 76, [("line 2", g.SERIES[0]), ("lines 3 and later", g.SERIES[3])])
svg.text(815, 96, "circle ZL3b-n · square IT2a-n", 11, anchor="end")
box = (240, 110, 560, 330)
x, y = g.axes(svg, *box, (0, 55), (0, len(GROUPS)), "lines that open on q (%)", "letter above",
              xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: "")
print("| Above | Reading | Line 2 q | Line 2 share | Later q | Later share |\n|---|---|---|---|---|---|")
for i, (label, classes) in enumerate(GROUPS):
    yy = y(len(GROUPS) - .5 - i)
    zl = counts("ZL3b", classes)
    svg.text(box[0] - 36, yy - 2, label, 12, g.INK, anchor="end")
    svg.text(box[0] - 36, yy + 13, f"{zl[1]} vs {zl[3]} lines", 11, anchor="end")
    for j, (n, shape) in enumerate((("ZL3b", "circle"), ("IT2a", "square"))):
        q2, n2, q3, n3 = counts(n, classes)
        yj = yy + (j - .5) * 16
        a, b = 100 * q2 / n2, 100 * q3 / n3
        svg.line(x(a), yj, x(b), yj, g.SERIES[-1], 1)
        for value, color, what, k, m in ((a, g.SERIES[0], "line 2", q2, n2), (b, g.SERIES[3], "later lines", q3, n3)):
            g.marker(svg, shape, x(value), yj, color, f"{n} {label} · {what} {value:.1f}% ({k} of {m})")
        print(f"| {label} | {n} | {q2} of {n2} | {a:.1f}% | {q3} of {n3} | {b:.1f}% |")
p, f = counts("ZL3b", "p"), counts("ZL3b", "f")
g.callout(svg, x(100 * p[2] / p[3]), y(len(GROUPS) - .5) - 8, f"only {p[3]} later lines", dx=110, dy=-2)
g.callout(svg, x(100 * f[2] / f[3]), y(len(GROUPS) - 3.5) - 8, f"{f[2]} of {f[3]} lines", dx=-110, dy=-19)
found = {n: gate[n]["gate"]["paragraph and class (filed)"]["planted"]["detected"] for n in gate}
svg.text(18, 500, f"The filed test is untestable: a halved share was found in {found['ZL3b']} (ZL3b) and {found['IT2a']} "
         "(IT2a) of 20 copies; 16 are needed.", 12, g.INK)
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t775_q.py · seed 775"], g.host_specs(),
                    ["The p and f shares for later lines rest on very few lines.",
                     "IT2a reads the same pages as ZL3b, so it is not a second sample."],
                    516, "https://github.com/nmoinvaz/voynich-log")
(out / "t775.svg").write_text(svg.finish(height))
