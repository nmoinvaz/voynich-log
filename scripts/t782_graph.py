"""T782: shared-word share of same-plant herbal page pairs minus the matched null mean, with the null's 95% range."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t782"
names = ("ZL3b", "IT2a")
score = {n: json.loads((out / f"score_{n}.json").read_text()) for n in names}
gate = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in names}
rows = []
for n in names:
    rows.append((f"{n} all pairs" + ("" if gate[n]["testable"] else " (gate failed)"), score[n]["tokens"]["all"], True))
for n in names:
    rows.append((f"{n} 30 commonest words dropped (post hoc)", score[n]["content"]["all"], False))
for gname, b in score["ZL3b"]["tokens"]["groups"].items():
    rows.append((f"ZL3b {gname} ({b['pairs']} pairs, post hoc)", b, False))
LO, HI = -0.20, 0.16
svg = g.Svg(855)
svg.text(18, 26, "Same-plant herbal pages: shared words above matched pages of other plants", 18, g.INK, weight="bold")
svg.text(18, 50, "Shared tokens over the shorter page, observed minus null mean; bar is the null's 95% range around its mean.")
g.legend(svg, 835, 76, [("Observed", g.SERIES[0]), ("Null 95% range", g.SERIES[9])])
rowh, top = 26, 100
box = (330, top, 440, rowh * len(rows) + 20)
x, y = g.axes(svg, *box, (LO, HI), (0, len(rows)), "excess shared share over null mean", "reading, set", xfmt=lambda v: f"{v:+.2f}", yfmt=lambda v: "")
svg.line(x(0), box[1], x(0), box[1] + box[3], g.INK, 1)
print("| Set | Pairs | Excess | Null 95% range | p |\n|---|---:|---:|---|---:|")
for i, (lab, r, main) in enumerate(rows):
    yy = top + 10 + i * rowh + rowh / 2
    m = r["null_mean"]
    svg.text(box[0] - 40, yy + 4, lab, 11, g.INK, anchor="end", weight="bold" if main else "normal")
    svg.line(x(r["lo"] - m), yy, x(r["hi"] - m), yy, g.SERIES[9], 6)
    g.marker(svg, "circle", x(r["obs"] - m), yy, g.SERIES[0], f"{lab} · excess {r['obs'] - m:+.4f}, p {r['p']:.4f}")
    print(f"| {lab} | {r['pairs']} | {r['obs'] - m:+.4f} | {r['lo'] - m:+.4f} to {r['hi'] - m:+.4f} | {r['p']:.4f} |")
base = top + box[3] + 52
svg.text(18, base, "ZL3b p .043 against the .0125 bar; IT2a p .025 but its gate failed. Arum carries most of the excess.", 12, g.INK)
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t782_plant.py · seed 782 · 10,000 null draws"], g.host_specs(),
                    ["Exploratory. 9 groups, 14 pairs. The IT2a gate called 4 of 20 random sets (limit 2)."],
                    base + 16, "https://github.com/nmoinvaz/voynich-log")
(out / "t782.svg").write_text(svg.finish(height))
