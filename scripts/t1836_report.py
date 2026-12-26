"""T1836: tables and graph from results/t1836/fit.json and heldout.json.
Prints them, and writes the tables between the marks in the README.
Usage: python3 t1836_report.py"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as dg  # noqa: E402

OUT = HERE.parent / "results/t1836"
TRAITS = {"edge": "Edge coupling (T448)", "R": "R", "reset": "Line reset", "wordmi": "Word-pair MI", "near": "Near repeats",
          "oneedit": "One-edit neighbors", "halves": "Halves MI", "drift": "Vocabulary drift rho", "types": "Types per 10k",
          "MF": "MF", "CV": "Word length CV", "Rlast": "R on last words"}
MORE = {"Singletons": (lambda x, e: x["gates"]["single"], ".1%"), "Split share, whole section": (lambda x, e: x.get("split_full", x["split"]), ".1%"),
        "h2 (chars)": (lambda x, e: x["gates"]["h2c"], ".3f"), "Edge coupling (gates)": (lambda x, e: x["gates"]["edge"], ".3f"),
        "Whole-word share of the junction (T242)": (lambda x, e: e.get("junction_share"), ".0%"),
        "Reader, lowest": (lambda x, e: x.get("recovered"), ".2%")}

med = statistics.median


def trait(x, k): return x["t448"][k][0] if k == "drift" else x["t448"][k]


def fmt(k, v):
    if k == "types": return f"{v:,.0f}"
    if k in ("near", "oneedit"): return f"{v:.1%}"
    return f"{v:.3f}"


def label(name):
    arm, j, n, q = name.split("_")
    j, n, q = int(j[1:]) / 100, int(n[1:]), int(q[1:]) / 100
    if arm == "none": return f"T535 ({n} tables, q {q:.2f})" if n == 6 else f"T1835 ({n} tables, q {q:.2f})"
    return f"`{arm}` j {j:g}, q {q:.2f}"


def held(d):
    measured = json.loads((OUT / "control.json").read_text())["junction_measure"]
    names = list(dict.fromkeys([d["chosen"], *(v for v in d["best"].values() if v), "none_j000_n6_q070", "none_j000_n4_q100"]))
    heads = [label(n) + (" (chosen)" if n == d["chosen"] else "") for n in names]
    out = []
    for L in "BA":
        voy = d["voynich"][L]
        keys = [[f"{L}_{n}_seed{s}" for s in range(700, 705)] for n in names]
        runs = [[d["texts"][k] for k in ks] for ks in keys]
        extras = [[d["extra"][k] for k in ks] for ks in keys]
        out += ["", f"### Section {L}", "", "Traits carry the number of seeds out of five that miss them.", "",
                f"| Measure | Voynich {L} | " + " | ".join(heads) + " |", "|---|---:|" + "---:|" * len(names)]
        for k, text in TRAITS.items():
            row = f"| {text} | {fmt(k, trait(voy, k))} |"
            for xs in runs:
                n = sum(k in x["misses"] for x in xs)
                row += f" {fmt(k, med(trait(x, k) for x in xs))}{f' ({n})' if n else ''} |"
            out.append(row)
        out.append("| **Traits missed, median** | |" + "".join(f" **{med(len(x['misses']) for x in xs):g}** |" for xs in runs))
        for text, (get, f) in MORE.items():
            pick = min if text.startswith("Reader") else med
            v = get(voy, {})
            if text.startswith("Whole-word"): v = measured[L]
            out.append(f"| {text} | {'' if v is None else format(v, f)} |"
                       + "".join(f" {format(pick(map(get, xs, es)), f)} |" for xs, es in zip(runs, extras)))
    return out


def grid(d):
    out = ["| Cell | Eligible | Misses | Traits missed (seeds of 3) | Types per 10k | Split | Singletons | h2 | Edge | Edge (gates) | R "
           "| Word-pair MI | Near repeats | Whole-word share | Reader, lowest | Outside band |",
           "|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, c in d["cells"].items():
        missed = ", ".join(f"{k} {n}" for k, n in c["missed"])
        mark = " ◀" if name == d["chosen"] else ""
        yes = "" if c["arm"] == "none" else "yes" if c["eligible"] else "no"
        out.append(f"| {label(name)}{mark} | {yes} | {c['misses']:g} | {missed} | {c['types']:,.0f} | {c['split']:.1%} | "
                   f"{c['singletons']:.1%} | {c['h2']:.3f} | {c['edge']:.3f} | {c['edge_gates']:.3f} | {c['R']:.3f} | {c['wordmi']:.3f} | "
                   f"{c['near']:.1%} | {c['junction_share']:.0%} | {c['reader']:.2%} | {c['outside']:.3f} |")
    return out


SERIES = {"end": ("ending table", dg.SERIES[0]), "join": ("joining step", dg.SERIES[1]), "both": ("both", dg.SERIES[2]),
          "none": ("no added step (T535, T1835)", dg.SERIES[-1])}
SHAPE = {.5: "circle", 1.0: "square", 0.0: "diamond"}


def graph(d):
    voy, bands = d["voynich"]["B"]["t448"], d["bands"]
    W, x0, y0, w, h = 900, 70, 104, 790, 400
    xlim, ylim = (0, 1.7), (0, .13)
    cells = d["cells"]
    assert all(xlim[0] <= c["edge"] <= xlim[1] and ylim[0] <= c["wordmi"] <= ylim[1] for c in cells.values())
    svg = dg.Svg(W)
    dg.caption(svg, 16, 24, "Word-pair MI against edge coupling for the four-table cipher scribe with added steps",
               "Each mark is one fit cell (median of seeds 690-692, section B). Shaded: within the choice rule's band of Voynich B. "
               "Of two like marks, q .70 is the right one.")
    xmap, ymap = dg.Axis(*xlim, x0, x0 + w), dg.Axis(*ylim, y0 + h, y0)
    (mi, mi_w), (edge, edge_w) = bands["wordmi"], bands["edge"]
    for rx, ry, rw, rh in ((xmap(edge - edge_w), y0, xmap(edge + edge_w) - xmap(edge - edge_w), h),
                           (x0, ymap(mi + mi_w), w, ymap(mi - mi_w) - ymap(mi + mi_w))):
        svg.add(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{rw:.1f}" height="{rh:.1f}" fill="{dg.INK_SOFT}" opacity="0.08"/>')
    X, Y = dg.axes(svg, x0, y0, w, h, xlim, ylim, "edge coupling, last glyph to next first glyph (bits above shuffled)",
                   "word-pair MI (bits above shuffled)", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: f"{v:.2f}")
    at = {name: [X(c["edge"]), Y(c["wordmi"])] for name, c in cells.items()}
    for i, a in enumerate(at.values()):
        for b in list(at.values())[i + 1:]:
            if abs(a[0] - b[0]) < 7 and abs(a[1] - b[1]) < 7:
                mid = (a[0] + b[0]) / 2; a[0], b[0] = mid - 6, mid + 6
    for name, c in cells.items():
        series, color = SERIES[c["arm"]]
        dg.marker(svg, SHAPE[c["j"]], *at[name], color,
                  f"{label(name).replace('`', '')}: edge {c['edge']:.3f}, word-pair MI {c['wordmi']:.3f}")
        if c["arm"] == "none": svg.text(at[name][0] - 11, at[name][1] + 4, label(name).split()[0], size=11, fill=dg.INK, anchor="end")
    svg.add(f'<path d="M {X(voy["edge"]) - 7:.1f} {Y(voy["wordmi"]):.1f} h 14 M {X(voy["edge"]):.1f} {Y(voy["wordmi"]) - 7:.1f} v 14" '
            f'stroke="{dg.INK}" stroke-width="2.5" fill="none"/>')
    dg.callout(svg, X(voy["edge"]), Y(voy["wordmi"]), f"Voynich B ({voy['edge']:.3f}, {voy['wordmi']:.3f})", dx=64, dy=-40)
    c = cells[d["chosen"]]
    dg.callout(svg, X(c["edge"]), Y(c["wordmi"]), f"chosen: {label(d['chosen']).replace('`', '')}", dx=44, dy=-30)
    px = 16
    for arm, (series, color) in SERIES.items():
        dg.marker(svg, "diamond" if arm == "none" else "circle", px + 6, 68, color, series)
        svg.text(px + 17, 72, series, size=11, fill=dg.INK)
        px += 36 + dg.text_width(series, 11)
    px += 24
    for j, shape in ((.5, "circle"), (1.0, "square")):
        dg.marker(svg, shape, px + 6, 68, dg.INK_SOFT, f"strength {j:g}")
        svg.text(px + 17, 72, f"strength {j:g}", size=11, fill=dg.INK)
        px += 36 + dg.text_width(f"strength {j:g}", 11)
    height = dg.footnote(svg, ["scripts/t1836_scribe.py over t1835_scribe.py", "Latin Bible, first 56,000 letters",
                               "fit seeds 690-692"], dg.host_specs(), [], y0 + h + 46, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "t1836.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    fit = json.loads((OUT / "fit.json").read_text())
    heldout = json.loads((OUT / "heldout.json").read_text())
    text = (OUT / "README.md").read_text()
    for mark, lines in (("held", held(heldout)), ("grid", grid(fit))):
        body = "\n".join(lines).strip()
        print(body, end="\n\n")
        head, rest = text.split(f"<!-- {mark} -->")
        text = f"{head}<!-- {mark} -->\n{body}\n<!-- end {mark} -->{rest.split(f'<!-- end {mark} -->')[1]}"
    (OUT / "README.md").write_text(text)
    graph(fit)
