"""The pooled GC2a ratio against its permutation null and the planted draws. Usage: t1632_graph.py"""
import json
from pathlib import Path

import data_graphs as g

OUT = Path(__file__).resolve().parent.parent / "results/t1632"
BIN, LO, HI = .04, .80, 3.20


def shares(pairs):
    """{bin index: percent} from (value, count) pairs."""
    out, total = {}, sum(n for _, n in pairs)
    for value, n in pairs:
        i = int((value - LO) / BIN + 1e-6)
        out[i] = out.get(i, 0) + 100 * n / total
    return out


def main():
    score = json.loads((OUT / "score_GC2a.json").read_text())
    plant = json.loads((OUT / "pos_GC2a.json").read_text())
    null = shares(score["null"]["counts"])
    planted = shares([(d["ratio"], 1) for d in plant["draws"]])
    top = 5 * (int(max(*null.values(), *planted.values()) / 5) + 1)

    svg = g.Svg(760)
    g.caption(svg, 70, 24, "Vowel after ch and sh: page-to-page variation, GC2a",
              f"Pages by e, o, a, y within section, language and hand. {score['pages']} pages, "
              f"{score['units']:,} units, df {score['df']}. 1.0 is sampling alone.")
    null_name, plant_name = "permuted within stratum (10,000)", "planted .10 switch (20 draws)"
    g.legend(svg, 670, 66, [(plant_name, g.SERIES[0]), (null_name, g.SERIES[-1])])
    x, y, w, h = 70, 80, 600, 240
    xmap, ymap = g.axes(svg, x, y, w, h, (LO, HI), (0, top), "chi-square / df",
                        "share of draws per 0.04 bin (%)", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: f"{v:.0f}")
    for series, color, name in ((null, g.SERIES[-1], null_name), (planted, g.SERIES[0], plant_name)):
        for i, share in sorted(series.items()):
            left = xmap(LO + i * BIN)
            svg.add(f'<rect x="{left + .5:.1f}" y="{ymap(share):.1f}" width="{xmap(LO + BIN) - x - 1:.1f}" '
                    f'height="{ymap(0) - ymap(share):.1f}" fill="{color}" fill-opacity="0.8">'
                    f'<title>{name}: {LO + i * BIN:.2f} to {LO + (i + 1) * BIN:.2f}, {share:.1f}%</title></rect>')
    seen = xmap(score["ratio"])
    svg.line(seen, ymap(top * .5), seen, ymap(0), g.SERIES[1], 3)
    g.callout(svg, seen, ymap(top * .5), f"manuscript {score['ratio']:.2f}, p = {score['p']:.4f}", dx=-40, dy=-40)
    g.better_hint(svg, x, y, w, h, "axis", label="varies more")
    bottom = g.footnote(svg, ["scripts/t1632_score.py, seed 1632, GC2a-n.txt rendered to EVA with the T442b table"],
                        g.host_specs(), [], y + h + 48, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "t1632.svg").write_text(svg.finish(bottom))
    print("| Bin | permuted % | planted % |\n|---|---:|---:|")
    for i in sorted(set(null) | set(planted)):
        print(f"| {LO + i * BIN:.2f} | {null.get(i, 0):.2f} | {planted.get(i, 0):.1f} |")
    print(f"manuscript {score['ratio']:.3f}, p {score['p']:.5f}")


if __name__ == "__main__":
    main()
