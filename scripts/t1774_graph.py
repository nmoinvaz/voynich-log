"""T1774 graph: each model's S against its U_space over ZL3b's, one panel per section.
Usage: python3.14 -B -s scripts/t1774_graph.py"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as G  # noqa: E402

OUT = HERE.parent / "results/t1774"
# label offsets (dx, dy, anchor) where the default right of the marker would collide
AT = {("A", "T335"): (0, 18, "middle"), ("A", "T530"): (-10, 4, "end"), ("A", "T466"): (-10, -4, "end"),
      ("A", "ZL3b"): (0, -11, "middle"), ("B", "ZL3b"): (9, -5, "start"), ("B", "T335"): (-9, -5, "end"),
      ("B", "T333"): (0, 19, "middle"), ("B", "T530"): (-10, 4, "end"), ("B", "T467"): (10, 6, "start"), ("B", "T466"): (0, 18, "middle")}
W, H, X0, Y0, PW, PH = 920, 0, 64, 96, 360, 320


def main():
    res = json.loads((OUT / "score.json").read_text())
    gate = json.loads((OUT / "gate.json").read_text())
    svg = G.Svg(W)
    svg.text(16, 24, "Do the junction generators make a space that carries memory like a glyph?", size=14, fill=G.INK, weight="bold")
    svg.text(16, 42, "A model passes a section inside the shaded box with word-length cv at most .40. Medians of five statistic seeds.", size=11)
    G.legend(svg, W - 16, 62, [("model, cv at most .40", G.SERIES[0]), ("model, cv over .40 (diamond)", G.SERIES[1]),
                               ("Voynich ZL3b (square)", G.SERIES[-1])])
    for k, lg in enumerate("AB"):
        x = X0 + k * (PW + 96)
        svg.text(x, Y0 - 12, f"Currier {lg}", size=12, fill=G.INK, weight="bold")
        xm, ym = G.axes(svg, x, Y0, PW, PH, (.3, 1.8), (0, .8), "U_space / ZL3b U_space", "S (share of glyphs below the space)",
                        xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: f"{v:.1f}")
        svg.add(f'<rect x="{xm(.5):.1f}" y="{Y0}" width="{x + PW - xm(.5):.1f}" height="{ym(.25) - Y0:.1f}" '
                f'fill="{G.SERIES[2]}" fill-opacity="0.10"/>')
        z = gate["runs"][f"ZL {lg}"]["1774"]
        points = [("ZL3b", 1.0, sorted(v["S"] for v in gate["runs"][f"ZL {lg}"].values())[2], z["cv"], "square", G.SERIES[-1])]
        points += [(r["model"], r["ratio"], r["S"], r["cv"], "diamond" if r["cv"] > .40 else "circle",
                    G.SERIES[1] if r["cv"] > .40 else G.SERIES[0]) for r in res["rows"] if r["section"] == lg]
        for name, ratio, S, cv, shape, color in points:
            px, py = xm(ratio), ym(S)
            G.marker(svg, shape, px, py, color, f"{name} {lg}: S {S:.2f}, U_space ratio {ratio:.2f}, cv {cv:.2f}")
            dx, dy, anchor = AT.get((lg, name), (9, 4, "start"))
            svg.text(px + dx, py + dy, name, size=11, fill=G.INK, anchor=anchor)
        if k == 1: G.better_hint(svg, x, Y0, PW, PH, "right", label="passes")
    height = G.footnote(svg, ["scripts/t1774_score.py, t1774_stat.py (statistic of t1774_explore.py at dc1e8060)", "ZL3b-n IVTFF"],
                        G.host_specs(), [], Y0 + PH + 40, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "space_memory.svg").write_text(svg.finish(height))
    for r in res["rows"]: print(f"{r['model']} {r['section']}  S {r['S']:.2f}  ratio {r['ratio']:.2f}  cv {r['cv']:.2f}")


if __name__ == "__main__":
    main()
