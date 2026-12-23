"""Plot T1602's non-deciding hand 1 accuracy against its 1,000 label shuffles."""
import json
import sys
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

OUT = Path(__file__).resolve().parents[1] / "results/t1602"
BIN = 0.025


def main():
    data = json.loads((OUT / "null.json").read_text())
    null, observed = data["null"], data["observed"]
    counts = [0] * 40
    for v in null:
        counts[min(int(v / BIN + 1e-9), 39)] += 1
    lo, hi = 0.1, 0.9
    top = 50 * (max(counts) // 50 + 1)
    svg = g.Svg(760)
    svg.text(20, 29, "Non-deciding: hand 1 sections separate above every label shuffle", 17, g.INK,
             weight="bold")
    svg.text(20, 49, "Herbal A (19 pages) against Pharmaceutical (15 pages), rates of ed, eo, cth- "
             "and so, leave-one-quire-out.", 12)
    svg.text(20, 65, "The fixed rule calls this contrast undecided: Pharmaceutical spans only 2 "
             "quires.", 12)
    box = (70, 90, 590, 270)
    x, y = g.axes(svg, *box, (lo, hi), (0, top), "balanced accuracy (%)",
                  "label shuffles per 2.5-point bin (count)", lambda v: f"{100 * v:.0f}", str)
    print("bin from | bin to | shuffles")
    for i, n in enumerate(counts):
        if not n:
            continue
        a, b = i * BIN, (i + 1) * BIN
        assert lo <= a and b <= hi
        svg.add(f'<rect x="{x(a) + 1:.1f}" y="{y(n):.1f}" width="{x(b) - x(a) - 2:.1f}" '
                f'height="{y(0) - y(n):.1f}" fill="{g.SERIES[-1]}">'
                f'<title>{100 * a:.1f}-{100 * b:.1f}%: {n} shuffles</title></rect>')
        print(f"{100 * a:.1f} | {100 * b:.1f} | {n}")
    svg.line(x(0.70), box[1], x(0.70), box[1] + box[3], g.INK_SOFT, 1)
    svg.text(x(0.70) - 5, box[1] + 14, "bar 70%", 11, g.INK_SOFT, "end")
    svg.line(x(observed), box[1], x(observed), box[1] + box[3], g.SERIES[0], 3)
    g.callout(svg, x(observed), box[1] + 60, f"real labels {100 * observed:.1f}%", 14, -30)
    print(f"real labels {100 * observed:.2f}% p {data['p']:.4f}")
    g.better_hint(svg, *box, "axis", label="better")
    height = g.footnote(svg, ["scripts/t1602_score.py, seed 1602", "ZL3b-n.txt 3b"],
                        g.host_specs(),
                        ["Exploratory only. Shuffles ignore quires, so p is likely too small."],
                        box[1] + box[3] + 40, repo_url="https://github.com/nmoinvaz/voynich-log")
    body = svg.finish(height)
    ElementTree.fromstring(body)
    (OUT / "hand1_null.svg").write_text(body)


main()
