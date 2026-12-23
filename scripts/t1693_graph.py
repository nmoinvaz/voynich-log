"""Graph of the T1693 score: excess agreement of twin forms by distance, IT2a, against its permutation spread."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from data_graphs import (INK, INK_SOFT, GRID, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = ROOT / "results" / "t1693"
DISTANCES = (("1", "next word"), ("2", "two words on"), ("3", "three words on"), ("break", "across a line break"))
PAIRS = (("pooled", "all three pairs", SERIES[0], "diamond"), ("ch", "ch / sh", SERIES[1], "circle"),
         ("o", "o / qo", SERIES[2], "square"), ("t", "t / k", SERIES[3], "triangle"))


def main():
    score = json.loads((OUT / "score_IT2a.json").read_text())
    rows = {(r["distance"], r["pair"]): r for r in score["rows_not_deciding"] if r["language"] == "all"}
    commit = subprocess.check_output(["git", "-C", str(ROOT), "log", "-1", "--format=%h", "--", "scripts/t1693.py"],
                                     text=True).strip()
    svg = Svg(780)
    caption(svg, 16, 22, "T1693: agreement of a twin form with the form written before it (IT2a)",
            "Observed minus expected share of agreeing units. Bar: 95% of the permutations around zero.")
    legend(svg, 748, 58, [(label, color) for _, label, color, _ in PAIRS])
    x, y, w, h = 70, 72, 650, 320
    low, high = -8, 8
    xmap, ymap = axes(svg, x, y, w, h, (0, 4), (low, high), "distance from the first word to the second",
                      "excess agreement (points of units)", xfmt=lambda v: "", yfmt=lambda v: f"{v:+g}")
    svg.line(x, ymap(0), x + w, ymap(0), INK_SOFT, 1)
    svg.line(xmap(0.08), ymap(3), xmap(0.92), ymap(3), INK, 1)
    svg.text(xmap(0.92), ymap(3) - 5, "planted +3", size=10, anchor="end")
    print("distance  pair     units  excess  2sd     p")
    for k, (distance, label) in enumerate(DISTANCES):
        for i, (pair, name, color, shape) in enumerate(PAIRS):
            row = rows[distance, pair]
            units, excess = row["units"], 100 * row["excess_share"]
            band = 196 * row["exact_sd"] / units
            print(f"{distance:<9} {pair:<7} {units:>6}  {excess:+.2f}  {band:.2f}   {row['p']:.4f}")
            if distance == "break" and pair != "pooled":
                continue
            px = xmap(k + 0.2 + 0.2 * i)
            svg.line(px, ymap(max(low, -band)), px, ymap(min(high, band)), GRID, 9)
            marker(svg, shape, px, ymap(max(low, min(high, excess))), color,
                   f"{label}, {name}: {excess:+.2f} points, {units} units, p {row['p']:.4f}")
        svg.text(xmap(k + 0.5), y + h - 24, label, size=12, fill=INK, anchor="middle")
        svg.text(xmap(k + 0.5), y + h - 8, f"{rows[distance, 'pooled']['units']:,} units", size=10, anchor="middle",
                 tabular=True)
    exact = json.loads((OUT / "exact_IT2a.json").read_text())["exact_p"]
    for k, distance, dx, dy, note in ((0, "1", 18, 108, f"next word: exact p {exact:.3f}, bar .05"),
                                      (1, "2", 16, -84, f"two words on: p {rows['2', 'pooled']['p']:.4f}")):
        callout(svg, xmap(k + 0.2), ymap(100 * rows[distance, "pooled"]["excess_share"]), note, dx=dx, dy=dy)
    better_hint(svg, x, y, w, h, "right", label="more repeat")
    height = footnote(svg, [f"t1693.py at {commit}", "IT2a 2a"], host_specs(),
                      [], y + h + 34, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "score.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
