"""Graph of the T1624 score: D with and without the previous ending held, per pair and file."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1624"
PAIRS = (("ch", "ch / sh"), ("o", "o / qo"), ("t", "t / k"))
HELD, MERGED = SERIES[0], SERIES[1]


def main():
    score = json.loads((OUT / "score.json").read_text())
    values = [r[k] for f in ("IT2a", "GC2a") for r in score[f]["pairs"].values()
              for k in ("D_stratified", "D_unstratified", "q99")]
    top = max(values) * 1.25
    low = min(0, min(values) * 1.25)
    svg = Svg(780)
    caption(svg, 16, 22, f"T1624: holding the previous word's last glyph, verdict {score['verdict']}",
            "D per twin pair on the same tokens. Black line: 99th percentile of the null with endings held.")
    legend(svg, 700, 62, [("previous ending held", HELD), ("endings merged", MERGED)])
    x, y, w, h = 84, 76, 614, 340
    xmap, ymap = axes(svg, x, y, w, h, (0, 3), (low, top), "glyph pair (A form / B form), by transcription",
                      "D: mid-line rightwardness, A minus B (line fraction)",
                      xfmt=lambda v: "", yfmt=lambda v: f"{v:+.2f}" if v else "0")
    print("file  pair      stratified  unstratified  share   p       q99")
    for k, (key, label) in enumerate(PAIRS):
        for name, centre in (("IT2a", k + 0.3), ("GC2a", k + 0.72)):
            row = score[name]["pairs"].get(key)
            svg.text(xmap(centre), y + h - 8, name, size=10, anchor="middle")
            if row is None:
                svg.text(xmap(centre), ymap(0) - 40, "control failed", size=10, anchor="middle")
                continue
            q99 = ymap(row["q99"])
            svg.line(xmap(centre - 0.14), q99, xmap(centre + 0.14), q99, INK, 2)
            marker(svg, "square", xmap(centre + 0.06), ymap(row["D_unstratified"]), MERGED,
                   f"{label} {name} endings merged: D {row['D_unstratified']:+.4f}")
            marker(svg, "circle", xmap(centre - 0.06), ymap(row["D_stratified"]), HELD,
                   f"{label} {name} ending held: D {row['D_stratified']:+.4f}, p {row['p']:.4f}")
            share = "-" if row["share"] is None else f"{100 * row['share']:.0f}%"
            svg.text(xmap(centre), ymap(max(row["D_stratified"], row["D_unstratified"], row["q99"])) - 14,
                     f"{share} kept", size=11, fill=INK, anchor="middle", tabular=True)
            print(f"{name}  {label:<9} {row['D_stratified']:+.4f}     {row['D_unstratified']:+.4f}       "
                  f"{share:<6}  {row['p']:.4f}  {row['q99']:+.4f}")
        svg.text(xmap(k + 0.5), y + h - 24, label, size=12, fill=INK, anchor="middle")
    shares = {k: r["share"] for k, r in score["IT2a"]["pairs"].items() if r["share"] is not None}
    if shares:
        low_key = min(shares, key=shares.get)
        k = [p[0] for p in PAIRS].index(low_key)
        row = score["IT2a"]["pairs"][low_key]
        callout(svg, xmap(k + 0.24), ymap(row["D_stratified"]), "holding the ending changes little", dx=18, dy=62)
    better_hint(svg, x, y, w, h, "right", label="A further right")
    height = footnote(svg, ["t1624.py at e4122b80, seed 1624, 10,000 permutations", "IT2a 2a, GC2a 2a"], host_specs(), [],
                      y + h + 34, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "score.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
