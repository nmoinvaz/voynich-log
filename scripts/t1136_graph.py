"""Draw T392's control rates, old against replay, with the pass bar. Run from the worktree root."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def rates(folder):
    out = []
    for name in ("t392.md", "t392_explore.md"):
        md = (ROOT / folder / name).read_text()
        for m in ("full", "core"):
            r = re.search(rf"^\| {m} \| (\d+)% \| (\d+)% \|", md, re.M)
            out += [int(r[1]), int(r[2])]
    return out


old, new = rates("results/t392"), rates("results/t1136/replay")
rows = [f"{text} {mode}: {rank}" for text in ("coded", "plain") for mode in ("full", "core") for rank in ("first", "top 3")]
W, x, y, w, row = 720, 150, 78, 510, 24
h = row * len(rows)
svg = dg.Svg(W)
dg.caption(svg, 16, 22, "T392 replay: languages that rank their own language first or in the top 3",
           "78 Bible languages; coded = random homophonic key (the control), plain = no key (exploratory)")
xm, _ = dg.axes(svg, x, y, w, h, (0, 100), (0, len(rows)), "languages finding themselves (%)", "test",
                xfmt=lambda v: f"{v:g}%", yfmt=lambda v: " " * 14)
print("test              T392  replay")
for i, (label, a, b) in enumerate(zip(rows, old, new)):
    gy = y + i * row
    coded = label.startswith("coded")
    svg.text(x - 8, gy + row / 2 + 4, label, size=11, fill=dg.INK, anchor="end")
    svg.add(f'<path d="{dg.bar_path(x, gy + 5, xm(b) - x, 14)}" fill="{dg.SERIES[0]}">'
            f'<title>{label}, replay: {b}%</title></path>')
    if coded:
        bar = xm(70 if label.endswith("first") else 90)
        svg.line(bar, gy + 2, bar, gy + row - 2, dg.INK, 2)
    dg.marker(svg, "diamond", xm(a), gy + 12, dg.SERIES[1], f"{label}, T392: {a}%")
    svg.text(xm(a) - 10, gy + 16, f"{b}%", size=10, fill="#ffffff", anchor="end", tabular=True)
    print(f"{label:17} {a:3}%  {b:5}%")
dg.callout(svg, xm(new[2]), y + 2 * row + 12, "under both bars", dx=110, dy=0)
dg.legend(svg, x + w, y - 10, [("replay (bar)", dg.SERIES[0]), ("T392 (diamond)", dg.SERIES[1]),
                               ("pass bar, 70% / 90% (line)", dg.INK)])
height = dg.footnote(svg, ["T392 scripts at 55396d2b", "replay at 0162cf9e"],
                     dg.host_specs(), [], y + h + 36, "github.com/nmoinvaz/voynich-log")
(ROOT / "results/t1136/t1136.svg").write_text(svg.finish(height))
