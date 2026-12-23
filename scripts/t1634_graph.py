"""Graph of the T1634 control: each copy's difference (versos minus rectos) and interval."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK_SOFT, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1634"
ARMS = (("planted", "planted .02 rectos, .05 versos", SERIES[0]), ("equal", "planted .035 both sides", SERIES[-1]))


def main():
    control = json.loads((OUT / "control.json").read_text())
    svg = Svg(780)
    found, clear = control["planted"]["excludes"], control["equal"]["includes"]
    caption(svg, 16, 22, f"T1634: control-failed, a .03 side difference is found in {found} of 20 copies",
            f"GC2a shuffled copies with 95% page bootstrap intervals. Bar 18 in each arm; equal drift met it "
            f"with {clear}. Real text not scored.")
    legend(svg, 764, 62, [(label, color) for _, label, color in ARMS])
    x, y, w, h = 84, 76, 672, 340
    xmap, ymap = axes(svg, x, y, w, h, (0, 42), (-0.04, 0.08), "copy (20 per arm)",
                      "D on versos minus D on rectos (line fraction)",
                      xfmt=lambda v: "", yfmt=lambda v: f"{v:+.2f}" if abs(v) > 1e-9 else "0")
    svg.line(x, ymap(0), x + w, ymap(0), INK_SOFT)
    missed = []
    print("arm      copy  difference  low      high     includes_0")
    for a, (arm, _, color) in enumerate(ARMS):
        for i, draw in enumerate(control[arm]["draws"]):
            px = xmap(1 + i + 20 * a + a)
            includes = draw["low"] <= 0 <= draw["high"]
            svg.line(px, ymap(draw["low"]), px, ymap(draw["high"]), color, 2)
            marker(svg, "circle", px, ymap(draw["diff"]), color,
                   f"{arm} copy {i}: {draw['diff']:+.4f} ({draw['low']:+.4f} to {draw['high']:+.4f})")
            if arm == "planted" and includes:
                missed.append((px, ymap(draw["diff"])))
            print(f"{arm:<8} {i:<5} {draw['diff']:+.4f}     {draw['low']:+.4f}  {draw['high']:+.4f}  "
                  f"{'yes' if includes else 'no'}")
    for px, py in missed:
        svg.add(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="10" fill="none" stroke="{INK_SOFT}" stroke-width="1.5"/>')
    if missed:
        callout(svg, *missed[0], f"ringed: {len(missed)} planted copies whose interval includes 0", dx=20, dy=130)
    better_hint(svg, x, y, w, h, "inside", label="versos drift more")
    height = footnote(svg, ["t1634.py at 4e5bf7e4", "GC2a 2a"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "control.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
