"""Graph of the T1601 score: the ch/sh drift of each text against GC2a's interval."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1601"
OBSERVED, TEXT, PLANTED, PLAIN = SERIES[0], SERIES[1], SERIES[2], SERIES[-1]
COLUMNS = (("GC2a", "GC2a", "Voynich"), ("Naibbe", "Naibbe", "poured"), ("Timm", "Timm", "own lines, cut"),
           ("Timm uncut", "Timm uncut", "not deciding"), ("Timm poured", "Timm poured", "not deciding"),
           ("planted", "planted", "20 Timm copies"), ("unplanted", "unplanted", "20 Timm copies"))


def main():
    control = json.loads((OUT / "control.json").read_text())
    score = json.loads((OUT / "score.json").read_text())
    ci, gate = control["interval"]["ch"], control["pairs"]["ch"]
    svg = Svg(780)
    caption(svg, 16, 22, "T1601: neither Naibbe nor Timm's generator drifts in ch / sh",
            "Mid-line D per text. Band: GC2a's 95% interval. Line: each text's null 99th percentile.")
    legend(svg, 764, 62, [("GC2a observed", OBSERVED), ("generated text", TEXT),
                          ("planted copy", PLANTED), ("unplanted copy", PLAIN)])
    x, y, w, h = 84, 76, 664, 340
    xmap, ymap = axes(svg, x, y, w, h, (0, 7), (-0.04, 0.08), "text (ch / sh, the one pair whose control passed)",
                      "D: mid-line rightwardness, ch minus sh (line fraction)",
                      xfmt=lambda v: "", yfmt=lambda v: f"{v:+.2f}" if v else "0")
    svg.add(f'<rect x="{x:.1f}" y="{ymap(ci["high"]):.1f}" width="{w:.1f}" '
            f'height="{ymap(ci["low"]) - ymap(ci["high"]):.1f}" fill="{OBSERVED}" fill-opacity="0.14"/>')
    print("column       D        null_q99  outcome")
    for k, (key, label, note) in enumerate(COLUMNS):
        centre = k + 0.5
        svg.text(xmap(centre), y + h - 26, label, size=12, fill=INK, anchor="middle")
        svg.text(xmap(centre), y + h - 11, note, size=10, anchor="middle")
        if key in ("planted", "unplanted"):
            color = PLANTED if key == "planted" else PLAIN
            for i, draw in enumerate(gate[key]["draws"]):
                marker(svg, "circle", xmap(centre + ((i % 5) - 2) * 0.09), ymap(draw["D"]), color,
                       f"{key} copy {i}: D {draw['D']:+.4f}, {'passes' if draw['pass'] else 'does not pass'}")
            print(f"{key:<12} {gate[key]['mean_D']:+.4f}  {gate['q99']:+.4f}   "
                  f"{gate[key]['reproduces']}/20 reproduce")
            continue
        if key == "GC2a":
            d, q99, outcome = ci["D"], None, f"{ci['low']:+.4f} to {ci['high']:+.4f}"
            shape, color = "diamond", OBSERVED
        else:
            row = score["texts"][key]["ch"]
            d, q99, outcome = row["D"], row["q99"], row["outcome"]
            shape, color = "square" if note == "not deciding" else "diamond", TEXT
        if q99 is not None:
            svg.line(xmap(k + 0.15), ymap(q99), xmap(k + 0.85), ymap(q99), INK, 2)
        marker(svg, shape, xmap(centre), ymap(d), color, f"{label}: D {d:+.4f}, {outcome}")
        svg.text(xmap(centre), ymap(d) - 12, f"{d:+.3f}", size=10, fill=INK, anchor="middle", tabular=True)
        print(f"{label:<12} {d:+.4f}  {'-' if q99 is None else f'{q99:+.4f}'}   {outcome}")
    callout(svg, xmap(2.5), ymap(score["texts"]["Timm"]["ch"]["D"]), "far below the band", dx=26, dy=44)
    better_hint(svg, x, y, w, h, "right", label="ch further right")
    height = footnote(svg, ["t1601_run.py cd1069ea", "GC2a 2a", "Naibbe 0a513353", "Timm a6ede220"],
                      host_specs(), [], y + h + 34, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "score.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
