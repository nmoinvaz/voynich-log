"""T778: D (restart chR minus mid-line chR, mean log(1 + f(R)) within strata) per reading, with beside word sets and its 95% interval."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1183/replay"
names = ("ZL3b", "IT2a")
score = {n: json.loads((out / f"score_{n}.json").read_text()) for n in names}
gate = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in names}
beside = {n: json.loads((out / f"beside_{n}.json").read_text()) for n in names}
rows = []
for n in names:
    rows += [(n, "restart A+B", score[n]["AB"], True), (n, "restart A", score[n]["A"], False), (n, "restart B", score[n]["B"], False),
             (n, "before a gap", beside[n]["before"], False), (n, "line start, same pages", beside[n]["linestart_same_pages"], False)]
LO, HI = -1.6, 2.0
svg = g.Svg(855)
svg.text(18, 26, "Restarts after a plant stem: rest of ch/sh words as common as an ordinary word's?", 18, g.INK, weight="bold")
svg.text(18, 50, "D = mean log(1 + f(R)) at the unit minus mid-line, same prefix, length and f(chR); 95% page bootstrap. Right of 0: start.")
g.legend(svg, 835, 76, [("Observed", g.SERIES[0]), ("Lexical plant", g.SERIES[9])])
rowh, top = 30, 100
box = (200, top, 560, rowh * len(rows) + 20)
x, y = g.axes(svg, *box, (LO, HI), (0, len(rows)), "D, log(1 + f(R)) units", "reading, unit set", xfmt=lambda v: f"{v:+.1f}", yfmt=lambda v: "")
svg.line(x(0), box[1], x(0), box[1] + box[3], g.INK, 1)
print("| Reading | Unit set | Units | D | Interval | Call |\n|---|---|---:|---:|---|---|")
for i, (n, lab, r, main) in enumerate(rows):
    yy = top + 10 + i * rowh + rowh / 2
    call = {"prefix": "start", "lexical": "margin"}.get(score[n]["call"], score[n]["call"]) if main else "post hoc"
    svg.text(box[0] - 40, yy + 4, f"{n} {lab}" + (f": {call}" if main else ""), 11, g.INK, anchor="end")
    svg.line(x(r["lo"]), yy, x(r["hi"]), yy, g.SERIES[0], 2)
    g.marker(svg, "circle", x(r["d"]), yy, g.SERIES[0], f"{n} {lab} · D {r['d']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f}), {r['units']} units")
    if main:
        pl = gate[n]["lex"]
        g.marker(svg, "diamond", x(pl["mean_d"]), yy, g.SERIES[9], f"{n} · lexical plant mean {pl['mean_d']:+.3f}, called lexical {pl['calls']['lexical']} of 20")
    print(f"| {n} | {lab} | {r['units']} | {r['d']:+.3f} | {r['lo']:+.3f} to {r['hi']:+.3f} | {call} |")
base = top + box[3] + 52
svg.text(18, base, "Both readings call start (gates 20 of 20 each); the prefix plant's mean D is +2.1, off the scale.", 12, g.INK)
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t778_restart.py · seed 778"], g.host_specs(),
                    ["Exploratory. Rows other than restart A+B are post hoc or beside. B has 34 and 29 restart units. The diamond is the lexical plant's mean D."],
                    base + 16, "https://github.com/nmoinvaz/voynich-log")
(out / "t778.svg").write_text(svg.finish(height))
