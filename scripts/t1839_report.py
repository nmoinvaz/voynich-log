"""T1839: tables and graph from results/t1839/fit.json and heldout.json.
Prints them, and writes the tables between the marks in the README.
Usage: python3 t1839_report.py"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as dg  # noqa: E402
import t1836_report as R  # noqa: E402

OUT = R.OUT = HERE.parent / "results/t1839"
J_GRID, Q_GRID = (.05, .1, .15, .2), (.8, .9)
T1836 = "join_j050_n4_q050"
NAMED = {"none_j000_n6_q070": "T535 (6 tables, q 0.70)", "none_j000_n4_q100": "T1835 (4 tables, q 1.00)",
         T1836: "T1836 (`join` j 0.5, q 0.50)"}


def name(arm, j, q): return f"{arm}_j{round(j * 100):03d}_n4_q{round(q * 100):03d}"


GRID = [name("join", j, q) for j in J_GRID for q in Q_GRID]


def label(k):
    if k in NAMED: return NAMED[k]
    arm, j, _, q = k.split("_")
    j, q = int(j[1:]) / 100, int(q[1:]) / 100
    return f"no step, q {q:.2f}" if arm == "none" else f"`join` j {j:.2f}, q {q:.2f}"


R.label = label
STRICT = {q: dg.SERIES[i] for i, q in enumerate(Q_GRID)}
OTHER = dg.SERIES[-1]


def graph(d):
    voy, bands = d["voynich"]["B"]["t448"], d["bands"]
    cells = d["cells"]
    W, x0, y0, w, h = 900, 70, 104, 790, 440
    xlim, ylim = (0, .6), (0, .13)
    assert all(xlim[0] <= c["edge"] <= xlim[1] and ylim[0] <= c["wordmi"] <= ylim[1] for c in cells.values())
    svg = dg.Svg(W)
    dg.caption(svg, 16, 24, "Word-pair MI against edge coupling for the four-table cipher scribe with a weak joining step",
               "Each mark is one fit cell (median of seeds 690-692, section B). Numbers are the joining strength j. "
               "Shaded: within a quarter of Voynich B.")
    xmap, ymap = dg.Axis(*xlim, x0, x0 + w), dg.Axis(*ylim, y0 + h, y0)
    (mi, mi_w), (edge, edge_w) = bands["wordmi"], bands["edge"]
    for rx, ry, rw, rh in ((xmap(edge - edge_w), y0, xmap(edge + edge_w) - xmap(edge - edge_w), h),
                           (x0, ymap(mi + mi_w), w, ymap(mi - mi_w) - ymap(mi + mi_w))):
        svg.add(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{rw:.1f}" height="{rh:.1f}" fill="{dg.INK_SOFT}" opacity="0.08"/>')
    X, Y = dg.axes(svg, x0, y0, w, h, xlim, ylim, "edge coupling, last glyph to next first glyph (bits above shuffled)",
                   "word-pair MI (bits above shuffled)", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: f"{v:.2f}")
    at = lambda c: (X(c["edge"]), Y(c["wordmi"]))
    for i, q in enumerate(Q_GRID):
        chain = [cells[name("none", 0.0, q)], *(cells[name("join", j, q)] for j in J_GRID)]
        for a, b in zip(chain, chain[1:]): svg.line(*at(a), *at(b), STRICT[q], 1.5)
        for c in chain:
            step = c["arm"] == "join"
            dg.marker(svg, "circle" if step else "diamond", *at(c), STRICT[q],
                      f"j {c['j']:.2f}, q {q:.2f}: edge {c['edge']:.3f}, word-pair MI {c['wordmi']:.3f}")
            x, y = at(c)
            if c is cells[d["chosen"]]: continue
            svg.text(x + 8 if i else x, y - 6 if i else y + 19, f"{c['j']:g}".lstrip("0") or "0", size=10, fill=dg.INK,
                     anchor="start" if i else "middle")
    for k, text in NAMED.items():
        c = cells[k]
        short = text.split()[0]
        dg.marker(svg, "square", *at(c), OTHER, f"{text.replace('`', '')}: edge {c['edge']:.3f}, word-pair MI {c['wordmi']:.3f}")
        svg.text(at(c)[0] + 10, at(c)[1] + 4, short, size=11, fill=dg.INK)
    vx, vy = X(voy["edge"]), Y(voy["wordmi"])
    svg.add(f'<path d="M {vx - 7:.1f} {vy:.1f} h 14 M {vx:.1f} {vy - 7:.1f} v 14" stroke="{dg.INK}" stroke-width="2.5" fill="none"/>')
    dg.callout(svg, vx, vy, f"Voynich B ({voy['edge']:.3f}, {voy['wordmi']:.3f})", dx=96, dy=34)
    c = cells[d["chosen"]]
    dg.callout(svg, *at(c), f"chosen: j {c['j']:g}, q {c['q']:.2f}", dx=60, dy=-64)
    px = 16
    for shape, color, text in [("circle", STRICT[q], f"joining step, strictness q {q:.2f}") for q in Q_GRID] + \
                              [("diamond", dg.INK_SOFT, "no step"), ("square", OTHER, "earlier chosen cells")]:
        dg.marker(svg, shape, px + 6, 68, color, text)
        svg.text(px + 17, 72, text, size=11, fill=dg.INK)
        px += 36 + dg.text_width(text, 11)
    height = dg.footnote(svg, ["scripts/t1839_scribe.py over t1836_scribe.py", "Latin Bible, first 56,000 letters",
                               "fit seeds 690-692"], dg.host_specs(), [], y0 + h + 46, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "t1839.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    fit = json.loads((OUT / "fit.json").read_text())
    heldout = json.loads((OUT / "heldout.json").read_text())
    for k, c in fit["cells"].items():
        if k not in GRID: fit["cells"][k] = {**c, "arm": "none"}
    text = (OUT / "README.md").read_text()
    held = R.held({**heldout, "best": {"t1836": T1836}})
    for mark, lines in (("held", held), ("grid", R.grid(fit))):
        body = "\n".join(lines).strip()
        print(body, end="\n\n")
        head, rest = text.split(f"<!-- {mark} -->")
        text = f"{head}<!-- {mark} -->\n{body}\n<!-- end {mark} -->{rest.split(f'<!-- end {mark} -->')[1]}"
    (OUT / "README.md").write_text(text)
    graph(json.loads((OUT / "fit.json").read_text()))
