"""Graph of the T1607 score: observed D in GC2a against its control copies and each pair's null."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1607"
PAIRS = (("ch", "ch / sh"), ("o", "o / qo"), ("t", "t / k"))
OBSERVED, ZL, PLANTED, PLAIN = SERIES[0], SERIES[1], SERIES[2], SERIES[-1]


def main():
    control = json.loads((OUT / "control.json").read_text())
    score = json.loads((OUT / "score.json").read_text())
    svg = Svg(780)
    caption(svg, 16, 22, "T1607: all three glyph drifts hold mid-line in GC2a",
            "Observed D, 20 planted and 20 unplanted within-line shuffled copies, and the null's 99th percentile (line).")
    legend(svg, 700, 62, [("GC2a observed", OBSERVED), ("ZL3b observed (exploratory)", ZL),
                          ("planted copy", PLANTED), ("unplanted copy", PLAIN)])
    x, y, w, h = 84, 76, 614, 340
    xmap, ymap = axes(svg, x, y, w, h, (0, 3), (-0.04, 0.07), "glyph pair (A form / B form)",
                      "D: mid-line rightwardness, A minus B (line fraction)",
                      xfmt=lambda v: "", yfmt=lambda v: f"{v:+.2f}" if v else "0")
    print("pair      null_q99  gc2a_D    zl3b_D    planted  unplanted  twins")
    for k, (key, label) in enumerate(PAIRS):
        row, seen, zl = control[key], score["GC2a"]["all"][key], score["ZL3b"]["all"][key]
        for arm, centre, color in (("unplanted", k + 0.18, PLAIN), ("planted", k + 0.45, PLANTED)):
            for i, draw in enumerate(row[arm]["draws"]):
                marker(svg, "circle", xmap(centre + ((i % 5) - 2) * 0.035), ymap(draw["D"]), color,
                       f"{label} {arm} copy {i}: D {draw['D']:+.4f}, {'passes' if draw['pass'] else 'does not pass'}")
        q99 = ymap(seen["q99"])
        svg.line(xmap(k + 0.08), q99, xmap(k + 0.90), q99, INK, 2)
        marker(svg, "diamond", xmap(k + 0.68), ymap(seen["D"]), OBSERVED,
               f"{label} GC2a observed D {seen['D']:+.4f}, {seen['ahead']}/{seen['pairs']} twin pairs")
        marker(svg, "diamond", xmap(k + 0.82), ymap(zl["D"]), ZL,
               f"{label} ZL3b observed D {zl['D']:+.4f}, {zl['ahead']}/{zl['pairs']} twin pairs")
        svg.text(xmap(k + 0.5), y + h - 26, label, size=12, fill=INK, anchor="middle")
        svg.text(xmap(k + 0.5), y + h - 10,
                 f"GC2a {seen['D']:+.3f}, {seen['ahead']}/{seen['pairs']} twins ahead",
                 size=10, anchor="middle", tabular=True)
        print(f"{label:<9} {seen['q99']:+.4f}   {seen['D']:+.4f}   {zl['D']:+.4f}   "
              f"{row['planted']['passes']}/20    {row['unplanted']['passes']}/20       "
              f"{seen['ahead']}/{seen['pairs']}")
    o = score["GC2a"]["all"]["o"]
    callout(svg, xmap(1.68), ymap(o["D"]), "closest to its null 99th percentile", dx=8, dy=-92)
    better_hint(svg, x, y, w, h, "right", label="A further right")
    height = footnote(svg, ["t1607.py at 2427e19f", "GC2a 2a, ZL3b 3b"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "score.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
