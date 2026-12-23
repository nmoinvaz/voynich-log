"""T769: echo O/E near minus far (gap of the word above), per cell with its 95% page-bootstrap interval."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1226/replay"
score = {n: json.loads((out / f"score_{n}.json").read_text()) for n in ("ZL3b", "IT2a")}
gate = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in ("ZL3b", "IT2a")}
cells = [("ZL3b", "B"), ("IT2a", "B"), ("ZL3b", "A"), ("IT2a", "A")]
LO, HI = -.4, .6
svg = g.Svg(855)
svg.text(18, 26, "Echo with the word above: near start against far start", 18, g.INK, weight="bold")
svg.text(18, 50, "Near (g <= 1) minus far (g >= 3) echo O/E, 95% page-bootstrap interval. Right of 0: stronger when the word above starts squarely above.")
g.legend(svg, 815, 76, [("Observed", g.SERIES[0]), ("Length matched", g.SERIES[3]), ("Gate plant, mean", g.SERIES[9])])
rowh, top = 56, 100
box = (150, top, 560, rowh * len(cells) + 20)
x, y = g.axes(svg, *box, (LO, HI), (0, len(cells)), "Near O/E minus far O/E", "cell", xfmt=lambda v: f"{v:+.1f}", yfmt=lambda v: "")
svg.line(x(0), box[1], x(0), box[1] + box[3], g.INK, 1)
print("| Cell | Units | Near | Far | Difference | Interval | Matched | Gate | Call |\n|---|---|---|---|---|---|---|---|---|")
for i, (n, s) in enumerate(cells):
    r = score[n][s]
    m = r["main"]
    yy = top + 10 + i * rowh + rowh / 2
    svg.text(box[0] - 36, yy + 4, f"{n} {s}" + (" (decides)" if (n, s) == ("ZL3b", "B") else ""), 12, g.INK, anchor="end")
    svg.text(box[0] - 36, yy + 18, r["call"], 11, g.INK, anchor="end")
    plant = gate[n][s]["strong"]["mean_d"]
    mlo, mhi = r["matched_ci"]
    svg.line(x(m["lo"]), yy - 12, x(m["hi"]), yy - 12, g.SERIES[0], 2)
    g.marker(svg, "circle", x(m["d"]), yy - 12, g.SERIES[0], f"{n} {s} · near minus far {m['d']:+.3f} ({m['lo']:+.3f} to {m['hi']:+.3f}), near {m['oe'][0]:.3f}, far {m['oe'][2]:.3f}")
    svg.line(x(mlo), yy, x(mhi), yy, g.SERIES[3], 2)
    g.marker(svg, "square", x(r["matched_d"]), yy, g.SERIES[3], f"{n} {s} · length matched {r['matched_d']:+.3f} ({mlo:+.3f} to {mhi:+.3f})")
    g.marker(svg, "diamond", x(plant), yy + 12, g.SERIES[9], f"{n} {s} · gate plant of 1.10 at g <= 1, mean difference {plant:+.3f}, detected {gate[n][s]['strong']['detected']} of 20")
    print(f"| {n} {s} | {r['units']} | {m['oe'][0]:.3f} | {m['oe'][2]:.3f} | {m['d']:+.3f} | {m['lo']:+.3f} to {m['hi']:+.3f} | {r['matched_d']:+.3f} | {gate[n][s]['strong']['detected']}/20 | {r['call']} |")
base = top + box[3] + 52
svg.text(18, base, "ZL3b B passed its gate (20 of 20) and includes 0: flat. A planted echo gives +0.31; observed +0.04.", 12, g.INK)
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t769_gap.py · seed 769"], g.host_specs(),
                    ["Exploratory. The gate planted a 1.10 echo on the offset partner at g <= 1 only; its mean difference is drawn as a diamond."],
                    base + 16, "https://github.com/nmoinvaz/voynich-log")
(out / "t769.svg").write_text(svg.finish(height))
