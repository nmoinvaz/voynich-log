"""T1799 graph: each candidate's gap and seed values by section, T1798 beside.

Usage: python3.14 -B -s scripts/t1799_graph.py COMMIT, COMMIT being the one that holds the runner."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

RESULTS = Path(__file__).resolve().parent.parent / "results"
CANDS = (("1e-09", "redraw only"), ("1", "beta 1"), ("2", "beta 2"))
SPLITS = (("t1799", "this split", D.SERIES[0], -18, range(21, 26)),
          ("t1798", "T1798's split", D.SERIES[-1], 18, range(11, 16)))


def main():
    got = {t: {s: json.loads((RESULTS / t / f"manuscript_{s}.jsonl").read_text()) for s in "AB"} for t, *_ in SPLITS}
    values = [v for t in got.values() for r in t.values() for c, _ in CANDS for v in r["gaps"][c]["seeds"]]
    lo, hi = min(values) - .02, max(values) + .025
    w, h, y = 300, 320, 130
    svg = D.Svg(820)
    D.caption(svg, 16, 24, "Bits the scribe's text loses on pages it never saw",
              "Gap: bits per glyph of a model trained on the scribe's pages, less one trained on the fit pages. "
              "Line: mean of 5 seeds. Dots: seeds.")
    D.legend(svg, 804, 62, [(name, color) for _, name, color, _, _ in SPLITS])
    print("| section | candidate | split | gap | min | max |\n|---|---|---|---:|---:|---:|")
    for x, sec in zip((76, 440), "AB"):
        svg.text(x, y - 36, f"Currier {sec}", size=12, fill=D.INK)
        svg.text(x, y - 20, f"D = {got['t1799'][sec]['D']:+.4f} here, {got['t1798'][sec]['D']:+.4f} in T1798 "
                            "(supported at +.015)", size=10)
        xm, ym = D.axes(svg, x, y, w, h, (-.5, len(CANDS) - .5), (lo, hi), "junction step", "gap (bits per glyph)",
                        xfmt=lambda v: CANDS[int(v)][1], yfmt=lambda v: f"{v:.2f}")
        for i, (key, name) in enumerate(CANDS):
            for task, split, color, shift, seeds in SPLITS:
                g = got[task][sec]["gaps"][key]
                px = xm(i) + shift
                svg.line(px, ym(min(g["seeds"])), px, ym(max(g["seeds"])), color, 2)
                svg.line(px - 11, ym(g["mean"]), px + 11, ym(g["mean"]), color, 3)
                for n, (seed, v) in enumerate(zip(seeds, g["seeds"])):
                    D.marker(svg, "circle", px + (n - 2) * 3, ym(v), color,
                             f"{sec}, {name}, {split}, seed {seed}: {v:.4f}")
                svg.text(px, ym(max(g["seeds"])) - 10, f"{g['mean']:.3f}", size=10, fill=D.INK, anchor="middle",
                         tabular=True)
                print(f"| {sec} | {name} | {split} | {g['mean']:.4f} | {min(g['seeds']):.4f} | {max(g['seeds']):.4f} |")
    b = got["t1799"]["B"]
    D.callout(svg, xm(1) - 18, ym(b["gaps"]["1"]["mean"]), f"B misses by {.015 - b['D']:.4f}", dx=28, dy=42)
    D.better_hint(svg, 440, y, w, h, "right", reverse=True)
    height = D.footnote(svg, [f"scripts/t1799_run.py at {sys.argv[1]}", "T1798 at 3c771333b", "ZL3b-n.txt"],
                        D.host_specs(), [], y + h + 40, repo_url="https://github.com/nmoinvaz/voynich-log")
    (RESULTS / "t1799/gap.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
