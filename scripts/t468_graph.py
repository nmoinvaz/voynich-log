"""T468 graph: traits missed and near-repeat excess. Usage: t468_graph.py T468.json OUT.svg"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as dg  # noqa: E402

ROWS = [("Voynich", "Voynich"), ("Grimoire", "Grimoire"), ("Notoria", "Notoria"), ("Heptameron", "Heptameron"),
        ("Agrippa", "Agrippa"), ("Exorcism OCR", "Exorcism*"), ("Pliny", "Pliny"), ("Bible", "Bible"), ("Timm", "Timm")]


def main(src, out):
    d = json.load(open(src)); res, cv = d["res"], d["counting"]
    def get(L, n): return res[L].get(f"{n}|{'eva' if n in ('Voynich', 'Timm') else cv.get(n)}")
    colors = {"A": dg.SERIES[0], "B": dg.SERIES[1]}
    svg = dg.Svg(860); step = 80
    panels = [("Traits missed, of 12", "Version with fewer misses in A, poured into the A and B layouts", (0, 12),
               "traits missed (lower is better)", lambda r: len(r["missed"]), lambda v: f"{v:.0f}", True),
              ("Near-repeat excess over shuffled order", "The mechanism in question: closer to Voynich is better", (-30, 40),
               "near-repeat excess (%)", lambda r: 100 * r["near"], lambda v: f"{v:+.0f}%", False)]
    top = 16
    for title, sub, (lo, hi), ylabel, value, fmt, misses in panels:
        y = dg.caption(svg, 16, top + 8, title, sub)
        dg.legend(svg, 830, top + 8, [("Currier A", colors["A"]), ("Currier B", colors["B"])])
        x, w, h = 72, step * len(ROWS), 210
        _, ym = dg.axes(svg, x, y, w, h, (0, 1), (lo, hi), "plaintext or generator", ylabel, xfmt=lambda v: "",
                        yfmt=lambda v: f"{v:g}")
        for i, (name, label) in enumerate(ROWS):
            cx = x + step * (i + .5)
            svg.text(cx, y + h + 15, label, size=11, anchor="middle")
            for L, dx in (("A", -9), ("B", 9)):
                r = get(L, name)
                if name == "Voynich" and misses: v = 0
                else: v = value(r)
                dg.marker(svg, "circle" if L == "A" else "square", cx + dx, ym(v), colors[L], f"{label} {L}: {fmt(v)}")
                svg.text(cx + dx * 1.7, ym(v) - 9, f"{v:.0f}" if misses else f"{v:+.0f}", size=9, anchor="middle", tabular=True)
        if misses:
            dg.callout(svg, x + step * 1.5 - 9, ym(len(get("A", "Grimoire")["missed"])), "one fewer than Pliny in A, none in B", dx=60, dy=55)
            dg.better_hint(svg, x, y, w, h, "right", reverse=True)
        else:
            dg.callout(svg, x + step * 3.5 + 9, ym(100 * get("B", "Heptameron")["near"]), "matches, 5k words only", dx=56, dy=4)
        top = y + h + 56
    height = dg.footnote(svg, ["T468, scripts/t468_spellbook.py", "* noisy OCR, descriptive only"], "",
                         ["short texts fill only part of a layout"], top - 10)
    Path(out).write_text(svg.finish(height))
    for name, _ in ROWS[1:]:
        print(name, *(f"{L}: {len(get(L, name)['missed'])} missed, near {get(L, name)['near']:+.1%}" for L in "AB"), sep="  ")


if __name__ == "__main__":
    main(*sys.argv[1:3])
