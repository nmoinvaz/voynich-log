"""T1778 graph: each glyph's U_g over its own text's U_space, ZL3b beside the deciding models.
Usage: python3.14 -B -s scripts/t1778_graph.py"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as G  # noqa: E402

OUT = HERE.parent / "results/t1778"
W, X0, Y0, PW, PH, STEP = 920, 64, 104, 800, 250, 340
SERIES = [("ZL3b", "square", G.SERIES[-1], -12), ("T213", "circle", G.SERIES[0], -4),
          ("T333", "diamond", G.SERIES[1], 4), ("T486", "triangle", G.SERIES[2], 12)]


def main():
    res = json.loads((OUT / "score.json").read_text())
    gate = json.loads((OUT / "gate.json").read_text())
    svg = G.Svg(W)
    svg.text(16, 24, "Do the junction models match the Voynich's memory glyph by glyph?", size=14, fill=G.INK, weight="bold")
    svg.text(16, 42, "Each glyph's U_g over the same text's U_space. Under the line at 1, the glyph carries less memory than the space.", size=11)
    svg.text(16, 57, "Glyphs eligible in ZL3b, in its order. Medians of five statistic seeds. Log scale.", size=11)
    G.legend(svg, W - 16, 76, [(f"{name} ({shape})", color) for name, shape, color, _ in SERIES])
    for k, lg in enumerate("AB"):
        y = Y0 + k * STEP
        z = gate["medians"][f"ZL {lg}"]
        texts = {"ZL3b": z, **{r["model"]: r for r in res["rows"] if r["section"] == lg}}
        glyphs = sorted(z["U"], key=z["U"].get)
        matched = ", ".join(f"{m} {'matches' if texts[m]['match'] else 'does not match'}" for m, _, _, _ in SERIES[1:])
        svg.text(X0, y - 10, f"Currier {lg}: {matched}", size=12, fill=G.INK, weight="bold")
        xm, ym = G.axes(svg, X0, y, PW, PH, (-.5, len(glyphs) - .5), (.02, 15, "log"), "in-word glyph g", "U_g / U_space",
                        xfmt=lambda v: "", yfmt=lambda v: f"{v:g}")
        svg.line(X0, ym(1), X0 + PW, ym(1), G.INK, 1.5)
        svg.text(X0 + PW + 4, ym(1) + 4, "space", size=11, fill=G.INK)
        for i, g in enumerate(glyphs):
            svg.text(xm(i), y + PH + 15, g, size=11, anchor="middle")
            for name, shape, color, dx in SERIES:
                t = texts[name]
                if g not in t["U"]: continue
                v = t["U"][g] / t["u_space"]
                G.marker(svg, shape, xm(i) + dx, ym(v), color, f"{name} {lg} {g}: U_g {t['U'][g]:.4f}, {v:.2f} of its space")
        if lg == "A":
            a, t = glyphs.index("a"), texts["T486"]
            G.callout(svg, xm(a) - 12, ym(z["U"]["a"] / z["u_space"]), "ZL3b a sits at the space", dx=-20, dy=-60)
            G.callout(svg, xm(glyphs.index("e")) + 12, ym(t["U"]["e"] / t["u_space"]), "T486 e falls under its space", dx=30, dy=44)
    height = G.footnote(svg, ["scripts/t1778_score.py, t1778_stat.py (statistic of T1774 at 49da9815)", "ZL3b-n IVTFF"],
                        G.host_specs(), [], Y0 + STEP + PH + 40, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "glyph_memory.svg").write_text(svg.finish(height))
    for r in res["rows"]:
        print(r["model"], r["section"], " ".join(f"{g} {v / r['u_space']:.2f}" for g, v in sorted(r["U"].items())))


if __name__ == "__main__":
    main()
