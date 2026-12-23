"""Draw the letters read by each T470 solve against the replay. Run from anywhere after t1149_run.sh."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RUNS = [("long signs, 8 x 4M", "gate_4m8.jsonl"), ("long signs, 32 x 16M", "gate_16m32.jsonl"),
        ("letters only, 8 x 4M", "exploratory_plain_4m8/gate_4m8.jsonl"),
        ("letters only, 32 x 16M", "exploratory_plain_16m32/gate_16m32.jsonl")]


def read(folder, name):
    rows = (json.loads(line) for line in (ROOT / folder / name).read_text().splitlines())
    return {r["lang"]: 100 * r["acc"] for r in rows}


bars = []
for label, name in RUNS:
    old, new = read("results/t470", name), read("results/t1149/replay", name)
    bars += [(f"{label}, {lg}", old[lg], new[lg]) for lg in ("Latin", "Italian")]

W, x, y, w, row = 760, 200, 78, 470, 24
h = row * len(bars)
svg = dg.Svg(W)
dg.caption(svg, 16, 22, "T470 replay: letters read on the positive control",
           "Every solve of the replay lands on T470's value; long signs stay far under the 60% bar")
xm, _ = dg.axes(svg, x, y, w, h, (0, 100), (0, len(bars)), "letters read (%)", "solve",
                xfmt=lambda v: f"{v:g}%", yfmt=lambda v: " " * 26)
limit = xm(60)
svg.line(limit, y, limit, y + h, dg.INK_SOFT, 1.5)
svg.text(limit, y - 6, "60% bar", size=10, anchor="middle")
print(f"{'run':32} {'T470':>7} {'replay':>7}")
for i, (label, a, b) in enumerate(bars):
    gy = y + i * row
    svg.text(x - 8, gy + row / 2 + 4, label, size=11, fill=dg.INK, anchor="end")
    svg.add(f'<path d="{dg.bar_path(x, gy + 6, xm(b) - x, 12)}" fill="{dg.SERIES[0]}">'
            f'<title>{label}, replay: {b:.1f}%</title></path>')
    dg.marker(svg, "diamond", xm(a), gy + 12, dg.SERIES[1], f"{label}, T470: {a:.1f}%")
    tx = xm(b) + 10
    if tx < limit + 4 and tx + 36 > limit:
        tx = limit + 5
    if b < 99 and i != 1:
        svg.text(tx, gy + 16, f"{b:.1f}%", size=10, tabular=True)
    print(f"{label:32} {a:6.1f}% {b:6.1f}%")
dg.callout(svg, xm(bars[-1][2]), y + (len(bars) - 1) * row + 12, "Italian letters only: 100%", dx=-40, dy=-30)
dg.callout(svg, xm(bars[1][2]), y + row + 12, "best long-sign solve: 17.3%", dx=230, dy=50)
dg.better_hint(svg, x, y, w, h, "axis")
dg.legend(svg, x + w, y - 24, [("replay (bar)", dg.SERIES[0]), ("T470 (diamond)", dg.SERIES[1])])
height = dg.footnote(svg, ["scripts/t470_long_signs.py on origin/main d7c8d698, solver at 73d38a1c"], dg.host_specs(), [],
                     y + h + 36, "github.com/nmoinvaz/voynich-log")
(ROOT / "results/t1149/t1149.svg").write_text(svg.finish(height))
