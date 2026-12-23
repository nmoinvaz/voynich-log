"""T771: whole-word reuse O/E, offset partner minus index partner, per cell with its 95% page-bootstrap interval."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1227/replay"
score = {n: json.loads((out / f"score_{n}.json").read_text()) for n in ("ZL3b", "IT2a")}
gate = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in ("ZL3b", "IT2a")}
cells = [("ZL3b", "B"), ("IT2a", "B"), ("ZL3b", "A"), ("IT2a", "A")]
LO, HI = -.5, .5
svg = g.Svg(855)
svg.text(18, 26, "Whole-word reuse: word above against word of the same index", 18, g.INK, weight="bold")
svg.text(18, 50, "Reuse O/E with the offset partner minus the index partner, 95% page-bootstrap interval. Right of 0: follows the word physically above.")
g.legend(svg, 815, 76, [("Observed", g.SERIES[0]), ("Offset plant, mean", g.SERIES[9]), ("Index plant, mean", g.SERIES[3])])
rowh, top = 52, 100
box = (150, top, 560, rowh * len(cells) + 20)
x, y = g.axes(svg, *box, (LO, HI), (0, len(cells)), "Offset reuse O/E minus index reuse O/E", "cell", xfmt=lambda v: f"{v:+.1f}", yfmt=lambda v: "")
svg.line(x(0), box[1], x(0), box[1] + box[3], g.INK, 1)
print("| Cell | Units | Offset O/E | Index O/E | Difference | Interval | Gate off/idx | Call |\n|---|---|---|---|---|---|---|---|")
for i, (n, s) in enumerate(cells):
    r = score[n][s]
    m = r["main"]
    gt = gate[n][s]
    yy = top + 10 + i * rowh + rowh / 2
    svg.text(box[0] - 36, yy + 4, f"{n} {s}" + (" (decides)" if (n, s) == ("ZL3b", "B") else ""), 12, g.INK, anchor="end")
    svg.text(box[0] - 36, yy + 18, r["call"], 11, g.INK, anchor="end")
    svg.line(x(m["lo"]), yy - 8, x(m["hi"]), yy - 8, g.SERIES[0], 2)
    g.marker(svg, "circle", x(m["d"]), yy - 8, g.SERIES[0], f"{n} {s} · difference {m['d']:+.3f} ({m['lo']:+.3f} to {m['hi']:+.3f}), offset {m['off']['oe']:.3f}, index {m['idx']['oe']:.3f}")
    g.marker(svg, "diamond", x(gt["off"]["mean_d"]), yy + 8, g.SERIES[9], f"{n} {s} · offset plant of 1.30, mean difference {gt['off']['mean_d']:+.3f}, detected {gt['off']['detected']} of 20")
    g.marker(svg, "triangle", x(gt["idx"]["mean_d"]), yy + 8, g.SERIES[3], f"{n} {s} · index plant of 1.30, mean difference {gt['idx']['mean_d']:+.3f}, detected {gt['idx']['detected']} of 20")
    print(f"| {n} {s} | {r['units']} | {m['off']['oe']:.3f} | {m['idx']['oe']:.3f} | {m['d']:+.3f} | {m['lo']:+.3f} to {m['hi']:+.3f} | {gt['off']['detected']}/{gt['idx']['detected']} | {r['call']} |")
base = top + box[3] + 52
svg.text(18, base, "ZL3b B passed both gates (19 and 20 of 20) and its interval includes 0: neither. Both A cells failed a gate.", 12, g.INK)
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t771_reuse.py · seed 771"], g.host_specs(),
                    ["Exploratory. Each gate planted a reuse O/E of 1.30 on one partner; the plants' mean differences are drawn as a diamond and a triangle."],
                    base + 16, "https://github.com/nmoinvaz/voynich-log")
(out / "t771.svg").write_text(svg.finish(height))
