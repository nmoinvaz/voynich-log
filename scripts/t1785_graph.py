"""T1785 graph of the topic shares. Usage: python3.14 -I -B scripts/t1785_graph.py; reads results/t1785/score.json."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as D  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "results/t1785"
TEXTS = ("IT2a", "ZL3b", "Dioscorides", "Apicius", "Macer")
NAMES = {"IT2a": "Voynich IT2a", "ZL3b": "Voynich ZL3b (not deciding)", "Dioscorides": "Dioscorides", "Apicius": "Apicius", "Macer": "Macer"}
SECTIONS = (("A", "circle", D.SERIES[0], .14), ("B", "square", D.SERIES[1], -.14))


def main():
    rows = {(r["text"], r["as"]): r for r in json.loads((OUT / "score.json").read_text(encoding="utf-8"))["rows"]
            if r["kind"] == "grouped" and r["merge"] == "none"}
    x, y, w, h = 200, 96, 500, 320
    svg = D.Svg(820)
    D.caption(svg, 16, 24, "Page-topic share of the link between neighboring words",
              "Mean of 5 seeds, 20 shuffles each; the line spans the seeds. Dashed: highest control + .03, the bar IT2a had to pass.")
    ys = lambda v: f"{NAMES[TEXTS[len(TEXTS) - 1 - int(v)]]}" if v == int(v) and 0 <= v < len(TEXTS) else ""
    xm, ym = D.axes(svg, x, y, w, h, (0, .4), (-.5, len(TEXTS) - .5), "topic share (part of the neighbor link that is page topic)", "text",
                    xfmt=lambda v: f"{v:.0%}", yfmt=ys)
    D.legend(svg, x + w, 82, [("paged as Currier A", D.SERIES[0]), ("paged as Currier B", D.SERIES[1])])
    bars = {k: max(rows[t, k]["share"] for t in ("Dioscorides", "Apicius", "Macer")) + .03 for k in "AB"}
    for key, shape, color, shift in SECTIONS:
        bar = bars[key]
        svg.add(f'<line x1="{xm(bar):.1f}" y1="{y}" x2="{xm(bar):.1f}" y2="{y + h}" stroke="{color}" stroke-width="1.5" stroke-dasharray="5 4"/>')
        for i, t in enumerate(TEXTS):
            r = rows[t, key]
            py = ym(len(TEXTS) - 1 - i + shift)
            svg.line(xm(min(r["seeds"])), py, xm(max(r["seeds"])), py, color, 2)
            D.marker(svg, shape, xm(r["share"]), py, color, f"{NAMES[t]}, {key}: {r['share']:.1%}")
            # control labels start right of both dashed lines
            svg.text(xm(max(max(r["seeds"]), *bars.values())) + 8, py + 4, f"{r['share']:.1%}", size=11, fill=D.INK, tabular=True)
    D.better_hint(svg, x, y, w, h, "axis", label="page-bound")
    height = D.footnote(svg, ["T1785 score.json", "IT2a-n, ZL3b-n"],
                        D.host_specs(), [], y + h + 40, repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "topic_share.svg").write_text(svg.finish(height), encoding="utf-8")
    print("| text | A | B |\n|---|---:|---:|")
    for t in TEXTS: print(f"| {NAMES[t]} | {rows[t, 'A']['share']:.4f} | {rows[t, 'B']['share']:.4f} |")


if __name__ == "__main__":
    main()
