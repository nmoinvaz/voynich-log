"""Draw T750's power by raise size, from results/t750/after.json and the gate files."""
import json
from pathlib import Path

import data_graphs as G

OUT = Path(__file__).resolve().parents[1] / "results/t750"
READINGS = (("ZL", "ZL3b-n"), ("GC", "GC2a-n"))


def main():
    after = json.loads((OUT / "after.json").read_text())
    gates = {r: json.loads((OUT / f"gate_{r}.json").read_text()) for r, _ in READINGS}
    W = 900
    box = (80, 112, 780, 300)

    svg = G.Svg(W)
    svg.text(16, 26, "The gate could not see a 1.3 raise often enough", size=16, fill=G.INK, weight="bold")
    svg.text(16, 47, "Long final lines, marks exchanged among lines of like length. Synthetic copies only: "
                     "no observed ratio was computed.")
    G.legend(svg, W - 40, 80, [(label, G.SERIES[i]) for i, (_, label) in enumerate(READINGS)])
    G.marker(svg, "diamond", 86, 76, G.INK_SOFT, "The gate")
    svg.text(98, 80, "the gate itself (20 copies); circles are 200 copies, added after", size=11)
    x, y = G.axes(svg, *box, (1.0, 1.5), (0, 1), "long final lines' per-gap mark rate raised by",
                  "share of copies detected", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: f"{v:.0%}")
    svg.line(box[0], y(.8), box[0] + box[2], y(.8), G.INK_SOFT, 1.5)
    svg.text(box[0] + 8, y(.8) - 7, "needed: 16 of 20", size=11, fill=G.INK)
    G.better_hint(svg, *box, "inside", label="more power")
    for i, (reader, label) in enumerate(READINGS):
        color, points = G.SERIES[i], after[reader]["power"]
        for a, b in zip(points[1:], points[2:]):
            svg.line(x(a["raised"]), y(a["detected"]), x(b["raised"]), y(b["detected"]), color, 2)
        for p in points:
            G.marker(svg, "circle", x(p["raised"]), y(p["detected"]), color,
                     f"{label}: raise {p['raised']:.2f}, detected {p['detected']:.1%}")
            print(reader, f"{p['raised']:.2f} {p['ratio']:.3f} {p['detected']:.3f}")
        share = gates[reader]["samples"]["All"]["detected"] / 20
        G.marker(svg, "diamond", x(1.3) + (-9 if reader == "ZL" else 9), y(share), color,
                 f"{label} gate: {share:.0%} of 20 copies")
    for reader, dx, dy in (("ZL", 40, 34), ("GC", -44, -40)):
        p = next(p for p in after[reader]["power"] if p["raised"] == 1.3)
        G.callout(svg, x(1.3), y(p["detected"]), f"{dict(READINGS)[reader]} {p['detected']:.0%} at 1.3", dx=dx, dy=dy)
    height = G.footnote(svg, ["ZL3b-n, GC2a-n", "t750_length.py, t750_after.py", "seed 750"], G.host_specs(), [],
                        box[1] + box[3] + 46, repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "t750.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    main()
