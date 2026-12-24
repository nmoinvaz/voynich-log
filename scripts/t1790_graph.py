"""T1790 graph of the topic shares. Usage: python3.14 -I -B scripts/t1790_graph.py; reads score.json of T1790 and T1785."""
import json, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as D  # noqa: E402

RESULTS = Path(__file__).resolve().parent.parent / "results"
# (text, source of its rows, row label)
TEXTS = (("IT2a", "t1790", "Voynich IT2a"),
         ("Timm", "t1790", "Timm"),
         ("own", "t1790", "Timm, own 29-line pages"),
         ("Timm lines dealt at random", "t1790", "Timm, lines dealt at random"),
         ("Naibbe", "t1790", "Naibbe ciphertext"),
         ("Dioscorides", "t1785", "Dioscorides"),
         ("Apicius", "t1785", "Apicius"),
         ("Macer", "t1785", "Macer"))
SECTIONS = (("A", "circle", D.SERIES[0], .14), ("B", "square", D.SERIES[1], -.14))


def load():
    rows = {}
    for task in ("t1790", "t1785"):
        for r in json.loads((RESULTS / task / "score.json").read_text(encoding="utf-8"))["rows"]:
            if r["kind"] == "own 29-line":
                rows["own", "-"] = r
            elif r["kind"] == "grouped" and r.get("merge", "none") == "none" and (task == "t1790" or r["text"] in ("Dioscorides", "Apicius", "Macer")):
                rows[r["text"], r["as"]] = r
    return rows


def main():
    rows = load()
    x, y, w, h = 200, 96, 500, 400
    svg = D.Svg(820)
    D.caption(svg, 16, 24, "Page-topic share of the link between neighboring words",
              "Median of 5 seeds; the line spans the seeds. Dashed: IT2a's median. Timm at or past it at both sizes refutes.")
    n = len(TEXTS)
    # the axis ticks skip rows, so blank ticks hold the margin and every row gets its own label
    xm, ym = D.axes(svg, x, y, w, h, (0, .55), (-.5, n - .5), "topic share (part of the neighbor link that is page topic)", "text",
                    xfmt=lambda v: f"{v:.0%}", yfmt=lambda v: " " * max(len(name) for _, _, name in TEXTS))
    for i, (_, _, name) in enumerate(TEXTS):
        py = ym(n - 1 - i)
        svg.line(x, py, x + w, py, D.GRID)
        svg.text(x - 6, py + 4, name, size=11, anchor="end")
    D.legend(svg, x + w, 82, [("paged as Currier A", D.SERIES[0]), ("paged as Currier B", D.SERIES[1]), ("own pages", D.SERIES[-1])])
    bars = sorted(statistics.median(rows["IT2a", k]["seeds"]) for k in "AB")
    for key, _, color, _ in SECTIONS:
        bar = xm(statistics.median(rows["IT2a", key]["seeds"]))
        svg.add(f'<line x1="{bar:.1f}" y1="{y}" x2="{bar:.1f}" y2="{y + h}" stroke="{color}" stroke-width="1.5" stroke-dasharray="5 4"/>')
    print("| text | A | B | own pages |\n|---|---:|---:|---:|")
    for i, (text, _, name) in enumerate(TEXTS):
        marks = (("-", "diamond", D.SERIES[-1], 0),) if text == "own" else SECTIONS
        cells = {}
        for key, shape, color, shift in marks:
            seeds = rows[text, key]["seeds"]
            mid = statistics.median(seeds)
            cells[key] = f"{mid:.4f}"
            py = ym(n - 1 - i + shift)
            svg.line(xm(min(seeds)), py, xm(max(seeds)), py, color, 2)
            D.marker(svg, shape, xm(mid), py, color, f"{name}, {key}: {mid:.1%}")
            # a value label moves past a dashed line it would sit on
            label = xm(max(seeds)) + 8
            for bar in bars:
                if label - 4 < xm(bar) < label + 40: label = xm(bar) + 8
            svg.text(label, py + 4, f"{mid:.1%}", size=11, fill=D.INK, tabular=True)
        print(f"| {name} | {cells.get('A', '')} | {cells.get('B', '')} | {cells.get('-', '')} |")
    D.callout(svg, xm(statistics.median(rows["Timm", "A"]["seeds"])), ym(n - 2 + .14), "past IT2a: refuted", dx=80, dy=-24)
    D.better_hint(svg, x, y, w, h, "axis", label="page-bound")
    height = D.footnote(svg, ["T1790 score.json", "T1785 score.json", "Timm generated_text.txt, seed 19"],
                        D.host_specs(), [], y + h + 40, repo_url="https://github.com/nmoinvaz/voynich-log")
    (RESULTS / "t1790/topic_share.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
