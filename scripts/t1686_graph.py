"""Graph of the T1686 score: page run-length lean against words per full line."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, INK_SOFT, SERIES, SHAPES, Svg, axes, better_hint, callout,  # noqa: E402
                         caption, footnote, host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1686"
SECTIONS = (("B", "bath section"), ("S", "recipe section"), ("H", "herbal"), ("T", "text pages"),
            ("C", "cosmological"))
READINGS = (("pooled", "run-length score (deciding)"), ("e", "e runs only"), ("i", "i runs only"),
            ("t1663", "T1663 glyph-pair score"))


def main():
    score = json.loads((OUT / "score_IT2a.json").read_text())
    points = [p for p in score["points"] if p["language"] == "B"]
    if len(points) != score["pooled"]["pages"] or {p["section"] for p in points} - {s for s, _ in SECTIONS}:
        raise ValueError("points do not match the scored pages")
    color = dict(zip([s for s, _ in SECTIONS], SERIES[:4] + SERIES[-1:]))
    shape = dict(zip([s for s, _ in SECTIONS], SHAPES))
    svg = Svg(780)
    caption(svg, 16, 22, "T1686: run-length lean and page size go together only as far as sections do",
            f"IT2a, {len(points)} Currier B pages. Spearman rho {score['pooled']['rho']:.3f}, "
            f"two-sided p {score['pooled']['p']:.2f} with page size permuted within section.")
    legend(svg, 748, 58, [(name, color[s]) for s, name in SECTIONS])
    x, y, w, h = 70, 70, 660, 320
    xmap, ymap = axes(svg, x, y, w, h, (6, 13), (-6, 6), "page size (mean words per full line)",
                      "run-length score (z, above 0 = longer runs)", xfmt=lambda v: f"{v:g}",
                      yfmt=lambda v: f"{v:g}")
    svg.line(x, ymap(0), x + w, ymap(0), INK_SOFT, 1)
    print("page     section  words_per_line  score")
    for p in points:
        marker(svg, shape[p["section"]], xmap(p["words_per_line"]), ymap(p["score"]), color[p["section"]],
               f"{p['page']}: {p['words_per_line']:.2f} words per line, score {p['score']:+.2f}")
        print(f"{p['page']:<8} {p['section']:<8} {p['words_per_line']:>6.2f}          {p['score']:+.2f}")
    low = min((p for p in points if p["section"] == "B"), key=lambda p: p["score"])
    callout(svg, xmap(low["words_per_line"]), ymap(low["score"]), "bath: short lines, short runs", dx=56, dy=-4)
    low = min((p for p in points if p["section"] == "S"), key=lambda p: p["score"])
    callout(svg, xmap(low["words_per_line"]), ymap(low["score"]), "long lines, runs just as short", dx=-70, dy=-4)
    better_hint(svg, x, y, w, h, "right", label="longer runs")

    top = y + h + 76
    caption(svg, 16, top, "Observed rho against what section alone gives",
            "Line: 95% of 10,000 within-section permutations, tick at their mean. Dot: the observed rho.")
    px, py, pw, row = 220, top + 34, 510, 30
    ph = row * len(READINGS)
    xmap, _ = axes(svg, px, py, pw, ph, (0, 0.7), (0, len(READINGS)), "Spearman rho, pooled", "reading",
                   xfmt=lambda v: f"{v:g}", yfmt=lambda v: "")
    print("\nreading  rho    null_2.5  null_mean  null_97.5  p")
    for k, (key, label) in enumerate(READINGS):
        got = (score["pooled"] if key == "pooled" else score["t1663_not_deciding"]["pooled"] if key == "t1663"
               else score["classes_not_deciding"][key]["pooled"])
        cy = py + row * k + row / 2
        tone = SERIES[0] if key == "pooled" else SERIES[-1]
        svg.line(xmap(got["null_rho_2.5"]), cy, xmap(got["null_rho_97.5"]), cy, tone, 4)
        svg.line(xmap(got["null_mean_rho"]), cy - 7, xmap(got["null_mean_rho"]), cy + 7, INK, 2)
        marker(svg, "circle", xmap(got["rho"]), cy, tone, f"{label}: rho {got['rho']:.3f}, p {got['p']:.3f}")
        svg.text(px - 46, cy + 4, label, size=11, fill=INK, anchor="end")
        print(f"{key:<8} {got['rho']:.3f}  {got['null_rho_2.5']:.3f}     {got['null_mean_rho']:.3f}      "
              f"{got['null_rho_97.5']:.3f}      {got['p']:.3f}")
    height = footnote(svg, ["t1686.py at be1c9e51", "IVTFF IT2a-n"], host_specs(), [], py + ph + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "score.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
