"""Graph of the pooled D of GC2a, each class's D and the planted copies against the shuffle null.

Usage: t1653_graph.py
"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, caption, footnote, host_specs,  # noqa: E402
                         legend, marker)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "t1653"
OBSERVED, PLANTED, NULL = SERIES[1], SERIES[0], SERIES[9]
WIDTH = 0.002  # bin of the stored null counts


def main():
    control = json.loads((OUT / "control.json").read_text())
    score = json.loads((OUT / "score.json").read_text())
    rows = score["GC2a"]["all"]
    pooled = rows["pooled"]
    commit = subprocess.check_output(["git", "-C", str(ROOT), "log", "-1", "--format=%h", "--", "scripts/t1653.py"],
                                     text=True).strip()
    counts = {int(k): n for k, n in pooled["null_counts"].items()}
    svg = Svg(880)
    caption(svg, 16, 22, f"T1653: pooled e-run and i-run drift, GC2a: {score['verdict']}",
            f"D = longer minus shorter rightwardness within 21 twins. Pooled D {pooled['D']:+.4f}, "
            f"two-sided p {pooled['p']:.4f}.")
    legend(svg, 846, 62, [("observed", OBSERVED), ("planted +.035", PLANTED), ("shuffle null", NULL)])
    x, y, w, h = 90, 82, 690, 210
    top = max(counts.values()) * 1.15
    xmap, ymap = axes(svg, x, y, w, h, (-0.04, 0.06), (0, top), "D (line widths)", "shuffles per .002 bin",
                      xfmt=lambda v: f"{v:+.2f}" if v else "0", yfmt=lambda v: f"{v:.0f}")
    for k, n in sorted(counts.items()):
        lo, hi = xmap(k * WIDTH), xmap((k + 1) * WIDTH)
        svg.add(f'<rect x="{lo:.1f}" y="{ymap(n):.1f}" width="{hi - lo - 1:.1f}" height="{y + h - ymap(n):.1f}" '
                f'fill="{NULL}" fill-opacity="0.45"><title>{k * WIDTH:+.3f} to {(k + 1) * WIDTH:+.3f}: {n}</title>'
                '</rect>')
    for k, copy in enumerate(control["copies"]):
        marker(svg, "diamond" if copy["pass"] else "cross", xmap(copy["D"]), y + 24 + 11 * (k % 4), PLANTED,
               f"planted copy {k}: D {copy['D']:+.4f}, p {copy['p']:.4f}")
    svg.text(xmap(control["mean_D"]), y + 14, f"{control['passes']} of {len(control['copies'])} planted copies pass",
             size=11, fill=INK, anchor="middle")
    marks = (("pooled", "circle", 100), ("e", "square", 134), ("i", "triangle", 168))
    print("class    D        p")
    for g, shape, drop in marks:
        row = rows[g]
        px, py = xmap(row["D"]), y + drop
        svg.line(px, py, px, y + h, OBSERVED, 2 if g == "pooled" else 1)
        marker(svg, shape, px, py, OBSERVED, f"observed {g}: D {row['D']:+.4f}, p {row['p']:.4f}")
        name = "pooled" if g == "pooled" else f"{g} runs alone"
        side = -1 if g == "e" else 1  # the e label would cross the pooled stem on the right
        svg.text(px + 12 * side, py + 4, f"{name} {row['D']:+.4f}", size=11, fill=INK, anchor="end" if side < 0 else "start",
                 weight="bold" if g == "pooled" else "normal")
        print(f"{g:<8} {row['D']:+.4f}  {row['p']:.4f}")
    better_hint(svg, x, y, w, h, "axis", label="longer later")
    height = footnote(svg, [f"t1653.py at {commit}", "GC2a 2a"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "score.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
