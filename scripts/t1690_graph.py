"""Graph of the T1690 score: each page's two run leans, and r against its permutation null."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_arrow, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1690"
SECTIONS = {"B": "bath (B)", "S": "stars (S)", "T": "text (T)", "C": "cosmological (C)", "P": "pharma (P)"}
SHAPES = dict(zip(SECTIONS, ("circle", "square", "diamond", "triangle", "cross")))


def load(name):
    return json.loads((OUT / name).read_text())


def main():
    score, control = load("score_IT2a.json"), load("control_IT2a.json")
    everything = score["all"]
    svg = Svg(820)
    caption(svg, 16, 22, "T1690: a page's e-run and i-run leans go together only weakly",
            f"IT2a, {everything['pages']} pages. r = {everything['r']:.3f}, p = {everything['p']:.4f}: "
            "over the .05 bar, refuted.")
    colors = dict(zip(SECTIONS, SERIES))
    legend(svg, 804, 58, [(SECTIONS[k], colors[k]) for k in SECTIONS])

    x, y, w, h = 62, 72, 340, 320
    low = min(min(p["z_e"], p["z_i"]) for p in score["pages"])
    high = max(max(p["z_e"], p["z_i"]) for p in score["pages"])
    reach = int(max(-low, high)) + 1
    xmap, ymap = axes(svg, x, y, w, h, (-reach, reach), (-reach, reach), "e-run page score (z, longer to the right)",
                      "i-run page score (z, longer upward)", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
    svg.line(x, ymap(0), x + w, ymap(0), SERIES[-1], 1)
    svg.line(xmap(0), y, xmap(0), y + h, SERIES[-1], 1)
    print("page     section  z_e     z_i")
    for row in score["pages"]:
        section = row["group"].split("/")[1]
        marker(svg, SHAPES[section], xmap(row["z_e"]), ymap(row["z_i"]), colors[section],
               f"{row['page']} ({row['group']}): e {row['z_e']:.2f}, i {row['z_i']:.2f}")
        print(f"{row['page']:<8} {section:<8} {row['z_e']:6.2f}  {row['z_i']:6.2f}")
    agreement = everything["agreement"]
    svg.text(x + 8, y + 16, f"same sign: {agreement['agree']} of {agreement['pages']} pages", size=11, fill=INK)

    hist = score["null_histogram"]
    x2, w2 = 474, 320
    top = max(hist["counts"])
    ceiling = (top // 100 + 2) * 100
    xmap2, ymap2 = axes(svg, x2, y, w2, h, (-0.4, 0.9), (0, ceiling), "Pearson r across pages",
                        "permutations (of 10,000)", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
    for n, count in enumerate(hist["counts"]):
        left = hist["low"] + n * hist["width"]
        if count:
            svg.add(f'<rect x="{xmap2(left):.1f}" y="{ymap2(count):.1f}" '
                    f'width="{max(xmap2(left + hist["width"]) - xmap2(left) - 0.5, 0.5):.1f}" '
                    f'height="{ymap2(0) - ymap2(count):.1f}" fill="{SERIES[-1]}"/>')
    svg.line(xmap2(everything["r"]), ymap2(0), xmap2(everything["r"]), ymap2(ceiling * 0.82), INK, 2)
    svg.line(xmap2(everything["null_q95"]), ymap2(0), xmap2(everything["null_q95"]), ymap2(ceiling * 0.6), SERIES[1], 2)
    for n, draw in enumerate(control["draws"]):
        marker(svg, "circle", xmap2(draw["r"]), ymap2(ceiling * (0.06 + 0.03 * (n % 4))), SERIES[6],
               f"planted copy {n}: r {draw['r']:.3f}")
    callout(svg, xmap2(everything["r"]), ymap2(ceiling * 0.82), "manuscript", dx=-22, dy=-8)
    callout(svg, xmap2(everything["null_q95"]), ymap2(ceiling * 0.6), "null 95th", dx=22, dy=-14)
    svg.text(xmap2(0.68), ymap2(ceiling * 0.22), "20 planted copies", size=11, fill=INK, anchor="middle")
    better_arrow(svg, x2 + 12, y + 30, x2 + 100, y + 30, label="more shared lean")
    height = footnote(svg, ["t1690.py at 22c81ef0", "IT2a 2a"], host_specs(), [], y + h + 48,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "score.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
