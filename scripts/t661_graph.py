"""Plot observed triple counts beside the pair-conditioned mean and spread."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t661"
text = (root / "tables.md").read_text()


def rows(heading):
    section = text.split("## " + heading)[1].split("##")[0]
    data = {}
    for line in [s for s in section.splitlines() if s.startswith("|")][2:]:
        if line.startswith("|"):
            name, *values = [s.strip() for s in line.split("|")[1:-1]]
            data[name] = values
    if set(data) != {"ZL3b", "IT2a", "GC2a"}:
        raise ValueError("missing reading")
    return data


ref = rows("Two independent streams")
observed = rows("Run counts")
svg = g.Svg(824)
svg.text(18, 27, "Three-line runs are close to the count expected from adjacent pairs", 17, g.INK, weight="bold")
svg.text(18, 49, "Each gray line spans one standard deviation on either side of the exact mean for that reading.")
g.legend(svg, 793, 75, [("Observed", g.SERIES[0]), ("Expected", g.SERIES[-1])])
box = (100, 88, 602, 201)
x, y = g.axes(svg, *box, (94, 106), (0.5, 3.5), "Three-line runs (count)", "Reading",
              xfmt=lambda n: f"{n:g}", yfmt=lambda n: " "*8)
g.better_hint(svg, *box, "axis", label="more runs")
print("| Reading | Observed | Expected | Null SD |\n|---|---:|---:|---:|")
for i, (name, vals) in enumerate(ref.items()):
    mu, sd = map(float, vals[4:6])
    count = int(observed[name][0])
    cy = y(3-i)
    svg.text(91, cy+4, name, 12, g.INK, "end")
    svg.line(x(mu-sd), cy, x(mu+sd), cy, g.SERIES[-1], 2)
    for n in (mu-sd, mu+sd):
        svg.line(x(n), cy-5, x(n), cy+5, g.SERIES[-1], 2)
    for n, color, offset in ((count, g.SERIES[0], -14), (mu, g.SERIES[-1], 21)):
        g.marker(svg, "circle", x(n), cy, color, f"{name} · {n}")
        if i == 0 and n == count:
            g.callout(svg, x(n), cy, str(n), dx=-32, dy=-18)
        else:
            svg.text(x(n), cy+offset, str(n), 12, g.INK, "middle", tabular=True)
    print(f"| {name} | {count} | {mu} | {sd} |")
h = g.footnote(svg, ["ZL3b, IT2a and GC2a", "t661_runs.py and t661_mass.py"], g.host_specs(),
               ["All readings cover the same manuscript."], 342, "https://github.com/nmoinvaz/voynich-log")
(root / "t661.svg").write_text(svg.finish(h))
