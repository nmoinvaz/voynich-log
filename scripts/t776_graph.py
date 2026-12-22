"""T776: D (line-start chR minus mid-line chR, mean log(1 + f(R)) within strata) per reading and section with its 95% interval."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t776"
names = ("ZL3b", "IT2a", "GC2a")
score = {n: json.loads((out / f"score_{n}.json").read_text()) for n in names}
gate = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in names}
rows = [(n, s) for n in names for s in ("AB", "A", "B")]
LO, HI = -.6, 1.6
svg = g.Svg(855)
svg.text(18, 26, "Rest of a line-initial ch/sh word: as common as an ordinary word's?", 18, g.INK, weight="bold")
svg.text(18, 50, "D = mean log(1 + f(R)) at line start minus mid-line, same prefix, length and f(chR); 95% page bootstrap. Right of 0: prefix.")
g.legend(svg, 835, 76, [("Observed", g.SERIES[0]), ("Lexical plant", g.SERIES[9])])
rowh, top = 30, 100
box = (190, top, 560, rowh * len(rows) + 20)
x, y = g.axes(svg, *box, (LO, HI), (0, len(rows)), "D, log(1 + f(R)) units", "reading, section", xfmt=lambda v: f"{v:+.1f}", yfmt=lambda v: "")
svg.line(x(0), box[1], x(0), box[1] + box[3], g.INK, 1)
print("| Reading | Section | Units | D | Interval | Call |\n|---|---|---:|---:|---|---|")
for i, (n, s) in enumerate(rows):
    r = score[n][s]
    yy = top + 10 + i * rowh + rowh / 2
    svg.text(box[0] - 40, yy + 4, f"{n} A+B: {score[n]['call']}" if s == "AB" else f"{n} {s}", 11, g.INK, anchor="end")
    svg.line(x(r["lo"]), yy, x(r["hi"]), yy, g.SERIES[0], 2)
    g.marker(svg, "circle", x(r["d"]), yy, g.SERIES[0], f"{n} {s} · D {r['d']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f}), {r['units']} line-start units")
    if s == "AB":
        g.marker(svg, "diamond", x(gate[n]["lex"]["mean_d"]), yy, g.SERIES[9], f"{n} · lexical plant mean {gate[n]['lex']['mean_d']:+.3f}, called lexical {gate[n]['lex']['calls']['lexical']} of 20")
    print(f"| {n} | {s} | {r['units']} | {r['d']:+.3f} | {r['lo']:+.3f} to {r['hi']:+.3f} | {score[n]['call'] if s == 'AB' else 'post hoc'} |")
base = top + box[3] + 52
svg.text(18, base, "Both readings call prefix (gates 20 and 19 of 20 for ZL3b and IT2a); the prefix plant's mean D is +2.3, off the scale.", 12, g.INK)
height = g.footnote(svg, ["ZL3b-n · IT2a-n · GC2a-n", "t776_prefix.py · seed 776"], g.host_specs(),
                    ["Exploratory: T379 used every page. A and B rows are post hoc. The diamond is the lexical plant's mean D, which the rule must call lexical."],
                    base + 16, "https://github.com/nmoinvaz/voynich-log")
(out / "t776.svg").write_text(svg.finish(height))
