"""Graph of the control: D of each class's planted and unplanted copies against its shuffle null.

Usage: t1639_graph.py
"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "t1639"
PLANTED, UNPLANTED, NULL = SERIES[0], SERIES[1], SERIES[9]


def main():
    control = json.loads((OUT / "control.json").read_text())
    commit = subprocess.check_output(["git", "-C", str(ROOT), "log", "-1", "--format=%h", "--", "scripts/t1639.py"],
                                     text=True).strip()
    svg = Svg(880)
    caption(svg, 16, 22, "T1639: the control fails, so neither run length is scored (GC2a)",
            "D = longer minus shorter rightwardness, 20 copies per arm. Diamonds pass two-sided p .005; crosses fail.")
    legend(svg, 846, 62, [("planted +.03", PLANTED), ("unplanted", UNPLANTED), ("null 0.5% to 99.5%", NULL)])
    x, y, w, h = 130, 82, 650, 200
    xmap, _ = axes(svg, x, y, w, h, (-0.04, 0.07), (0, 4), "D (line widths)", "class and arm",
                   xfmt=lambda v: f"{v:+.2f}" if v else "0", yfmt=lambda v: "")
    print("class  arm        passes  mean_D   min_D    max_D")
    for i, (g, row) in enumerate(control["classes"].items()):
        top = y + i * h / 2
        x0, x1 = xmap(row["null_q005"]), xmap(row["null_q995"])
        svg.add(f'<rect x="{x0:.1f}" y="{top + 6:.1f}" width="{x1 - x0:.1f}" height="{h / 2 - 12:.1f}" '
                f'fill="{NULL}" fill-opacity="0.18"><title>{g} null 0.5% to 99.5%: {row["null_q005"]:+.4f} to '
                f'{row["null_q995"]:+.4f}</title></rect>')
        for a, (arm, color) in enumerate((("planted", PLANTED), ("unplanted", UNPLANTED))):
            base = top + 28 + a * 46
            svg.text(x - 8, base + 4, f"{g} runs, {arm}", size=11, fill=INK, anchor="end")
            for k, draw in enumerate(row[arm]["draws"]):
                marker(svg, "diamond" if draw["pass"] else "cross", xmap(draw["D"]), base + 7 * (k % 3 - 1), color,
                       f"{g} {arm} copy {k}: D {draw['D']:+.4f}, p {draw['p']:.4f}")
            ds = [d["D"] for d in row[arm]["draws"]]
            svg.text(x + w - 4, base + 4, f"{row[arm]['passes']} of {len(ds)} pass", size=11, fill=INK, anchor="end",
                     weight="bold" if arm == "planted" else "normal")
            print(f"{g:<6} {arm:<10} {row[arm]['passes']:>6}  {row[arm]['mean_D']:+.4f}  {min(ds):+.4f}  "
                  f"{max(ds):+.4f}")
    svg.line(xmap(0.03), y, xmap(0.03), y + h, PLANTED, 1)
    svg.text(xmap(0.03) + 4, y + 12, "planted +.03", size=10, fill=INK)
    better_hint(svg, x, y, w, h, "axis", label="longer later")
    height = footnote(svg, [f"t1639.py at {commit}", "GC2a 2a"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "control.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
