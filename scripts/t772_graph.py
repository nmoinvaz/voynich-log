"""T772: seven-pair O/E for line n's opener and its restart, against the opener below."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t772"
score = {n: json.loads((out / f"score_{n}.json").read_text()) for n in ("ZL3b", "IT2a")}
gate = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in score}


def values(n, word, null):
    if word == "opener":
        c = gate[n]["control"]
        return dict(c[null], observed=c["observed"])
    return score[n]["restart"]["all"][null]


rows = [("opener", "page", "opener (control) · page"), ("restart", "page", "restart · page"),
        ("restart", "class", "restart · page x class")]
LO, HI = .8, 2.2
svg = g.Svg(855)
svg.text(18, 26, "Does a line's opener pair with the restart after a stem above?", 18, g.INK, weight="bold")
svg.text(18, 50, "Seven-pair count over its exchange expectation, with a 95% page-bootstrap interval.")
g.legend(svg, 815, 76, [("ZL3b-n", g.SERIES[0]), ("IT2a-n", g.SERIES[3])])
box = (240, 100, 560, 210)
x, y = g.axes(svg, *box, (LO, HI), (0, len(rows)), "observed / expected (seven pairs)", "word on line n and exchange",
              xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: "")
for v in (1, 1.37):
    svg.line(x(v), box[1], x(v), box[1] + box[3], g.INK, 1)
svg.text(x(1) - 4, box[1] - 6, "chance", 11, g.INK, anchor="end")
svg.text(x(1.37) + 4, box[1] - 6, "rival 1.37", 11, g.INK)
print("| Word and exchange | Reading | O | E | O/E | Interval | p |\n|---|---|---|---|---|---|---|")
for i, (word, null, label) in enumerate(rows):
    yy = y(len(rows) - .5 - i)
    svg.text(box[0] - 36, yy + 4, label, 12, g.INK, anchor="end")
    for j, (n, color, shape) in enumerate((("ZL3b", g.SERIES[0], "circle"), ("IT2a", g.SERIES[3], "square"))):
        v = values(n, word, null)
        lo, hi = v["interval"]
        yj = yy + (j - .5) * 14
        svg.line(x(max(LO, lo)), yj, x(min(HI, hi)), yj, color, 2)
        g.marker(svg, shape, x(v["ratio"]), yj, color,
                 f"{n} {label} · O/E {v['ratio']:.2f} ({lo:.2f} to {hi:.2f}) · {v['observed']} of {v['expected']:.1f} · p {v['p']:.4f}")
        print(f"| {label} | {n} | {v['observed']} | {v['expected']:.1f} | {v['ratio']:.2f} | {lo:.2f} to {hi:.2f} | {v['p']:.4f} |")
near = values("ZL3b", "restart", "page")
g.callout(svg, x(near["ratio"]), y(len(rows) - 1.5) - 7, f"ZL: top {near['interval'][1]:.2f}, under 1.37", dx=190, dy=-6)
found = {n: gate[n]["gate"]["detected"] for n in gate}
svg.text(18, 374, f"The planted 1.37 was found in {found['ZL3b']} (ZL3b) and {found['IT2a']} (IT2a) of 20 copies; 16 are needed. "
         "ZL3b decides: glance holds.", 12, g.INK)
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t772_restart.py · seed 772"], g.host_specs(),
                    ["IT2a reads the same pages as ZL3b, so it is not a second sample."],
                    390, "https://github.com/nmoinvaz/voynich-log")
(out / "t772.svg").write_text(svg.finish(height))
