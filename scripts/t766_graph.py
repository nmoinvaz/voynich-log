"""T766: Mantel-Haenszel odds of a word opening on a glyph, ring starts against mid-line words and against line starts."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t766"
score = {n: json.loads((out / f"score_{n}.json").read_text())["primary"] for n in ("ZL3b", "IT2a")}
LO, HI = 0.03, 30
comps = (("ring_mid", "Ring starts against mid-line"), ("ring_line", "Ring starts against line starts"), ("line_mid_all", "Line starts against mid-line"))
glyphs = (("y", "y"), ("t", "t"), ("ch", "ch"), ("any", "y, t or ch"))
svg = g.Svg(855)
svg.text(18, 26, "Opening odds of ring starts, by glyph, against mid-line words and line starts", 18, g.INK, weight="bold")
svg.text(18, 50, "Mantel-Haenszel odds of opening on the glyph, with a 95% page-bootstrap interval. Log axis, line at 1 (equal odds).")
g.legend(svg, 815, 76, [("ZL3b-n", g.SERIES[0]), ("IT2a-n", g.SERIES[3])])
rowh, top = 20, 100
box = (270, top, 520, rowh * 12 + 20)
x, y = g.axes(svg, *box, (LO, HI, "log"), (0, 12), "Odds of opening on the glyph", "comparison", xfmt=lambda v: f"{v:g}", yfmt=lambda v: "")
svg.line(x(1), box[1], x(1), box[1] + box[3], g.INK, 1)
print("| Glyph | Comparison | Reading | Odds | Interval |\n|---|---|---|---|---|")
for gi, (gk, gname) in enumerate(glyphs):
    svg.text(18, top + 10 + gi * 3 * rowh + rowh / 2 + 4, gname, 13, g.INK, weight="bold")
    for ci, (ck, cname) in enumerate(comps):
        row = gi * 3 + ci
        yy = top + 10 + row * rowh + rowh / 2
        svg.text(box[0] - 36, yy + 4, cname, 11, g.INK, anchor="end")
        for j, (n, color, shape) in enumerate((("ZL3b", g.SERIES[0], "circle"), ("IT2a", g.SERIES[3], "square"))):
            s = score[n][gk][ck]
            yj = yy + (j - .5) * 7
            lo = max(LO, s["lo"] or LO)
            hi = min(HI, s["hi"] or HI)
            svg.line(x(lo), yj, x(hi), yj, color, 2)
            if s["odds"]:
                g.marker(svg, shape, x(min(HI, max(LO, s["odds"]))), yj, color, f"{n} {gname} {cname} · odds {s['odds']:.2f} ({s['lo'] or 0:.2f} to {s['hi'] or 0:.2f})")
            print(f"| {gname} | {cname} | {n} | {s['odds'] or 0:.2f} | {s['lo'] or 0:.2f} to {s['hi'] or 0:.2f} |")
base = top + box[3] + 52
svg.text(18, base, "The pre-set union gate failed (4 and 5 of 20), so the call is untestable. Per-glyph gates (post hoc) passed for y and ch only.", 12, g.INK)
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t766_starts.py · seed 766"], g.host_specs(),
                    ["Ring starts rest on 209 and 212 words on 28 pages; the line-start comparison uses 10 pages. Per-glyph rows are post hoc."],
                    base + 16, "https://github.com/nmoinvaz/voynich-log")
(out / "t766.svg").write_text(svg.finish(height))
