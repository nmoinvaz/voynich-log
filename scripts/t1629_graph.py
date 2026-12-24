"""Graph of planted ch/sh twin pair counts at T1622's table size and at T1629's."""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, esc,  # noqa: E402
                         footnote, host_specs, legend)

RESULTS = Path(__file__).resolve().parents[1] / "results"


def main():
    arms = [("40 rows (T1622)", "t1622", SERIES[-1]), ("1,600 rows (T1629)", "t1629", SERIES[0])]
    twins = {task: [r["twins"] for r in json.loads((RESULTS / task / "control.json").read_text())["planted"]]
             for _, task, _ in arms}
    observed = json.loads((RESULTS / "t1629" / "cause.json").read_text())["currier_b"]["twins"]
    counts = {task: Counter(values) for task, values in twins.items()}
    top = max(max(c.values()) for c in counts.values())

    svg = Svg(780)
    caption(svg, 16, 22, "A 40 times larger table adds few twin pairs",
            "ch/sh twin pairs in each of 20 planted reset texts, 13 columns. The control needs 5 or more in 18 of 20.")
    legend(svg, 694, 62, [(label, color) for label, _, color in arms])
    x, y, w, h = 84, 76, 596, 320
    xmap, ymap = axes(svg, x, y, w, h, (0, 12), (0, top + 2),
                      "ch / sh twin pairs in one generated text", "tables (of 20)",
                      xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
    wide = 16
    print("twin pairs  40 rows  1600 rows")
    for n in range(1, 12):
        print(f"{n:<11} {counts['t1622'][n]:<8} {counts['t1629'][n]}")
        for k, (label, task, color) in enumerate(arms):
            v = counts[task][n]
            if not v:
                continue
            left = xmap(n) - wide - 1 + k * (wide + 2)
            tip = f"{label}: {v} tables with {n} twin pairs"
            svg.add(f'<rect x="{left:.1f}" y="{ymap(v):.1f}" width="{wide}" height="{ymap(0) - ymap(v):.1f}" '
                    f'fill="{color}"><title>{esc(tip)}</title></rect>')
    svg.line(xmap(4.5), y, xmap(4.5), y + h, INK, 2)
    svg.text(xmap(4.5) + 6, y + 14, "5 pairs needed", size=11, fill=INK)
    enough = sum(v >= 5 for v in twins["t1629"])
    callout(svg, xmap(5) + wide / 2, ymap(counts["t1629"][5]), f"only {enough} of 20 reach 5 (bar 18)", dx=60, dy=-30)
    svg.line(xmap(observed), ymap(0), xmap(observed), ymap(2), INK, 2)
    svg.text(xmap(observed), ymap(2) - 6, f"Currier B itself: {observed}", size=11, fill=INK, anchor="middle")
    better_hint(svg, x, y, w, h, "axis", label="more")
    height = footnote(svg, ["t1622.py at b106fb9d", "t1629.py at 69ba7f67", "GC2a 2a, Currier B"], host_specs(), [],
                      y + h + 46, "https://github.com/nmoinvaz/voynich-log")
    (RESULTS / "t1629" / "control.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
