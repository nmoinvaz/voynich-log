"""T779: D (unit minus mid-line, mean log(1 + f(R)) within language, prefix, length and f(chR) strata) per reading and unit set."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t779"
names = ("ZL3b", "IT2a")
score = {(n, k): json.loads((out / f"score_{n}_{k}.json").read_text()) for n in names for k in ("label", "ring")}
gate = {(n, k): json.loads((out / f"gate_{n}_{k}.json").read_text()) for n in names for k in ("label", "ring")}
beside = {n: json.loads((out / f"beside_{n}.json").read_text()) for n in names}
rows = []
for n in names:
    rows += [(n, "labels A+B", score[(n, "label")]["AB"], (n, "label")), (n, "labels, A only", score[(n, "label")]["A"], None),
             (n, "ring starts", score[(n, "ring")]["AB"], (n, "ring")),
             (n, "line starts (beside)", beside[n]["linestart"], None), (n, "restarts (beside)", beside[n]["restart"], None)]
LO, HI = -1.6, 2.4
svg = g.Svg(855)
svg.text(18, 26, "Labels and ring starts: rest of ch/sh words as common as an ordinary word's?", 18, g.INK, weight="bold")
svg.text(18, 50, "D = mean log(1 + f(R)) at the unit minus running text, same language, prefix, length, f(chR); 95% page bootstrap.")
g.legend(svg, 835, 76, [("Observed", g.SERIES[0]), ("Lexical plant", g.SERIES[9])])
rowh, top = 30, 100
box = (200, top, 560, rowh * len(rows) + 20)
x, y = g.axes(svg, *box, (LO, HI), (0, len(rows)), "D, log(1 + f(R)) units", "reading, unit set", xfmt=lambda v: f"{v:+.1f}", yfmt=lambda v: "")
svg.line(x(0), box[1], x(0), box[1] + box[3], g.INK, 1)
print("| Reading | Unit set | Units (counted) | D | Interval | Call |\n|---|---|---:|---:|---|---|")
for i, (n, lab, r, gk) in enumerate(rows):
    yy = top + 10 + i * rowh + rowh / 2
    call = ""
    if gk:
        call = {"prefix": "start", "lexical": "running text"}.get(score[gk]["call"], score[gk]["call"])
    svg.text(box[0] - 40, yy + 4, f"{n} {lab}" + (f": {call}" if call else ""), 11, g.INK, anchor="end")
    svg.line(x(r["lo"]), yy, x(r["hi"]), yy, g.SERIES[0], 2)
    g.marker(svg, "circle", x(r["d"]), yy, g.SERIES[0], f"{n} {lab} · D {r['d']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f}), {r['units']} units, {r['ls_included']} counted")
    if gk:
        pl = gate[gk]["lex"]
        g.marker(svg, "diamond", x(pl["mean_d"]), yy, g.SERIES[9], f"{n} {lab} · lexical plant mean {pl['mean_d']:+.3f}, called lexical {pl['calls']['lexical']} of 20")
    print(f"| {n} | {lab} | {r['units']} ({r['ls_included']}) | {r['d']:+.3f} | {r['lo']:+.3f} to {r['hi']:+.3f} | {call or 'beside' if 'beside' in lab else call or 'post hoc'} |")
base = top + box[3] + 52
svg.text(18, base, "Label intervals hold 0 but are wide (to +0.77 and +0.54). Ring starts fail the prefix gate on 12 units.", 12, g.INK)
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t779_lead.py · seed 779"], g.host_specs(),
                    ["Exploratory. Counted units: labels 30 and 27, rings 3 and 2. Diamond: lexical plant mean D."],
                    base + 16, "https://github.com/nmoinvaz/voynich-log")
(out / "t779.svg").write_text(svg.finish(height))
