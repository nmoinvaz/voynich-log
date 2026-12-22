"""T768: echo O/E difference, offset partner minus index partner, per cell with its 95% page-bootstrap interval."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t768"
score = {n: json.loads((out / f"score_{n}.json").read_text()) for n in ("ZL3b", "IT2a")}
gate = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in ("ZL3b", "IT2a")}
cells = [("ZL3b", "B"), ("IT2a", "B"), ("ZL3b", "A"), ("IT2a", "A")]
LO, HI = -.2, .3
svg = g.Svg(855)
svg.text(18, 26, "Echo of the word above: offset partner against index partner", 18, g.INK, weight="bold")
svg.text(18, 50, "Offset minus index O/E over words whose two partners differ, with a 95% page-bootstrap interval. Right of 0: follows the glance.")
g.legend(svg, 815, 76, [("Observed", g.SERIES[0]), ("Gate plant, mean", g.SERIES[9])])
rowh, top = 44, 100
box = (150, top, 560, rowh * len(cells) + 20)
x, y = g.axes(svg, *box, (LO, HI), (0, len(cells)), "Offset-partner O/E minus index-partner O/E", "cell", xfmt=lambda v: f"{v:+.2f}", yfmt=lambda v: "")
svg.line(x(0), box[1], x(0), box[1] + box[3], g.INK, 1)
print("| Cell | Words | Offset | Index | Difference | Interval | Gate | Call |\n|---|---|---|---|---|---|---|---|")
for i, (n, s) in enumerate(cells):
    r = score[n][s]
    d = r["differ_stat"]
    yy = top + 10 + i * rowh + rowh / 2
    svg.text(box[0] - 36, yy + 4, f"{n} {s}" + (" (decides)" if (n, s) == ("ZL3b", "B") else ""), 12, g.INK, anchor="end")
    svg.text(box[0] - 36, yy + 18, f"{r['call']}", 11, g.INK, anchor="end")
    mean_plant = sum(c["d"] for c in gate[n][s]["off"]["copies"]) / len(gate[n][s]["off"]["copies"])
    svg.line(x(d["lo"]), yy - 5, x(d["hi"]), yy - 5, g.SERIES[0], 2)
    g.marker(svg, "circle", x(d["d"]), yy - 5, g.SERIES[0], f"{n} {s} · difference {d['d']:+.3f} ({d['lo']:+.3f} to {d['hi']:+.3f}), offset {d['oe_off']:.3f}, index {d['oe_idx']:.3f}")
    g.marker(svg, "diamond", x(mean_plant), yy + 8, g.SERIES[9], f"{n} {s} · gate plant of 1.10 on the offset partner, mean difference {mean_plant:+.3f}, detected {gate[n][s]['off']['detected']} of 20")
    print(f"| {n} {s} | {d['units']} | {d['oe_off']:.3f} | {d['oe_idx']:.3f} | {d['d']:+.3f} | {d['lo']:+.3f} to {d['hi']:+.3f} | {gate[n][s]['off']['detected']}/20 | {r['call']} |")
base = top + box[3] + 52
svg.text(18, base, "ZL3b B passed its gate (19 of 20) and its interval includes 0: neither. Both A cells failed their gates (10 and 6 of 20).", 12, g.INK)
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t768_echo.py · seed 768"], g.host_specs(),
                    ["Gate planted a 1.10 echo on the offset partner; the plant's mean difference is drawn as a diamond. Both A cells are untestable."],
                    base + 16, "https://github.com/nmoinvaz/voynich-log")
(out / "t768.svg").write_text(svg.finish(height))
