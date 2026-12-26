"""T1835: tables and graph from results/t1835/fit.json and heldout.json.
Prints them, and writes the tables between the marks in the README.
Usage: python3 t1835_report.py"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as dg  # noqa: E402

OUT = HERE.parent / "results/t1835"
TRAITS = {"edge": "Edge coupling (T448)", "R": "R", "reset": "Line reset", "wordmi": "Word-pair MI", "near": "Near repeats",
          "oneedit": "One-edit neighbors", "halves": "Halves MI", "drift": "Vocabulary drift rho", "types": "Types per 10k",
          "MF": "MF", "CV": "Word length CV", "Rlast": "R on last words"}
MORE = {"Singletons": (lambda x: x["gates"]["single"], ".1%"), "Split share, whole section": (lambda x: x.get("split_full", x["split"]), ".1%"),
        "h2 (chars)": (lambda x: x["gates"]["h2c"], ".3f"), "Edge coupling (gates)": (lambda x: x["gates"]["edge"], ".3f"),
        "Reader, lowest": (lambda x: x.get("recovered"), ".2%")}

med = statistics.median


def trait(x, k): return x["t448"][k][0] if k == "drift" else x["t448"][k]


def fmt(k, v):
    if k == "types": return f"{v:,.0f}"
    if k in ("near", "oneedit"): return f"{v:.1%}"
    return f"{v:.3f}"


def held(d):
    cells = (d["chosen"], d["t535"])
    heads = [f"{n} tables, q {q:.2f}" for n, q in cells]
    out = []
    for L in "BA":
        voy = d["voynich"][L]
        runs = [[d["texts"][f"{L}_n{n}_q{round(q * 100):03d}_seed{s}"] for s in range(700, 705)] for n, q in cells]
        out += ["", f"### Section {L}", "",
                f"| Measure | Voynich {L} | Chosen: {heads[0]} | Seeds missing | T535 and T1834: {heads[1]} | Seeds missing |",
                "|---|---:|---:|---:|---:|---:|"]
        for k, label in TRAITS.items():
            row = f"| {label} | {fmt(k, trait(voy, k))} |"
            for xs in runs: row += f" {fmt(k, med(trait(x, k) for x in xs))} | {sum(k in x['misses'] for x in xs)}/5 |"
            out.append(row)
        out.append("| **Traits missed, median** | |" + "".join(f" **{med(len(x['misses']) for x in xs):g}** | |" for xs in runs))
        for label, (get, f) in MORE.items():
            pick = min if label.startswith("Reader") else med
            v = "" if get(voy) is None else format(get(voy), f)
            out.append(f"| {label} | {v} |" + "".join(f" {format(pick(map(get, xs)), f)} | |" for xs in runs))
        for head, xs in zip(heads, runs):
            out += ["", f"Missed per seed, {head}: " + "; ".join(f"{700 + i} {', '.join(x['misses'])}" for i, x in enumerate(xs)) + "."]
    return out


def grid(d):
    out = ["| n | q | Misses | Traits missed (seeds of 3) | Types per 10k | Split | Singletons | h2 | Edge | Edge (gates) | R | Word-pair MI "
           "| Near repeats | Reader, lowest | Outside band |",
           "|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    rows = [*d["cells"].items(), ("t535", d["t535_from_t1834"])]
    for name, c in rows:
        missed = ", ".join(f"{k} {n}" for k, n in c["missed"])
        mark = " ◀" if name == d["chosen"] else " (T535)" if name == "t535" else ""
        out.append(f"| {c['n']} | {c['q']:.2f}{mark} | {c['misses']:g} | {missed} | {c['types']:,.0f} | {c['split']:.1%} | "
                   f"{c['singletons']:.1%} | {c['h2']:.3f} | {c['edge']:.3f} | {c['edge_gates']:.3f} | {c['R']:.3f} | {c['wordmi']:.3f} | "
                   f"{c['near']:.1%} | {c['reader']:.2%} | {c['outside']:.3f} |")
    return out


def graph(d):
    voy = d["voynich"]["B"]["t448"]
    W, H, TOP, LEFT = 900, 300, 92, (70, 516)
    svg = dg.Svg(W)
    dg.caption(svg, 16, 24, "Edge coupling and word types of the cipher scribe as it follows the table chart more strictly",
               "Medians of fit seeds 690-692, section B. Line and shading: Voynich B and the band the choice rule uses.")
    series = ((4, "4 tables", dg.SERIES[0]), (5, "5 tables", dg.SERIES[1]), (6, "6 tables (T535)", dg.SERIES[-1]))
    cells = [*d["cells"].values(), d["t535_from_t1834"]]
    panels = (("edge", "edge coupling (T448 excess)", max(.25 * voy["edge"], .02), (0, .45), lambda v: f"{v:.2f}", lambda v: f"{v:.3f}"),
              ("types", "word types per 10,000 words", max(.25 * voy["types"], 300), (1500, 3500), lambda v: f"{v:,.0f}",
               lambda v: f"{v:,.0f}"))
    for x0, (key, label, band, (lo, hi), tick, value) in zip(LEFT, panels):
        w, target = 366, voy[key]
        assert all(lo <= c[key] <= hi for c in cells)
        ymap = dg.Axis(lo, hi, TOP + H, TOP)
        svg.add(f'<rect x="{x0}" y="{ymap(target + band):.1f}" width="{w}" height="{ymap(target - band) - ymap(target + band):.1f}" '
                f'fill="{dg.INK_SOFT}" opacity="0.10"/>')
        X, Y = dg.axes(svg, x0, TOP, w, H, (.66, 1.04), (lo, hi), "chart strictness q in B", label,
                       xfmt=lambda v: f"{v:.2f}", yfmt=tick)
        svg.line(x0, Y(target), x0 + w, Y(target), dg.INK, 1.5)
        svg.text(x0 + w - 4, Y(target) - 5, f"Voynich B {value(target)}", size=11, fill=dg.INK, anchor="end")
        for i, (n, name, color) in enumerate(series):
            mine = [c for c in cells if c["n"] == n]
            pts = [(X(c["q"]) - (10 if n == 6 else 0), Y(c[key])) for c in mine]  # beside the 5-table mark, not on it
            for a, b in zip(pts, pts[1:]): svg.line(*a, *b, color, 2)
            for c, (px, py) in zip(mine, pts):
                dg.marker(svg, dg.SHAPES[i], px, py, color, f"{name}, q {c['q']:.2f}: {value(c[key])}")
        c = d["cells"][d["chosen"]]
        dx, dy = CALLOUT[key]
        dg.callout(svg, X(c["q"]), Y(c[key]), "chosen", dx=dx, dy=dy)
    for i, (n, name, color) in enumerate(series):
        px = 500 + 110 * i + (10 if i else 0)
        dg.marker(svg, dg.SHAPES[i], px, 66, color, name)
        svg.text(px + 11, 70, name, size=11, fill=dg.INK)
    height = dg.footnote(svg, ["scripts/t1835_scribe.py over t1834_scribe.py", "Latin Bible, first 56,000 letters",
                               "fit seeds 690-692"], dg.host_specs(), [], TOP + H + 46, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "t1835.svg").write_text(svg.finish(height))


CALLOUT = {"edge": (-10, 48), "types": (-14, 36)}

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
