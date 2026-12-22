"""Show panel outcomes and paired changes in the ending-link statistic."""
from pathlib import Path
import sys
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g
from t757_edits import ROOT, verify


def table(filename, heading):
    rows = (ROOT / filename).read_text().split("## "+heading+"\n\n")[1].split("\n\n")[0]
    return [[v.strip() for v in row.split("|")[1:-1]] for row in rows.splitlines()[2:]]


counts = table("panel.md", "Verdicts")
panel = table("panel.md", "All scored rows")
paired = table("ending.md", "Matched page deletions")
verify(len(counts) == 3 and len(panel) == 44 and len(paired) == 6, "missing graph input")
svg = g.Svg(986)
svg.text(18, 30, "Which findings survive joining doubtful ZL spaces?", 19, g.INK, weight="bold")
svg.text(18, 53, "Each bar covers all 44 scored rows. Full joins every comma. Shared joins only those also marked in GC on T744 lines.")
colors = [g.SERIES[i] for i in (0, 3, 7, -1)]
for i, label in enumerate(("Replicate", "Weaker", "Contradict", "Untestable")):
    x = 548+106*i
    svg.line(x, 81, x+12, 81, colors[i], 11)
    svg.text(x+17, 85, label, 11, g.INK)
for i, (name, testable, *details) in enumerate(counts):
    groups = list(map(int, details[:4]))
    verify(sum(groups) == len(panel), "outcome coverage")
    y = 108+33*i
    svg.text(18, y+4, name.capitalize(), 12, g.INK, weight="bold")
    x = 120
    for j, (count, color) in enumerate(zip(groups, colors)):
        if count:
            svg.line(x, y, x+count*8.9, y, color, 17)
            x += count*8.9
        svg.text(594+106*j, y+4, str(count), 13, g.INK, "middle", "bold", tabular=True)
svg.line(18, 200, 965, 200, g.GRID)
svg.text(18, 226, "Rows with a different call from the original", 15, g.INK, weight="bold")
for x, text in ((18, "Row"), (76, "Claim"), (614, "Full"), (795, "Shared")):
    svg.text(x, 251, text, 12, g.INK_SOFT, weight="bold")
top = 273
for row, label, _, _, full, _, shared, flag in panel:
    if full == shared == "replicates":
        continue
    svg.text(18, top, row, 12, g.INK, weight="bold")
    label = label.replace(chr(96), "")
    svg.text(76, top, label, 11 if len(label) > 65 else 12, g.INK)
    for x, verdict in ((614, full), (795, shared)):
        index = ("replicates", "weaker", "contradicts", "not testable").index(verdict.split(",")[0])
        svg.line(x, top-4, x+9, top-4, colors[index], 9)
        svg.text(x+16, top, verdict, 12, g.INK)
    top += 24
svg.line(18, top, 965, top, g.GRID)
svg.text(18, top+26, "Row 7b · paired change in the ending ratio", 15, g.INK, weight="bold")
svg.text(18, top+47, "Points show joined minus original means across ten seeds. Each bar extends one paired jackknife standard error on either side.")
rows = [(section, name, float(change), float(se)) for section, name, *_, change, se, distance in paired
        if name != "original"]
bound = max(abs(v)+se for _, _, v, se in rows)*1.1


def x(value):
    return 461+285*value/bound


for i in (-2, -1, 0, 1, 2):
    t = bound*i/2
    svg.line(x(t), top+69, x(t), top+184, g.GRID if i else g.INK_SOFT)
    svg.text(x(t), top+204, f"{t:+.3f}" if t else "0", 11, g.INK, "middle")
for j, (sec, variant, v, se) in enumerate(rows):
    y = top+82+j*30
    color = g.SERIES[j % 2]
    svg.text(18, y+4, sec+" · "+variant, 12, g.INK, weight="bold")
    svg.line(x(v-se), y, x(v+se), y, color, 2)
    for value in (v-se, v+se):
        svg.line(x(value), y-4, x(value), y+4, color, 2)
    g.marker(svg, "circle", x(v), y, color, f"{v:+.6f}")
    svg.text(792, y+4, f"{v:+.4f} ± {se:.4f}", 12, g.INK, tabular=True)
height = g.footnote(svg, ["T646 row rules", "T734 paired SE", "T757 ZL3b-n"], None,
                    ["Controls can fail after joining. A failed control cannot establish an opposite effect."],
                    top+222, "https://github.com/nmoinvaz/voynich-log")
text = svg.finish(height)
verify(len(ElementTree.fromstring(text).findall(".//{*}circle")) == 4, "ending graph")
(ROOT / "t757.svg").write_text(text)
