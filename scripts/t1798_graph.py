"""T1798 graph: each candidate's gap and seed values by section. Usage: python3.14 -B -s scripts/t1798_graph.py"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "results/t1798"
CANDS = (("0", "no step", False), ("1e-09", "redraw only", True), ("1", "beta 1", True),
         ("1.25", "beta 1.25", False), ("2", "beta 2", True))


def main():
    got = {s: json.loads((OUT / f"manuscript_{s}.jsonl").read_text()) for s in "AB"}
    values = [v for r in got.values() for g in r["gaps"].values() for v in g["seeds"]]
    lo, hi = min(values) - .03, max(values) + .03
    w, h, y = 300, 320, 130
    svg = D.Svg(820)
    D.caption(svg, 16, 24, "Bits the scribe's text loses on even pages it never saw",
              "Gap: bits per glyph of a model trained on the scribe's pages, less one trained on the odd pages. Dots: seeds 11 to 15.")
    D.legend(svg, 804, 62, [("decides", D.SERIES[0]), ("beside", D.SERIES[-1])])
    print("| section | candidate | gap | min | max |\n|---|---|---:|---:|---:|")
    for x, (sec, r) in zip((76, 440), got.items()):
        cands = [c for c in CANDS if c[0] in r["gaps"]]
        svg.text(x, y - 36, f"Currier {sec}", size=12, fill=D.INK)
        svg.text(x, y - 20, f"D = {r['D']:+.4f} (supported at .015 or more, refuted at .005 or less)", size=10)
        xm, ym = D.axes(svg, x, y, w, h, (-.5, len(cands) - .5), (lo, hi), "junction step", "gap (bits per glyph)",
                        xfmt=lambda v: cands[int(v)][1], yfmt=lambda v: f"{v:.2f}")
        for i, (key, name, decides) in enumerate(cands):
            g = r["gaps"][key]
            color = D.SERIES[0] if decides else D.SERIES[-1]
            px = xm(i)
            svg.line(px, ym(min(g["seeds"])), px, ym(max(g["seeds"])), color, 2)
            svg.line(px - 14, ym(g["mean"]), px + 14, ym(g["mean"]), color, 3)
            for seed, v in zip(range(11, 16), g["seeds"]):
                D.marker(svg, "circle", px + (seed - 13) * 3, ym(v), color, f"{sec}, {name}, seed {seed}: {v:.4f}")
            svg.text(px, ym(max(g["seeds"])) - 10, f"{g['mean']:.3f}", size=11, fill=D.INK, anchor="middle", tabular=True)
            print(f"| {sec} | {name} | {g['mean']:.4f} | {min(g['seeds']):.4f} | {max(g['seeds']):.4f} |")
    D.better_hint(svg, 440, y, w, h, "right", reverse=True)
    height = D.footnote(svg, ["scripts/t1798_run.py at 327bd1fba, manuscript_A.jsonl and manuscript_B.jsonl", "ZL3b-n.txt"],
                        D.host_specs(), [], y + h + 40, repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "gap.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
